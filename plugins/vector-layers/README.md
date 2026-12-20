# Vector layers

Vector layers adds a kind of layer whose strokes stay strokes. Draw with any brush, then move, restyle, cut or hide the strokes, and fill by dropping a colour in them.

## What it does

- Vector layer: a new kind of layer, offered beside a plain layer. Every stroke is kept as a stroke.
- Eraser: Mask, Whole, Cut or Soft mask.
- Selections take touching strokes: a selection takes strokes it touches, not only those wholly inside it.
- Selections take masks: a selection takes erasing masks too. On as it starts.
- Fills close gaps: how wide a gap in your lines a fill stays out of, 0 to 32 px. It starts at 6 px; at 0 it shows Off.
- Smudge nudges strokes: the smudge tool pushes the strokes under it along and bends them. On as it starts.
- SVG (vector layers): Share Image can write the vector layers as an SVG file.

## How to use it

1. Open the Plugins page and find Vector layers. Tap Turn on.
2. In the Layers panel, tap +. Choose Vector layer. Its thumbnail shows a small curve badge.
3. Draw on it with any brush. Each stroke stays a stroke. You can undo every change.
4. To choose what the eraser does, set Eraser on the plugin's card:
   - Mask keeps an erasing stroke that hides what is under it. Deleting it brings the strokes back.
   - Soft mask hides only part of what is under it, as the eraser does at half its opacity.
   - Whole takes away every stroke the eraser's path reaches, whole.
   - Cut takes away the parts of strokes the eraser passes over. What is left of each becomes strokes of its own.
5. To select strokes, make a selection. It takes the strokes wholly inside it. A tap takes the stroke or fill under it. Turn on Selections take touching strokes or Selections take masks on the card to take more.
6. To fill, drop a colour on the layer. It fills the region round where it lands and stays out of gaps up to Fills close gaps. The fill is an item of its own, behind the strokes. Dropped on a stroke or a fill, the colour recolours it.
7. To bend strokes, use the smudge tool with Smudge nudges strokes on.
8. To export, use Share Image and choose SVG (vector layers).

## What it looks like

Pictures of the plugin at work:

<!-- pictures -->

![A vector layer, marked in the Layers panel: its strokes stay strokes](screenshots/1.png)

![Recolour them or give them another brush after they are drawn](screenshots/2.png)

<!-- /pictures -->

## What it asks for

The app's permission prompt lists nothing beyond reading and changing the drawing it works on. The plugin asks for no permissions of its own. It adds a kind of layer, and the import screen says so. It keeps the layer's strokes in data of its own, saved with the artwork.

## Version

1.2.25. See [CHANGELOG.md](CHANGELOG.md).

It is a plugin for ProCraft.

Part of [ProCraft plugins](../../README.md). Licence: MIT OR Apache-2.0.
