# Verify what survives an interaction

Use `checkJourney` with an existing Playwright page and fictional data. Choose one user action and the exact controls or content the user expects to keep. Scope each CSS selector to one element in the document at both checkpoints. Begin in the state a user reaches. End the callback when the intended state has settled.

```js
import { checkJourney } from './scripts/journey.mjs'

const result = await checkJourney(page, [
  { selector: '#compose #save', keep: ['center', 'footprint', 'focused', 'unobstructed'] },
  { selector: '#filters [aria-controls="open-items"]', keep: ['selected'] },
  { selector: '#open-items #order-42', keep: ['anchor'], tolerancePx: 2 },
], async () => {
  await page.keyboard.press('Space')
  await page.locator('#compose [data-state="saved"]').waitFor()
})
if (!result.ok) throw new Error(JSON.stringify(result.issues, null, 2))
```

Start with keyboard focus on Save and the Open filter selected. Pick only the predicates the interaction promises.

| Predicate | Checks both checkpoints |
|---|---|
| `center` | The action center stays within the tolerance on each axis. |
| `footprint` | Width and height each stay within the tolerance. |
| `selected` | The control is checked, selected, or pressed using native checked state or the corresponding ARIA attribute. |
| `focused` | The control is the active element and matches `:focus-visible`. |
| `anchor` | The content's top edge stays within the tolerance relative to the viewport. The document scroll offset can change as content above it changes. |
| `unobstructed` | The existing probe reports target-specific clipping or blocked samples. |

The default tolerance is one CSS pixel per coordinate. Every listed target must have a visible box that intersects the layout viewport. Use `unobstructed` for an element that must be fully visible. Expected changes such as an unselected tab becoming selected or focus moving into a modal belong in the interaction's own assertions.

The result holds selector strings, geometry, states and sampled coordinates. Use selectors free of private values. The check takes two snapshots without scrolling. It samples the main document, and focus and selection checks measure browser states. Use rendered review to check styling, focus rings, paint, and what happens between checkpoints.

Run the fictional interaction fixtures from the design-review folder with `PLAYWRIGHT_ROOT=/path/to/project node scripts/test-journey.mjs`.
