#!/usr/bin/env python3
"""Make a local review page from two equal-sized screenshots."""

import argparse
import base64
import hashlib
import html
from pathlib import Path
import struct
from string import Template


PAGE = Template("""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy"
      content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Compare screenshots</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; background: #f3f2ed; color: #202422;
    font: 1rem/1.5 system-ui, sans-serif;
  }
  main { width: min(100% - 32px, max(27rem, ${limit}px)); margin: 0 auto; padding: 28px 0 44px; }
  h1 { margin: 0; font: 500 clamp(1.25rem, 5vw, 1.65rem)/1.25 Georgia, serif; }
  p { margin: 8px 0; overflow-wrap: anywhere; }
  .task { margin-bottom: 20px; white-space: pre-wrap; overflow-wrap: anywhere; }
  .muted { color: #505952; font-size: .875rem; }
  .row { display: flex; flex-wrap: wrap; gap: 6px; }
  button, textarea { color: inherit; font: inherit; }
  button {
    min-height: 44px; min-width: 44px; padding: 7px 14px;
    background: #fff; border: 1px solid #b9bcb5; border-radius: 8px; cursor: pointer;
  }
  [aria-pressed="true"], #copy { background: #263e34; border-color: #263e34; color: #fff; }
  button:disabled { background: #fff; border-color: #b9bcb5; color: #545c55; cursor: default; }
  :focus-visible { outline: 3px solid #4b685b; outline-offset: 2px; }
  #frame {
    display: block; position: relative; width: 100%; max-width: ${limit}px; padding: 0;
    min-height: 44px; margin: 12px 0 0; border: 0;
    outline-offset: 4px; box-shadow: 0 0 0 1px #b9bcb5; cursor: crosshair;
  }
  #canvas { display: block; position: relative; max-width: ${limit}px; margin: auto; }
  #keys { display: none; }
  #frame:focus-visible + #hint #keys { display: inline; }
  img { display: block; width: 100%; height: auto; border-radius: 8px; }
  #pin {
    position: absolute; width: 18px; height: 18px; border-radius: 50%;
    border: 2px solid white; background: #263e34; box-shadow: 0 0 0 1px #263e34;
    transform: translate(-50%, -50%); pointer-events: none;
  }
  [hidden] { display: none !important; }
  section { border-top: 1px solid #c9cbc4; margin-top: 22px; padding-top: 16px; }
  h2 { font-size: 1.05rem; margin: 0 0 10px; }
  label { display: block; font-weight: 600; margin: 14px 0 4px; }
  textarea {
    display: block; width: 100%; min-height: 64px; padding: 9px 10px;
    background: #fff; border: 1px solid #a2a79e; border-radius: 8px; resize: vertical;
  }
  #feedback { background: #fbfaf7; }
  #copy { margin-top: 8px; }
</style>
</head>
<body>
<main>
  <h1 class="task" id="task">${task}</h1>
  <div class="row" role="group" aria-label="Variant">
    <button type="button" data-variant="A" aria-pressed="true">A</button>
    <button type="button" data-variant="B" aria-pressed="false">B</button>
  </div>
  <button type="button" id="frame" aria-label="Mark a point on variant A" aria-describedby="hint">
    <span id="canvas">
      <img id="imageA" src="data:image/png;base64,${a}" width="${width}" height="${height}"
           alt="" draggable="false">
      <img id="imageB" src="data:image/png;base64,${b}" width="${width}" height="${height}"
           alt="" draggable="false" hidden>
      <span id="pin" hidden></span>
    </span>
  </button>
  <p class="muted" id="hint">Tap to mark a point. Tap again to move it. <span id="keys">Use the arrow keys and hold Shift to move one pixel at a time.</span></p>
  <p class="muted" id="point" aria-live="polite">No point marked.</p>

  <section aria-labelledby="decision" hidden>
    <h2 id="decision">What should happen here?</h2>
    <div class="row" role="group" aria-labelledby="decision">
      <button type="button" data-choice="Keep" aria-pressed="false">Keep</button>
      <button type="button" data-choice="Change" aria-pressed="false">Change</button>
      <button type="button" data-choice="Unclear" aria-pressed="false">Unclear</button>
    </div>
    <label for="note">Context (optional)</label>
    <textarea autocomplete="off" id="note" rows="2" maxlength="300"></textarea>
    <label for="feedback">Feedback to paste</label>
    <textarea autocomplete="off" id="feedback" rows="3" readonly placeholder="Mark a point and choose Keep, Change, or Unclear."></textarea>
    <button type="button" id="copy" disabled>Copy feedback</button>
    <span class="muted" id="status" role="status"></span>
  </section>
</main>
<script>
  const frame = document.querySelector('#frame')
  const images = { A: document.querySelector('#imageA'), B: document.querySelector('#imageB') }
  for (const image of Object.values(images)) {
    image.decode().catch(() => {
      document.querySelector('main').textContent = 'One screenshot could not be read. Export both PNGs again.'
    })
  }
  const pin = document.querySelector('#pin')
  const decision = document.querySelector('section')
  const point = document.querySelector('#point')
  const note = document.querySelector('#note')
  const feedback = document.querySelector('#feedback')
  const copy = document.querySelector('#copy')
  const status = document.querySelector('#status')
  const variants = document.querySelectorAll('[data-variant]')
  const choices = document.querySelectorAll('[data-choice]')
  const drafts = { A: { point: null, choice: '', note: '' }, B: { point: null, choice: '', note: '' } }
  const width = ${width}
  const height = ${height}
  let variant = 'A'

  function render() {
    const draft = drafts[variant]
    draft.note = note.value
    for (const button of variants) button.setAttribute('aria-pressed', button.dataset.variant === variant)
    for (const button of choices) button.setAttribute('aria-pressed', button.dataset.choice === draft.choice)
    frame.setAttribute('aria-label', 'Mark a point on variant ' + variant)
    images.A.hidden = variant !== 'A'
    images.B.hidden = variant !== 'B'
    pin.hidden = draft.point === null
    decision.hidden = pin.hidden
    let position = ''
    if (draft.point) {
      const { x, y } = draft.point
      pin.style.left = (x + 0.5) / width * 100 + '%'
      pin.style.top = (y + 0.5) / height * 100 + '%'
      position = 'x ' + x + ', y ' + y + ' px'
    }
    const pointLabel = position || 'No point marked.'
    if (point.textContent !== pointLabel) point.textContent = pointLabel
    feedback.value = position && draft.choice
      ? 'Pair ${pair}. Variant ' + variant + ' (' + position + '). ' + draft.choice + '.'
        + (draft.note.trim() ? ' ' + draft.note.trim() : '')
      : ''
    copy.disabled = !feedback.value
    status.textContent = ''
  }

  function mark(x, y) {
    drafts[variant].point = {
      x: Math.min(width - 1, Math.max(0, Math.floor(x))),
      y: Math.min(height - 1, Math.max(0, Math.floor(y))),
    }
    render()
  }

  for (const button of variants) button.addEventListener('click', () => {
    variant = button.dataset.variant
    note.value = drafts[variant].note
    render()
  })
  for (const button of choices) button.addEventListener('click', () => {
    drafts[variant].choice = button.dataset.choice
    render()
  })
  note.addEventListener('input', render)
  frame.addEventListener('click', (event) => {
    if (event.detail === 0) {
      if (!drafts[variant].point) mark(width / 2, height / 2)
      return
    }
    const box = images[variant].getBoundingClientRect()
    if (event.clientX < box.left || event.clientX >= box.right ||
        event.clientY < box.top || event.clientY >= box.bottom) return
    mark((event.clientX - box.left) * width / box.width,
         (event.clientY - box.top) * height / box.height)
  })
  const directions = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }
  frame.addEventListener('keydown', (event) => {
    const direction = directions[event.key]
    if (!direction) return
    event.preventDefault()
    const { x, y } = drafts[variant].point ?? { x: Math.floor(width / 2), y: Math.floor(height / 2) }
    const [dx, dy] = direction
    mark(x + dx * (event.shiftKey ? 1 : Math.ceil(width / 100)),
         y + dy * (event.shiftKey ? 1 : Math.ceil(height / 100)))
  })
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(feedback.value)
      status.textContent = 'Copied.'
    } catch {
      feedback.focus()
      feedback.select()
      status.textContent = 'Feedback selected. Copy it using your browser.'
    }
  })
</script>
</body>
</html>
""")


