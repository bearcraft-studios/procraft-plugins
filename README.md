# ProCraft plugins

The list of community plugins for ProCraft. The app reads it when someone opens **Browse plugins**
on its Plugins page, and installs each plugin from its author's own GitHub releases. This
repository holds no plugin files.

- `plugins.json`: one entry per plugin, read by the app from this repository's `main` branch.
- `stats.json`: each plugin's downloads, newest version and when that came out. An Action writes it
  once a day; please don't edit it.

ProCraft and ToonCraft are separate apps with separate lists. A plugin that runs in both is listed
in each: the same entry here and in [`bearcraft-studios/tooncraft-plugins`](https://github.com/bearcraft-studios/tooncraft-plugins).

## Listing your plugin

1. **Make a public repository** for the plugin, with a `README.md` at the top of its default
   branch. The plugin's page in the app shows that README (headings, paragraphs, lists, quotes and
   code; pictures, HTML and link addresses are left out).
2. **Publish a release** whose tag is the version (`1.2.0` or `v1.2.0`), not a draft or a
   pre-release, carrying **one plugin file**: `your-plugin.craft-plugin`. The file's manifest `id`
   is the id you list, and its `apps` names `procraft`. Build the file from the source in the
   repository.
3. **Open a pull request** adding your entry at the end of `plugins.json`:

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

4. **The check** on your pull request reads the list as the app does, finds your newest release,
   downloads its plugin file and checks that its manifest has your entry's `id` and names your
   entry's `apps`. Then a maintainer reads the plugin's source and merges. From then on, Browse
   lists your plugin.

### The entry

| Field | Rule |
|---|---|
| `id` | The plugin's id, as its manifest gives it: lower-case letters, digits and `-`, in at least two dotted parts (`jane.grid-tools`). Not an app's own (`procraft.…`, `tooncraft.…`, `craft.…`). One entry per id. |
| `name` | 1 to 60 characters. |
| `author` | 1 to 60 characters. |
| `description` | 1 to 200 characters. One sentence. |
| `repo` | `owner/name` on GitHub. One entry per repository. |
| `apps` | The apps it runs in (`procraft`, `tooncraft`). Must include `procraft`: ProCraft shows only the entries naming it. |
| `minAppVersion` | Optional. The oldest ProCraft it runs on (`"0.0.9"`), or one per app (`{"procraft": "0.0.9"}`). Older apps don't show it. |
| `tags` | Optional. Up to 8 words, each 1 to 24 lower-case letters, digits and `-`. |

Text is plain: no control or invisible characters. An entry that breaks a rule isn't shown by the
app, and the check says which rule.

## Updates

A new release is the update; no pull request needed. People with your plugin installed see an
Update button and install it themselves, after seeing what the new version can do. To change your
listing (its name, description or apps), open another pull request.

## Downloads

`stats.json` counts the downloads of every plugin file (`.craft-plugin`) over all your releases,
drafts left out, and notes your newest release's version and date. Browse sorts by them.

## What the app checks, and what it doesn't

Every plugin installed from this list is read and checked as any imported plugin file is, starts
off, and shows what it can do before it's installed and before every update. The app checks the
download's size and the SHA-256 GitHub gives for it, and that it is the plugin this list names. It
doesn't check who the author is, or releases made after a listing was reviewed: a plugin found
doing harm is taken off the list.

Plugins not on the list can still be installed in the app with **Install from URL** (a repository's
`owner/name` or a file's address).
