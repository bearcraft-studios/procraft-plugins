"""Builds a version 2 plugin and packs it as a .craft-plugin file:

    python tools/pack_plugin_v2.py FOLDER [--out DIR]

FOLDER holds the plugin's crate (built to WebAssembly: rustup target add wasm32-unknown-unknown),
its manifest.json, and optionally assets/, README.md, LICENSE and CHANGELOG.md, which go in as they
are. The file is a zip of manifest.json, plugin.wasm and those; it lands in DIR (target/plugins-v2
unless --out says where), named after the plugin's id. A file packed again from the same folder with
the same Rust comes out the same, byte for byte.
"""

import argparse
import json
import os
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack_plugin import ROOT, TARGET, entry, pack_profile, remaps, std_source  # noqa: E402

MODULE = 'plugin.wasm'
MANIFEST = 'manifest.json'
EXTRAS = ('README.md', 'LICENSE', 'CHANGELOG.md')
TARGET_DIR = os.path.join(ROOT, 'target', 'plugins-v2')


def crate_name(folder):
    for line in open(os.path.join(folder, 'Cargo.toml'), encoding='utf-8'):
        line = line.strip()
        if line.startswith('name'):
            return line.split('=', 1)[1].strip().strip('"')
    raise SystemExit(f'{folder}: no crate name in Cargo.toml')


def built(folder):
    """The crate in `folder` built to WebAssembly, with no local path in it."""
    env = dict(os.environ)
    cargo_home = env.get('CARGO_HOME') or os.path.join(os.path.expanduser('~'), '.cargo')
    flags = [*remaps(cargo_home, folder), std_source(folder)]
    env.pop('RUSTFLAGS', None)
    env['CARGO_ENCODED_RUSTFLAGS'] = '\x1f'.join(flags)
    env['CARGO_INCREMENTAL'] = '0'
    locked = ['--locked']
    subprocess.run(
        ['cargo', 'build', '--release', *locked, *pack_profile(folder), '--target', TARGET, '--target-dir', TARGET_DIR],
        cwd=folder,
        check=True,
        env=env,
    )
    name = crate_name(folder).replace('-', '_')
    with open(os.path.join(TARGET_DIR, TARGET, 'release', f'{name}.wasm'), 'rb') as f:
        return f.read()


def files_of(folder):
    """What goes in besides the manifest and the module: assets/ and the readme, licence and
    changelog, by their paths inside the file."""
    found = []
    assets = os.path.join(folder, 'assets')
    for here, dirs, names in os.walk(assets):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.'))
        for name in sorted(names):
            if not name.startswith('.'):
                path = os.path.join(here, name)
                found.append((os.path.relpath(path, folder).replace(os.sep, '/'), path))
    for name in EXTRAS:
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            found.append((name, path))
    return sorted(found)


def pack(folder, out_path):
    with open(os.path.join(folder, MANIFEST), 'rb') as f:
        manifest_bytes = f.read()
    manifest = json.loads(manifest_bytes)
    locales = manifest.pop('locales', None)
    module = built(folder)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with zipfile.ZipFile(out_path, 'w') as z:
        z.writestr(entry(MANIFEST), json.dumps(manifest, ensure_ascii=False, separators=(',', ':')))
        z.writestr(entry(MODULE), module)
        if locales:
            z.writestr(entry('assets/procraft-locales.json'), json.dumps(locales, ensure_ascii=False, separators=(',', ':')))
        for inside, path in files_of(folder):
            if locales and inside == 'assets/procraft-locales.json':
                raise ValueError(f'{inside} is already provided by the manifest')
            with open(path, 'rb') as f:
                z.writestr(entry(inside), f.read())
    print(f'{out_path}: {os.path.getsize(out_path)} bytes, module {len(module)} bytes')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('folder')
    parser.add_argument('--out', help='where the file goes (default target/plugins-v2)')
    args = parser.parse_args()
    folder = os.path.abspath(args.folder)
    with open(os.path.join(folder, MANIFEST), encoding='utf-8') as f:
        manifest = json.load(f)
    out = os.path.abspath(args.out) if args.out else TARGET_DIR
    pack(folder, os.path.join(out, f"{manifest['id']}.craft-plugin"))


if __name__ == '__main__':
    main()
