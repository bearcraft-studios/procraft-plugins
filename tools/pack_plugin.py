"""Builds the plugins under plugins/ and packs each as <folder>.craft-plugin, the file a release carries
and the app imports:

    python tools/pack_plugin.py [colour-tools | krita-brushes | ...] [--out DIR]

With no name it packs them all. What goes in is what the manifest's `holds` says: for `hooks`, the
folder's crate built to WebAssembly (rustup target add wasm32-unknown-unknown), and for code on the
`picker` hook its picture.wgsl too; for `filter`, its text: filter.wgsl, or the filters/<key>.wgsl of each
filter its `filters` list names; for `brushes`, its brushes.brushset. A file is a zip of the manifest,
with those listed by size and SHA-256 as the app asks, and them. They land in target/plugins unless
--out says where. A file packed again from the same folder with the same Rust comes out the same,
byte for byte, wherever the repository is cloned.

A folder with a manifest.json is a version 2 plugin: it is packed as tools/pack_plugin_v2.py packs
one (its assets/, README.md, LICENSE and CHANGELOG.md go into the file as they are).
"""

import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tomllib
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGINS = os.path.join(ROOT, 'plugins')
TARGET = 'wasm32-unknown-unknown'
MODULE = 'plugin.wasm'
FILTER = 'filter.wgsl'
PICTURE = 'picture.wgsl'
BRUSH_SET = 'brushes.brushset'
FILTERS = 'filters'
MANIFEST = 'craft-extension.json'
MANIFEST_V2 = 'manifest.json'
TARGET_DIR = os.path.join(ROOT, 'target', 'plugins')
EXTENSION = '.craft-plugin'


def std_source(folder):
    """The `--remap-path-prefix` that names the standard library's source as rustc does without the
    rust-src component (/rustc/<its commit>/): with it installed, rustc names the local copy instead
    (in the user's toolchain folder)."""
    def rustc(*args):
        return subprocess.run(['rustc', *args], cwd=folder, capture_output=True, text=True, check=True).stdout
    sysroot = rustc('--print', 'sysroot').strip()
    commit = next(line.split(':', 1)[1].strip() for line in rustc('-vV').splitlines() if line.startswith('commit-hash:'))
    return f"--remap-path-prefix={os.path.join(sysroot, 'lib', 'rustlib', 'src', 'rust')}=/rustc/{commit}/"


def app_checkout():
    """The folder cargo checked the app's repository out into for the plugin interface and the engine
    (the commit named in Cargo.toml), or None before the first build."""
    with open(os.path.join(ROOT, 'Cargo.toml'), encoding='utf-8') as f:
        rev = re.search(r'rev = "([0-9a-f]{7,40})"', f.read()).group(1)
    cargo_home = os.environ.get('CARGO_HOME') or os.path.join(os.path.expanduser('~'), '.cargo')
    for found in glob.glob(os.path.join(cargo_home, 'git', 'checkouts', 'procraft-*', rev[:7] + '*')):
        return found
    return None


def pack_profile(folder):
    """The `--config` arguments for the settings a plugin's Cargo.toml asks for under
    [package.metadata.pack] (opt-level, codegen-units): for the whole build, as when each plugin was
    a workspace of its own."""
    with open(os.path.join(folder, 'Cargo.toml'), 'rb') as f:
        asked = tomllib.load(f).get('package', {}).get('metadata', {}).get('pack', {})
    found = []
    for key in ('opt-level', 'codegen-units'):
        if key in asked:
            found += ['--config', f'profile.release.{key}={json.dumps(asked[key])}']
    return found


def remaps(cargo_home, folder=None):
    """The paths a module must not carry, as fixed names: this repository is /procraft/, cargo's
    home /cargo/, and the app's checkout (where the interface and the engine are read from) the
    app's own /procraft/ too, so a panic's location reads as it did when they were one repository.
    The most specific is last: rustc takes the last that matches."""
    found = [f'--remap-path-prefix={ROOT}=/procraft', f'--remap-path-prefix={cargo_home}=/cargo']
    if folder:
        # the plugin's own files are named from its folder, as when it was built on its own
        here = os.path.relpath(folder, ROOT).replace(os.sep, '/')
        found.append(f'--remap-path-prefix={here}=')
        # the shared kit, named as its own folder of the repository
        found.append(f'--remap-path-prefix=plugins/kit=/procraft{os.sep}plugins{os.sep}kit')
    if checkout := app_checkout():
        found.append(f'--remap-path-prefix={checkout}=/procraft')
    return found


