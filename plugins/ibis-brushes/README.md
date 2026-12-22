# ibisPaint brushes

Brings in ibisPaint brushes from pictures of their QR codes and draws them the way ibisPaint draws them. It has a brush studio of its own, and it can save a brush as a QR code picture again.

## What it does

- Reads QR code pictures: PNG, JPEG, WebP, GIF and BMP files. A screenshot or a photo works if the code is sharp and whole. Several codes in one picture all come in.
- Draws the brush as ibisPaint draws it: timed ends, pressure and speed, jitter and particles, and Double and Watercolor brushes.
- **ibisPaint brush studio**: change a brush on seven pages. They are Basics, Ends, Pressure and speed, Jitter, Particles, Type (Watercolor and Double), and Pictures and sharing. Each change is written back into the brush's code.
- **Save as a QR code picture**: writes `<brush name>.png` into a folder you pick once. It never writes over a file.

If no code can be read in a picture, the app says so. If the code holds something else, such as a link or a colour palette, it says that these are not brush QR codes. A code that shows its three corner marks but cannot be read is counted and reported. Try a sharper, larger picture of it.

## How to use it

Import a brush:

1. Open the Plugins page (Actions > Plugins in ProCraft, Settings > Plugins in ToonCraft) and switch on **ibisPaint brushes**. It comes with the app and starts off.
2. In the brush library, tap **+** and then **Add from File**.
3. Pick the picture of the QR code. Each code becomes a brush, named as its code names it. A code that keeps its base brush's name comes in as "Untitled Brush".
4. Pick the brush and draw.

Change a brush:

1. Open the brush in the app's brush studio. The plugin's studio opens in its place.
2. Go to a page and move its sliders and switches.
3. To keep it, tap **Save as a QR code picture** on the Pictures and sharing page and pick a folder.

With the plugin off, ProCraft still reads the codes on its own round brush. ToonCraft reads them only through the plugin.

## What it looks like

Pictures of the plugin at work:

<!-- pictures -->

![A brush read from a picture of its QR code, in several colours and sizes](screenshots/1.png)

![The ibisPaint brush studio, with that brush's own settings](screenshots/2.png)

<!-- /pictures -->

## What it asks for

Nothing beyond reading and changing the drawing it works on. It reads the pictures you import. It does not use the internet. It asks for a folder only when you save a brush as a QR code picture, and then only the one you pick.

## Version

1.0.13. See [CHANGELOG.md](CHANGELOG.md).

A plugin for ProCraft (0.0.8 and later) and ToonCraft (0.0.1 and later).

Part of [ProCraft plugins](../../README.md). Licence: MIT OR Apache-2.0.
