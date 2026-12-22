#!/usr/bin/env node
import { mkdir } from 'node:fs/promises'
import { join } from 'node:path'

// Samples the current viewport. Very small overlaps can fall between samples.
// Browser hit testing cannot resolve paint per pixel (e.g. transparent image pixels,
// pseudo-elements, shadows, and some masks). Document CSS selectors do not cross
// shadow roots or frames. Inspect screenshots before judging visual quality.
export async function probe(page, selectors) {
  if (!Array.isArray(selectors) || selectors.length === 0 ||
      selectors.some(selector => typeof selector !== 'string' || !selector.trim()) ||
      new Set(selectors).size !== selectors.length) {
    throw new TypeError('Expected a nonempty array of distinct CSS selectors')
  }

  return page.evaluate(selectors => {
    const root = document.documentElement
    const viewport = { width: root.clientWidth, height: root.clientHeight }
    const scrollWidth = Math.max(root.scrollWidth, document.body?.scrollWidth ?? 0)
    const issues = []
    const targets = []
    if (scrollWidth > viewport.width + 1) {
      issues.push({ type: 'horizontal-overflow', pixels: scrollWidth - viewport.width })
    }

    function transparent(element) {
      for (let current = element; current; current = current.parentElement) {
        if (Number(getComputedStyle(current).opacity) === 0) return true
      }
      return false
    }

    function hasPaint(element) {
      const style = getComputedStyle(element)
      const filters = ['backdrop-filter', '-webkit-backdrop-filter'].map(name => style.getPropertyValue(name))
      if (filters.some(value => value && value !== 'none')) return true
      if (style.backgroundColor !== 'rgba(0, 0, 0, 0)' || style.backgroundImage !== 'none') {
        return true
      }
      if (element.matches('img,svg,canvas,video,iframe,object,embed,input,select,textarea,button')) {
        return true
      }
      return [...element.childNodes].some(node => node.nodeType === Node.TEXT_NODE && node.textContent.trim()) ||
        ['::before', '::after'].some(pseudo => {
          const { content } = getComputedStyle(element, pseudo)
          return content !== 'none' && content !== 'normal'
        })
    }

    function roundedBox(style, rect) {
      const length = (value, size) => parseFloat(value) * (value.endsWith('%') ? size / 100 : 1)
      const radii = ['TopLeft', 'TopRight', 'BottomLeft', 'BottomRight'].map(corner => {
        const [x, y = x] = style['border' + corner + 'Radius'].split(' ')
        return [length(x, rect.width), length(y, rect.height)]
      })
      const [tl, tr, bl, br] = radii
      const scale = Math.min(1, rect.width / Math.max(tl[0] + tr[0], bl[0] + br[0]),
        rect.height / Math.max(tl[1] + bl[1], tr[1] + br[1]))
      return (x, y) => radii.every(([rx, ry], i) => {
        const dx = i % 2 ? rect.right - x : x - rect.left
        const dy = i < 2 ? y - rect.top : rect.bottom - y
        if (!(dx < rx * scale && dy < ry * scale)) return true
        return (1 - dx / (rx * scale)) ** 2 + (1 - dy / (ry * scale)) ** 2 <= 1
      })
    }

    const samples = []
    for (const selector of selectors) {
      let matches
      try {
        matches = document.querySelectorAll(selector)
      } catch {
        issues.push({ type: 'invalid-selector', selector })
        continue
      }
      if (matches.length !== 1) {
        issues.push({ type: matches.length ? 'ambiguous' : 'missing', selector, count: matches.length })
        continue
      }

      const element = matches[0]
      const rects = [...element.getClientRects()].filter(rect => rect.width > 0 && rect.height > 0)
      const report = { selector, sampled: 0, clipped: 0, occluded: 0 }
      targets.push(report)
      if (!rects.length || getComputedStyle(element).visibility !== 'visible' || transparent(element)) {
        issues.push({ type: 'hidden', selector })
        continue
      }

      let outside = false
      for (const rect of rects) {
        const left = Math.max(0, rect.left)
        const top = Math.max(0, rect.top)
        const right = Math.min(viewport.width, rect.right)
        const bottom = Math.min(viewport.height, rect.bottom)
        outside ||= left > rect.left || top > rect.top || right < rect.right || bottom < rect.bottom
        if (right <= left || bottom <= top) continue
        const inside = roundedBox(getComputedStyle(element), rect)
        for (let row = 0; row < 7; row++) {
          for (let column = 0; column < 7; column++) {
            const x = left + (column + 0.5) * (right - left) / 7
            const y = top + (row + 0.5) * (bottom - top) / 7
            if (!inside(x, y)) continue
            const nativeHits = new Set(document.elementsFromPoint(x, y))
            samples.push({ x, y, element, report, nativeHits })
          }
        }
      }
      if (outside) issues.push({ type: 'viewport-clipping', selector })
    }

    // Read inherited styles before changing any ancestor. Set inline important
    // values for this synchronous pass so author rules cannot hide overlays.
    const disabled = samples.length ? [...document.querySelectorAll('*')]
      .filter(element => element.style && getComputedStyle(element).pointerEvents === 'none')
      .map(element => [element, element.getAttribute('style')]) : []
    try {
      for (const [element] of disabled) element.style.setProperty('pointer-events', 'auto', 'important')
      for (const { x, y, element, report, nativeHits } of samples) {
        report.sampled++
        const stack = document.elementsFromPoint(x, y)
        const index = stack.findIndex(hit => element.contains(hit))
        if (index < 0) {
          report.clipped++
          report.clippedAt ??= { x, y }
          continue
        }
        const blocker = stack.slice(0, index).find(hit =>
          !hit.contains(element) && (nativeHits.has(hit) || (hasPaint(hit) && !transparent(hit)))
        )
        if (blocker) {
          report.occluded++
          report.occludedAt ??= { x, y, tag: blocker.localName, id: blocker.id || null }
        }
      }
    } finally {
      for (const [element, style] of disabled) {
        if (style === null) element.removeAttribute('style')
        else element.setAttribute('style', style)
      }
    }

    for (const { selector, clipped, clippedAt, occluded, occludedAt } of targets) {
      if (clipped) issues.push({ type: 'clipped', selector, samples: clipped, at: clippedAt })
      if (occluded) issues.push({ type: 'occluded', selector, samples: occluded, at: occludedAt })
    }
    return { ok: issues.length === 0, issues, viewport, scrollWidth, targets }
  }, selectors)
}

