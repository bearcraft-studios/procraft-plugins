# Keyboard shortcuts

Lets you change which keys do what. It also gives keys to zooming, turning and panning the canvas: pick a shortcut and press the new keys.

## What it does

- Change shortcuts: a panel called Keyboard shortcuts that lists the app's shortcuts a group at a time.
- Pick a shortcut and press new keys for it.
- As it came: puts one shortcut back to its own keys.
- No keys: leaves a shortcut with none.
- Reset all: puts every shortcut back.
- Step: how far a turning shortcut turns the canvas (5, 10, 15, 30, 45 or 90 degrees; 15 to start).
- What you set is kept and holds through a restart. With the plugin off, every key is as it came.

## How to use it

It reads presses of a hardware keyboard.

1. Open the Plugins page and switch on Keyboard shortcuts.
2. Tap Change shortcuts on its card. The Keyboard shortcuts panel opens.
3. Under Shortcuts, pick a group.
4. Tap the shortcut you want to change.
5. Press the new keys. Escape goes back.
6. A key the app keeps stays as it is, and the panel says which action holds it.
7. To go back, tap As it came for that shortcut, or No keys to clear it. Tap Back to return to the list.
8. For a turn, set Step before you press the key.
9. To put everything back, tap Reset all in the list.

## What it looks like

Pictures of the plugin at work:

<!-- pictures -->

![Every shortcut and its keys: tap one and press the new keys](screenshots/1.png)

![Keys for the tools](screenshots/2.png)

<!-- /pictures -->

## What it asks for

- Show a panel: it needs this to open its Keyboard shortcuts panel.
- Key presses: it sees each key press on the canvas before the app's own shortcuts do, so a key you bound can take over.

It does not read or change the drawing.

## Version

1.1.24. A plugin for ProCraft (its manifest names no other app). See [CHANGELOG.md](CHANGELOG.md).

Part of [ProCraft plugins](../../README.md). Licence: MIT OR Apache-2.0.
