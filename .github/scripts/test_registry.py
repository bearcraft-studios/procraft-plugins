"""Tests of registry.py and report.py: good and bad entries, folders and pictures, the stats rows and
the pull request report. No network: the API is replaced where a test reaches for it.

    python3 -m unittest discover -s .github/scripts -p 'test_*.py'
"""

import json
import os
import struct
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import registry  # noqa: E402
import report  # noqa: E402


def png(width=2, height=2):
    def chunk(kind, data):
        body = kind + data
        return struct.pack('>I', len(data)) + body + struct.pack('>I', zlib.crc32(body))
    raw = b''.join(b'\x00' + b'\x00\x00\x00' * width for _ in range(height))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


def jpeg(width=7, height=5):
    sof = b'\xff\xc0' + struct.pack('>HBHHB', 11, 8, height, width, 1) + b'\x01\x11\x00'
    return b'\xff\xd8' + b'\xff\xe0' + struct.pack('>H', 4) + b'\x00\x00' + sof + b'\xff\xd9'


def webp_lossless(width=9, height=3):
    bits = (width - 1) | ((height - 1) << 14)
    return b'RIFF' + struct.pack('<I', 22) + b'WEBPVP8L' + struct.pack('<I', 10) + b'\x2f' + struct.pack('<I', bits) + b'\x00' * 5


GOOD = {'id': 'io.example.thing', 'name': 'Thing', 'author': 'Bearcraft Studios', 'description': 'Does a thing.',
        'folder': 'thing', 'apps': ['procraft'], 'minAppVersion': '0.0.9', 'tags': ['colour']}


class Pictures(unittest.TestCase):
    def test_sniffing(self):
        self.assertEqual(registry.image_info(png(30, 20)), ('png', 30, 20))
        self.assertEqual(registry.image_info(jpeg(7, 5)), ('jpeg', 7, 5))
        self.assertEqual(registry.image_info(webp_lossless(9, 3)), ('webp', 9, 3))
        self.assertIsNone(registry.image_info(b'GIF89a......'))
        self.assertIsNone(registry.image_info(b''))

    def test_rules(self):
        self.assertEqual(registry.check_picture('a.png', png()), [])
        self.assertTrue(registry.check_picture('a.jpg', png()))  # named JPEG, holds PNG
        self.assertTrue(registry.check_picture('a.png', b'not a picture'))
        self.assertTrue(registry.check_picture('a.png', png(5000, 10)))  # over 4096 a side
        self.assertTrue(registry.check_picture('a.png', png() + b'\0' * registry.MOST_PICTURE))  # over 2 MB

    def test_addresses(self):
        repo, prefix = 'bearcraft-studios/procraft-plugins', 'plugins/thing/'
        good = registry.resolve_picture
        self.assertEqual(good('screenshots/1.png', repo, prefix), ('screenshots/1.png', None))
        raw = 'https://raw.githubusercontent.com/bearcraft-studios/procraft-plugins/main/plugins/thing/screenshots/2.png'
        self.assertEqual(good(raw, repo, prefix), ('screenshots/2.png', None))
        for bad in ('../other/1.png', '/etc/1.png', 'https://example.com/1.png', 'a.png?x=1', 'screenshots/1.gif',
                    'https://raw.githubusercontent.com/someone/else/main/plugins/thing/1.png',
                    'https://raw.githubusercontent.com/bearcraft-studios/procraft-plugins/main/plugins/other/1.png',
                    'a\\b.png', 'C:/x.png'):
            self.assertIsNone(good(bad, repo, prefix)[0], bad)

    def test_readme_pictures(self):
        pictures = {'screenshots/1.png': png(), 'screenshots/2.png': b'junk'}
        text = '![one](screenshots/1.png)\n![two](screenshots/2.png)\n![gone](screenshots/3.png)\n![bad](../x.png)\n'
        found = registry.check_readme_pictures(text, 'a/b', 'plugins/t/', pictures.get)
        self.assertEqual(len(found), 3, found)
        many = ''.join(f'![](screenshots/{i}.png)\n' for i in range(11))
        self.assertTrue(any('11 pictures' in p for p in registry.check_readme_pictures(many, 'a/b', '', lambda p: png())))


