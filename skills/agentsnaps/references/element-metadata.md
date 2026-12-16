# Element metadata

Element metadata is optional. Without it the reviewer can still click anywhere and leave a comment on a point. With it, hovering shows the element's role and label, and comments are tied to that element, so your prompt reads `button "Sign in" (identifier "login.submit", frame 24,700,342,48)` instead of a bare coordinate.

## Format

A JSON array (or `{ "elements": [...] }`), passed with `--elements <file>`, `--elements -` (stdin) or inline JSON:

```json
[
  { "id": "3", "role": "button", "label": "Sign in", "identifier": "login.submit",
    "frame": { "x": 24, "y": 700, "width": 342, "height": 48 } }
]
```

- `frame` is in points, relative to the screenshot's top-left. `[x, y, width, height]` also works. Elements without a positive width and height are dropped and reported as a warning.
- `id` is optional (numbered from 1 when missing) and must be unique per screen. `role` defaults to `element`. `label`, `identifier` and `parent` are optional.
- Optional `"changed": true` and `"changeNote": "..."` mark an element as changed in this revision (see Declaring changes below).
- Pass `--scale 3` to `agentsnaps add` when the screenshot is @3x, so the frames and the image line up.
- Only include elements a reviewer would comment on (buttons, text, images, cells). A few dozen is plenty; the cloud accepts at most 1500 elements (and 256 KB of metadata) per screen.

## Where to get it

- **iOS Simulator with RocketSim:** the output of `rocketsim snapshot` already uses `id`, `role`, `label`, `identifier` and `frame`; pass its elements straight through.
- **Web pages with Playwright** (tested: 50 elements of a full-page capture, none dropped):

```js
await page.screenshot({ path: "home.png", fullPage: true });   // page created with deviceScaleFactor: 2
const elements = await page.evaluate(() =>
  [...document.querySelectorAll("button, a, h1, h2, h3, p, img, input, [role]")].map((n, i) => {
    const r = n.getBoundingClientRect();
    return { id: String(i + 1), role: n.getAttribute("role") || n.tagName.toLowerCase(),
      label: (n.getAttribute("aria-label") || n.textContent || n.alt || "").trim().slice(0, 120),
      identifier: n.id || n.getAttribute("data-testid") || undefined,
      // + scrollX/scrollY: a full-page screenshot starts at the top of the document, not the viewport.
      frame: { x: r.x + scrollX, y: r.y + scrollY, width: r.width, height: r.height } };
  }).filter((e) => e.frame.width > 0 && e.frame.height > 0));
fs.writeFileSync("home-elements.json", JSON.stringify(elements));
```

  Then `agentsnaps add home.png --key home --scale 2 --elements home-elements.json`. Frames stay in CSS pixels because `--scale` is the device scale factor.

## How to read points

Every comment carries `point` or `element.frame`, plus `canvas` and `imageSize` for its screen. They use the screen's **canvas**: the image size divided by the `--scale` you passed to `agentsnaps add`.

- **Web capture at `deviceScaleFactor: 1`, no `--scale`:** points are image pixels, which are also CSS pixels (a 1280px capture gives x from 0 to 1280).
- **Web capture at `deviceScaleFactor: 2`:** pass `--scale 2`. Points are then CSS pixels again (`canvas` is half of `imageSize`). Without `--scale` they are device pixels, twice the CSS values.
- **Simulator (@3x):** pass `--scale 3` and points are UI points.
- To find the element under a point, prefer `--elements`: comments on a named element carry its `id`, `label` and `identifier`, so you do not need to map coordinates at all. For a bare point, `document.elementFromPoint(x - scrollX, y - scrollY)` finds the node in a page of the same width.
- **Anything else:** any accessibility dump that has frames can be mapped to this shape.

## Declaring what changed

The reviewer's "Highlight changes" shows the parts you declare. Without declarations AgentSnaps diffs the screenshot against the previous revision, which also flags a moved dialog, a different toast or other content behind it. Declared regions are the main highlights; the pixel diff stays as a quieter "Other differences (not listed by the agent)" toggle (on by default only when nothing was declared).

Four ways, combinable on one `agentsnaps add` (single screenshot):

- `"changed": true` (and optional `"changeNote"`) on elements in the metadata file.
- `--changed <id|identifier|label>`, repeatable. Matches an element id first, then an identifier, then a label (case-insensitive, every label match counts). An unmatched name is an error, so a typo cannot silently drop a highlight.
- `--changed-region "x,y,w,h:note"`, repeatable, for things with no element (a toast, a gap, a removed row). Coordinates are in **points**: image pixels divided by `--scale`, the same space as element frames. A region that lies outside the screenshot is an error with the canvas size in the hint; a region that partly overlaps is clipped.
- `--baseline <png>`: a screenshot of the same screen before your change, same viewport and scale. It is compared on this machine and never stored or uploaded. What differs becomes the highlight (also in revision 1), a declared region that is mostly unchanged shrinks to what differs, and one that matches no difference is dropped with a warning in `data.warnings`. This is the most reliable option because nobody has to guess coordinates.

Declarations belong to the revision that made them: a screen carried over unchanged to the next revision has none. `agentsnaps show --json` lists `changes` and `highlight` (`declared` or `pixel-diff`) per screen, and the feedback prompt repeats the declared frames per commented screen.

Playwright recipe: record the frames of the elements you changed right before the screenshot, in CSS pixels, and pass the same device scale factor as `--scale`.

```js
const changed = ["[data-testid=go-back]", "[data-testid=connect]"];            // what you edited
const frames = [];
for (const sel of changed) {
  const box = await page.locator(sel).boundingBox();   // CSS pixels relative to the viewport
  if (box) frames.push(`${box.x},${box.y},${box.width},${box.height}:${sel.replace(/\[data-testid=(.*)\]/, "$1")}`);
}
await page.screenshot({ path: "dialog.png" });          // viewport capture (for fullPage add scrollX/scrollY to x,y), page at deviceScaleFactor: 2
// agentsnaps add dialog.png --key dialog --scale 2 --changed-region "<frame 1>" --changed-region "<frame 2>"
```
