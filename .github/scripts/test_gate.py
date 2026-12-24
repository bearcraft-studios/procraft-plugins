"""Tests of the guard on changes to the checks (gate.py, and its use in registry.py and report.py).
No network: the API is replaced where a test reaches for it.

    python3 -m unittest discover -s .github/scripts -p 'test_*.py'
"""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gate  # noqa: E402
import registry  # noqa: E402
import report  # noqa: E402


class Which(unittest.TestCase):
    def test_files_of_the_checks(self):
        for path in ('.github/workflows/check.yml', '.github/scripts/test_gate.py', 'tools/pack_plugin.py',
                     'registry.py', 'sub/report.py', './tools/x', '.GitHub/workflows/a.yml', 'tools\\x.py'):
            self.assertTrue(gate.touches_checks(path), path)
        for path in ('plugins.json', 'plugins/colour-tools/src/lib.rs', 'README.md', 'stats.json',
                     'plugins/a/tools.md', 'github/x'):
            self.assertFalse(gate.touches_checks(path), path)

    def test_touched_is_sorted_and_once(self):
        self.assertEqual(gate.touched(['tools/b', 'README.md', 'tools/a', 'tools/b', 5]), ['tools/a', 'tools/b'])

    def test_first_time(self):
        for who in ('FIRST_TIME_CONTRIBUTOR', 'FIRST_TIMER', 'NONE', '', 'SOMETHING_NEW'):
            self.assertTrue(gate.first_time(who), who)
        for who in ('OWNER', 'MEMBER', 'COLLABORATOR', 'CONTRIBUTOR'):
            self.assertFalse(gate.first_time(who), who)


class Decide(unittest.TestCase):
    def test_nothing_touched_never_fails(self):
        self.assertEqual(gate.decide(['plugins.json'], 'NONE', False), ([], None))

    def test_first_timer_fails_until_approved(self):
        touching, why = gate.decide(['tools/x.py'], 'FIRST_TIME_CONTRIBUTOR', False)
        self.assertEqual(touching, ['tools/x.py'])
        self.assertIn('checks-ok', why)
        self.assertIsNone(gate.decide(['tools/x.py'], 'FIRST_TIME_CONTRIBUTOR', True)[1])

    def test_known_people_only_get_the_warning(self):
        touching, why = gate.decide(['.github/scripts/registry.py'], 'CONTRIBUTOR', False)
        self.assertEqual(len(touching), 1)
        self.assertIsNone(why)
        self.assertIn('touches-checks', gate.warning(touching))
        self.assertEqual(gate.warning([]), '')

    def test_the_warning_is_cut_and_plain(self):
        text = gate.warning([f'tools/f{i}.py' for i in range(30)] + ['tools/a`b'])
        self.assertIn('and 11 more', text)
        self.assertNotIn('a`b', text)


class Approval(unittest.TestCase):
    def ev(self, kind, when, name='checks-ok'):
        return {'event': kind, 'created_at': when, 'label': {'name': name}}

    def test_label_after_the_last_push_counts(self):
        self.assertTrue(gate.approved_since([self.ev('labeled', '2026-12-20T12:00:00Z')], '2026-12-20T11:00:00Z'))

    def test_label_before_the_last_push_is_stale(self):
        self.assertFalse(gate.approved_since([self.ev('labeled', '2026-12-20T10:00:00Z')], '2026-12-20T11:00:00Z'))

    def test_removed_label_and_other_labels(self):
        events = [self.ev('labeled', '2026-12-20T12:00:00Z'), self.ev('unlabeled', '2026-12-20T13:00:00Z')]
        self.assertFalse(gate.approved_since(events, '2026-12-20T11:00:00Z'))
        self.assertFalse(gate.approved_since([self.ev('labeled', '2026-12-20T12:00:00Z', 'bug')], '2026-12-20T11:00:00Z'))
        self.assertFalse(gate.approved_since([self.ev('labeled', '2026-12-20T12:00:00Z')], None))
        self.assertFalse(gate.approved_since(['junk', {}], '2026-12-20T11:00:00Z'))


