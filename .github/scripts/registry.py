#!/usr/bin/env python3
"""The plugin list's two jobs, run by its Actions with Python's own library only.

    python3 .github/scripts/registry.py stats
        Writes stats.json from plugins.json: each listed plugin's downloads of its plugin files over
        all its releases, and its newest release's version and when it came out. A repository that
        can't be read keeps its last numbers. stats.json is written only when a number changed.

    python3 .github/scripts/registry.py check [BASE]
        Checks plugins.json as the app reads it, every entry holding to the list's rules, and the
        newest release of each entry added or changed since BASE (the list before a pull request;
        without it, every entry): a public repository, a release whose tag is a version, carrying a
        plugin file of the size and SHA-256 its release gives, whose manifest has the entry's id and
        names the apps the entry names. Exits 1 if anything doesn't hold.

GitHub's API is read with the workflow's GITHUB_TOKEN when it is set.
"""

import datetime
import hashlib
import io
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.request
import zipfile

# The app whose list this is.
APP = 'procraft'

API = os.environ.get('GITHUB_API_URL', 'https://api.github.com').rstrip('/')
LIST = 'plugins.json'
STATS = 'stats.json'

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

TIME = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z')
TAG = re.compile(r'[a-z0-9-]+\Z')
REPO_PART = re.compile(r'[A-Za-z0-9._-]+\Z')
ID_PART = re.compile(r'[a-z0-9-]+\Z')
APP_ID = re.compile(r'[a-z0-9]+\Z')
DIGITS = re.compile(r'[0-9]+\Z')


class Unread(Exception):
    """A request that brought no good answer."""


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


def problems(item):
    """What breaks the list's rules in one entry, as the app reads it (the first thing it finds)."""
    if not isinstance(item, dict):
        return ['it isn\'t an object']
    plugin_id = item.get('id')
    if not (isinstance(plugin_id, str) and valid_id(plugin_id) and not own_id(plugin_id)):
        return ['`id`: lower-case letters, digits and -, in at least two dotted parts, not an app\'s own']
    for field, most in (('name', 60), ('author', 60), ('description', 200)):
        if plain(item.get(field), most) is None:
            return [f'`{field}`: 1 to {most} characters, plain']
    if not repository(item.get('repo')):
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
    return []


def read_list(path=LIST):
    """plugins.json's entries; SystemExit if it doesn't read as the app needs it to."""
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


def stats(now=None):
    """stats.json written again; whether it changed."""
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


def check(base=None):
    """plugins.json checked; whether it all holds."""
    items = read_list()
    found = []
    if len(items) > MOST_ENTRIES:
        found.append(f'over {MOST_ENTRIES} entries')
    ids, repos = {}, {}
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
    if base:
        try:
            before = {i['id']: i for i in read_list(base) if isinstance(i, dict) and isinstance(i.get('id'), str)}
        except SystemExit:
            before = {}
    changed = [i for i in kept(items) if before.get(i['id']) != i]
    for item in changed:
        print(f'Checking the release of {item["id"]} ({item["repo"]})')
        found.extend(f'{item["id"]}: {problem}' for problem in check_release(item))
    for problem in found:
        print(annotation('error', problem, LIST))
    print(f'{len(items)} entries, {len(changed)} added or changed, {len(found)} problems')
    return not found


def main(args):
    if args[:1] == ['stats'] and len(args) == 1:
        stats()
        return 0
    if args[:1] == ['check'] and len(args) <= 2:
        return 0 if check(args[1] if len(args) == 2 else None) else 1
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
