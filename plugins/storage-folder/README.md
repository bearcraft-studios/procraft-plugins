# Storage folder

Keeps your artworks and time-lapse videos in a folder you pick, such as one a sync app keeps the same on your other devices. It also brings in what changed there. In ToonCraft it keeps your projects and exports.

## What it does

- **Folder**: the folder you pick. Tap Choose to pick it, or Clear to let it go. What is in it stays.
- **Keep artworks in a folder**: after each save, the artwork is written to the folder as one file, as Share makes it, named after it and kept up to date. A file there that the app did not write is never written over. In ToonCraft: **Keep projects in a folder**.
- **Save time-lapse videos there**: a time-lapse video you export also goes into the folder. In ToonCraft: **Save exports there**.
- **Bring in changes from the folder**: as the gallery opens, a newer file there replaces the gallery's copy, and new files come in. Changed in both places, both are kept. Nothing in the folder is deleted. In ToonCraft the same happens as the projects screen opens.

## How to use it

1. Open the Plugins page (Actions > Plugins in ProCraft, Settings > Plugins in ToonCraft) and switch on **Storage folder**. It comes with the app and starts off.
2. On its card, under **Folder**, tap Choose and pick a folder in the system's folder picker.
3. Switch on the features you want:
   - **Keep artworks in a folder** to have each saved artwork written there.
   - **Save time-lapse videos there** to put exported time-lapse videos there too.
   - **Bring in changes from the folder** to have newer files there come into the gallery.
4. Work as usual. The files appear in the folder after you save or export.

Take care with **Bring in changes from the folder**. A newer file in the folder replaces the gallery's copy. If a file changed in both places, both are kept.

If the folder cannot be reached, the app tells you once and goes on as usual.

## What it looks like

Pictures of the plugin at work:

<!-- pictures -->

![Pick a folder for artworks and time-lapse videos, and choose what goes in it](screenshots/1.png)

<!-- /pictures -->

## What it asks for

It asks to use the folder you pick, and only that folder. It needs it to write your artworks and videos there and to read what changed there. It never takes a file out of the folder. It does not use the internet. Clear on its card takes the folder back.

It reads your artworks when they are saved and when the gallery opens, so it can write and bring in the files.

## Version

2.0.2. See [CHANGELOG.md](CHANGELOG.md).

A plugin for ProCraft (0.0.8 and later) and ToonCraft (0.0.1 and later).

Part of [ProCraft plugins](../../README.md). Licence: MIT OR Apache-2.0.
