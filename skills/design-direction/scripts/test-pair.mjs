#!/usr/bin/env node
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const require = process.env.PLAYWRIGHT_ROOT
  ? createRequire(join(resolve(process.env.PLAYWRIGHT_ROOT), 'package.json'))
  : createRequire(import.meta.url)
const { chromium } = require('playwright')
const script = fileURLToPath(new URL('./pair.py', import.meta.url))
const dir = await mkdtemp(join(tmpdir(), 'screenshot-pair-'))
const a = join(dir, 'a.png')
const b = join(dir, 'b.png')
const other = join(dir, 'other.png')
const out = join(dir, 'pair.html')
const task = 'Review <button> & "labels" after scrolling.'
const generate = (second, output, width) =>
  spawnSync('python3', [script, a, second, output, '--task', task, '--width', width], { encoding: 'utf8' })

let browser
try {
  browser = await chromium.launch()
  const page = await browser.newPage({ viewport: { width: 800, height: 900 } })
  for (const [file, width, color] of [[a, 400, '#e6e9ec'], [b, 400, '#dce5db'], [other, 300, '#f1ece5']]) {
    const data = await page.evaluate(({ width, color }) => {
      const canvas = document.createElement('canvas')
      canvas.width = width
      canvas.height = 600
      const context = canvas.getContext('2d')
      context.fillStyle = color
      context.fillRect(0, 0, width, 600)
      return canvas.toDataURL('image/png').split(',')[1]
    }, { width, color })
    await writeFile(file, Buffer.from(data, 'base64'))
  }

  const invalid = join(dir, 'invalid.png')
  await writeFile(invalid, 'not a PNG')
  const rejected = generate(invalid, out, '390')
  assert.equal(rejected.status, 2)
  assert.match(rejected.stderr, /not a PNG/)
  const mismatch = generate(other, out, '390')
  assert.equal(mismatch.status, 2)
  assert.match(mismatch.stderr, /equal dimensions/)
  assert.equal(generate(b, out, '0').status, 2)
  assert.equal(generate(b, a, '390').status, 2)
  const existing = join(dir, 'existing.html')
  await writeFile(existing, 'existing draft')
  assert.equal(generate(b, existing, '390').status, 2)
  assert.equal(await readFile(existing, 'utf8'), 'existing draft')
  await writeFile(invalid, (await readFile(b)).subarray(0, 33))
  const truncated = generate(invalid, out, '390')
  assert.equal(truncated.status, 2)
  assert.match(truncated.stderr, /incomplete PNG/)
  const generated = generate(b, out, '390')
  assert.equal(generated.status, 0, generated.stderr)

  const remote = []
  page.on('request', request => {
    if (/^https?:/.test(request.url())) remote.push(request.url())
  })
  const url = pathToFileURL(out).href
  await page.goto(url)
  assert.equal(await page.locator('#task').textContent(), task)
  assert.equal(await page.getByRole('heading', { name: task }).count(), 1)
  const aButton = page.getByRole('button', { name: 'A', exact: true })
  const bButton = page.getByRole('button', { name: 'B', exact: true })
  const frameA = page.getByRole('button', { name: 'Mark a point on variant A' })
  const frameB = page.getByRole('button', { name: 'Mark a point on variant B' })
  const feedback = page.locator('#feedback')
  const note = page.locator('#note')
  const copy = page.getByRole('button', { name: 'Copy feedback' })
  assert.equal(await aButton.getAttribute('aria-pressed'), 'true')
  const imageA = frameA.locator('img:visible')
  const sourceA = await imageA.getAttribute('src')
  assert.equal(await imageA.evaluate(image => image.naturalWidth), 400)
  assert.equal((await frameA.boundingBox()).width, 390)
  assert.equal(await copy.isVisible(), false)

  await frameA.click({ position: { x: 195, y: 292 } })
  await page.getByRole('button', { name: 'Keep' }).click()
  await note.fill('Keep the label visible.')
  const pair = (await feedback.inputValue()).match(/^Pair ([a-f0-9]{12})\./)[1]
  assert.equal(await feedback.inputValue(), `Pair ${pair}. Variant A (x 200, y 299 px). Keep. Keep the label visible.`)
  await bButton.click()
  assert.equal(await bButton.getAttribute('aria-pressed'), 'true')
  const imageB = frameB.locator('img:visible')
  assert.equal(await imageB.evaluate(image => image.naturalHeight), 600)
  assert.notEqual(await imageB.getAttribute('src'), sourceA)
  assert.equal(await copy.isVisible(), false)
  assert.equal(await feedback.inputValue(), '')
  assert.equal(await note.inputValue(), '')

  await frameB.focus()
  await page.keyboard.press('Enter')
  await page.keyboard.press('ArrowRight')
  await page.keyboard.press('Shift+ArrowUp')
  await page.getByRole('button', { name: 'Change' }).click()
  const bFeedback = `Pair ${pair}. Variant B (x 204, y 299 px). Change.`
  assert.equal(await feedback.inputValue(), bFeedback)
  await page.evaluate(() => {
    Object.defineProperty(navigator, 'clipboard', { value: undefined })
  })
  await copy.click()
  assert.match(await page.getByRole('status').textContent(), /Feedback selected/)
  assert.equal(await feedback.evaluate(box => box.selectionEnd - box.selectionStart), bFeedback.length)

  await aButton.click()
  assert.equal(await note.inputValue(), 'Keep the label visible.')
  await page.goto('about:blank')
  await page.goBack()
  await frameA.click({ position: { x: 195, y: 292 } })
  await page.getByRole('button', { name: 'Change' }).click()
  assert.equal(await feedback.inputValue(),
    (`Pair ${pair}. Variant A (x 200, y 299 px). Change. ` + await note.inputValue()).trim())
  await note.evaluate(box => { box.value = 'Restored without input' })
  await page.getByRole('button', { name: 'Change' }).click()
  assert.match(await feedback.inputValue(), /Change\. Restored without input$/)
  await page.reload()
  assert.equal(await feedback.inputValue(), '')
  assert.equal(await note.inputValue(), '')
  assert.deepEqual(remote, [])

  const mobile = await browser.newPage({ viewport: { width: 320, height: 640 }, isMobile: true, hasTouch: true })
  await mobile.goto(url)
  assert.equal(await mobile.evaluate(() => document.documentElement.scrollWidth), 320)
  const mobileFrame = mobile.getByRole('button', { name: 'Mark a point on variant A' })
  assert.equal((await mobileFrame.boundingBox()).width, 288)
  await mobileFrame.tap({ position: { x: 72, y: 108 } })
  await mobile.getByRole('button', { name: 'Unclear' }).tap()
  assert.equal(await mobile.getByLabel('Feedback to paste').inputValue(), `Pair ${pair}. Variant A (x 100, y 150 px). Unclear.`)
  assert.equal(await mobile.locator('button').evaluateAll(buttons =>
    buttons.every(button => button.offsetHeight >= 44 && button.offsetWidth >= 44)), true)
  if (process.env.PAIR_SCREENSHOT) await mobile.screenshot({ path: process.env.PAIR_SCREENSHOT, fullPage: true })
  console.log('Pair passed on Chromium at desktop and 320px touch widths.')
} finally {
  await browser?.close()
  await rm(dir, { recursive: true, force: true })
}