def read_png(path):
    data = path.read_bytes()
    if len(data) < 33 or data[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
        raise ValueError(f"{path} is not a PNG")
    if not data.endswith(b"\x00\x00\x00\x00IEND\xaeB\x60\x82"):
        raise ValueError(f"{path} is an incomplete PNG")
    width, height = struct.unpack(">II", data[16:24])
    if not (0 < width <= 2**31 - 1 and 0 < height <= 2**31 - 1):
        raise ValueError(f"{path} has invalid PNG dimensions")
    return (width, height), base64.b64encode(data).decode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a", type=Path)
    parser.add_argument("b", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--task", required=True)
    parser.add_argument("--width", type=int, help="maximum screenshot width in CSS pixels")
    args = parser.parse_args()
    if args.width is not None and args.width < 1:
        parser.error("--width must be positive")
    try:
        (width, height), a = read_png(args.a)
        size_b, b = read_png(args.b)
        if size_b != (width, height):
            parser.error(f"screenshots must have equal dimensions ({width}×{height} and {size_b[0]}×{size_b[1]})")
        pair = hashlib.sha256(f"{a}:{b}".encode("ascii")).hexdigest()[:12]
        page = PAGE.substitute(task=html.escape(args.task), a=a, b=b, width=width,
                               height=height, limit=args.width or width, pair=pair)
        with args.output.open("x", encoding="utf-8") as output:
            output.write(page)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
