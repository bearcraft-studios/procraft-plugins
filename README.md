# ProCraft plugins

The plugins for ProCraft. The app reads this repository when someone opens **Browse plugins** on
its Plugins page, and installs a plugin from its releases.

Two kinds of plugins are listed in `plugins.json`:

- **In a folder here** (`"folders"`): the plugins of Bearcraft Studios. Each has a folder under
  `plugins/` with its source, README, pictures and changelog, and its releases are in this
  repository, tagged `<folder>-<version>` (`colour-tools-1.1.24`) with one file,
  `<folder>.craft-plugin`.
- **In the author's own repository** (`"plugins"`): everyone else's. The author keeps the source and
  the releases; this list only names them. See [CONTRIBUTING.md](CONTRIBUTING.md) to list one.

## The plugins in folders

<!-- plugins -->

| | Plugin | What it does | Version |
|---|---|---|---|
| <img src="plugins/brush-engine/screenshots/1.png" width="160" alt="ProCraft brushes"> | [ProCraft brushes](plugins/brush-engine/) | Brushes from .brush and .brushset files, drawn by ProCraft's own brush engine: their shapes, grains, spacing, jitter, tapers, pen dynamics, colour dynamics and dual brushes. | 1.1.1 |
| <img src="plugins/brush-extras/screenshots/1.png" width="160" alt="Brush extras"> | [Brush extras](plugins/brush-extras/) | Randomise in the brush studio, a sound as you draw, a pressure for your finger, strokes moved off the pen tip and QuickShape curves, each with a switch of its own. | 1.0.25 |
| <img src="plugins/colour-tools/screenshots/1.png" width="160" alt="Colour tools"> | [Colour tools](plugins/colour-tools/) | A colour triangle in Classic, colour labels on layers and ColorDrop tools, each with a switch of its own. | 1.1.24 |
| <img src="plugins/edit-layout/screenshots/1.png" width="160" alt="Edit layout"> | [Edit layout](plugins/edit-layout/) | Panels that float, snap to the edges and to each other, fold to a tab and make room for the canvas, and bars you move anywhere, kept for each way the screen turns. | 1.1.24 |
| <img src="plugins/ibis-brushes/screenshots/1.png" width="160" alt="ibisPaint brushes"> | [ibisPaint brushes](plugins/ibis-brushes/) | ibisPaint brushes from pictures of their QR codes, drawn as that app draws them: timed ends, pressure and speed, jitter and particles, Double and Watercolor brushes, with a brush studio of their own. | 1.0.13 |
| <img src="plugins/infinite-plugins/screenshots/1.png" width="160" alt="Infinite Plugins"> | [Infinite Plugins](plugins/infinite-plugins/) | Lasso fill, a paper for each artwork, the Solo and Trace layer views, filter layers and colour panel extras, each with a switch of its own. | 1.0.24 |
| <img src="plugins/interface-look/screenshots/1.png" width="160" alt="Interface look"> | [Interface look](plugins/interface-look/) | The interface's size, colour and notices, its sliders, the area round the canvas and coloured brush previews, each with a switch of its own. | 1.1.24 |
| <img src="plugins/keyboard-shortcuts/screenshots/1.png" width="160" alt="Keyboard shortcuts"> | [Keyboard shortcuts](plugins/keyboard-shortcuts/) | Lets you change which keys do what, and give keys to zooming, turning and panning the canvas: pick a shortcut and press the new keys. | 1.1.24 |
| <img src="plugins/krita-brushes/screenshots/1.png" width="160" alt="Krita tools"> | [Krita tools](plugins/krita-brushes/) | Krita brush presets and bundles drawn as Krita draws them, edited in a Krita brush studio of their own, and Krita's reference pictures, on the canvas and round it. | 2.1.0 |
| <img src="plugins/layer-toolbox/screenshots/1.png" width="160" alt="Layer tools"> | [Layer tools](plugins/layer-toolbox/) | Picked layers take one opacity together, paste goes into masks and the eyedropper picks from a layer; grid and paper fills; and effects, each with a switch of its own. | 1.3.24 |
| <img src="plugins/pop-up-palette/screenshots/1.png" width="160" alt="Pop-up palette"> | [Pop-up palette](plugins/pop-up-palette/) | A ring of your recent colours and brushes that opens where the pen is: set a pen button to Pop-up palette in Prefs, Pen buttons, then tap a colour or a brush to take it. | 1.0.24 |
| <img src="plugins/radial-segments/screenshots/1.png" width="160" alt="Radial symmetry segments"> | [Radial symmetry segments](plugins/radial-segments/) | Radial symmetry makes as many parts as you choose, not only eight. | 2.0.1 |
| <img src="plugins/storage-folder/screenshots/1.png" width="160" alt="Storage folder"> | [Storage folder](plugins/storage-folder/) | Keeps your artworks and time-lapse videos in a folder you pick, such as one a sync app keeps the same on your other devices, and brings in what changed there. | 2.0.2 |
| <img src="plugins/tweening/screenshots/1.png" width="160" alt="Tweening"> | [Tweening](plugins/tweening/) | Animation Assist's frame options get In-between: a frame drawn between a frame and the next, the drawings slid and faded between them. Tap again for more. | 1.1.24 |
| <img src="plugins/vector-layers/screenshots/1.png" width="160" alt="Vector layers"> | [Vector layers](plugins/vector-layers/) | Layers whose strokes stay strokes: drawn with any brush, then moved, restyled, cut or hidden as strokes, and filled by dropping a colour in them. | 1.2.25 |
| <img src="plugins/view-tools/screenshots/1.png" width="160" alt="View tools"> | [View tools](plugins/view-tools/) | Values only, more Reference windows, Reset rotation and smoothing when zoomed in, each with a switch of its own. What you save and export stays as it is. | 2.0.1 |

