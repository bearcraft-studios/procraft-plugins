"""Tests of removed.json and broken.json: their format, and what a removal keeps from coming back.
No network.

    python3 -m unittest discover -s .github/scripts -p 'test_*.py'
"""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import registry  # noqa: E402

GONE = {'id': 'io.example.thing', 'date': '2026-12-20', 'reason': 'It sent what it drew to a server nobody named.'}


def write(directory, name, whole):
    path = os.path.join(directory, name)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(whole if isinstance(whole, str) else json.dumps(whole))
    return path


class Removed(unittest.TestCase):
    def test_empty_and_good(self):
        d = tempfile.mkdtemp()
        self.assertEqual(registry.read_removed(write(d, 'a.json', {'schema': 1, 'removed': []})), ([], []))
        entries, found = registry.read_removed(write(d, 'b.json', {'schema': 1, 'removed': [GONE]}))
        self.assertEqual((entries, found), ([GONE], []))

    def test_this_repository_starts_empty_and_holds(self):
        here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.assertEqual(registry.read_removed(os.path.join(here, 'removed.json')), ([], []))

    def test_bad_files(self):
        d = tempfile.mkdtemp()
        for whole in ('junk', '[]', {'removed': []}, {'schema': 2, 'removed': []}, {'schema': 1, 'removed': {}}):
            self.assertTrue(registry.read_removed(write(d, 'x.json', whole))[1], whole)
        self.assertEqual(registry.read_removed(os.path.join(d, 'none.json'))[0], [])
        self.assertIn('missing', registry.read_removed(os.path.join(d, 'none.json'))[1][0])

    def test_bad_entries(self):
        d = tempfile.mkdtemp()
        cases = [({**GONE, 'id': 'nodots'}, 'id'), ({**GONE, 'id': 5}, 'id'), ({**GONE, 'date': '20-12-2026'}, 'date'),
                 ({**GONE, 'date': '2026-13-40'}, 'date'), ({**GONE, 'reason': ''}, 'reason'),
                 ({**GONE, 'reason': 'x' * 301}, 'reason'), ({**GONE, 'reason': 'a\u200bb'}, 'reason'),
                 ({**GONE, 'note': 'x'}, 'note'), ('text', 'object')]
        for entry, word in cases:
            found = registry.read_removed(write(d, 'x.json', {'schema': 1, 'removed': [entry]}))[1]
            self.assertTrue(any(word in p for p in found), (entry, found))

    def test_an_id_twice(self):
        d = tempfile.mkdtemp()
        found = registry.read_removed(write(d, 'x.json', {'schema': 1, 'removed': [GONE, GONE]}))[1]
        self.assertTrue(any('twice' in p for p in found))


BAD = {'id': 'io.example.thing', 'versions': ['1.0.2', '1.0.3'], 'date': '2026-12-20',
       'reason': 'It crashes ProCraft when it starts.'}


class Broken(unittest.TestCase):
    def test_empty_and_good(self):
        d = tempfile.mkdtemp()
        self.assertEqual(registry.read_broken(write(d, 'a.json', {'schema': 1, 'broken': []})), ([], []))
        self.assertEqual(registry.read_broken(write(d, 'b.json', {'schema': 1, 'broken': [BAD]})), ([BAD], []))

    def test_this_repository_starts_empty_and_holds(self):
        here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.assertEqual(registry.read_broken(os.path.join(here, 'broken.json')), ([], []))

    def test_bad_entries(self):
        d = tempfile.mkdtemp()
        cases = [({**BAD, 'versions': []}, 'versions'), ({**BAD, 'versions': '1.0.2'}, 'versions'),
                 ({**BAD, 'versions': ['1.0']}, 'versions'), ({**BAD, 'versions': ['1.0.2', '1.0.2']}, 'versions'),
                 ({**BAD, 'versions': ['1.0.2-beta']}, 'versions'), ({**BAD, 'versions': [f'1.0.{i}' for i in range(51)]}, 'versions'),
                 ({k: v for k, v in BAD.items() if k != 'versions'}, 'versions'), ({**BAD, 'id': 'x'}, 'id'),
                 ({**BAD, 'date': 'today'}, 'date'), ({**BAD, 'reason': ' '}, 'reason'), ({**BAD, 'since': 1}, 'since')]
        for entry, word in cases:
            found = registry.read_broken(write(d, 'x.json', {'schema': 1, 'broken': [entry]}))[1]
            self.assertTrue(any(word in p for p in found), (entry, found))

    def test_a_bad_file_fails_the_check(self):
        root = tempfile.mkdtemp()
        write(root, 'plugins.json', {'schema': 1, 'folders': [], 'plugins': []})
        write(root, 'removed.json', {'schema': 1, 'removed': []})
        write(root, 'broken.json', {'schema': 1, 'broken': [{**BAD, 'versions': []}]})
        old = os.getcwd()
        os.chdir(root)
        try:
            self.assertFalse(registry.check())
            os.remove('broken.json')
            self.assertFalse(registry.check())
            write(root, 'broken.json', {'schema': 1, 'broken': [BAD]})
            self.assertTrue(registry.check())
        finally:
            os.chdir(old)


class ComingBack(unittest.TestCase):
    gone = {GONE['id']: GONE}

    def test_a_new_listing_of_a_removed_id_needs_the_label(self):
        found = registry.came_back({GONE['id']}, set(), self.gone, False)
        self.assertEqual(len(found), 1)
        self.assertIn('relist-ok', found[0])
        self.assertEqual(registry.came_back({GONE['id']}, set(), self.gone, True), [])

    def test_an_entry_already_listed_before_is_left_alone(self):
        self.assertEqual(registry.came_back({GONE['id']}, {GONE['id']}, self.gone, False), [])

    def test_without_a_base_an_overlap_is_a_problem(self):
        self.assertEqual(len(registry.came_back({GONE['id']}, None, self.gone, True)), 1)
        self.assertEqual(registry.came_back({'io.other.thing'}, None, self.gone, False), [])

    def test_the_whole_check_uses_the_base_files(self):
        """A pull request that adds a removed plugin and deletes its notice at once is still held."""
        root = tempfile.mkdtemp()
        entry = {'id': GONE['id'], 'name': 'Thing', 'author': 'Bearcraft Studios', 'description': 'Does a thing.',
                 'folder': 'thing', 'apps': ['procraft']}
        write(root, 'plugins.json', {'schema': 1, 'folders': [entry], 'plugins': []})
        write(root, 'removed.json', {'schema': 1, 'removed': []})
        base = write(root, 'base.json', {'plugins': []})
        base_removed = write(root, 'base-removed.json', {'schema': 1, 'removed': [GONE]})
        old = os.getcwd()
        os.chdir(root)
        try:
            texts = []
            for pull in (None, {'paths': [], 'association': 'OWNER', 'approved': False, 'relist': False},
                         {'paths': [], 'association': 'OWNER', 'approved': False, 'relist': True}):
                out = tempfile.mkdtemp()
                registry.check(base, out, pull, base_removed)
                with open(os.path.join(out, 'report.md'), encoding='utf-8') as f:
                    texts.append(f.read())
        finally:
            os.chdir(old)
        # (the folder itself is missing here, so the check fails on that too; only the notice is looked at)
        self.assertIn('relist-ok', texts[0])
        self.assertIn('relist-ok', texts[1])
        self.assertNotIn('relist-ok', texts[2])


if __name__ == '__main__':
    unittest.main()
