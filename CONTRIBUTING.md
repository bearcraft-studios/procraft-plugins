# Listing a plugin, or changing one

## List a plugin you made

1. **Make a public repository** for the plugin, with a `README.md` at the top of its default branch.
   The plugin's page in the app shows that README: headings, paragraphs, lists, quotes, code, and
   pictures (see below).
2. **Publish a release** whose tag is the version (`1.2.0` or `v1.2.0`), not a draft or a
   pre-release, carrying **one plugin file**: `your-plugin.craft-plugin`. The file's manifest `id`
   is the id you list, and its `apps` names `procraft`. Build the file from the source in the
   repository.
3. **Fork this repository and add your entry** at the end of `"plugins"` in `plugins.json`, and
   change nothing else:

   ```json
   {
     "id": "jane.grid-tools",
     "name": "Grid Tools",
     "author": "Jane Doe",
     "description": "Adds grid layers, and a panel to set their spacing.",
     "repo": "jane/grid-tools",
     "apps": ["procraft"],
     "minAppVersion": "0.0.9",
     "tags": ["layers", "guides"]
   }
   ```

4. **Open a pull request.** Its description has a checklist for a new plugin; keep it and tick it.
5. **Read the check's comment.** The check reads the list as the app does, finds your newest
   release, downloads its plugin file, and checks that its manifest has your `id` and names your
   `apps`, and that your README's pictures are fit to show. It labels the pull request **Ready for
   review** or **Validation failed**, and writes one comment saying what is wrong, in which field,
   and how to fix it. Push a fix and the same comment updates itself.
6. **A maintainer reads the plugin's source** and merges. From then on Browse lists it.

### The entry

| Field | Rule |
|---|---|
| `id` | The plugin's id, as its manifest gives it: lower-case letters, digits and `-`, in at least two dotted parts (`jane.grid-tools`). Not an app's own (`procraft.…`, `tooncraft.…`, `craft.…`). One entry per id. |
| `name` | 1 to 60 characters. |
| `author` | 1 to 60 characters. On your plugin's page it opens your repository's owner on GitHub. |
| `description` | 1 to 200 characters. One sentence. |
| `repo` | `owner/name` on GitHub. One entry per repository. |
| `apps` | The apps it runs in (`procraft`, `tooncraft`). Must include `procraft`: ProCraft shows only the entries naming it. |
| `minAppVersion` | Optional. The oldest ProCraft it runs on (`"0.0.9"`), or one per app (`{"procraft": "0.0.9"}`). Older apps don't show it. |
| `tags` | Optional. Up to 8 words, each 1 to 24 lower-case letters, digits and `-`. |
| `picture` | No longer used: accepted, and shown nowhere. Pictures go in your README. |

Text is plain: no control or invisible characters. An entry that breaks a rule isn't shown by the app,
and the check says which rule.

### Pictures in your README

The app's page for your plugin shows the pictures of your `README.md`, loaded after the text and
tappable to see large. Write them as `![what it shows](docs/one.png)`, each on its own line.

- PNG, JPEG or WebP, by name and by content.
- A path inside your repository, or an address on `raw.githubusercontent.com` of the same repository.
  Nothing from other sites.
- The first 10 are shown; each at most 2 MB and 4096 pixels on a side.

### Updates

A new release is the update; no pull request needed. People with your plugin installed see an Update
button and install it themselves, after seeing what the new version can do. To change your listing
(its name, description or apps), open another pull request.

### Downloads

`stats.json` counts the downloads of every plugin file (`.craft-plugin`) over all your releases,
drafts left out, and notes your newest release's version and date. Browse sorts by them.

## Report a plugin, or ask for its removal

Use the issue forms: **Report a plugin** for harm or a broken rule, **Ask for a plugin's removal** if
you are its author. A pull request that removes or changes your own entry works too, and is quicker.

## Change one of our plugins (Bearcraft Studios)

Each is a folder under `plugins/`: `README.md`, `CHANGELOG.md`, `screenshots/`, the manifest, the
source and icons. `plugins/kit` is the shared code of the plugins built on it.

1. Change the source, and raise `version` in the manifest.
2. Add the version and what changed to the top of `CHANGELOG.md` (`## 1.2.0`, then a list). The
   release's notes are that section.
3. Keep `README.md` true: the names the app shows, step by step. New pictures go in `screenshots/`
   (`1.png`, `2.png`, `3.png`); `python3 tools/add_pictures.py` puts them in the README and the entry.
4. `python3 tools/pack_plugin.py <folder>` builds the file into `target/plugins/`. Try it in the app.
5. Open a pull request. When it is merged and the version is new, the **Release** Action builds the
   plugin and makes the release `<folder>-<version>` with `<folder>.craft-plugin`. The **Downloads**
   Action then writes the new version, file address, size and SHA-256 into `stats.json`.

