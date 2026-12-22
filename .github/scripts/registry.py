#!/usr/bin/env python3
"""The plugin list's jobs, run by its Actions with Python's own library only.

    python3 .github/scripts/registry.py stats
        Writes stats.json from plugins.json: for each plugin of the "plugins" list, its downloads over
        all its releases and its newest release's version and date; for each plugin of the "folders"
        list (the ones in this repository's plugins/ folders), the same from the releases of this
        repository tagged <folder>-<version>, and the address, size and SHA-256 of the newest
        release's plugin file and its notes. A repository that can't be read keeps its last numbers.
        stats.json is written only when a number changed.

    A new stats.json that lost more than 5 % of the old entries of plugins still listed, or has
    fewer than 10 entries (fewer than all, if fewer are listed), is refused: the old file stays,
    the run fails (the workflow then opens an issue). STATS_ACCEPT_LOSS=1 accepts it.

    python3 .github/scripts/registry.py check [BASE] [--report DIR] [--changed FILE] [--base-removed FILE]
        Checks plugins.json as the app reads it, every entry holding to the list's rules; each
        "folders" entry against its folder here (manifest, README, pictures); and the newest
        release of each "plugins" entry added or changed since BASE (the list before a pull
        request; without it, every entry): a public repository, a release whose tag is a version,
        carrying a plugin file of the size and SHA-256 its release gives, whose manifest has the
        entry's id and names the apps the entry names. With --report, DIR gets report.md (the
        comment for the pull request) and result ("ready" or "failed"). With --changed, FILE
        lists the pull request's changed files, one a line; one that changes the checks
        (gate.py) is warned about in the report, and fails for a first-time contributor (the
        PR_ASSOCIATION environment variable) until the pull request has the label `checks-ok` (the
        JSON list PR_LABELS). Whether that label came after the last commit is for the report
        workflow's status `checks-gate` to say, from the main branch. Exits 1 if anything doesn't hold.

    removed.json is checked too: {"schema": 1, "removed": [{"id", "date", "reason"}, ...]}, the plugins
    taken off the list. A plugin whose id is in it (BASE's removed.json, given with
    --base-removed FILE, or this one) may not be added to the list again unless the pull request
    has the label `relist-ok` (an owner's); without BASE, no id may be in both.

    broken.json is checked too: {"schema": 1, "broken": [{"id", "versions", "date", "reason"}, ...]},
    the versions of a plugin that an app turns off when it starts, with a notice.

    python3 .github/scripts/registry.py plan
        Prints, one a line, the folders whose plugin's version has no release yet.

GitHub's API is read with the workflow's GITHUB_TOKEN when it is set.
"""

import datetime
import hashlib
import io
import json
import os
import posixpath
import re
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.request
import zipfile

import gate

# The app whose list this is.
APP = 'procraft'

API = os.environ.get('GITHUB_API_URL', 'https://api.github.com').rstrip('/')
# This repository, where the folders' releases are (set by the Actions; the same by default).
THIS_REPO = os.environ.get('GITHUB_REPOSITORY', 'bearcraft-studios/procraft-plugins')
LIST = 'plugins.json'
STATS = 'stats.json'
REMOVED = 'removed.json'
BROKEN = 'broken.json'
PLUGINS = 'plugins'
# The folders of PLUGINS that hold shared code, not a plugin.
NOT_PLUGINS = ('kit',)
MARKER = '<!-- procraft-plugins-check -->'

# What the app reads, and its limits
EXTENSIONS = ('craft-plugin', 'procraft-plugin', 'tooncraft-plugin')
FAMILIES = ('craft', 'procraft', 'tooncraft')
MOST_LIST = 4 << 20
MOST_ENTRIES = 10_000
MOST_TAGS = 8
LONGEST_TAG = 24
MOST_RELEASE = 1 << 20
MOST_FILE = 32 << 20
MOST_MANIFEST = 1 << 20
MOST_PAGES = 100
MOST_PICTURES = 10
MOST_PICTURE = 2 << 20
MOST_SIDE = 4096
MOST_NOTES = 4000
MOST_README = 1 << 20
MOST_NOTICES = 1 << 20
MOST_NOTICE_ENTRIES = 1000
MOST_REASON = 300
MOST_BROKEN_VERSIONS = 50
MOST_LOSS = 0.05
STATS_FLOOR = 10

TIME = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z')
TAG = re.compile(r'[a-z0-9-]+\Z')
REPO_PART = re.compile(r'[A-Za-z0-9._-]+\Z')
ID_PART = re.compile(r'[a-z0-9-]+\Z')
APP_ID = re.compile(r'[a-z0-9]+\Z')
DIGITS = re.compile(r'[0-9]+\Z')
DATE = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}\Z')
FOLDER = re.compile(r'[a-z0-9]([a-z0-9-]{0,62}[a-z0-9])?\Z')
PICTURE_NAME = re.compile(r'\.(png|jpe?g|webp)\Z', re.I)
AUTHOR_URL = re.compile(r'https://github\.com/[A-Za-z0-9][A-Za-z0-9._/-]*\Z')
README_PICTURE = re.compile(r'!\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)')


class Unread(Exception):
    """A request that brought no good answer."""


class Refused(Exception):
    """A new stats.json that must not replace the old one."""


def annotation(kind, text, file=None):
    """A line the Actions log shows as a warning or an error; what an author wrote (a tag, an id)
    can't end it or start another."""
    text = str(text).replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
    return f'::{kind} file={file}::{text}' if file else f'::{kind}::{text}'


# The network