// The clip is anchored to the baseline viewport. CSS that moves the target will
// show that movement in the same frame. Call with stable data and settled fonts.
export async function compare(page, selector, disableCSS, outputDir) {
  const target = page.locator(selector)
  if (await target.count() !== 1) throw new Error('Comparison needs exactly one target')
  await target.scrollIntoViewIfNeeded()
  const box = await target.boundingBox()
  if (!box) throw new Error('Comparison target has no bounding box')

  const viewport = await page.evaluate(() => ({
    width: window.innerWidth,
    height: window.innerHeight,
  }))
  const x = Math.max(0, Math.floor(box.x))
  const y = Math.max(0, Math.floor(box.y))
  const width = Math.min(viewport.width, Math.ceil(box.x + box.width)) - x
  const height = Math.min(viewport.height, Math.ceil(box.y + box.height)) - y
  if (width <= 0 || height <= 0) throw new Error('Comparison target is outside the viewport')
  const clip = { x, y, width, height }

  await mkdir(outputDir, { recursive: true })
  const baseline = join(outputDir, 'baseline.png')
  const effectOff = join(outputDir, 'effect-off.png')
  const options = { clip, animations: 'disabled', caret: 'hide', scale: 'css' }
  await page.screenshot({ ...options, path: baseline })
  const style = await page.addStyleTag({ content: disableCSS })
  try {
    await page.screenshot({ ...options, path: effectOff })
  } finally {
    await style.evaluate(element => element.remove())
  }
  return { baseline, effectOff, clip }
}
