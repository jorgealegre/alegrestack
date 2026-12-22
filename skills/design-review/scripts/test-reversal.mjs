#!/usr/bin/env node
import assert from 'node:assert/strict'
import { createRequire } from 'node:module'
import { join, resolve } from 'node:path'
import { checkReversal } from './reversal.mjs'

assert(process.env.PLAYWRIGHT_ROOT, 'Set PLAYWRIGHT_ROOT to a project with Playwright installed')
const require = createRequire(join(resolve(process.env.PLAYWRIGHT_ROOT), 'package.json'))
const { chromium } = require('playwright')
const browser = await chromium.launch()

try {
  const page = await browser.newPage()
  const durationMs = 700

  async function review(variation) {
    return checkReversal(page, {
      target: '#moving',
      open: '#open',
      reverse: '#close',
      opened: '[data-state="open"]',
      closed: '[data-state="closed"]',
      durationMs,
      timeoutMs: 1850,
      reset: async page => {
        await page.goto('about:blank')
        await page.setContent(`<!doctype html>
          <button id="open">Open</button><button id="close">Close</button>
          <div id="moving" data-state="closed" style="width: 30px; height: 30px"></div>
          <script>
            const moving = document.querySelector('#moving')
            const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches
            const duration = reduced ? 0 : ${durationMs}
            const variant = ${JSON.stringify(variation)}
            let motion

            function move(from, to, state) {
              motion?.cancel()
              const transform = px => 'translateX(' + px + 'px)'
              moving.style.transform = transform(to)
              motion = moving.animate(
                [{transform: transform(from)}, {transform: transform(to)}],
                {duration},
              )
              motion.onfinish = () => { moving.dataset.state = state }
            }

            document.querySelector('#open').onclick = () => {
              if (variant === 'idle') return
              if (variant === 'instant') {
                moving.style.transform = 'translateX(200px)'
                moving.dataset.state = 'open'
                return
              }
              moving.dataset.state = 'opening'
              move(0, 200, 'open')
            }
            document.querySelector('#close').onclick = () => {
              const x = new DOMMatrix(getComputedStyle(moving).transform).m41
              moving.dataset.state = 'closing'
              if (variant === 'stuck') {
                move(x, 40, 'closed')
              } else {
                move(x + (variant === 'jump' ? 70 : 0), 0, 'closed')
              }
            }
          </script>`)
        await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve()))))
      },
    })
  }

  const clean = await review('clean')
  assert.deepEqual(clean.runs.map(run => run.fraction), [0.3, 0.7])
  for (const run of clean.runs) {
    assert.equal(run.status, 'completed')
    assert.deepEqual(run.final, { closed: true, returnedToStart: true, animating: false })
    const { actualFraction, beforeIndex, afterIndex, immediateStepPx } = run.interruption
    assert.ok(actualFraction >= run.fraction)
    assert.equal(run.frames[beforeIndex].animating, true)
    assert.equal(run.frames[afterIndex].label, 'after-reverse')
    assert.ok(Math.abs(immediateStepPx[0]) < 1)
    assert.ok(run.frames.some(frame => frame.intervalMs > 0 && Math.abs(frame.stepPx?.[0]) > 0))
  }
  assert.equal(clean.reducedMotion.status, 'completed')
  assert.ok(clean.reducedMotion.openedBeforeReverse)
  assert.ok(clean.reducedMotion.final.returnedToStart)
  const [origin] = clean.reducedMotion.frames[0].positionPx
  const positions = new Set(clean.reducedMotion.frames.map(({ positionPx }) => positionPx[0] - origin))
  assert.deepEqual(positions, new Set([0, 200]))

  for (const example of ['idle', 'instant']) {
    const inactive = await review(example)
    for (const run of inactive.runs) assert.equal(run.status, 'interruption-not-observed')
    assert.equal(inactive.reducedMotion.status, example === 'idle' ? 'timed-out' : 'completed')
  }

  const jump = await review('jump')
  for (const run of jump.runs) {
    assert.equal(run.status, 'completed')
    assert.ok(Math.abs(run.interruption.immediateStepPx[0] - 70) < 1)
  }

  const stuck = await review('stuck')
  for (const run of [...stuck.runs, stuck.reducedMotion]) {
    assert.equal(run.status, 'timed-out')
    assert.deepEqual(run.final, { closed: true, returnedToStart: false, animating: false })
  }
} finally {
  await browser.close()
}