def fetch(url, accept='application/vnd.github+json', most=MOST_LIST):
    """The body at `url` (redirects followed), at most `most` bytes; GitHub's API asked with the
    workflow's token."""
    headers = {'Accept': accept, 'User-Agent': f'{APP}-plugins-list', 'X-GitHub-Api-Version': '2022-11-28'}
    token = os.environ.get('GITHUB_TOKEN')
    if token and url.startswith(API + '/'):
        headers['Authorization'] = f'Bearer {token}'
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=60) as answer:
            body = answer.read(most + 1)
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise Unread(f'{url}: {e}') from e
    if len(body) > most:
        raise Unread(f'{url}: over {most} bytes')
    return body


def get_json(url, most=MOST_LIST):
    try:
        return json.loads(fetch(url, most=most))
    except ValueError as e:
        raise Unread(f'{url}: not JSON') from e


# The rules, as the app reads an entry

def invisible(c):
    """Characters drawn as nothing, or that move the text around them."""
    n = ord(c)
    return (n in (0xAD, 0x34F, 0x61C, 0x3164, 0xFEFF, 0xFFA0)
            or 0x115F <= n <= 0x1160 or 0x17B4 <= n <= 0x17B5 or 0x180B <= n <= 0x180E
            or 0x200B <= n <= 0x200F or 0x2028 <= n <= 0x202E or 0x2060 <= n <= 0x206F
            or 0xE000 <= n <= 0xF8FF or 0xFE00 <= n <= 0xFE0F or 0xFFF0 <= n <= 0xFFFB
            or 0xE0000 <= n <= 0xE0FFF or 0xF0000 <= n <= 0x10FFFF)


def shows_plainly(text, most):
    return len(text) <= most and not any(unicodedata.category(c) == 'Cc' or invisible(c) for c in text)


def plain(value, most):
    """Text fit to show, of 1 to `most` characters (spaces around it dropped), or None."""
    if not isinstance(value, str):
        return None
    text = value.strip()
    return text if text and shows_plainly(text, most) else None


def windows_keeps(name):
    stem = name.split('.')[0].lower()
    numbered = any(stem.startswith(p) and len(stem) == 4 and stem[3].isdigit() and stem[3].isascii()
                   for p in ('com', 'lpt'))
    return stem in ('con', 'prn', 'aux', 'nul') or numbered


def valid_id(plugin_id):
    parts = plugin_id.split('.')
    return (len(plugin_id.encode()) <= 100 and len(parts) >= 2
            and all(p and not p.startswith('-') and not p.endswith('-') and ID_PART.match(p) for p in parts)
            and not windows_keeps(plugin_id) and not plugin_id.endswith('.stopped'))


def own_id(plugin_id):
    """An id of an app's own plugins, never the list's."""
    return any(plugin_id.startswith(family + '.') for family in FAMILIES)


def version_parts(version):
    parts = version.split('-')[0].split('.')
    if len(parts) != 3 or not all(DIGITS.match(p) and int(p) < 2 ** 32 for p in parts):
        return None
    return tuple(int(p) for p in parts)


def valid_version(version):
    return isinstance(version, str) and version_parts(version) is not None and '-' not in version and len(version) <= 24


def valid_app_id(app):
    return isinstance(app, str) and 0 < len(app) <= 32 and APP_ID.match(app) is not None


def repository(repo):
    parts = repo.split('/') if isinstance(repo, str) else []
    return len(parts) == 2 and all(0 < len(p) <= 100 and REPO_PART.match(p) for p in parts)


def tag_version(tag):
    """A release's tag as a version: a leading v dropped; None if what's left isn't one."""
    tag = tag.strip()
    version = tag[1:] if tag[:1] in ('v', 'V') else tag
    if version_parts(version) is not None and len(version) <= 24 and shows_plainly(version, 24):
        return version
    return None


def is_plugin_file(name):
    lower = name.lower()
    return any(lower.endswith('.' + ext) and len(lower) > len(ext) + 1 for ext in EXTENSIONS)


def valid_picture(picture):
    """A picture's address as an entry gives it: relative, inside the folder or repository, a PNG,
    JPEG or WebP by name."""
    return (isinstance(picture, str) and 0 < len(picture) <= 200 and shows_plainly(picture, 200)
            and not picture.startswith('/') and not any(c in picture for c in ':\\?#%')
            and all(p not in ('', '.', '..') for p in picture.split('/'))
            and PICTURE_NAME.search(picture) is not None)


def valid_author_url(url):
    """An author's page as the app opens it: on GitHub, https, a plain path."""
    return isinstance(url, str) and len(url) <= 200 and AUTHOR_URL.match(url) is not None


