# ProCraft brushes

Reads brush files and draws their brushes with ProCraft's own brush engine. It handles `.brush` and `.brushset` files, and `.brushlibrary` files that come without a name.

## What it does

- Brush files: reads `.brush`, `.brushset` and `.brushlibrary` files as you import them. Each brush in the file becomes a brush in your library, with the file's preview.
- Shapes and grains: draws a brush's shape and grain pictures, its blend mode, and how its stamps build up.
- Strokes: spacing, jitter, scatter, rotation, count, tapers and streamline.
- Pen dynamics: pressure, tilt and speed.
- Colour dynamics: each dab can take its own colour.
- Dual brushes: a second brush drawn along the same stroke and combined with the first.

Not drawn yet, so a brush that uses them draws without them:

- tilt gradation, and pressure and tilt bleed
- wet mix (dilution, charge, attack, pull, grade and blur)
- the grain of a dual brush's second brush
- some stock shapes and grains, which are drawn with a stand-in picture

## How to use it

This plugin does not come with the app. You install it from the plugin store like any other plugin.

1. Open the Plugins page (Actions > Plugins in ProCraft, Settings > Plugins in ToonCraft).
2. Tap **Browse plugins**, find **ProCraft brushes** and install it.
3. Switch it on in its card on the Plugins page.
4. Import a brush file. In the brush library, tap **+** and then **Add from File**, or open the file from a file manager with the app.
5. Pick one of the new brushes and draw. Size, opacity, colour, the eraser and smudge tools, undo and layers work as with any brush.

With the plugin off or removed, a brush it made draws as the app read it.

ProCraft reads these files by itself. The plugin is mainly for ToonCraft and other apps that do not.

## What it looks like

Pictures of the plugin at work:

<!-- pictures -->

![Brushes from .brush and .brushset files, drawn by ProCraft's brush engine (shown in ProCraft, which has the engine built in)](screenshots/1.png)

![Every setting of a brush, with a pad to try it on](screenshots/2.png)

<!-- /pictures -->

## What it asks for

Nothing beyond reading and changing the drawing it works on. It reads brush files you import and draws their brushes. It does not use the internet and does not ask for a folder.

## Version

1.1.1. See [CHANGELOG.md](CHANGELOG.md).

A plugin for ProCraft (0.0.8 and later) and ToonCraft (0.0.1 and later).

Part of [ProCraft plugins](../../README.md). Licence: MIT OR Apache-2.0.
