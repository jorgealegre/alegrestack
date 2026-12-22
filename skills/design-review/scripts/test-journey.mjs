#!/usr/bin/env node
import assert from 'node:assert/strict'
import { createRequire } from 'node:module'
import { join, resolve } from 'node:path'
import { checkJourney } from './journey.mjs'

assert(process.env.PLAYWRIGHT_ROOT, 'Set PLAYWRIGHT_ROOT to a project with Playwright installed')
const require = createRequire(join(resolve(process.env.PLAYWRIGHT_ROOT), 'package.json'))
const { chromium } = require('playwright')
const browser = await chromium.launch()

try {
  const page = await browser.newPage({ viewport: { width: 320, height: 240 } })
  const checks = [
    { selector: '#save', keep: ['center', 'footprint', 'focused', 'unobstructed'] },
    { selector: '#filters [aria-controls="orders"]', keep: ['selected'] },
    { selector: '#orders article', keep: ['anchor'] },
  ]

  async function run(variation) {
    await page.setContent(`<!doctype html>
      <style>
        html { overflow-anchor: none }
        body { margin: 0 }
        #space { height: 340px }
        #orders { min-height: 500px }
        #filters { position: fixed; top: 8px; right: 8px }
        #save { position: fixed; left: 100px; bottom: 10px; width: 100px; height: 40px }
        #cover { position: fixed; z-index: 1; left: 170px; bottom: 10px;
                 width: 30px; height: 40px; background: red; pointer-events: none }
      </style>
      <button id="save">Save</button>
      <div id="filters">
        <button aria-pressed="true" aria-controls="orders">Open</button>
      </div>
      <div id="space"></div>
      <section id="orders"><article>Fictional order</article></section>
      <script>
        document.querySelector('#save').onclick = () => {
          document.querySelector('#save').textContent = 'Saved';
          document.querySelector('#space').style.height = '420px';
          window.scrollTo(0, 340);
        };
      </script>
    `)
    await page.evaluate(() => {
      document.activeElement.blur()
      scrollTo(0, 260)
    })
    await page.locator('#save').focus()
    await page.keyboard.press('Tab')
    await page.keyboard.press('Shift+Tab')
    return checkJourney(page, checks, async () => {
      await page.keyboard.press('Space')
      assert.equal(await page.locator('#save').textContent(), 'Saved')
      assert.equal(await page.evaluate(() => scrollY), 340)
      if (variation) await page.evaluate(variation)
    })
  }

  assert.deepEqual(await run(), { ok: true, issues: [] })

  const withinTolerance = await run(() => {
    document.querySelector('#save').style.transform = 'translateX(1px)'
    window.scrollBy(0, 1)
  })
  assert.equal(withinTolerance.ok, true)

  const moved = await run(() => {
    document.querySelector('#save').style.left = '112px'
  })
  assert.deepEqual(moved.issues, [{
    selector: '#save', predicate: 'center',
    before: [150, 210], after: [162, 210], deltaPx: [12, 0], tolerancePx: 1,
  }])

  const resized = await run(() => {
    const save = document.querySelector('#save')
    save.style.left = '110px'
    save.style.width = '80px'
  })
  assert.deepEqual(resized.issues.map(issue => issue.predicate), ['footprint'])

  const lostState = await run(() => {
    const filter = document.querySelector('#filters button')
    filter.focus()
    filter.setAttribute('aria-pressed', 'false')
  })
  assert.deepEqual(lostState.issues.map(({ predicate, before, after }) => [predicate, before, after]), [
    ['focused', true, false], ['selected', true, false],
  ])

  const lostPlace = await run(() => window.scrollTo(0, 310))
  assert.deepEqual(lostPlace.issues.map(({ predicate, deltaPx }) => [predicate, deltaPx]), [
    ['anchor', [30]],
  ])

  const occluded = await run(() => document.body.insertAdjacentHTML('beforeend', '<div id="cover"></div>'))
  assert.equal(occluded.ok, false)
  assert.deepEqual(occluded.issues.map(({ predicate, phase, type }) => [predicate, phase, type]), [
    ['unobstructed', 'after', 'occluded'],
  ])

  const hidden = await run(() => { document.querySelector('#filters').style.opacity = '0' })
  assert.deepEqual(hidden.issues.map(({ type, phase }) => [type, phase]), [['outside-or-hidden', 'after']])

  const ambiguous = await run(() => {
    document.querySelector('#orders').insertAdjacentHTML('beforeend', '<article>Another order</article>')
  })
  assert.deepEqual(ambiguous.issues.map(({ type, phase, count }) => [type, phase, count]), [['ambiguous', 'after', 2]])

  await page.locator('#filters button').evaluate(filter => filter.setAttribute('aria-pressed', 'false'))
  const wrongBaseline = await checkJourney(page, [checks[1]], async () => {})
  assert.deepEqual(wrongBaseline.issues.map(({ predicate, before, after }) => [predicate, before, after]), [
    ['selected', false, false],
  ])
  await assert.rejects(checkJourney(page, [{ selector: '#save', keep: ['typo'] }], () => {}), TypeError)

  console.log('Design review journey fixtures passed')
} finally {
  await browser.close()
}