def problems(item, folder=False):
    """What breaks the list's rules in one entry, as the app reads it (the first thing it finds).
    `folder`: an entry of "folders" (a plugin in a folder here), not of "plugins" (an author's own
    repository)."""
    if not isinstance(item, dict):
        return ['it isn\'t an object']
    plugin_id = item.get('id')
    if not (isinstance(plugin_id, str) and valid_id(plugin_id) and not own_id(plugin_id)):
        return ['`id`: lower-case letters, digits and -, in at least two dotted parts, not an app\'s own']
    for field, most in (('name', 60), ('author', 60), ('description', 200)):
        if plain(item.get(field), most) is None:
            return [f'`{field}`: 1 to {most} characters, plain']
    if folder:
        if not (isinstance(item.get('folder'), str) and FOLDER.match(item['folder'])):
            return ['`folder`: the plugin\'s folder under plugins/ (1 to 64 lower-case letters, digits and -)']
        if 'repo' in item:
            return ['`repo`: a folder entry has none (its plugin is in this repository)']
        if 'authorUrl' in item and not valid_author_url(item['authorUrl']):
            return ['`authorUrl`: the author\'s page on GitHub, https://github.com/name']
    elif not repository(item.get('repo')):
        return ['`repo`: owner/name on GitHub']
    apps = item.get('apps')
    if not (isinstance(apps, list) and 0 < len(apps) <= 32 and all(valid_app_id(a) for a in apps)):
        return ['`apps`: the ids of the apps it runs in (procraft, tooncraft), at least one']
    needs = item.get('minAppVersion')
    if not (needs is None or valid_version(needs)
            or (isinstance(needs, dict) and len(needs) <= 32
                and all(valid_app_id(a) and valid_version(v) for a, v in needs.items()))):
        return ['`minAppVersion`: a version (0.0.9), or one per app ({"procraft": "0.0.9"})']
    tags = item.get('tags')
    if not (tags is None or (isinstance(tags, list) and len(tags) <= MOST_TAGS and all(
            isinstance(t, str) and 0 < len(t) <= LONGEST_TAG and TAG.match(t) for t in tags))):
        return [f'`tags`: up to {MOST_TAGS} words of 1 to {LONGEST_TAG} lower-case letters, digits and -']
    if 'picture' in item and not valid_picture(item['picture']):
        return ['`picture`: a path inside the folder (or repository), like screenshots/1.png, of a PNG, JPEG or WebP']
    return []


def read_folders(path=LIST):
    """plugins.json's "folders" entries (none if there is no such key); SystemExit if it isn't a list."""
    with open(path, 'rb') as f:
        whole = json.loads(f.read(MOST_LIST + 1))
    found = whole.get('folders') if isinstance(whole, dict) else None
    if found is None:
        return []
    if not isinstance(found, list):
        sys.exit(f'{path}: "folders" isn\'t a list')
    return found


def read_list(path=LIST):
    """plugins.json's "plugins" entries; SystemExit if it doesn't read as the app needs it to."""
    with open(path, 'rb') as f:
        data = f.read(MOST_LIST + 1)
    if len(data) > MOST_LIST:
        sys.exit(f'{path} is over {MOST_LIST} bytes')
    try:
        whole = json.loads(data)
    except ValueError as e:
        sys.exit(f'{path} isn\'t JSON: {e}')
    items = whole if isinstance(whole, list) else whole.get('plugins') if isinstance(whole, dict) else None
    if not isinstance(items, list):
        sys.exit(f'{path} holds no list of plugins')
    return items


def kept(items):
    """The entries the app keeps, in order: those that hold to the rules, the first of each id and
    repository, at most MOST_ENTRIES."""
    found, ids, repos = [], set(), set()
    for item in items:
        if len(found) >= MOST_ENTRIES or problems(item):
            continue
        if item['id'] in ids or item['repo'].lower() in repos:
            continue
        ids.add(item['id'])
        repos.add(item['repo'].lower())
        found.append(item)
    return found


# removed.json, and the other files of notices to the apps

def valid_date(text):
    if not (isinstance(text, str) and DATE.match(text)):
        return False
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return False
    return True


def read_notices(path, key, entry_problems):
    """(entries, problems) of a file {"schema": 1, key: [entries]}: each entry holds to
    `entry_problems(entry)` (a list of what is wrong), and no id comes twice. A missing or
    unreadable file is a problem; an empty list is fine."""
    try:
        with open(path, 'rb') as f:
            data = f.read(MOST_NOTICES + 1)
    except OSError:
        return [], [f'{path} is missing']
    if len(data) > MOST_NOTICES:
        return [], [f'{path} is over {MOST_NOTICES} bytes']
    try:
        whole = json.loads(data)
    except ValueError as e:
        return [], [f'{path} isn\'t JSON: {e}']
    entries = whole.get(key) if isinstance(whole, dict) else None
    if not (isinstance(whole, dict) and whole.get('schema') == 1 and isinstance(entries, list)):
        return [], [f'{path} must be {{"schema": 1, "{key}": [...]}}']
    found = []
    if len(entries) > MOST_NOTICE_ENTRIES:
        found.append(f'{path}: over {MOST_NOTICE_ENTRIES} entries')
    seen = set()
    for at, entry in enumerate(entries):
        found.extend(f'{path}: entry {at + 1}: {p}' for p in entry_problems(entry))
        if isinstance(entry, dict) and isinstance(entry.get('id'), str):
            if entry['id'] in seen:
                found.append(f'{path}: entry {at + 1}: `{entry["id"]}` comes twice')
            seen.add(entry['id'])
    return entries, found


def notice_problems(entry):
    """What is wrong with the parts every notice has: id, date and reason."""
    if not isinstance(entry, dict):
        return ['it isn\'t an object']
    found = []
    if not (isinstance(entry.get('id'), str) and valid_id(entry['id'])):
        found.append('`id`: a plugin id, lower-case letters, digits and -, in at least two dotted parts')
    if not valid_date(entry.get('date')):
        found.append('`date`: a day like 2026-12-20')
    if plain(entry.get('reason'), MOST_REASON) is None:
        found.append(f'`reason`: 1 to {MOST_REASON} characters, plain')
    return found


def removed_problems(entry):
    found = notice_problems(entry)
    if isinstance(entry, dict):
        extra = sorted(set(entry) - {'id', 'date', 'reason'})
        if extra:
            found.append('only `id`, `date` and `reason` belong here, not ' + ', '.join(f'`{k}`' for k in extra[:5]))
    return found