class InTheCheck(unittest.TestCase):
    def run_check(self, pull):
        root = tempfile.mkdtemp()
        with open(os.path.join(root, 'plugins.json'), 'w') as f:
            json.dump({'schema': 1, 'folders': [], 'plugins': []}, f)
        with open(os.path.join(root, 'removed.json'), 'w') as f:
            json.dump({'schema': 1, 'removed': []}, f)
        with open(os.path.join(root, 'broken.json'), 'w') as f:
            json.dump({'schema': 1, 'broken': []}, f)
        out = os.path.join(root, 'report')
        old = os.getcwd()
        os.chdir(root)
        try:
            ok = registry.check(None, out, pull)
            with open(os.path.join(out, 'report.md'), encoding='utf-8') as f:
                text = f.read()
        finally:
            os.chdir(old)
        return ok, text

    def test_first_timer_changing_the_checks_fails_with_a_warning(self):
        ok, text = self.run_check({'paths': ['.github/scripts/registry.py'], 'association': 'FIRST_TIME_CONTRIBUTOR', 'approved': False})
        self.assertFalse(ok)
        self.assertIn('changes the checks', text)
        self.assertIn('checks-ok', text)

    def test_owner_label_lets_it_pass_but_the_warning_stays(self):
        ok, text = self.run_check({'paths': ['tools/x.py'], 'association': 'NONE', 'approved': True, 'relist': False})
        self.assertTrue(ok)
        self.assertIn('changes the checks', text)

    def test_other_changes_are_not_warned_about(self):
        ok, text = self.run_check({'paths': ['plugins.json'], 'association': 'NONE', 'approved': False})
        self.assertTrue(ok)
        self.assertNotIn('changes the checks', text)

    def test_the_environment_is_read_strictly(self):
        d = tempfile.mkdtemp()
        path = os.path.join(d, 'changed.txt')
        with open(path, 'w') as f:
            f.write('tools/a\n\n plugins.json \n')
        pull = registry.pull_from_env(path, {'PR_ASSOCIATION': 'NONE', 'PR_LABELS': '["bug", "checks-ok"]'})
        self.assertEqual(pull, {'paths': ['tools/a', 'plugins.json'], 'association': 'NONE', 'approved': True, 'relist': False})
        for labels in ('["bug"]', 'junk', '{"checks-ok": 1}', ''):
            pull = registry.pull_from_env(path, {'PR_ASSOCIATION': 'NONE', 'PR_LABELS': labels})
            self.assertFalse(pull['approved'], labels)
        self.assertEqual(registry.pull_from_env(os.path.join(d, 'none'), {})['paths'], [])


class InTheReport(unittest.TestCase):
    def fake(self, files, association, events, runs):
        calls = []

        def request(method, path, body=None, ok=()):
            calls.append((method, path, body))
            if '/pulls/5/files' in path:
                return 200, files if 'page=1' in path else []
            if path.endswith('/pulls/5'):
                return 200, {'author_association': association}
            if '/issues/5/events' in path:
                return 200, events
            if '/actions/workflows/check.yml/runs' in path:
                return 200, {'workflow_runs': runs}
            return 200, {}
        return request, calls

    def run_gate(self, files, association, events=(), runs=()):
        request, calls = self.fake(files, association, list(events), list(runs))
        real, report.request = report.request, request
        report.REPO = 'o/r'
        try:
            warning = report.put_gate(5, 'a' * 40)
        finally:
            report.request = real
        return warning, calls

    def status(self, calls):
        return next(b for m, p, b in calls if p.endswith('/statuses/' + 'a' * 40))

    def test_first_timer_is_red_and_labelled(self):
        warning, calls = self.run_gate([{'filename': 'tools/x.py'}], 'FIRST_TIME_CONTRIBUTOR')
        self.assertEqual(self.status(calls)['state'], 'failure')
        self.assertEqual(self.status(calls)['context'], 'checks-gate')
        self.assertIn('changes the checks', warning)
        self.assertTrue(any(m == 'POST' and p.endswith('/issues/5/labels') and b == {'labels': ['touches-checks']} for m, p, b in calls))

    def test_a_rename_out_of_tools_counts(self):
        warning, calls = self.run_gate([{'filename': 'misc/x.py', 'previous_filename': 'tools/x.py'}], 'NONE')
        self.assertEqual(self.status(calls)['state'], 'failure')

    def test_owner_label_after_the_push_turns_it_green(self):
        events = [{'event': 'labeled', 'created_at': '2026-12-20T12:00:00Z', 'label': {'name': 'checks-ok'}}]
        runs = [{'created_at': '2026-12-20T11:00:00Z'}, {'created_at': '2026-12-20T11:30:00Z'}]
        _, calls = self.run_gate([{'filename': 'tools/x.py'}], 'NONE', events, runs)
        self.assertEqual(self.status(calls)['state'], 'success')

    def test_a_push_after_the_label_makes_it_stale(self):
        events = [{'event': 'labeled', 'created_at': '2026-12-20T10:00:00Z', 'label': {'name': 'checks-ok'}}]
        _, calls = self.run_gate([{'filename': 'tools/x.py'}], 'NONE', events, [{'created_at': '2026-12-20T11:00:00Z'}])
        self.assertEqual(self.status(calls)['state'], 'failure')

    def test_other_pull_requests_are_green_and_lose_the_label(self):
        warning, calls = self.run_gate([{'filename': 'plugins.json'}], 'NONE')
        self.assertEqual(warning, '')
        self.assertEqual(self.status(calls)['state'], 'success')
        self.assertTrue(any(m == 'DELETE' and p.endswith('/labels/touches-checks') for m, p, b in calls))


if __name__ == '__main__':
    unittest.main()
