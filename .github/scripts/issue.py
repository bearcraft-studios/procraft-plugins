#!/usr/bin/env python3
"""One issue for a failing scheduled run: opened when it fails, updated while it goes on failing,
closed when a run works again.

    python3 .github/scripts/issue.py fail NAME TITLE   (RUN_URL, GITHUB_TOKEN, GITHUB_REPOSITORY)
    python3 .github/scripts/issue.py ok NAME

NAME is the run's short name ("stats"); the issue is found by a marker with it in its body, made
by this workflow's bot, so one issue exists per NAME at a time. The body is updated, not added to:
no comment, so a run that fails every day makes no noise after the first. The run's link is in it.
"""

import datetime
import sys

import report

LABEL = ('run-failed', 'b60205', 'A scheduled run failed; see the issue for its link')


def marker(name):
    return f'<!-- procraft-plugins-run-failed:{name} -->'


def find(name):
    """The open issue (not a pull request) this workflow made for `name`, or None."""
    for found in report.pages(f'/repos/{report.REPO}/issues?state=open&labels={LABEL[0]}'):
        if (isinstance(found, dict) and 'pull_request' not in found and marker(name) in str(found.get('body', ''))
                and found.get('user', {}).get('type') == 'Bot'):
            return found
    return None


def body_of(name, title, run_url, now):
    return (f'{marker(name)}\n{title}\n\nLast failed run ({now}): {run_url}\n\n'
            'Nothing was changed by that run. This issue is updated by each failing run and closed by '
            'the first run that works.\n')


def fail(name, title, run_url, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    body = body_of(name, title, run_url, now)
    existing = find(name)
    if existing:
        report.request('PATCH', f'/repos/{report.REPO}/issues/{existing["number"]}', {'body': body})
        return existing['number']
    report.request('POST', f'/repos/{report.REPO}/labels', {'name': LABEL[0], 'color': LABEL[1], 'description': LABEL[2]})
    status, made = report.request('POST', f'/repos/{report.REPO}/issues', {'title': title, 'body': body, 'labels': [LABEL[0]]})
    return made.get('number') if status == 201 and isinstance(made, dict) else None


def ok(name):
    existing = find(name)
    if existing:
        report.request('PATCH', f'/repos/{report.REPO}/issues/{existing["number"]}', {'state': 'closed', 'state_reason': 'completed'})
    return existing['number'] if existing else None


def main(args):
    import os
    if len(args) == 3 and args[0] == 'fail':
        number = fail(args[1], args[2], os.environ.get('RUN_URL', ''))
        print(f'issue #{number}')
        return 0
    if len(args) == 2 and args[0] == 'ok':
        print(f'closed #{ok(args[1])}')
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