class Entries(unittest.TestCase):
    def test_good_folder_entry(self):
        self.assertEqual(registry.problems(GOOD, folder=True), [])
        self.assertEqual(registry.problems({**GOOD, 'picture': 'screenshots/1.png'}, folder=True), [])
        self.assertEqual(registry.problems({**GOOD, 'authorUrl': 'https://github.com/jane'}, folder=True), [])

    def test_bad_folder_entries(self):
        for change in ({'folder': 'Bad Folder'}, {'folder': '-x'}, {'folder': 'a' * 65}, {'repo': 'a/b'},
                       {'id': 'procraft.thing'}, {'id': 'one'}, {'name': ''}, {'description': 'x' * 201},
                       {'apps': []}, {'tags': ['Upper']}, {'minAppVersion': 'new'}, {'picture': '../x.png'},
                       {'picture': 'https://example.com/x.png'}, {'picture': 'x.gif'}, {'author': 'a\u200bb'},
                       {'authorUrl': 'http://github.com/jane'}, {'authorUrl': 'https://github.com.example.com/jane'},
                       {'authorUrl': 'https://github.com/'}, {'authorUrl': 'https://github.com/jane\n'}, {'authorUrl': None}):
            self.assertTrue(registry.problems({**GOOD, **change}, folder=True), change)
        self.assertTrue(registry.problems({k: v for k, v in GOOD.items() if k != 'folder'}, folder=True))

    def test_community_entry_keeps_its_rules(self):
        entry = {**{k: v for k, v in GOOD.items() if k != 'folder'}, 'repo': 'jane/thing'}
        self.assertEqual(registry.problems(entry), [])
        self.assertTrue(registry.problems({**entry, 'repo': 'nope'}))
        self.assertTrue(registry.problems({**entry, 'picture': 'a.bmp'}))
        self.assertEqual(registry.problems({**entry, 'picture': 'docs/a.webp'}), [])
        self.assertTrue(registry.problems(GOOD))  # a folder entry has no repo: not a community one


class Folders(unittest.TestCase):
    def make(self, manifest=None, readme='# Thing\n![a](screenshots/1.png)\n', pictures=None):
        root = tempfile.mkdtemp()
        folder = os.path.join(root, 'thing')
        os.makedirs(os.path.join(folder, 'screenshots'))
        if manifest is not None:
            with open(os.path.join(folder, 'craft-extension.json'), 'w', encoding='utf-8') as f:
                json.dump(manifest, f)
        if readme is not None:
            with open(os.path.join(folder, 'README.md'), 'w', encoding='utf-8') as f:
                f.write(readme)
        for name, data in (pictures if pictures is not None else {'1.png': png()}).items():
            with open(os.path.join(folder, 'screenshots', name), 'wb') as f:
                f.write(data)
        return root

    def test_good(self):
        root = self.make({'id': GOOD['id'], 'version': '1.0.0'})
        self.assertEqual(registry.check_folder({**GOOD, 'picture': 'screenshots/1.png'}, root), [])
        self.assertEqual(registry.unlisted_folders({'thing'}, root), [])

    def test_bad(self):
        cases = [
            (dict(manifest={'id': 'other.id', 'version': '1.0.0'}), 'id'),
            (dict(manifest={'id': GOOD['id'], 'version': 'one'}), 'version'),
            (dict(manifest={'id': GOOD['id'], 'version': '1.0.0', 'apps': {'tooncraft': '0.1.0'}}), 'apps'),
            (dict(manifest={'id': GOOD['id'], 'version': '1.0.0'}, readme=None), 'README.md is missing'),
            (dict(manifest={'id': GOOD['id'], 'version': '1.0.0'}, pictures={}), 'screenshots/1.png'),
            (dict(manifest={'id': GOOD['id'], 'version': '1.0.0'}, pictures={'1.png': b'junk'}), 'PNG'),
            (dict(manifest=None), 'no manifest'),
        ]
        for kwargs, word in cases:
            root = self.make(**kwargs)
            found = registry.check_folder({**GOOD, 'picture': 'screenshots/1.png'}, root)
            self.assertTrue(any(word in p for p in found), (word, found))

    def test_missing_folder_and_unlisted(self):
        root = self.make({'id': GOOD['id'], 'version': '1.0.0'})
        self.assertTrue(registry.check_folder({**GOOD, 'folder': 'nothere'}, root))
        self.assertEqual(len(registry.unlisted_folders(set(), root)), 1)

    def test_this_repository(self):
        """The real plugins.json and plugins/ hold to the rules (folders only: no network)."""
        here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        old = os.getcwd()
        os.chdir(here)
        try:
            folders = registry.read_folders()
            self.assertGreaterEqual(len(folders), 1)
            for item in folders:
                self.assertEqual(registry.problems(item, folder=True), [], item.get('id'))
                self.assertEqual(registry.check_folder(item), [], item.get('id'))
            self.assertEqual(registry.unlisted_folders({i['folder'] for i in folders}), [])
        finally:
            os.chdir(old)