<!-- /plugins -->

Shared code of the plugins that use it is in [`plugins/kit`](plugins/kit). To build a plugin:
`python3 tools/pack_plugin.py colour-tools` (Rust with the `wasm32-unknown-unknown` target); the file
lands in `target/plugins/`.

## Files

- `plugins.json`: the list, read by the app from this repository's `main` branch.
- `stats.json`: written by an Action, not by hand. Per plugin: downloads, newest version and when it
  came out; for a plugin in a folder also the address, size and SHA-256 of its newest file and the
  release notes, which is what the app installs from.
- `removed.json`: plugins taken off the list, each with its id, date and reason.
  `broken.json`: plugin versions the apps turn off at start, with a notice. Both are written by owners.
- `plugins/`: the folders. `tools/`: packing. `.github/`: the checks and the releases.

ProCraft and ToonCraft are separate apps with separate lists. A plugin that runs in both is listed in
each: the same entry here and in [`bearcraft-studios/tooncraft-plugins`](https://github.com/bearcraft-studios/tooncraft-plugins).

## How the app reads the list

The app reads this repository only when the person asks (opening **Browse plugins**, Refresh, Check
for updates, opening a plugin's page, Install, Update); nothing in the background, nothing at start.

- **The list.** `plugins.json` and `stats.json` are read together from `main`, and kept for an hour.
  An entry that breaks the list's rules isn't shown. Only entries whose `apps` names the app, and
  whose `minAppVersion` the app meets, are listed.
- **What is searched.** What is typed is split into words, and each word must be in the plugin's
  `name`, `author`, `description`, `id` or `tags`, in any case. Nothing else is searched: not the
  README, not the plugin's code.
- **When the README is read.** When a plugin's page opens, not for the cards: from `README.md` at the
  top of the plugin's default branch (for a plugin in a folder here, the one in its folder), with
  its pictures after the text. The `picture` of an entry is the card's small picture.
- **When the manifest is read.** When a file is installed or updated, from the file itself, and
  never before: the app checks that its `id` is the entry's and shows what the plugin can do. The
  list's own fields (`name`, `author`, `description`) are what Browse shows before that.
- **How a release is picked.** A plugin in its own repository: the repository's newest release that
  is not a draft or a pre-release, GitHub's own "latest", whose tag is a version (`1.2.0` or
  `v1.2.0`); its plugin file is the first asset ending `.craft-plugin`, and the size and SHA-256 the
  release gives for it must match what is downloaded. A plugin in a folder here: what `stats.json`
  says (the newest release tagged `<folder>-<version>`, with its file's address, size and
  SHA-256), because this repository's releases are many plugins' together. A release is newer
  than the installed one by its version numbers.
- **Plugins taken off, and versions turned off.** `removed.json` and `broken.json` hold them, with a
  reason each; see [CONTRIBUTING.md](CONTRIBUTING.md).

## Where to report a plugin's bugs

A bug or a request about a plugin goes to **that plugin's own issues**: for a plugin by someone else,
the repository its page names; for one of ours in a folder here, an issue in this repository with
the plugin's name in the title. This repository's issues are for the **list**: a plugin that does
harm or breaks a rule (**Report a plugin**), a removal its author asks for, and the list's own
files. An issue here about how a plugin of someone else's behaves is passed on to its author.

## Announce a release

A new release needs no pull request: publish it and people with the plugin installed see an Update
button. To tell people about it, post it in the ProCraft Discord:
[discord.gg/AbYsjXU8rj](https://discord.gg/AbYsjXU8rj), with a link to the release and a line on
what changed.

## What the app checks, and what it doesn't

Every plugin installed from this list is read and checked as any imported plugin file is, starts off,
and shows what it can do before it's installed and before every update. The app checks the download's
size and SHA-256, and that it is the plugin the list names. It doesn't check who the author is, or
releases made after a listing was reviewed: a plugin found doing harm is taken off the list.

Plugins not on the list can still be installed in the app with **Install from URL** (a repository's
`owner/name` or a file's address).

Chat: [discord.gg/AbYsjXU8rj](https://discord.gg/AbYsjXU8rj).
