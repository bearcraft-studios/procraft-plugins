#!/usr/bin/env python3
"""Puts the check's report on its pull request (run by report.yml, from the main branch).

Reads REPORT_DIR/report.md and REPORT_DIR/result ("ready" or "failed") as plain data, finds the
open pull request whose head is HEAD_SHA, writes one comment of its own (the one holding MARKER,
made by this workflow's bot; updated, never added to) and sets the label "Ready for review" or
"Validation failed". Nothing the pull request brings is run.
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API = os.environ.get('GITHUB_API_URL', 'https://api.github.com').rstrip('/')
REPO = os.environ.get('GITHUB_REPOSITORY', '')
MARKER = '<!-- procraft-plugins-check -->'
LABELS = {
    'ready': ('Ready for review', '0e8a16', 'The check passed; a maintainer reads the plugin next'),
    'failed': ('Validation failed', 'b60205', 'The check found something to fix'),
}
MOST_BODY = 60000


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
    put_comment(number, body)
    put_label(number, result)
    print(f'#{number}: {result}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