class Community(unittest.TestCase):
    """An author's own repository, with GitHub's answers replaced by ours."""

    ENTRY = {'id': 'jane.thing', 'name': 'Thing', 'author': 'Jane', 'description': 'Does a thing.',
             'repo': 'jane/thing', 'apps': ['procraft'], 'picture': 'docs/card.png'}

    def serve(self, manifest, readme=b'# Thing\n![a](docs/card.png)\n', picture=None, tag='v1.0.0', private=False):
        import io
        import zipfile
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w') as z:
            z.writestr('manifest.json', json.dumps(manifest))
        plugin = buffer.getvalue()
        import hashlib
        asset = {'name': 'thing.craft-plugin', 'browser_download_url': 'https://github.com/jane/thing/releases/download/x/thing.craft-plugin',
                 'size': len(plugin), 'digest': 'sha256:' + hashlib.sha256(plugin).hexdigest()}
        answers = {
            f'{registry.API}/repos/jane/thing': {'private': private},
            f'{registry.API}/repos/jane/thing/releases/latest': {'tag_name': tag, 'assets': [asset]},
        }
        files = {asset['browser_download_url']: plugin,
                 'https://raw.githubusercontent.com/jane/thing/HEAD/README.md': readme,
                 'https://raw.githubusercontent.com/jane/thing/HEAD/docs/card.png': picture if picture is not None else png()}

        def get_json(url, most=0):
            if url not in answers:
                raise registry.Unread(url)
            return answers[url]

        def fetch(url, accept='', most=0):
            if url not in files:
                raise registry.Unread(url)
            return files[url]
        self.saved = (registry.get_json, registry.fetch)
        registry.get_json, registry.fetch = get_json, fetch
        self.addCleanup(lambda: setattr(registry, 'get_json', self.saved[0]) or setattr(registry, 'fetch', self.saved[1]))

    def test_good(self):
        self.serve({'id': 'jane.thing', 'apps': {'procraft': '0.0.9'}})
        self.assertEqual(registry.check_release(self.ENTRY), [])
        self.assertEqual(registry.check_repo_readme(self.ENTRY), [])

    def test_bad_release(self):
        self.serve({'id': 'someone.else', 'apps': {'tooncraft': '0.1.0'}}, tag='latest')
        found = ' '.join(registry.check_release(self.ENTRY))
        self.assertIn('isn\'t a version', found)
        self.assertIn('someone.else', found)
        self.assertIn('procraft', found)
        self.serve({'id': 'jane.thing', 'apps': {'procraft': '1'}}, private=True)
        self.assertIn('isn\'t public', ' '.join(registry.check_release(self.ENTRY)))

    def test_bad_pictures(self):
        self.serve({'id': 'jane.thing', 'apps': {'procraft': '1'}}, picture=b'junk')
        self.assertTrue(registry.check_repo_readme(self.ENTRY))
        self.serve({'id': 'jane.thing', 'apps': {'procraft': '1'}}, readme=b'![x](https://example.com/a.png)')
        self.assertTrue(any('raw.githubusercontent' in p for p in registry.check_repo_readme({**self.ENTRY, 'picture': 'docs/card.png'})))


