#!/usr/bin/env node
import assert from 'node:assert/strict'
import { mkdtemp, readFile, rm } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { compare, probe } from './probe.mjs'

assert(process.env.PLAYWRIGHT_ROOT, 'Set PLAYWRIGHT_ROOT to a project with Playwright installed')
const require = createRequire(join(resolve(process.env.PLAYWRIGHT_ROOT), 'package.json'))
const { chromium } = require('playwright')
const output = await mkdtemp(join(tmpdir(), 'design-review-'))
let browser
try {
  browser = await chromium.launch()
  const page = await browser.newPage({ viewport: { width: 320, height: 240 } })
  await page.setContent(`<!doctype html>
    <style>
      body { margin: 0 }
      #target { position: relative; width: 140px; height: 100px; background: red }
      #cover { position: absolute; z-index: 1; left: 100px; top: 0;
               width: 40px; height: 100px; background: blue }
      #viewport-clip { position: absolute; top: 195px; width: 140px; height: 65px }
      #clip { width: 60px; height: 70px; overflow: hidden }
      #child { width: 140px; height: 70px }
      #wide { width: 375px; height: 1px }
    </style>
    <div id="target"><span>Label</span></div><div id="cover" style="pointer-events: none !important"></div>
    <div id="clip"><div id="child"></div></div>
    <div id="viewport-clip"></div><div id="wide"></div>
    <div id="hidden" hidden></div><i class="duplicate"></i><i class="duplicate"></i>
  `)
  const result = await probe(page, [
    '#target', '#child', '#viewport-clip', '#missing', '#hidden', '.duplicate', '[',
  ])
  assert.equal(result.ok, false)
  assert.equal(result.scrollWidth, 375)
  assert(result.issues.some(issue => issue.type === 'horizontal-overflow' && issue.pixels === 55))
  assert(result.issues.some(issue => issue.type === 'occluded' && issue.at.id === 'cover'))
  const target = result.targets.find(target => target.selector === '#target')
  assert(target.occluded > 0 && target.occluded < target.sampled)
  assert(result.issues.some(issue => issue.type === 'clipped' && issue.selector === '#child'))
  assert(result.issues.some(issue => issue.type === 'viewport-clipping' && issue.selector === '#viewport-clip'))
  assert(result.issues.some(issue => issue.type === 'missing' && issue.selector === '#missing'))
  assert(result.issues.some(issue => issue.type === 'hidden' && issue.selector === '#hidden'))
  assert(result.issues.some(issue => issue.type === 'ambiguous' && issue.count === 2))
  assert(result.issues.some(issue => issue.type === 'invalid-selector' && issue.selector === '['))
  assert.equal(await page.locator('#cover').getAttribute('style'), 'pointer-events: none !important')
  await assert.rejects(probe(page, ['#target', '#target']), TypeError)

  await page.setContent(`<!doctype html>
    <h1>Today</h1>
    <div id="glass" style="position:fixed;inset:0;pointer-events:none;backdrop-filter:blur(8px)"></div>
  `)
  const glass = await probe(page, ['h1'])
  assert(glass.issues.some(issue => issue.type === 'occluded' && issue.at.id === 'glass'))
  await page.locator('#glass').evaluate(node => node.style.backdropFilter = 'none')
  assert.equal((await probe(page, ['h1'])).ok, true)

  await page.setContent(`<!doctype html>
    <style>
      body { margin: 0 }
      #target { margin-top: 400px; margin-bottom: 400px; width: 140px; height: 100px; background: red }
    </style>
    <div id="target"><span>Label</span></div>
  `)
  await page.evaluate(() => {
    for (const [id, width, radius] of [['circle', 44, '50%'], ['pill', 140, '999px']]) {
      const button = document.createElement('button')
      button.id = id
      button.style.cssText = 'position:fixed;top:4px;left:' + (width === 44 ? 4 : 60) +
        'px;width:' + width + 'px;height:44px;border-radius:' + radius
      document.body.append(button)
    }
  })
  assert.deepEqual((await probe(page, ['#circle', '#pill'])).issues, [])
  await page.evaluate(() => document.querySelectorAll('button').forEach(button => button.remove()))
  const shots = await compare(page, '#target', '#target { background: lime }', output)
  assert(await page.evaluate(() => window.scrollY > 0))
  assert.equal((await probe(page, ['#target'])).ok, true)
  assert.deepEqual([shots.clip.width, shots.clip.height], [140, 100])
  const colors = []
  for (const path of [shots.baseline, shots.effectOff]) {
    const png = await readFile(path)
    assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [140, 100])
    colors.push(await page.evaluate(async base64 => {
      const img = new Image()
      img.src = 'data:image/png;base64,' + base64
      await img.decode()
      const context = document.createElement('canvas').getContext('2d')
      context.drawImage(img, 0, 0)
      return Array.from(context.getImageData(100, 50, 1, 1).data)
    }, png.toString('base64')))
  }
  assert.deepEqual(colors, [[255, 0, 0, 255], [0, 255, 0, 255]])
  const getBackground = () => page.locator('#target').evaluate(node => getComputedStyle(node).backgroundColor)
  assert.equal(await getBackground(), 'rgb(255, 0, 0)')

  const failure = {
    locator: selector => page.locator(selector),
    evaluate: callback => page.evaluate(callback),
    addStyleTag: options => page.addStyleTag(options),
    screenshot: async options => {
      if (options.path.endsWith('effect-off.png')) throw new Error('Screenshot failed')
      return page.screenshot(options)
    },
  }
  await assert.rejects(compare(failure, '#target', '#target { background: lime }', output), /Screenshot failed/)
  assert.equal(await getBackground(), 'rgb(255, 0, 0)')
  console.log('Design review probe and comparison fixtures passed')
} finally {
  await browser?.close()
  await rm(output, { recursive: true, force: true })
}