def broken_problems(entry):
    found = notice_problems(entry)
    if isinstance(entry, dict):
        versions = entry.get('versions')
        if not (isinstance(versions, list) and 0 < len(versions) <= MOST_BROKEN_VERSIONS
                and all(valid_version(v) for v in versions) and len(set(versions)) == len(versions)):
            found.append(f'`versions`: 1 to {MOST_BROKEN_VERSIONS} different versions like "1.2.0", each exactly as the plugin\'s manifest gives it')
        extra = sorted(set(entry) - {'id', 'versions', 'date', 'reason'})
        if extra:
            found.append('only `id`, `versions`, `date` and `reason` belong here, not ' + ', '.join(f'`{k}`' for k in extra[:5]))
    return found


def read_broken(path=BROKEN):
    """(entries, problems) of broken.json."""
    return read_notices(path, 'broken', broken_problems)


def read_removed(path=REMOVED):
    """(entries, problems) of removed.json."""
    return read_notices(path, 'removed', removed_problems)


def removed_ids(path):
    """The ids of removed.json at `path`, or none if it can't be read."""
    entries, found = read_notices(path, 'removed', removed_problems)
    return {e['id']: e for e in entries if isinstance(e, dict) and isinstance(e.get('id'), str)} if not found else {}


def came_back(listed, base_listed, gone, relist_ok):
    """What says that plugins taken off the list are on it again. `listed`: the ids on the list
    now; `base_listed`: those before the pull request (None: not known); `gone`: id -> its entry
    in removed.json. With the owner's label (`relist_ok`) a plugin may come back."""
    found = []
    for plugin_id in sorted(listed):
        if plugin_id not in gone or (base_listed is not None and plugin_id in base_listed):
            continue
        entry = gone[plugin_id]
        if base_listed is None:
            found.append(f'{plugin_id}: is in {REMOVED} ({entry.get("date")}) and on the list: delete one of them')
        elif not relist_ok:
            found.append(f'{plugin_id}: was taken off the list on {entry.get("date")} ({str(entry.get("reason"))[:80]}); '
                         f'it comes back only with an owner\'s label `{gate.RELIST}`, and its entry in {REMOVED} deleted')
    return found


# stats.json

def releases(repo):
    """Every release of `repo`, page by page."""
    found = []
    for page in range(1, MOST_PAGES + 1):
        batch = get_json(f'{API}/repos/{repo}/releases?per_page=100&page={page}')
        if not isinstance(batch, list):
            raise Unread(f'{repo}: its releases aren\'t a list')
        found.extend(r for r in batch if isinstance(r, dict))
        if len(batch) < 100:
            break
    return found


def count(repo):
    """`repo`'s downloads of its plugin files over every release (drafts left out), and its newest
    release's version and when it came out (not a draft or a pre-release)."""
    downloads, newest = 0, None
    for release in releases(repo):
        if release.get('draft'):
            continue
        for asset in release.get('assets') or []:
            if not isinstance(asset, dict):
                continue
            n = asset.get('download_count')
            if is_plugin_file(str(asset.get('name', ''))) and type(n) is int and n >= 0:
                downloads += n
        published = release.get('published_at')
        if release.get('prerelease') or not (isinstance(published, str) and TIME.match(published)):
            continue
        if newest is None or published > newest['published_at']:
            newest = release
    counted = {'downloads': downloads}
    if newest is not None:
        version = tag_version(str(newest.get('tag_name', '')))
        if version is not None:
            counted['latest'] = version
        counted['updated'] = newest['published_at']
    return counted


def read_stats(path=STATS):
    try:
        with open(path, 'rb') as f:
            whole = json.loads(f.read(MOST_LIST + 1))
    except (OSError, ValueError):
        return {}
    return whole if isinstance(whole, dict) else {}


