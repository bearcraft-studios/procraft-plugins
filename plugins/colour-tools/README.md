# Colour tools

Colour tools changes how you pick and fill colour. It gives the Classic colour tab a triangle, gives layers colour labels, and makes ColorDrop fill by every layer you see and keep out of gaps in your lines. Each part has a switch of its own.

## What it does

- Colour triangle: the colour panel's Classic tab picks saturation and brightness in a triangle instead of a square.
- Triangle in Classic: shows the triangle in the Classic tab.
- Hue ring around the triangle: puts the hue on a ring round the triangle.
- Picker only in the floating window: the floating colour window shows only Classic's picker, with its grabber, Close and the hue slider.
- Colour labels: gives a layer or a group one of eight colour labels. The label shows on its row in the Layers panel and is saved with the artwork.
- ColorDrop tools: ColorDrop fills up to the lines on every layer you see, and keeps out of gaps in your lines.
- ColorDrop fills by all layers: fills as if the visible layers were one picture.
- ColorDrop gap closing: keeps a fill out of gaps in your lines.
- Gap: how wide a gap the fill stays out of, 0 to 32 px. At 0 it shows Off.

## How to use it

Switch it on first. Open the Plugins page and find Colour tools under Core plugins. Tap Turn on. Its switches are on its card.

Colour triangle
1. On the Plugins page, turn on Colour tools, then turn on Colour triangle and Triangle in Classic.
2. Open the colour panel and go to the Classic tab.
3. Tap the menu in the tab's corner and choose Square, Triangle or Hue ring.
4. To put the hue on a ring round the triangle, turn on Hue ring around the triangle on the plugin's card.
5. To keep the floating colour window to the picker alone, turn on Picker only in the floating window.

Colour labels
1. On the Plugins page, turn on Colour labels.
2. In the Layers panel, open the options of a layer or a group.
3. Tap Colour label and choose one of the colours.
4. The label shows on the layer's row.

ColorDrop
1. On the Plugins page, turn on ColorDrop tools.
2. Turn on ColorDrop fills by all layers to fill by every layer you see.
3. Turn on ColorDrop gap closing, then set Gap to the widest gap you want the fill to stay out of.
4. Drop a colour into an area as usual.

## What it looks like

Pictures of the plugin at work:

<!-- pictures -->

![A colour triangle inside the hue ring, in Classic](screenshots/1.png)

![Colour label in the layer options: eight colours to mark a layer with](screenshots/2.png)

<!-- /pictures -->

## What it asks for

The app's permission prompt lists these:

- Read the drawing (artwork.read): to read the colour label a layer has.
- Change the drawing (artwork.write): to save a colour label with a layer.
- Show a panel (panel): to ask which colour label you want, in a row of colours.

It also answers the picker, floating picker, layer label and ColorDrop fill hooks, so the colour panel, the Layers panel and ColorDrop use it.

## Version

1.1.24. See [CHANGELOG.md](CHANGELOG.md).

It is a plugin for ProCraft.

Part of [ProCraft plugins](../../README.md). Licence: MIT OR Apache-2.0.
