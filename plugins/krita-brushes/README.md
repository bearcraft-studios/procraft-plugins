# Krita tools

Reads Krita brush files and draws their brushes the way Krita draws them, with a Krita brush studio of its own. It also puts reference pictures on the canvas, and loads and saves Krita's reference sets. Its id is still `io.github.artcraftandroid.krita-brushes`, the name it had, so what people set comes along.

## What it does

- Reads Krita brush presets (`.kpp`), brush bundles (`.bundle`) and MyPaint brushes (`.myb`).
- Pixel brushes and colour smudge brushes, as Krita draws them. Quick, tangent normal, sketch, spray, bristle, hatching, curve, particle, grid, clone, deform, filter and shape brushes are drawn as far as dabs can draw them.
- Brush tips: round and rectangle tips, pictures (PNG and SVG) and GIMP brushes (`.gbr`) and pipes (`.gih`).
- Spacing, and pen dynamics (pressure, tilt, speed, drawing angle, distance, time and fade), each through its curve.
- Wash and build-up painting, sharpness, airbrush and precision.
- Textures, and masking brushes that lay a second brush along the same path.
- **Reference pictures**: pictures kept in the artwork that you arrange round and on the canvas, in ProCraft. A switch on the plugin's card, off at first.
- Krita reference sets (`.krf`) load and save: pictures, places, opacity, saturation, crop and proportions.
- **Krita brush studio**: shows a brush's Krita settings one page at a time. The pages depend on the brush's engine, for example tip, spacing, size, opacity, flow, scatter, colour and texture for a pixel brush.

## How to use it

Import a brush:

1. Open the Plugins page (Actions > Plugins in ProCraft, Settings > Plugins in ToonCraft) and switch on **Krita brushes**. It comes with the app and starts off.
2. In the brush library, tap **+** and then **Add from File**. You can also open the file from a file manager with the app.
3. Pick a `.kpp`, `.bundle` or `.myb` file. Each brush in it comes into your library.
4. Pick a brush and draw.

Change a brush:

1. Open the brush in the app's brush studio. The Krita brush studio opens in its place.
2. Go to a page and change its settings. Each setting is named and ranged as in Krita. Each option comes with the sensor it follows and its curve.

Use reference pictures (ProCraft only):

1. On the plugin's card, switch on Reference pictures.
2. Open Actions > Canvas > Reference pictures. The panel opens, and while it is open touches on the canvas arrange the pictures; closed, they paint, and the pictures stay up.
3. Add pictures from files or photos, the clipboard, the current layer, or all that shows.
4. Tap a picture to select it, drag to move it, drag a corner to scale it, use the handle above it to turn it. Select several selects more than one. The panel also has opacity, saturation, keeping proportions, cropping, quarter turns, mirroring, back to its own size, order and delete.
5. Hide and show them together from the panel, or from a pen button. They are never in an export, the thumbnail, the time-lapse or the layers.
6. To load or save a Krita set, use the panel's `.krf` buttons. Pictures a set only links to by a path on someone's computer are left out, and the panel says how many.

With the plugin off, a brush it made draws as the app read it.

## What it looks like

Pictures of the plugin at work:

<!-- pictures -->

![A Krita bundle's brushes in the library, each drawn the way Krita draws it](screenshots/1.png)

![The Krita brush studio, with that brush's own settings](screenshots/2.png)

<!-- /pictures -->

## What it asks for

Nothing beyond reading and changing the drawing it works on. It reads the brush files you import and the reference sets you load. Reference pictures are kept in the artwork, never as links. It does not use the internet and does not ask for a folder.

## Version

2.1.0. See [CHANGELOG.md](CHANGELOG.md).

A plugin for ProCraft (0.0.8 and later) and ToonCraft (0.0.1 and later).

Part of [ProCraft plugins](../../README.md). Licence: MIT OR Apache-2.0.
