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

| Plugin | What it does |
|---|---|
| [ProCraft brushes](plugins/brush-engine/) | Use .brush and .brushset brushes in ToonCraft. |
| [Brush extras](plugins/brush-extras/) | Random brushes, drawing sounds, finger pressure and curvy QuickShapes. |
| [Colour tools](plugins/colour-tools/) | A colour triangle, layer colour labels and a smarter ColorDrop. |
| [Edit layout](plugins/edit-layout/) | Move panels and toolbars wherever you want them. |
| [ibisPaint brushes](plugins/ibis-brushes/) | Import ibisPaint brushes from their QR codes. |
| [Infinite Plugins](plugins/infinite-plugins/) | Lasso fill, paper textures, filter layers and layer solo. |
| [Interface look](plugins/interface-look/) | Change the app's size, colours and canvas background. |
| [Keyboard shortcuts](plugins/keyboard-shortcuts/) | Change your keyboard shortcuts. |
| [Krita tools](plugins/krita-brushes/) | Use Krita brushes and reference images. |
| [Layer tools](plugins/layer-toolbox/) | Extra layer options, grids, paper and outline effects. |
| [Pop-up palette](plugins/pop-up-palette/) | Recent colours and brushes in a ring at your pen. |
| [Radial symmetry segments](plugins/radial-segments/) | Radial symmetry with 2 to 32 segments. |
| [Storage folder](plugins/storage-folder/) | Save your artworks to a folder you choose. |
| [Tweening](plugins/tweening/) | Draws the in-between frames of an animation for you. |
| [Vector layers](plugins/vector-layers/) | Layers where you can edit strokes after drawing them. |
| [View tools](plugins/view-tools/) | Check values in grey, open more references, reset rotation. |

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
