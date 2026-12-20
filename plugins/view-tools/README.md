# View tools

Four small helpers for the canvas view: a greys-only look, more Reference windows, a Reset rotation action with pinch locks, and a smoother view when you zoom in. Each has a switch of its own. What you save and export stays as it is.

## What it does

- Value check: Values only shows the canvas in greys, with a Contrast slider.
- Reference windows: more than one Reference window open at once, up to the number you set under Windows at once.
- Rotation reset: Reset rotation, Reset to, Lock rotation while pinching and No fit on a quick pinch.
- Smooth when zoomed: shows the canvas smoothed when you zoom in, not each pixel as a square.

## How to use it

Start by switching on View tools in the Plugins page. It comes with the app and starts off. Its features are switches on its card there, and each starts off too.

Value check

1. On the plugin's card, switch on Value check.
2. Switch on Values only. You can also do it in Actions > Canvas, or press Alt+G.
3. Set Contrast between 1 and 2. It starts at 1.
4. This is on the screen alone. What you save, export and pick stays in colour.

Reference windows

1. On the plugin's card, switch on Reference windows.
2. Set Windows at once, from 2 to 8. It starts at 3.
3. In a Reference window, tap + to open another. Each shows the canvas or a picture of its own, and is kept with the artwork.

Rotation reset

1. On the plugin's card, switch on Rotation reset.
2. Set Reset to: Upright or Nearest 90°.
3. In Actions > Canvas, tap Reset rotation, or press Alt+R. The canvas turns upright or to the nearest right angle.
4. Switch on Lock rotation while pinching to keep pinching from turning the canvas. They are on the card and in Actions > Canvas.
5. Switch on No fit on a quick pinch to keep a quick pinch from fitting the canvas to the screen.

Smooth when zoomed

1. On the plugin's card, switch on Smooth when zoomed.
2. Zoom in. The canvas shows smoothed between its pixels. This is on the screen alone.

## What it looks like

Pictures of the plugin at work:

<!-- pictures -->

![Values only: the canvas in greys, with the Reference window in colour](screenshots/1.png)

![Its switches in Actions, Canvas](screenshots/2.png)

<!-- /pictures -->

## What it asks for

Its manifest lists no permissions. It does not read or change the drawing. It answers the app's questions about the view: how the canvas looks on screen, how many Reference windows may be open, whether pinching may turn or fit the canvas, and whether the canvas is shown smoothed.

## Version

2.0.1. See [CHANGELOG.md](CHANGELOG.md).

It is a plugin for ProCraft. It needs ProCraft 0.0.8 or newer.

Part of [ProCraft plugins](../../README.md). Licence: MIT OR Apache-2.0.
