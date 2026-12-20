# Brush extras

Brush extras adds a Randomise button to the brush studio, a sound as you draw, a pressure for your finger, a way to move strokes off the pen tip, and QuickShape curves. Each has a switch of its own.

## What it does

- Brush randomiser: a Randomise button in the brush studio sets the brush's settings at random. Cancel takes it back.
- Brush sounds: a sound as you draw, chosen by the brush: eraser, pencil, pen, paintbrush, airbrush or spray can. You can import a recording for any of them. A brush can have its own sound in the Brush Studio.
- Finger pressure: gives your finger a pressure, as a pen has. The faster it moves the lighter it presses, and each stroke tapers in and out. Pens and mice draw as they do.
- Touch position offset: moves where your strokes land, for a pen whose ink does not sit under its tip.
- QuickShape curves: a stroke that bends more than once snaps to a curve you can reshape. Drag its points, or tap one to make it a corner.

Settings on its card:

- Brush sounds: Volume, Sound (By brush, Eraser, Pencil, Pen, Paintbrush, Airbrush, Spray can), Sound when erasing, Erasing sound, and a recording for each sound (Eraser, Pencil, Pen, Paintbrush, Airbrush, Spray can).
- Finger pressure: Speed influence, Start taper, End taper, Least pressure, Most pressure.
- Touch position offset: X and Y, each from -100 to 100 px.

## How to use it

Switch it on first. Open the Plugins page and find Brush extras under Core plugins. Tap Turn on. Its switches are on its card.

Brush randomiser
1. Turn on Brush randomiser on the plugin's card.
2. Open the brush studio.
3. Tap Randomise, beside Cancel. Tap Cancel to take it back.

Brush sounds
1. Turn on Brush sounds on the card.
2. Set Volume, and set Sound to By brush or to one sound.
3. To use your own sound, pick a file for Eraser recording, Pencil recording, Pen recording, Paintbrush recording, Airbrush recording or Spray can recording.
4. To give one brush its own sound, open that brush in the Brush Studio and set Sound there (Default, Eraser, Pencil, Pen, Paintbrush, Airbrush, Spray can or No sound).

Finger pressure
1. Turn on Finger pressure on the card.
2. Set Speed influence, Start taper, End taper, Least pressure and Most pressure.
3. Draw with your finger.

Touch position offset
1. Turn on Touch position offset on the card.
2. Set X and Y, then draw. Strokes land that far from the pen tip.

QuickShape curves
1. Turn on QuickShape curves on the card.
2. Draw a stroke that bends more than once and hold it so QuickShape snaps it.
3. Drag its points to reshape it, or tap a point to make it a corner.

## What it looks like

Pictures of the plugin at work:

<!-- pictures -->

![Randomise in the brush studio, beside Cancel](screenshots/1.png)

![The same strokes after Randomise: a new brush from the old one's settings](screenshots/2.png)

<!-- /pictures -->

## What it asks for

The app's permission prompt lists nothing beyond reading and changing the drawing it works on. The plugin asks for no permissions of its own. It answers these hooks: the brush studio's Randomise, stroke sound, pressure, position and QuickShape curve. For sounds, it reads the recording files you pick on its card.

## Version

1.0.25. See [CHANGELOG.md](CHANGELOG.md).

It is a plugin for ProCraft.

Part of [ProCraft plugins](../../README.md). Licence: MIT OR Apache-2.0.
