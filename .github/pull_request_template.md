<!-- Delete the part that doesn't apply. The check on this pull request reads your entry and your
plugin and says on the pull request what to fix. -->

## Adding a plugin

Listing a plugin that lives in your own repository:

- [ ] My entry is at the end of `"plugins"` in `plugins.json`, and it is the only thing I changed.
- [ ] The repository is public, and its `README.md` says what the plugin does and how to use it.
- [ ] Its newest release (not a draft or a pre-release) has the version as its tag and carries the
      plugin file (`.craft-plugin`), built from the source in the repository.
- [ ] The file's manifest has the entry's `id`, and its `apps` names every app the entry names.
- [ ] The README's pictures, if any, are PNG, JPEG or WebP, in my repository, at most 10 of 2 MB each.
- [ ] I have read what the plugin may ask for (reading or changing the drawing, folders, the network)
      and it is written in the plugin's README.

What the plugin does, and what it reaches beyond the app, if anything:

## Changing a plugin or a listing

A change to a plugin in this repository's `plugins/` folders, or to an entry:

- [ ] I changed its source in `plugins/<folder>/` and raised `version` in its manifest (a new
      version is what makes the release).
- [ ] I added the version and what changed to the top of its `CHANGELOG.md`.
- [ ] `README.md` still says what the plugin does and how to use it, with the names the app shows.
- [ ] If its look changed, the pictures in `screenshots/` show it now.
- [ ] I built it (`python3 tools/pack_plugin.py <folder>`) and tried the file in the app.
- [ ] A change to an entry (name, description, apps) is in `plugins.json` and nothing else.

What changed, and why:
