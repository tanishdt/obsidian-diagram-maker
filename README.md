# Diagram Maker for Obsidian

**A freeform drawing and diagram editor inside your notes and Canvas.** Start with a genuinely blank drawing surface, create any combination of editable objects, and reopen it whenever you need to. Diagram Maker is a separate plugin based on SketchGraph's proven editing engine; installing it does not replace or modify SketchGraph.

![Diagram Maker editor, showing an editable decision tree in the test host](docs/editor.png)

## Get started

1. Install Diagram Maker and enable it in Settings → Community plugins.
2. Open any editable Markdown note, or the text editor of an Obsidian Canvas card.
3. Open the command palette and choose **Diagram Maker: Insert diagram into note**. The preview appears in Reading view or Live Preview once the code block is rendered.
4. Click **Edit diagram** (or double-click the preview) to open the editor. Start with a clean canvas. Double-click an empty area to create a text box, or choose a drawing tool.
5. Click **Save**. The original note/card now holds the editable diagram. Click **Discard** if you do not want to keep the changes.

If the Canvas text editor does not expose the standard editor command, use **Diagram Maker: Copy blank diagram block to clipboard** and paste the block into the text card. Use **Copy diagram** to paste an independent copy into another note. A pasted *raw block* with a duplicate ID is ambiguous; use the plugin's copy action to generate a fresh ID.

![Inline preview in the synthetic Markdown/Canvas test host](docs/inline-preview.png)

## Make your own diagram

| Tool | What you can do |
|---|---|
| Select | Click an object, Shift-click to add/remove, drag an empty area for a box or freehand lasso, drag selected objects or group interior to move. |
| Text | Double-click an empty area or choose Text; double-click an existing item to edit its label. Enter finishes; Shift+Enter creates a new line. |
| Shapes | Choose from 22 shape types: circle, square, rectangle, ellipse, triangle, diamond, Venn (2 and 3 sets), rounded rectangle, pill, parallelogram, trapezoid, hexagon, pentagon, octagon, star, cross, database cylinder, document, cloud, speech bubble and heart. |
| Arrows | Straight, curved, double-headed straight/curved, elbow and double-headed elbow. Connect to the side of a shape or point; the connector follows the attached element. |
| Line / Curve | Drag or click endpoints for a line; add bends to a curve and press Enter to finish. |
| Pen / Fill | Draw freehand, or click polygon vertices and finish to shade an area. |
| Image | Import a local PNG, JPEG, WebP or GIF up to 2 MB; it is embedded in the diagram and can be moved/resized/rotated. |
| Styling | Preset or custom stroke, custom fill and opacity, text color, dashed outline, stroke width, font size, bold, italic and underline. Select multiple items to edit shared styling. |
| Arrange | Bring forward/back/to front/to back; align to six edges/centres; distribute horizontally/vertically; group/ungroup; flip horizontal/vertical. |
| Transform | Move individual or multiple elements; drag any of four square corner handles to scale an entire selection proportionally, including labels and stroke widths. Drag the round handle above it to rotate; hold Shift for 15-degree steps. |
| Canvas settings | Optional graph axes, numbers, grid, title, ranges and tick settings; all hidden by default. Zoom in/out, Fit view, and Fit content to bring every object back inside the drawing. |
| Export | Save a standalone SVG with resolved appearance, or copy the entire editable Markdown block. |

The shape menu works by dragging or by clicking two opposite corners. Circles and squares preserve equal sides. To add a label to a shape, switch to Select and double-click inside it. To change only a label's placement, drag the label.

### Quick layouts

Twelve editable starter diagrams: process flow, decision tree, mind map, organisation chart, cycle, timeline, SWOT matrix, pyramid, cause-and-effect diagram, swimlane, comparison, and network map. They insert ordinary shapes, labels and connectors, not flattened images.

### SketchGraph tools retained

The editor includes the same statistical chart generator, basic chart inserts, five distribution curves and 20 linear-regression templates. Generate Charts accepts data from a spreadsheet; chart cards can be edited after insertion. Toggle optional graph axes under Canvas settings.

### Keyboard shortcuts

- **Ctrl/Cmd+A** select all
- **Ctrl/Cmd+C / X / V** copy, cut, paste selected objects
- **Ctrl/Cmd+D** duplicate selected objects
- **Ctrl/Cmd+Z / Shift+Z** undo / redo; Ctrl/Cmd+Y also redoes
- **Arrow keys** nudge, Shift+arrow moves ten pixels
- **Delete / Backspace** remove selected objects
- **V** select, **T** text, **P** point, **L** line, **A** arrow, **K** curved arrow, **C** curve, **F** fill, **D** pen, **E** erase
- **G** toggle snap; **Esc** cancel active gesture or clear selection, then return to Select, then close
- While editing text, typing and ordinary text selection shortcuts stay native.

## Storage, compatibility and installation

Diagram data is JSON inside a fenced `diagrammaker` Markdown code block. It syncs with your notes, stays editable, and requires no account, cloud backend, or network request. Imported image data is included inside the block, so use small images to avoid large notes. Diagram Maker uses its own block language, plugin identifier and CSS namespace; existing `sketchgraph` blocks remain associated with SketchGraph.

**Latest stable release: [1.0.0](https://github.com/tanishdt/obsidian-diagram-maker/releases/tag/1.0.0).** Requires Obsidian 1.6 or later.

- **BRAT:** Install and enable [Obsidian42 – BRAT](https://github.com/TfTHacker/obsidian42-brat). Run **BRAT: Add a beta plugin for testing**, paste `https://github.com/tanishdt/obsidian-diagram-maker`, then enable **Diagram Maker** under Settings → Community plugins.
- **Manual:** Download `main.js`, `manifest.json`, and `styles.css` from the [latest GitHub release](https://github.com/tanishdt/obsidian-diagram-maker/releases/latest). Place the three files directly in `.obsidian/plugins/diagram-maker/` inside your vault, restart Obsidian (or reload plugins), and enable **Diagram Maker**. The auto-generated source archive is not the installation package.

Native Obsidian/BRAT installation remains unverified; use a disposable test vault first.

The editor is designed for Obsidian 1.6+ and responsive desktop/mobile layouts. The first build was tested with real Chromium browser interaction and a synthetic Obsidian host for both note and Canvas save paths, plus unit/model/gesture regression tests. Native Obsidian and a physical mobile device have not yet been tested. Start with a disposable note/card before relying on a new plugin in an important workflow.

<details><summary>Narrow layout preview</summary>

![Narrow editor in the Chromium test host](docs/narrow-editor.png)

</details>

## Development

No npm dependencies or bundling are needed: the plugin uses the Obsidian API and SVG. Run all checks with Node:

```sh
node --check main.js
for test in tests/*.cjs; do node "$test" || exit 1; done
node --test axis-controls.test.cjs
```

Optional browser acceptance test: install Python Playwright and a compatible Chromium binary, then run `CHROMIUM_PATH=/path/to/chromium python tests/browser-test.py`. The fixture uses the actual plugin editor, actual DOM/SVG and synthetic note/Canvas persistence. Screenshots are from that test, not a claim of native Obsidian testing.

## Author

Tanish Vijayvargiya · [tanish.digital](https://tanish.digital)

This plugin was created by [Tanish Vijay](https://tanish.digital/). If you receive permission to reuse or redistribute the code, credit Tanish Vijay and retain existing copyright notices. This attribution notice does not grant permission to reuse or redistribute the code.
