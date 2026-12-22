#!/usr/bin/env node
export async function checkReversal(page, options) {
  const {
    reset, target, open, reverse, opened, closed, durationMs,
    timeoutMs = 3000, tolerancePx = 1,
  } = options
  if (typeof reset !== 'function' ||
      [target, open, reverse, opened, closed].some(selector => typeof selector !== 'string' || !selector.trim()) ||
      !Number.isFinite(durationMs) || durationMs <= 0 ||
      !Number.isFinite(timeoutMs) || timeoutMs <= durationMs ||
      !Number.isFinite(tolerancePx) || tolerancePx < 0) {
    throw new TypeError('Provide a reset, five selectors, a positive duration, a longer timeout and a nonnegative position tolerance')
  }

  async function run(fraction) {
    await reset(page)
    return page.evaluate(({ fraction, target, open, reverse, opened, closed, durationMs, timeoutMs, tolerancePx }) => {
      function unique(selector) {
        const matches = document.querySelectorAll(selector)
        return matches.length === 1 ? matches[0] : null
      }

      if (document.querySelector(opened)) throw new Error('Reset must not match the opened state')
      document.querySelector(reverse)
      const moving = unique(target)
      const opener = unique(open)
      if (!moving || !opener || typeof opener.click !== 'function' || opener.matches(':disabled') || !unique(closed)) {
        throw new Error('Reset must produce one moving element, one opener and the closed state')
      }

      const frames = []
      const start = performance.now()
      let phase = 'start'
      let interruption = null
      let openedBeforeReverse = false
      let frameId
      let stableFrames = 0

      function sample(label, now = performance.now()) {
        const rect = moving.getBoundingClientRect()
        const positionPx = moving.isConnected && rect.width > 0 && rect.height > 0
          ? [rect.left, rect.top]
          : null
        const previous = frames.at(-1)
        const frame = {
          label,
          elapsedMs: now - start,
          positionPx,
          intervalMs: previous ? now - start - previous.elapsedMs : null,
          stepPx: positionPx && previous?.positionPx
            ? positionPx.map((value, index) => value - previous.positionPx[index])
            : null,
          animating: moving.getAnimations().some(animation => animation.pending || animation.playState === 'running'),
        }
        frames.push(frame)
        return frame
      }

      const initial = sample('initial').positionPx
      if (!initial) throw new Error('The moving element needs a box in the closed state')
      phase = 'opening'
      const started = performance.now()
      opener.click()

      return new Promise(resolve => {
        const timer = setTimeout(() => finish('timed-out'), timeoutMs)
        function finish(status) {
          clearTimeout(timer)
          cancelAnimationFrame(frameId)
          const final = sample('final')
          const closedState = Boolean(unique(closed))
          const returnedToStart = Boolean(final.positionPx &&
            final.positionPx.every((value, index) => Math.abs(value - initial[index]) <= tolerancePx))
          resolve({
            fraction,
            status,
            interruption,
            openedBeforeReverse,
            final: { closed: closedState, returnedToStart, animating: final.animating },
            frames,
          })
        }

        function tick() {
          const now = performance.now()
          const frame = sample(phase, now)
          if (phase === 'opening') {
            const openingElapsedMs = now - started
            const openedState = Boolean(unique(opened)) && !document.querySelector(closed)
            stableFrames = openedState && !frame.animating ? stableFrames + 1 : 0
            const ready = fraction === null ? stableFrames >= 2 : openingElapsedMs >= durationMs * fraction
            if (ready) {
              if (fraction !== null && (!frame.animating || !frame.positionPx ||
                  !frames.some(f => f.positionPx?.some((x, axis) => Math.abs(x - initial[axis]) > tolerancePx)))) {
                finish('interruption-not-observed')
                return
              }
              const reverser = unique(reverse)
              if (!reverser || typeof reverser.click !== 'function' || reverser.matches(':disabled')) {
                finish('reverse-control-unavailable')
                return
              }
              openedBeforeReverse = openedState
              const beforeIndex = frames.length - 1
              reverser.click()
              const after = sample('after-reverse')
              interruption = {
                actualFraction: fraction === null ? null : openingElapsedMs / durationMs,
                beforeIndex,
                afterIndex: frames.length - 1,
                immediateStepPx: after.stepPx,
              }
              stableFrames = 0
              phase = 'closing'
            }
          } else {
            const returned = frame.positionPx &&
              frame.positionPx.every((value, index) => Math.abs(value - initial[index]) <= tolerancePx)
            stableFrames = unique(closed) && !document.querySelector(opened) && returned && !frame.animating ? stableFrames + 1 : 0
            if (stableFrames >= 2) {
              finish('completed')
              return
            }
          }
          frameId = requestAnimationFrame(tick)
        }

        frameId = requestAnimationFrame(tick)
      })
    }, { fraction, target, open, reverse, opened, closed, durationMs, timeoutMs, tolerancePx })
  }

  try {
    await page.emulateMedia({ reducedMotion: 'no-preference' })
    const runs = [await run(0.3), await run(0.7)]
    await page.emulateMedia({ reducedMotion: 'reduce' })
    const reducedMotion = await run(null)
    return { runs, reducedMotion }
  } finally {
    await page.emulateMedia({ reducedMotion: null })
  }
}