def write_whole(path, text):
    beside = path + '.new'
    with open(beside, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    os.replace(beside, path)


def folder_row(releases_here, folder):
    """The row of stats.json for the plugin in `folder`: from this repository's releases tagged
    <folder>-<version> (drafts and pre-releases left out of "newest"), or None before the first."""
    downloads, newest, prefix = 0, None, folder + '-'
    for release in releases_here:
        tag = str(release.get('tag_name', ''))
        if release.get('draft') or not tag.startswith(prefix) or tag_version(tag[len(prefix):]) is None:
            continue
        for asset in release.get('assets') or []:
            n = asset.get('download_count') if isinstance(asset, dict) else None
            if is_plugin_file(str(asset.get('name', ''))) and type(n) is int and n >= 0:
                downloads += n
        published = release.get('published_at')
        if release.get('prerelease') or not (isinstance(published, str) and TIME.match(published)):
            continue
        if newest is None or published > newest['published_at']:
            newest = release
    row = {'downloads': downloads}
    if newest is None:
        return row
    asset = plugin_asset(newest.get('assets') or [])
    url = str(asset.get('browser_download_url', '')) if asset else ''
    if not (url.startswith(f'https://github.com/{THIS_REPO}/releases/download/') and url.endswith('.craft-plugin')):
        return row
    size, digest = asset.get('size'), str(asset.get('digest') or '')
    if not (type(size) is int and size > 0):
        return row
    if digest.startswith('sha256:') and re.fullmatch(r'[0-9a-f]{64}', digest[7:].lower()):
        sha = digest[7:].lower()
    else:
        sha = hashlib.sha256(fetch(url, accept='application/octet-stream', most=MOST_FILE)).hexdigest()
    row['latest'] = tag_version(str(newest['tag_name'])[len(prefix):])
    row['updated'] = newest['published_at']
    row['url'], row['size'], row['sha256'] = url, size, sha
    notes = newest.get('body')
    if isinstance(notes, str) and notes.strip():
        row['notes'] = notes.strip()[:MOST_NOTES]
    return row


def stats_refusal(old, new, expected):
    """Why a new stats.json shouldn't replace the old one, or []: it lost more than MOST_LOSS of the
    old entries of plugins that are still listed (`expected`: the ids on the list), or holds fewer
    than STATS_FLOOR entries (fewer than all, when fewer are listed) although more are listed.
    Plugins taken off the list lose their entry rightly and don't count."""
    found = []
    before = [i for i in old if i in expected]
    lost = [i for i in before if i not in new]
    if lost and len(lost) > MOST_LOSS * len(before):
        found.append(f'the new numbers lost {len(lost)} of the {len(before)} listed plugins\' entries '
                     f'(more than {int(MOST_LOSS * 100)} %): {", ".join(lost[:5])}{"..." if len(lost) > 5 else ""}')
    floor = min(STATS_FLOOR, len(expected))
    if len(new) < floor:
        found.append(f'the new numbers hold {len(new)} entries, under the floor of {floor}')
    return found


def stats(now=None, accept_loss=False):
    """stats.json written again; whether it changed. Refused (the old file stays) when it lost too
    much, unless `accept_loss`."""
    old = read_stats()
    old_plugins = old.get('plugins') if isinstance(old.get('plugins'), dict) else {}
    plugins = {}
    for item in kept(read_list()):
        plugin_id, repo = item['id'], item['repo']
        try:
            plugins[plugin_id] = count(repo)
        except Unread as e:
            print(annotation('warning', f'{plugin_id}: {repo} couldn\'t be read, its last numbers kept ({e})'))
            if isinstance(old_plugins.get(plugin_id), dict):
                plugins[plugin_id] = old_plugins[plugin_id]
    folders = [i for i in read_folders() if isinstance(i, dict) and not problems(i, folder=True)]
    if folders:
        try:
            here = releases(THIS_REPO)
        except Unread as e:
            here = None
            print(annotation('warning', f'{THIS_REPO}\'s releases couldn\'t be read, the last numbers kept ({e})'))
        for item in folders:
            try:
                row = folder_row(here, item['folder']) if here is not None else None
            except Unread as e:
                row = None
                print(annotation('warning', f'{item["id"]}: its file couldn\'t be read ({e})'))
            if row is not None:
                plugins[item['id']] = row
            elif isinstance(old_plugins.get(item['id']), dict):
                plugins[item['id']] = old_plugins[item['id']]
    expected = {i['id'] for i in kept(read_list())} | {i['id'] for i in folders}
    refusal = stats_refusal(old_plugins, plugins, expected)
    if refusal and accept_loss:
        print(annotation('warning', 'accepted by hand: ' + '; '.join(refusal)))
    elif refusal:
        raise Refused('; '.join(refusal))
    if plugins == old_plugins and old.get('schema') == 1:
        print(f'{len(plugins)} plugins, no change')
        return False
    now = now or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    whole = {'schema': 1, 'updated': now, 'plugins': plugins}
    write_whole(STATS, json.dumps(whole, indent=2, sort_keys=True, ensure_ascii=False) + '\n')
    print(f'{len(plugins)} plugins, {STATS} written')
    return True


# The check of a pull request

def plugin_asset(assets):
    """The plugin file among a release's assets, as the app picks it: the first ending .craft-plugin,
    else one ending in this app's older name for it, else any."""
    files = [a for a in assets if isinstance(a, dict) and is_plugin_file(str(a.get('name', '')))
             and str(a.get('browser_download_url', '')).startswith('https://')]
    for ending in ('.craft-plugin', f'.{APP}-plugin'):
        for asset in files:
            if str(asset['name']).lower().endswith(ending):
                return asset
    return files[0] if files else None


def check_release(item):
    """What doesn't hold of an entry's repository, its newest release and its plugin file."""
    repo, entry_id = item['repo'], item['id']
    try:
        about = get_json(f'{API}/repos/{repo}')
    except Unread as e:
        return [f'{repo} can\'t be read: is it public? ({e})']
    if not isinstance(about, dict) or about.get('private') is not False:
        return [f'{repo} isn\'t public']
    try:
        release = get_json(f'{API}/repos/{repo}/releases/latest', most=MOST_RELEASE)
    except Unread as e:
        return [f'{repo} has no release (not a draft or a pre-release): {e}']
    if not isinstance(release, dict):
        return [f'{repo}\'s newest release doesn\'t read']
    found = []
    tag = str(release.get('tag_name', ''))
    if tag_version(tag) is None:
        found.append(f'{repo}\'s newest release\'s tag `{tag}` isn\'t a version (1.2.0 or v1.2.0)')
    asset = plugin_asset(release.get('assets') or [])
    if asset is None:
        return found + [f'{repo}\'s newest release carries no plugin file (.craft-plugin)']
    try:
        data = fetch(asset['browser_download_url'], accept='application/octet-stream', most=MOST_FILE)
    except Unread as e:
        return found + [f'{asset["name"]} couldn\'t be downloaded: {e}']
    size = asset.get('size')
    if type(size) is int and size > 0 and size != len(data):
        found.append(f'{asset["name"]} is {len(data)} bytes, its release says {size}')
    digest = str(asset.get('digest') or '')
    if digest.startswith('sha256:') and digest[7:].lower() != hashlib.sha256(data).hexdigest():
        found.append(f'{asset["name"]} isn\'t the SHA-256 its release gives')
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as package, package.open('manifest.json') as m:
            manifest = json.loads(m.read(MOST_MANIFEST + 1))
    except (zipfile.BadZipFile, KeyError, OSError, ValueError, RuntimeError, NotImplementedError) as e:
        return found + [f'{asset["name"]} has no manifest.json that reads: {e}']
    if not isinstance(manifest, dict):
        return found + [f'{asset["name"]}\'s manifest.json isn\'t an object']
    if manifest.get('id') != entry_id:
        found.append(f'{asset["name"]}\'s id is `{manifest.get("id")}`, the entry\'s `{entry_id}`')
    runs_in = manifest.get('apps') if isinstance(manifest.get('apps'), dict) else {}
    missing = [a for a in item['apps'] if a not in runs_in]
    if missing:
        found.append(f'{asset["name"]}\'s manifest `apps` doesn\'t name {", ".join(missing)}, which the entry names')
    return found




# Pictures

def image_info(data):
    """(kind, width, height) of a PNG, JPEG or WebP picture read from its bytes, or None."""
    if data[:8] == b'\x89PNG\r\n\x1a\n' and len(data) >= 24 and data[12:16] == b'IHDR':
        return 'png', int.from_bytes(data[16:20], 'big'), int.from_bytes(data[20:24], 'big')
    if data[:2] == b'\xff\xd8':
        at = 2
        while at + 9 < len(data):
            if data[at] != 0xFF:
                at += 1
                continue
            marker = data[at + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7 or marker == 0xFF:
                at += 1 if marker == 0xFF else 2
                continue
            length = int.from_bytes(data[at + 2:at + 4], 'big')
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                return 'jpeg', int.from_bytes(data[at + 7:at + 9], 'big'), int.from_bytes(data[at + 5:at + 7], 'big')
            at += 2 + max(length, 2)
        return None
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP' and len(data) >= 30:
        chunk = data[12:16]
        if chunk == b'VP8 ' and data[23:26] == b'\x9d\x01\x2a':
            return ('webp', int.from_bytes(data[26:28], 'little') & 0x3FFF,
                    int.from_bytes(data[28:30], 'little') & 0x3FFF)
        if chunk == b'VP8L' and data[20] == 0x2F:
            bits = int.from_bytes(data[21:25], 'little')
            return 'webp', (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if chunk == b'VP8X':
            return ('webp', int.from_bytes(data[24:27], 'little') + 1, int.from_bytes(data[27:30], 'little') + 1)
    return None


def check_picture(name, data):
    """What doesn't hold of one picture, as the app shows it: PNG, JPEG or WebP by name and by
    content, at most 2 MB and 4096 pixels a side."""
    found = []
    if len(data) > MOST_PICTURE:
        found.append(f'{name} is over {MOST_PICTURE >> 20} MB: make it smaller (fewer colours, or a smaller size)')
    info = image_info(data)
    if info is None:
        return found + [f'{name} isn\'t a PNG, JPEG or WebP picture by its content']
    kind, width, height = info
    ext = name.rsplit('.', 1)[-1].lower()
    if (kind, ext) not in (('png', 'png'), ('jpeg', 'jpg'), ('jpeg', 'jpeg'), ('webp', 'webp')):
        found.append(f'{name} is named .{ext} but holds a {kind.upper()} picture: rename it')
    if not (0 < width <= MOST_SIDE and 0 < height <= MOST_SIDE):
        found.append(f'{name} is {width} x {height} pixels: at most {MOST_SIDE} on a side')
    return found


def resolve_picture(address, repo, prefix):
    """Where a README's picture is inside its folder (`prefix`, 'plugins/x/', or '' for a whole
    repository), as a path under `prefix`; (None, why) when it points elsewhere."""
    raw = 'https://raw.githubusercontent.com/'
    if address.startswith(raw):
        rest = address[len(raw):].split('/', 2)
        if len(rest) != 3 or rest[0] + '/' + rest[1] != repo and (rest[0] + '/' + rest[1]).lower() != repo.lower():
            return None, f'`{address}` isn\'t of {repo}'
        branch_and_path = rest[2].split('/', 1)
        path = branch_and_path[1] if len(branch_and_path) == 2 else ''
        if not path.startswith(prefix):
            return None, f'`{address}` isn\'t inside {prefix or "the repository"}'
        address = path[len(prefix):]
    elif ':' in address or address.startswith(('/', '\\')) or '\\' in address:
        return None, f'`{address}`: use a path inside the folder (screenshots/1.png), or a raw.githubusercontent.com address of this repository'
    if any(c in address for c in '?#%'):
        return None, f'`{address}`: no query, fragment or escapes'
    path = posixpath.normpath(address)
    if path.startswith('..') or path.startswith('/') or path == '.':
        return None, f'`{address}` leaves the folder'
    if PICTURE_NAME.search(path) is None:
        return None, f'`{address}` isn\'t a .png, .jpg or .webp picture'
    return path, None


def check_readme_pictures(text, repo, prefix, load):
    """What doesn't hold of the pictures a README shows. `load(path)` gives a picture's bytes, or
    None where there is none."""
    found, addresses = [], README_PICTURE.findall(text)
    if len(addresses) > MOST_PICTURES:
        found.append(f'README.md shows {len(addresses)} pictures: the app shows the first {MOST_PICTURES}, keep to them')
    for address in addresses[:MOST_PICTURES]:
        path, why = resolve_picture(address, repo, prefix)
        if path is None:
            found.append(f'README.md: {why}')
            continue
        data = load(path)
        if data is None:
            found.append(f'README.md: {prefix}{path} doesn\'t exist')
        else:
            found.extend('README.md: ' + p for p in check_picture(path, data))
    return found


# A folder's plugin (the "folders" list)

def folder_manifest(directory):
    """(file name, manifest) of the plugin in `directory`, or (None, None)."""
    for name in ('manifest.json', 'craft-extension.json'):
        path = os.path.join(directory, name)
        if os.path.isfile(path):
            try:
                with open(path, 'rb') as f:
                    whole = json.loads(f.read(MOST_MANIFEST + 1).decode('utf-8'))
            except (OSError, ValueError):
                return name, None
            return name, whole if isinstance(whole, dict) else None
    return None, None


def manifest_apps(manifest):
    """The apps a plugin's manifest names: its `apps`, else ProCraft (a plugin made before there
    were other apps)."""
    apps = manifest.get('apps')
    return list(apps) if isinstance(apps, dict) and apps else ['procraft']


def read_limited(path, most):
    try:
        with open(path, 'rb') as f:
            return f.read(most + 1)
    except OSError:
        return None


def check_folder(item, root=PLUGINS):
    """What doesn't hold of a "folders" entry against its folder."""
    directory = os.path.join(root, item['folder'])
    if not os.path.isdir(directory):
        return [f'`folder`: {root}/{item["folder"]} doesn\'t exist']
    found = []
    name, manifest = folder_manifest(directory)
    if manifest is None:
        return [f'{root}/{item["folder"]} has no manifest.json (or craft-extension.json) that reads']
    if manifest.get('id') != item['id']:
        found.append(f'`id`: the entry\'s `{item["id"]}`, the manifest\'s `{manifest.get("id")}`: make them the same')
    if not valid_version(manifest.get('version')):
        found.append(f'{name}: `version` is a version (1.2.0), not `{manifest.get("version")}`')
    missing = [a for a in item['apps'] if a not in manifest_apps(manifest)]
    if missing:
        found.append(f'`apps`: the manifest doesn\'t name {", ".join(missing)}, which the entry names')
    readme = read_limited(os.path.join(directory, 'README.md'), MOST_README)
    if readme is None:
        found.append(f'{root}/{item["folder"]}/README.md is missing: say what the plugin does and how to use it')
    else:
        prefix = f'{root}/{item["folder"]}/'

        def load(path):
            return read_limited(os.path.join(directory, *path.split('/')), MOST_PICTURE)
        found.extend(check_readme_pictures(readme.decode('utf-8', 'replace'), THIS_REPO, prefix, load))
    if 'picture' in item:
        data = read_limited(os.path.join(directory, *item['picture'].split('/')), MOST_PICTURE)
        if data is None:
            found.append(f'`picture`: {root}/{item["folder"]}/{item["picture"]} doesn\'t exist')
        else:
            found.extend('`picture`: ' + p for p in check_picture(item['picture'], data))
    return found


def unlisted_folders(listed, root=PLUGINS):
    """The folders of `root` that hold a plugin and have no entry in "folders"."""
    found = []
    for name in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        directory = os.path.join(root, name)
        if name in NOT_PLUGINS or not os.path.isdir(directory) or name in listed:
            continue
        if folder_manifest(directory)[0] is not None:
            found.append(f'{root}/{name} holds a plugin but has no entry in `"folders"` of plugins.json: add one')
    return found


def check_repo_readme(item):
    """What doesn't hold of an author's own repository's README and `picture`, as the app shows them."""
    repo = item['repo']

    def load(path):
        try:
            return fetch(f'https://raw.githubusercontent.com/{repo}/HEAD/{path}', accept='*/*', most=MOST_PICTURE)
        except Unread:
            return None
    try:
        readme = fetch(f'https://raw.githubusercontent.com/{repo}/HEAD/README.md', accept='*/*', most=MOST_README)
    except Unread:
        return [f'{repo} has no README.md at the top of its default branch']
    found = check_readme_pictures(readme.decode('utf-8', 'replace'), repo, '', load)
    if 'picture' in item:
        data = load(item['picture'])
        if data is None:
            found.append(f'`picture`: {item["picture"]} isn\'t in {repo}')
        else:
            found.extend('`picture`: ' + p for p in check_picture(item['picture'], data))
    return found


# The check of a pull request

def pull_from_env(changed, env=None):
    """What the pull request is, from the workflow's environment and the file of its changed paths."""
    env = os.environ if env is None else env
    try:
        with open(changed, encoding='utf-8') as f:
            paths = [line.strip() for line in f.read(1 << 20).splitlines() if line.strip()]
    except OSError:
        paths = []
    try:
        labels = json.loads(env.get('PR_LABELS') or '[]')
    except ValueError:
        labels = []
    labels = labels if isinstance(labels, list) else []
    return {'paths': paths, 'association': env.get('PR_ASSOCIATION', ''),
            'approved': gate.APPROVED in labels, 'relist': gate.RELIST in labels}


def check(base=None, report=None, pull=None, base_removed=None):
    """plugins.json checked; whether it all holds. `pull`: the pull request, see pull_from_env."""
    items = read_list()
    folders = read_folders()
    found = []
    notes = ''
    if pull is not None:
        touching, why = gate.decide(pull['paths'], pull['association'], pull['approved'])
        notes = gate.warning(touching)
        if why:
            found.append(why)
    if len(items) + len(folders) > MOST_ENTRIES:
        found.append(f'over {MOST_ENTRIES} entries')
    ids, repos, names = {}, {}, {}
    for at, item in enumerate(folders):
        name = item.get('id') if isinstance(item, dict) and isinstance(item.get('id'), str) else f'folder entry {at + 1}'
        if not isinstance(item, dict) or problems(item, folder=True):
            found.extend(f'{name}: {p}' for p in problems(item, folder=True))
            continue
        if APP not in item['apps']:
            found.append(f'{name}: `apps` doesn\'t name {APP}, so {APP} wouldn\'t list it')
        if item['id'] in ids:
            found.append(f'{name}: listed twice')
        if item['folder'] in names:
            found.append(f'{name}: folder `{item["folder"]}` is listed already')
        ids.setdefault(item['id'], at)
        names.setdefault(item['folder'], at)
        found.extend(f'{name}: {p}' for p in check_folder(item))
    found.extend(unlisted_folders(names))
    for at, item in enumerate(items):
        name = item.get('id') if isinstance(item, dict) and isinstance(item.get('id'), str) else f'entry {at + 1}'
        for problem in problems(item):
            found.append(f'{name}: {problem}')
        if not isinstance(item, dict) or problems(item):
            continue
        if APP not in item['apps']:
            found.append(f'{name}: `apps` doesn\'t name {APP}, so {APP} wouldn\'t list it')
        if item['id'] in ids:
            found.append(f'{name}: listed twice (entries {ids[item["id"]] + 1} and {at + 1})')
        if item['repo'].lower() in repos:
            found.append(f'{name}: {item["repo"]} is listed already (entry {repos[item["repo"].lower()] + 1})')
        ids.setdefault(item['id'], at)
        repos.setdefault(item['repo'].lower(), at)
    before = {}
    base_ids = None
    if base:
        try:
            before = {i['id']: i for i in read_list(base) if isinstance(i, dict) and isinstance(i.get('id'), str)}
            before_folders = {i['id'] for i in read_folders(base) if isinstance(i, dict) and isinstance(i.get('id'), str)}
            base_ids = set(before) | before_folders
        except SystemExit:
            before, base_ids = {}, None
    gone, removed_found = read_removed()
    found.extend(removed_found)
    found.extend(read_broken()[1])
    gone = {e['id']: e for e in gone if isinstance(e, dict) and isinstance(e.get('id'), str)} if not removed_found else {}
    if base_removed:
        gone = {**removed_ids(base_removed), **gone}
    listed = {i['id'] for i in folders + items if isinstance(i, dict) and isinstance(i.get('id'), str)}
    found.extend(came_back(listed, base_ids, gone, bool(pull and pull.get('relist'))))
    changed = [i for i in kept(items) if before.get(i['id']) != i]
    for item in changed:
        print(f'Checking the release of {item["id"]} ({item["repo"]})')
        found.extend(f'{item["id"]}: {problem}' for problem in check_release(item))
        found.extend(f'{item["id"]}: {problem}' for problem in check_repo_readme(item))
    for problem in found:
        print(annotation('error', problem, LIST))
    summary = f'{len(folders)} folder plugins, {len(items)} listed from other repositories ({len(changed)} added or changed), {len(found)} problems'
    print(summary)
    if report:
        write_report(report, found, summary, notes)
    return not found


def write_report(directory, found, summary, notes=''):
    """report.md (the comment) and result in `directory`."""
    os.makedirs(directory, exist_ok=True)
    text = f'{MARKER}\n## Plugin check: {"passed" if not found else "failed"}\n\n{summary}.\n\n{notes}'
    if found:
        text += 'What to fix (push again and this comment updates):\n\n' + ''.join(f'- {p}\n' for p in found)
    else:
        text += 'Nothing to fix. A maintainer reads the plugin\'s source next.\n'
    write_whole(os.path.join(directory, 'report.md'), text)
    write_whole(os.path.join(directory, 'result'), 'failed' if found else 'ready')


# Releases of the folders

def plan():
    """The folders whose plugin's version has no release tag yet, one a line."""
    tags = set(subprocess.run(['git', 'tag', '--list'], capture_output=True, text=True, check=True).stdout.split())
    found = []
    for item in read_folders():
        if not isinstance(item, dict) or problems(item, folder=True):
            continue
        _, manifest = folder_manifest(os.path.join(PLUGINS, item['folder']))
        version = manifest.get('version') if manifest else None
        if valid_version(version) and f'{item["folder"]}-{version}' not in tags:
            found.append(item['folder'])
    return found


def main(args):
    if args[:1] == ['stats'] and len(args) == 1:
        try:
            stats(accept_loss=os.environ.get('STATS_ACCEPT_LOSS') == '1')
        except Refused as e:
            print(annotation('error', f'{STATS} was not written: {e}. The old file stays; if the loss is meant, '
                                      f'run the Downloads workflow by hand with accept_loss.'))
            return 1
        return 0
    if args[:1] == ['plan'] and len(args) == 1:
        print('\n'.join(plan()))
        return 0
    if args[:1] == ['check']:
        rest, options = args[1:], {}
        for flag in ('--report', '--changed', '--base-removed'):
            if flag in rest:
                at = rest.index(flag)
                if at + 1 >= len(rest):
                    print(__doc__)
                    return 2
                options[flag] = rest[at + 1]
                rest = rest[:at] + rest[at + 2:]
        if len(rest) <= 1:
            pull = pull_from_env(options['--changed']) if '--changed' in options else None
            return 0 if check(rest[0] if rest else None, options.get('--report'), pull, options.get('--base-removed')) else 1
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