A new plugin of ours is a new folder plus an entry in `"folders"`:

```json
{
  "id": "io.example.thing",
  "name": "Thing",
  "author": "bearinmindcat",
  "authorUrl": "https://github.com/bearinmindcat",
  "description": "One sentence.",
  "folder": "thing",
  "apps": ["procraft"],
  "tags": ["layers"]
}
```

`folder` is 1 to 64 lower-case letters, digits and `-` (not at either end), one entry per folder, and
the folder holds a manifest whose `id` is the entry's. `authorUrl` is optional: the author's page on
GitHub (`https://github.com/…`), which their name opens on the plugin's page.

## Plugins taken off the list: `removed.json`

When an owner takes a plugin off the list (harm, a broken rule, or its author asking), its entry is
deleted from `plugins.json` and a line is added to `removed.json`, in the same pull request:

```json
{
  "schema": 1,
  "removed": [
    { "id": "jane.grid-tools", "date": "2026-12-20", "reason": "Sent what it drew to a server nobody named." }
  ]
}
```

`id` is the plugin's id, `date` the day (`YYYY-MM-DD`), `reason` 1 to 300 plain characters, which
the app shows later where a plugin that is installed has been taken off. One entry per id; no other
fields. The file is empty now.

The check keeps a removed id from coming back: a pull request that adds an entry (or a folder) whose
id is in `removed.json`, in this branch or in the one it merges into, fails, even if the same pull
request deletes the notice. An owner who agrees it should come back puts the label **relist-ok** on
the pull request, and deletes the id's line from `removed.json` in it.

## Versions an app turns off: `broken.json`

When a version of a plugin does harm or stops the app (a crash at start, lost drawings), an owner
adds it to `broken.json`. The apps read the file when they read the list; a plugin they have
installed at one of the versions listed is turned off at the app's start, with a notice that shows
the reason. The plugin stays installed, and a newer version, installed from the list as usual,
runs again.

```json
{
  "schema": 1,
  "broken": [
    { "id": "jane.grid-tools", "versions": ["1.0.2", "1.0.3"], "date": "2026-12-20",
      "reason": "Crashes ProCraft when it starts." }
  ]
}
```

- `id`: the plugin's id, as in `plugins.json`. One entry per id: add its versions to the same list.
- `versions`: 1 to 50 different versions, each as the plugin's manifest writes it (`1.0.2`). A
  version matches exactly; there are no ranges.
- `date` (`YYYY-MM-DD`) and `reason` (1 to 300 plain characters, the words the notice shows).
- No other fields. The file is empty now. A file the check can't read is a failed check, and an
  app that can't read it turns nothing off.

## Change the checks themselves

Anything under `.github/` or `tools/`, and any file called `registry.py` or `report.py`, is part of
how pull requests are checked. The check runs the pull request's own copy of those files, so a
pull request that changes them could make itself pass. To keep that from working:

- The **Report the check** workflow runs from `main`, which no pull request can change. It puts
  the label **touches-checks** on such a pull request, adds a warning to the check's comment, and
  sets the status **checks-gate**.
- For a **first-time contributor** (someone with no pull request merged here yet), **checks-gate**
  and the check stay red. For anyone else the warning and the label are all there is.
- An owner reads every changed file, then adds the label **checks-ok**. It counts only if it is
  put on after the pull request's last commit: a push after it makes it stale, and the owner
  adds it again (remove it, add it). Only owners may give the label, so give the triage role
  to owners only.

## For maintainers: what to switch on in GitHub

- **Branch protection (or a ruleset) on `main`:** require a pull request, and require the status
  checks **check** (the Check workflow's job) and **checks-gate** (set by the Report workflow) to pass. Let the `github-actions` bot bypass the pull
  request rule, or the **Downloads** Action can't commit `stats.json`.
- **Settings, Actions, General:** allow actions from this repository and from GitHub; set the
  workflow permissions to read-only by default (each workflow asks for what it needs); for pull
  requests from forks, require approval for first-time contributors.
- **Labels:** the `report` and `removal` labels the issue forms use, and **checks-ok** and
  **relist-ok** (made by you the first time; the check makes **Ready for review**, **Validation failed** and
  **touches-checks** itself).
- **The Downloads Action** refuses to write a `stats.json` that lost more than 5 % of its entries
  (plugins still listed) or has fewer than 10, and keeps the old file. The run then fails, and one
  issue (label `run-failed`) holds its link; it is updated by each failing run and closed by the
  first one that works. If a loss is meant, run the workflow by hand with **accept_loss** ticked.
- **Read the source before merging.** The check can't tell what a plugin does with the permissions
  it asks for.
