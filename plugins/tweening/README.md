# Tweening

Tweening adds In-between to Animation Assist's frame options. It draws a frame between a frame and the next, with the drawings slid and faded between them. Tap again for more.

## What it does

- In-between: draws a frame between the current frame and the next, and puts it after the current one.
- Slide the drawings: slides each drawing from its own place and size toward the other's, and fades between them.
- Nearer the next frame: sets how near the new frame is to the next frame, 10% to 90%. It starts at 50%.

## How to use it

1. Open the Plugins page and find Tweening. Tap Turn on.
2. On its card, leave Slide the drawings on to slide the drawings, or turn it off.
3. Set Nearer the next frame. At 50% the new frame is halfway.
4. Open Animation Assist's frame options on a frame that has a next frame.
5. Tap In-between. The new frame goes just after the current one and becomes the current frame. It is one undo step.
6. Tap In-between again to draw a frame between the new frame and the next.

Each of the two frames must be a single layer.

## What it looks like

Pictures of the plugin at work:

<!-- pictures -->

![Two frames, and In-between in the frame options](screenshots/1.png)

![In-between tapped: a frame drawn between them, the drawing slid and faded](screenshots/2.png)

<!-- /pictures -->

## What it asks for

The app's permission prompt lists nothing beyond reading and changing the drawing it works on. The plugin asks for no permissions of its own. It answers one hook, In-between: the app hands it the pixels of the two frames and takes back the frame it draws. It has no other access to your files.

## Version

1.1.24. See [CHANGELOG.md](CHANGELOG.md).

It is a plugin for ProCraft.

Part of [ProCraft plugins](../../README.md). Licence: MIT OR Apache-2.0.
