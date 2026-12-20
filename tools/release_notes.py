"""The notes of a folder's release, from its CHANGELOG.md:

    python3 tools/release_notes.py FOLDER NOTES_FILE

Writes NOTES_FILE (the section of the plugin's current version, or a plain line when the changelog
has none) and prints shell lines `VERSION=...` and `NAME=...` for the release workflow.
"""

import json
import os
import re
import shlex
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def manifest(folder):
    for name in ('manifest.json', 'craft-extension.json'):
        path = os.path.join(ROOT, 'plugins', folder, name)
        if os.path.isfile(path):
            with open(path, encoding='utf-8') as f:
                return json.load(f)
    raise SystemExit(f'plugins/{folder} has no manifest')


def section(folder, version):
    """The lines under `## version` in the folder's CHANGELOG.md, or None."""
    path = os.path.join(ROOT, 'plugins', folder, 'CHANGELOG.md')
    if not os.path.isfile(path):
        return None
    with open(path, encoding='utf-8') as f:
        text = f.read()
    found = re.search(rf'^## {re.escape(version)}\s*\n(.*?)(?=^## |\Z)', text, re.S | re.M)
    body = found.group(1).strip() if found else ''
    return body or None


def main(args):
    if len(args) != 2:
        print(__doc__)
        return 2
    folder, out = args
    m = manifest(folder)
    version, name = str(m['version']), str(m.get('name', folder))
    notes = section(folder, version) or f'{name} {version}.'
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(notes + '\n')
    print(f'VERSION={shlex.quote(version)}')
    print(f'NAME={shlex.quote(name)}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