class Stats(unittest.TestCase):
    def release(self, tag, downloads=3, body='Notes', **more):
        base = 'https://github.com/' + registry.THIS_REPO + '/releases/download/' + tag + '/thing.craft-plugin'
        return {'tag_name': tag, 'published_at': '2026-12-20T10:00:00Z', 'body': body, 'draft': False,
                'prerelease': False, 'assets': [{'name': 'thing.craft-plugin', 'browser_download_url': base,
                                                 'size': 1234, 'digest': 'sha256:' + 'ab' * 32,
                                                 'download_count': downloads}], **more}

    def test_newest_folder_release(self):
        old = self.release('thing-1.0.0', 5)
        old['published_at'] = '2026-12-01T10:00:00Z'
        new = self.release('thing-1.1.0', 7)
        other = self.release('other-9.0.0', 100)
        row = registry.folder_row([old, new, other], 'thing')
        self.assertEqual(row['downloads'], 12)
        self.assertEqual((row['latest'], row['size'], row['sha256']), ('1.1.0', 1234, 'ab' * 32))
        self.assertTrue(row['url'].endswith('/thing-1.1.0/thing.craft-plugin'))
        self.assertEqual(row['notes'], 'Notes')

    def test_drafts_prereleases_and_foreign_files_do_not_count(self):
        draft = self.release('thing-2.0.0', draft=True)
        pre = self.release('thing-3.0.0', prerelease=True)
        good = self.release('thing-1.0.0')
        self.assertEqual(registry.folder_row([draft, pre, good], 'thing')['latest'], '1.0.0')
        elsewhere = self.release('thing-1.0.0')
        elsewhere['assets'][0]['browser_download_url'] = 'https://example.com/thing.craft-plugin'
        self.assertNotIn('url', registry.folder_row([elsewhere], 'thing'))
        self.assertEqual(registry.folder_row([], 'thing'), {'downloads': 0})

    def test_notes_are_cut(self):
        long = self.release('thing-1.0.0', body='x' * 9000)
        self.assertEqual(len(registry.folder_row([long], 'thing')['notes']), registry.MOST_NOTES)


class Reports(unittest.TestCase):
    def test_body_is_cleaned(self):
        _, body = report.read_report('/nonexistent', 'https://example.com/run/1')
        self.assertTrue(body.startswith(report.MARKER))
        self.assertIn('did not finish', body)
        d = tempfile.mkdtemp()
        registry.write_report(d, ['x: ping @someone <b>hi</b>'], 'summary')
        result, body = report.read_report(d)
        self.assertEqual(result, 'failed')
        self.assertNotIn('@someone', body)
        self.assertNotIn('<b>', body)
        self.assertEqual(body.count(report.MARKER), 1)
        registry.write_report(d, [], 'summary')
        self.assertEqual(report.read_report(d)[0], 'ready')

    def test_a_bad_result_word_is_a_failure(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, 'result'), 'w') as f:
            f.write('ready; rm -rf')
        with open(os.path.join(d, 'report.md'), 'w') as f:
            f.write('hi')
        self.assertEqual(report.read_report(d)[0], 'failed')

    def test_comment_is_updated_not_added(self):
        calls = []

        def fake(method, path, body=None, ok=()):
            calls.append((method, path))
            if method == 'GET' and path.endswith('/comments?per_page=100&page=1'):
                return 200, [{'id': 7, 'body': report.MARKER + ' old', 'user': {'type': 'Bot'}},
                             {'id': 8, 'body': report.MARKER + ' faked', 'user': {'type': 'User'}}]
            return 200, {}
        real, report.request = report.request, fake
        try:
            report.REPO = 'o/r'
            report.put_comment(5, 'new')
            report.put_label(5, 'failed')
        finally:
            report.request = real
        self.assertIn(('PATCH', '/repos/o/r/issues/comments/7'), calls)
        self.assertNotIn(('POST', '/repos/o/r/issues/5/comments'), calls)
        self.assertIn(('DELETE', '/repos/o/r/issues/5/labels/Ready%20for%20review'), calls)


if __name__ == '__main__':
    unittest.main()