def built(name, folder):
    """The module of the crate in `folder`, with no local path in it: a panic's location names its
    source file, so the repository, cargo's home and the standard library's source go in under fixed
    names (a module packed anywhere comes out the same, and names nobody's folders)."""
    env = dict(os.environ)
    cargo_home = env.get('CARGO_HOME') or os.path.join(os.path.expanduser('~'), '.cargo')
    flags = [*remaps(cargo_home, folder), std_source(folder)]
    env.pop('RUSTFLAGS', None)
    env['CARGO_ENCODED_RUSTFLAGS'] = '\x1f'.join(flags)
    # an incremental build splits the code differently, and its functions come out in another order
    env['CARGO_INCREMENTAL'] = '0'
    subprocess.run(
        ['cargo', 'build', '--release', '--locked', *pack_profile(folder), '--target', TARGET, '--target-dir', TARGET_DIR],
        cwd=folder,
        check=True,
        env=env,
    )
    with open(os.path.join(TARGET_DIR, TARGET, 'release', f"{name.replace('-', '_')}.wasm"), 'rb') as f:
        return f.read()


def entry(inside):
    """A zip entry for `inside`, the same on every run and system: no clock, no owner."""
    info = zipfile.ZipInfo(inside, date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o644 << 16
    return info


def digest(folder):
    """The SHA-256 of what `folder` holds: each file's path, size and bytes in order of path, with
    `target` and names starting with a dot left out. The core's tests work it out the same way."""
    paths = []
    for here, dirs, names in os.walk(folder):
        dirs[:] = [d for d in dirs if d != 'target' and not d.startswith('.')]
        for name in names:
            if not name.startswith('.'):
                paths.append(os.path.relpath(os.path.join(here, name), folder).replace(os.sep, '/'))
    sha = hashlib.sha256()
    for path in sorted(paths):
        with open(os.path.join(folder, path), 'rb') as f:
            data = f.read()
        sha.update(f'{path}\n{len(data)}\n'.encode())
        sha.update(data)
    return sha.hexdigest()


def is_v2(name):
    """Whether plugins/`name` is a version 2 plugin: a manifest.json and no craft-extension.json."""
    folder = os.path.join(PLUGINS, name)
    return os.path.isfile(os.path.join(folder, MANIFEST_V2)) and not os.path.isfile(os.path.join(folder, MANIFEST))


def pack(name, out):
    """The file `name`, of what its folder's manifest says it holds."""
    folder = os.path.join(PLUGINS, name)
    if is_v2(name):
        import pack_plugin_v2  # (it reads this file's helpers)
        place = os.path.abspath(out) if out else TARGET_DIR
        pack_plugin_v2.pack(folder, os.path.join(place, f'{name}{EXTENSION}'))
        return
    with open(os.path.join(folder, MANIFEST), encoding='utf-8') as f:
        manifest = json.load(f)
    files = {}
    if locales := manifest.pop('locales', None):
        files['assets/procraft-locales.json'] = json.dumps(locales, ensure_ascii=False, separators=(',', ':')).encode()
    if 'hooks' in manifest['holds']:
        files[MODULE] = built(name, folder)
    if 'filter' in manifest['holds']:
        # one filter, or several listed, each of its own file
        listed = [f"{FILTERS}/{filter['key']}.wgsl" for filter in manifest.get('filters', [])]
        for inside in listed or [FILTER]:
            with open(os.path.join(folder, *inside.split('/')), 'rb') as f:
                files[inside] = f.read()
    # a picker brings its picture
    if 'picker' in manifest.get('hooks', []):
        with open(os.path.join(folder, PICTURE), 'rb') as f:
            files[PICTURE] = f.read()
    # and a set of brushes, its set file
    if 'brushes' in manifest['holds']:
        with open(os.path.join(folder, BRUSH_SET), 'rb') as f:
            files[BRUSH_SET] = f.read()
    manifest['files'] = [
        {'path': path, 'sha256': hashlib.sha256(data).hexdigest(), 'size': len(data)} for path, data in files.items()
    ]
    place = os.path.abspath(out) if out else TARGET_DIR
    os.makedirs(place, exist_ok=True)
    path = os.path.join(place, f'{name}{EXTENSION}')
    with zipfile.ZipFile(path, 'w') as file:
        file.writestr(entry(MANIFEST), json.dumps(manifest, ensure_ascii=False, separators=(',', ':')))
        for inside, data in files.items():
            file.writestr(entry(inside), data)
    print(f"{path}: {', '.join(f'{len(data)} bytes of {inside}' for inside, data in files.items())}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('name', nargs='?', help='its folder under plugins/; all of them if left out')
    parser.add_argument('--out', help='the folder the files go in')
    args = parser.parse_args()
    names = sorted(
        n for n in os.listdir(PLUGINS) if os.path.isfile(os.path.join(PLUGINS, n, MANIFEST)) or is_v2(n)
    )
    if args.name and args.name not in names:
        parser.error(f'no plugins/{args.name}')
    for name in [args.name] if args.name else names:
        pack(name, args.out)


if __name__ == '__main__':
    sys.exit(main())
