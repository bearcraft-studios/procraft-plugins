#!/usr/bin/env python3
"""Puts the check's report on its pull request (run by report.yml, from the main branch).

Reads REPORT_DIR/report.md and REPORT_DIR/result ("ready" or "failed") as plain data, finds the
open pull request whose head is HEAD_SHA, writes one comment of its own (the one holding MARKER,
made by this workflow's bot; updated, never added to) and sets the label "Ready for review" or
"Validation failed". Nothing the pull request brings is run.

It also guards the checks themselves, since it is the one part of them a pull request can't change:
a pull request that changes the checks gets the label `touches-checks`, a warning in the comment
and the status `checks-gate` (red for a first-time contributor until an owner's `checks-ok`).
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

import gate

API = os.environ.get('GITHUB_API_URL', 'https://api.github.com').rstrip('/')
REPO = os.environ.get('GITHUB_REPOSITORY', '')
MARKER = '<!-- procraft-plugins-check -->'
LABELS = {
    'ready': ('Ready for review', '0e8a16', 'The check passed; a maintainer reads the plugin next'),
    'failed': ('Validation failed', 'b60205', 'The check found something to fix'),
}
TOUCHES = (gate.TOUCHES, 'fbca04', 'The pull request changes the checks: an owner reads those files first')
MOST_BODY = 60000
MOST_FILE_PAGES = 30


def request(method, path, body=None, ok=(200, 201, 204)):
    """One call to GitHub's API with the workflow's token: (status, parsed answer)."""
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f'{API}{path}', data=data, method=method, headers={
        'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28',
        'Authorization': f'Bearer {os.environ["GITHUB_TOKEN"]}', 'User-Agent': 'procraft-plugins-report',
        'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as answer:
            raw = answer.read()
            status = answer.status
    except urllib.error.HTTPError as e:
        raw, status = e.read(), e.code
    try:
        return status, json.loads(raw) if raw else None
    except ValueError:
        return status, None


def clean(text):
    """Text from the report made safe to post: no mentions, no HTML, a size; the marker first."""
    text = text.replace(MARKER, '').strip()[:MOST_BODY]
    text = text.replace('<', '&lt;').replace('@', '@\u200b')
    return f'{MARKER}\n{text}\n'


def read_report(directory, run_url=''):
    """(result, comment) from the report files, or a failure that says the check didn't finish."""
    result, text = 'failed', None
    try:
        with open(os.path.join(directory, 'result'), encoding='utf-8') as f:
            word = f.read(20).strip()
        with open(os.path.join(directory, 'report.md'), encoding='utf-8') as f:
            text = f.read(MOST_BODY + 1)
        if word in LABELS:
            result = word
        else:
            text = None
    except OSError:
        text = None
    if text is None:
        result = 'failed'
        text = '## Plugin check: failed\n\nThe check did not finish' + (f': see [its run]({run_url}).' if run_url else '.')
    return result, clean(text)


def pull_of(sha):
    """The number of the open pull request of this repository whose head is `sha`, or None."""
    status, found = request('GET', f'/repos/{REPO}/commits/{sha}/pulls?per_page=100')
    for pull in found if status == 200 and isinstance(found, list) else []:
        if pull.get('state') == 'open' and pull.get('head', {}).get('sha') == sha:
            return pull['number']
    return None


def put_comment(number, body):
    page = 1
    while True:
        status, found = request('GET', f'/repos/{REPO}/issues/{number}/comments?per_page=100&page={page}')
        if status != 200 or not isinstance(found, list):
            break
        for c in found:
            if MARKER in str(c.get('body', '')) and c.get('user', {}).get('type') == 'Bot':
                request('PATCH', f'/repos/{REPO}/issues/comments/{c["id"]}', {'body': body})
                return
        if len(found) < 100:
            break
        page += 1
    request('POST', f'/repos/{REPO}/issues/{number}/comments', {'body': body})


def put_label(number, result):
    for key, (name, colour, description) in LABELS.items():
        request('POST', f'/repos/{REPO}/labels', {'name': name, 'color': colour, 'description': description})
        if key != result:
            request('DELETE', f'/repos/{REPO}/issues/{number}/labels/{urllib.parse.quote(name)}')
    request('POST', f'/repos/{REPO}/issues/{number}/labels', {'labels': [LABELS[result][0]]})


def pages(path, key=None, most=10):
    """Every item of a list the API gives in pages of 100 (`key`: the list's name in an object)."""
    found = []
    for page in range(1, most + 1):
        status, got = request('GET', f'{path}{"&" if "?" in path else "?"}per_page=100&page={page}')
        got = got.get(key) if key and isinstance(got, dict) else got
        if status != 200 or not isinstance(got, list):
            break
        found.extend(got)
        if len(got) < 100:
            break
    return found


def changed_paths(number):
    """The paths the pull request changes, renames counted at both ends. GitHub lists at most 3000
    files; a pull request that long is treated as touching the checks."""
    files = pages(f'/repos/{REPO}/pulls/{number}/files', most=MOST_FILE_PAGES)
    paths = [f[k] for f in files if isinstance(f, dict) for k in ('filename', 'previous_filename') if isinstance(f.get(k), str)]
    if len(files) >= 100 * MOST_FILE_PAGES:
        paths.append('.github/(more files than GitHub lists)')
    return paths


def first_check_run(sha):
    """When the Check workflow first ran on `sha`, or None."""
    runs = pages(f'/repos/{REPO}/actions/workflows/check.yml/runs?head_sha={sha}&event=pull_request', key='workflow_runs', most=1)
    times = [r['created_at'] for r in runs if isinstance(r, dict) and isinstance(r.get('created_at'), str)]
    return min(times) if times else None


def put_touches_label(number, touching):
    name, colour, description = TOUCHES
    if touching:
        request('POST', f'/repos/{REPO}/labels', {'name': name, 'color': colour, 'description': description})
        request('POST', f'/repos/{REPO}/issues/{number}/labels', {'labels': [name]})
    else:
        request('DELETE', f'/repos/{REPO}/issues/{number}/labels/{urllib.parse.quote(name)}')


def put_gate(number, sha):
    """The label `touches-checks`, the status `checks-gate` on the commit, and the warning (or '')."""
    paths = changed_paths(number)
    status, pull = request('GET', f'/repos/{REPO}/pulls/{number}')
    association = pull.get('author_association', '') if status == 200 and isinstance(pull, dict) else ''
    events = pages(f'/repos/{REPO}/issues/{number}/events') if gate.touched(paths) else []
    approved = gate.approved_since(events, first_check_run(sha)) if events else False
    touching, why = gate.decide(paths, association, approved)
    put_touches_label(number, touching)
    state, text = ('failure', why) if why else ('success', 'the checks are unchanged' if not touching else 'the checks changed: an owner has read them or the author is known')
    request('POST', f'/repos/{REPO}/statuses/{sha}', {'state': state, 'context': gate.STATUS, 'description': text[:140]})
    return gate.warning(touching)


def main():
    sha = os.environ.get('HEAD_SHA', '')
    if len(sha) != 40 or any(c not in '0123456789abcdef' for c in sha):
        print('no head commit')
        return 0
    number = pull_of(sha)
    if number is None:
        print('no open pull request for that commit')
        return 0
    result, body = read_report(os.environ.get('REPORT_DIR', 'report'), os.environ.get('RUN_URL', ''))
    warning = put_gate(number, sha)
    if warning and 'changes the checks' not in body:
        body = body.rstrip('\n') + '\n\n' + warning.replace('<', '&lt;').replace('@', '@\u200b')
    put_comment(number, body)
    put_label(number, result)
    print(f'#{number}: {result}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
