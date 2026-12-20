# Interface look

Changes how the interface looks: its size and colour, the notices, the sliders, the area round the canvas and the colour of brush previews. Each has a switch of its own.

## What it does

- Interface: the interface to suit you.
  - Interface size, with a Size slider (75 to 125 %)
  - Size parts separately: Floating panels, Popovers and menus, Side bar, Top bar and Panels (50 to 150 % each)
  - UI stays below status bar
  - Interface colour, with Hue and Saturation
  - Hide undo notices
  - Hide all action notices
- Slider look: the side bar's size and opacity sliders become see-through, with Opacity and Frosted.
- Canvas surround: shows the area round the canvas in a colour you pick, with Hue, Saturation and Brightness. A picture of your own and a Picture file can go there instead.
- Coloured brush previews: draws the brush library's sample strokes in your paint colour or a colour you pick.
  - A colour of its own, with Hue, Saturation and Brightness
  - The brush in use too

## How to use it

1. Open the Plugins page and switch on Interface look. Its feature switches are on its card there.

Interface:

1. Switch on Interface, then switch on Interface size and move Size.
2. For different sizes by part, switch on Size parts separately and move each slider.
3. Switch on Interface colour and move Hue and Saturation.
4. Switch on Hide undo notices or Hide all action notices to stop those messages.

Slider look:

1. Switch on Slider look.
2. Move Opacity, or switch Frosted off to lose the blur.

Canvas surround:

1. Switch on Canvas surround.
2. Move Hue, Saturation and Brightness.
3. For a picture, switch on A picture of your own and pick a file under Picture.

Coloured brush previews:

1. Switch on Coloured brush previews. The sample strokes use your paint colour.
2. To pick a colour, switch on A colour of its own and set Hue, Saturation and Brightness.
3. Switch on The brush in use too to colour the brush now selected as well.

## What it looks like

Pictures of the plugin at work:

<!-- pictures -->

![Brush previews in your colour, and a surround of your own round the canvas](screenshots/1.png)

![The interface in a colour you choose](screenshots/2.png)

![Each part has a switch of its own](screenshots/3.png)

<!-- /pictures -->

## What it asks for

Nothing beyond reading and changing the drawing it works on. It asks for no permissions. It answers the app's hooks for size, colour, notices, sliders, the canvas surround and brush previews, so it can change how those look. With a picture, it reads the file you pick.

## Version

1.1.24. A plugin for ProCraft (its manifest names no other app). See [CHANGELOG.md](CHANGELOG.md).

Part of [ProCraft plugins](../../README.md). Licence: MIT OR Apache-2.0.
