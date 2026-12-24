"""Puts each plugin's screenshots into its README and the first into its entry, and writes the table
of the plugins in the top README (between `<!-- plugins -->` and `<!-- /plugins -->`):

    python3 tools/add_pictures.py [CAPTIONS_ROOT]

For every plugins/<folder>/screenshots/N.png (or .jpg, .webp), numbered from 1, the README gets a
line `![caption](screenshots/N.png)` between `<!-- pictures -->` and `<!-- /pictures -->` (the
first time it only has the opening marker), and plugins.json's entry for the folder gets
"picture": "screenshots/1.png". The caption of N is line N of CAPTIONS_ROOT/<folder>/captions.txt
(one line each), else the plugin's name. Run again when a picture changes.
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPEN, CLOSE = '<!-- pictures -->', '<!-- /pictures -->'


def pictures(folder):
    found = []
    for n in range(1, 11):
        for ext in ('png', 'jpg', 'webp'):
            name = f'{n}.{ext}'
            if os.path.isfile(os.path.join(ROOT, 'plugins', folder, 'screenshots', name)):
                found.append(name)
                break
        else:
            break
    return found


def version_of(folder):
    for name in ('manifest.json', 'craft-extension.json'):
        path = os.path.join(ROOT, 'plugins', folder, name)
        if os.path.isfile(path):
            with open(path, encoding='utf-8') as f:
                return json.load(f).get('version', '')
    return ''


def table(entries):
    rows = ['| | Plugin | What it does | Version |', '|---|---|---|---|']
    for e in entries:
        picture = (f'<img src="plugins/{e["folder"]}/{e["picture"]}" width="160" alt="{e["name"]}">'
                   if e.get('picture') else '')
        rows.append(f'| {picture} | [{e["name"]}](plugins/{e["folder"]}/) | {e["description"]} | {version_of(e["folder"])} |')
    return '\n'.join(rows)


def main(args):
    captions_root = args[0] if args else None
    path = os.path.join(ROOT, 'plugins.json')
    with open(path, encoding='utf-8') as f:
        whole = json.load(f)
    for entry in whole.get('folders', []):
        folder = entry['folder']
        names = pictures(folder)
        if not names:
            continue
        captions = []
        if captions_root and os.path.isfile(os.path.join(captions_root, folder, 'captions.txt')):
            with open(os.path.join(captions_root, folder, 'captions.txt'), encoding='utf-8') as f:
                captions = [l.strip() for l in f if l.strip()]
        lines = [f'![{(captions[i] if i < len(captions) else entry["name"]).replace("]", ")")}](screenshots/{n})'
                 for i, n in enumerate(names)]
        readme = os.path.join(ROOT, 'plugins', folder, 'README.md')
        with open(readme, encoding='utf-8') as f:
            text = f.read()
        block = OPEN + '\n\n' + '\n\n'.join(lines) + '\n\n' + CLOSE
        if CLOSE in text:
            text = re.sub(re.escape(OPEN) + r'.*?' + re.escape(CLOSE), lambda _: block, text, flags=re.S)
        elif OPEN in text:
            text = text.replace(OPEN, block)
        else:
            sys.exit(f'{readme} has no {OPEN}')
        with open(readme, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        entry['picture'] = f'screenshots/{names[0]}'
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(whole, f, indent=2, ensure_ascii=False)
        f.write('\n')
    top = os.path.join(ROOT, 'README.md')
    with open(top, encoding='utf-8') as f:
        text = f.read()
    block = '<!-- plugins -->\n\n' + table(whole.get('folders', [])) + '\n\n<!-- /plugins -->'
    text = re.sub(r'<!-- plugins -->.*?<!-- /plugins -->', lambda _: block, text, flags=re.S)
    with open(top, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


if __name__ == '__main__':
    main(sys.argv[1:])
