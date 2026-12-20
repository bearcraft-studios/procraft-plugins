"""Tests of the guard on a new stats.json, and of the issue a failing run opens. No network.

    python3 -m unittest discover -s .github/scripts -p 'test_*.py'
"""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import issue  # noqa: E402
import registry  # noqa: E402
import report  # noqa: E402


def ids(n):
    return [f'io.example.p{i:02d}' for i in range(n)]


def rows(names):
    return {i: {'downloads': 1, 'latest': '1.0.0'} for i in names}


class Guard(unittest.TestCase):
    def test_no_loss_is_fine(self):
        names = ids(20)
        self.assertEqual(registry.stats_refusal(rows(names), rows(names), set(names)), [])

    def test_more_than_five_percent_is_refused(self):
        names = ids(20)
        self.assertEqual(registry.stats_refusal(rows(names), rows(names[1:]), set(names)), [])  # exactly 5 %
        found = registry.stats_refusal(rows(names), rows(names[2:]), set(names))
        self.assertEqual(len(found), 1)
        self.assertIn('lost 2 of the 20', found[0])

    def test_a_listed_plugin_lost_among_sixteen_is_refused(self):
        names = ids(16)
        self.assertTrue(registry.stats_refusal(rows(names), rows(names[1:]), set(names)))

    def test_plugins_taken_off_the_list_may_go(self):
        names = ids(16)
        self.assertEqual(registry.stats_refusal(rows(names), rows(names[:12]), set(names[:12])), [])

    def test_the_floor(self):
        names = ids(30)
        found = registry.stats_refusal({}, rows(names[:9]), set(names))
        self.assertTrue(any('floor of 10' in p for p in found), found)
        self.assertEqual(registry.stats_refusal({}, rows(names[:10]), set(names)), [])
        # a short list's floor is all of it, and an empty list has none
        self.assertTrue(registry.stats_refusal({}, rows(names[:2]), set(names[:3])))
        self.assertEqual(registry.stats_refusal({}, {}, set()), [])

    def test_the_first_run_writes_everything(self):
        names = ids(16)
        self.assertEqual(registry.stats_refusal({}, rows(names), set(names)), [])

    def test_a_refused_run_leaves_stats_json_alone_and_fails(self):
        root = tempfile.mkdtemp()
        names = ids(16)
        folder = lambda n: {'id': n, 'name': 'N', 'author': 'A', 'description': 'D', 'folder': n.split('.')[-1], 'apps': ['procraft']}  # noqa: E731
        with open(os.path.join(root, 'plugins.json'), 'w') as f:
            json.dump({'schema': 1, 'folders': [folder(n) for n in names], 'plugins': []}, f)
        old = '{"schema": 1, "plugins": {"io.example'    # a damaged stats.json reads as no old numbers at all

        def unreadable(repo):
            raise registry.Unread('the API is down')
        with open(os.path.join(root, 'stats.json'), 'w') as f:
            f.write(old)
        before, registry.releases = registry.releases, unreadable
        cwd = os.getcwd()
        os.chdir(root)
        try:
            self.assertEqual(registry.main(['stats']), 1)
            with open('stats.json') as f:
                self.assertEqual(f.read(), old)
            os.environ['STATS_ACCEPT_LOSS'] = '1'
            self.assertEqual(registry.main(['stats']), 0)
        finally:
            os.environ.pop('STATS_ACCEPT_LOSS', None)
            os.chdir(cwd)
            registry.releases = before


class Issues(unittest.TestCase):
    def run_with(self, existing, action):
        calls = []

        def request(method, path, body=None, ok=()):
            calls.append((method, path, body))
            if method == 'GET' and '/issues?' in path:
                return 200, existing if 'page=1' in path else []
            if method == 'POST' and path.endswith('/issues'):
                return 201, {'number': 9}
            return 200, {}
        real, report.request = report.request, request
        report.REPO = 'o/r'
        try:
            result = action()
        finally:
            report.request = real
        return result, calls

    def test_the_first_failure_opens_an_issue_with_the_link(self):
        number, calls = self.run_with([], lambda: issue.fail('stats', 'The download counts failed', 'https://example.com/run/1', 'now'))
        self.assertEqual(number, 9)
        post = next(b for m, p, b in calls if m == 'POST' and p.endswith('/issues'))
        self.assertIn('https://example.com/run/1', post['body'])
        self.assertIn(issue.marker('stats'), post['body'])
        self.assertEqual(post['labels'], ['run-failed'])

    def test_the_next_failure_updates_that_issue_and_adds_nothing(self):
        mine = {'number': 4, 'body': issue.marker('stats') + ' old', 'user': {'type': 'Bot'}}
        number, calls = self.run_with([mine], lambda: issue.fail('stats', 't', 'https://example.com/run/2', 'later'))
        self.assertEqual(number, 4)
        self.assertEqual([m for m, p, b in calls if m in ('POST', 'PATCH') and 'labels' not in p], ['PATCH'])
        patch = next(b for m, p, b in calls if m == 'PATCH')
        self.assertIn('https://example.com/run/2', patch['body'])

    def test_a_foreign_or_pull_request_issue_is_not_mine(self):
        others = [{'number': 1, 'body': issue.marker('stats'), 'user': {'type': 'User'}},
                  {'number': 2, 'body': issue.marker('stats'), 'user': {'type': 'Bot'}, 'pull_request': {}},
                  {'number': 3, 'body': issue.marker('other'), 'user': {'type': 'Bot'}}]
        number, calls = self.run_with(others, lambda: issue.fail('stats', 't', 'u', 'now'))
        self.assertEqual(number, 9)

    def test_a_good_run_closes_it(self):
        mine = {'number': 4, 'body': issue.marker('stats'), 'user': {'type': 'Bot'}}
        number, calls = self.run_with([mine], lambda: issue.ok('stats'))
        self.assertEqual(number, 4)
        self.assertIn(('PATCH', '/repos/o/r/issues/4', {'state': 'closed', 'state_reason': 'completed'}), calls)
        self.assertIsNone(self.run_with([], lambda: issue.ok('stats'))[0])


if __name__ == '__main__':
    unittest.main()
