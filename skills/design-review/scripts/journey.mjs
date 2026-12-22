#!/usr/bin/env node
import { probe } from './probe.mjs'

const predicates = ['center', 'footprint', 'selected', 'focused', 'anchor', 'unobstructed']

async function snapshot(page, checks) {
  const targets = await page.evaluate(selectors => selectors.map(selector => {
    let matches
    try {
      matches = document.querySelectorAll(selector)
    } catch {
      return { problem: 'invalid-selector' }
    }
    if (matches.length !== 1) {
      return { problem: matches.length ? 'ambiguous' : 'missing', count: matches.length }
    }
    const target = matches[0]
    const { left, top, right, bottom, width, height } = target.getBoundingClientRect()
    const root = document.documentElement
    const visible = width > 0 && height > 0 && right > 0 && bottom > 0 &&
      left < root.clientWidth && top < root.clientHeight &&
      target.checkVisibility({ opacityProperty: true, visibilityProperty: true })
    return {
      visible,
      center: [left + width / 2, top + height / 2],
      footprint: [width, height],
      anchor: [top],
      selected: target.matches(':checked,[aria-selected="true"],[aria-pressed="true"],[aria-checked="true"]'),
      focused: target === document.activeElement && target.matches(':focus-visible'),
    }
  }), checks.map(({ selector }) => selector))

  const selectors = checks.filter(({ keep }) => keep.includes('unobstructed')).map(({ selector }) => selector)
  const obstruction = new Map(selectors.map(selector => [selector, []]))
  if (selectors.length) {
    const { issues } = await probe(page, selectors)
    for (const { selector, type, samples, at } of issues) {
      if (obstruction.has(selector)) {
        obstruction.get(selector).push({ type, samples, at: at && { x: at.x, y: at.y } })
      }
    }
  }
  return { targets, obstruction }
}

export async function checkJourney(page, checks, interact) {
  if (typeof interact !== 'function' || !Array.isArray(checks) || !checks.length ||
      checks.some(check => !check || typeof check.selector !== 'string' || !check.selector.trim() ||
        !Array.isArray(check.keep) || !check.keep.length ||
        check.keep.some(predicate => !predicates.includes(predicate)) ||
        new Set(check.keep).size !== check.keep.length ||
        (check.tolerancePx !== undefined && (!Number.isFinite(check.tolerancePx) || check.tolerancePx < 0))) ||
      new Set(checks.map(({ selector }) => selector)).size !== checks.length) {
    throw new TypeError('Expected unique CSS targets, known predicates, a nonnegative pixel tolerance, and an interaction')
  }

  const before = await snapshot(page, checks)
  await interact()
  const after = await snapshot(page, checks)
  const issues = []
  for (const [index, { selector, keep, tolerancePx = 1 }] of checks.entries()) {
    const start = before.targets[index]
    const end = after.targets[index]
    for (const [phase, target] of [['before', start], ['after', end]]) {
      if (target.problem) {
        issues.push({ selector, phase, type: target.problem, count: target.count })
      } else if (!target.visible) {
        issues.push({ selector, phase, type: 'outside-or-hidden' })
      }
    }
    if (!start.visible || !end.visible) continue

    for (const predicate of keep) {
      if (predicate === 'unobstructed') {
        for (const [phase, capture] of [['before', before], ['after', after]]) {
          for (const evidence of capture.obstruction.get(selector)) {
            issues.push({ selector, predicate, phase, ...evidence })
          }
        }
      } else if (predicate === 'selected' || predicate === 'focused') {
        if (!start[predicate] || !end[predicate]) {
          issues.push({ selector, predicate, before: start[predicate], after: end[predicate] })
        }
      } else {
        const deltaPx = end[predicate].map((value, coordinate) => value - start[predicate][coordinate])
        if (deltaPx.some(delta => Math.abs(delta) > tolerancePx)) {
          issues.push({ selector, predicate, before: start[predicate], after: end[predicate], deltaPx, tolerancePx })
        }
      }
    }
  }
  return { ok: issues.length === 0, issues }
}
