#!/usr/bin/env python3
"""Who may change how pull requests are checked, and which plugins may come back.

Plain functions of data (paths, an author association, labels, label events), so the check in the
pull request and the report from the main branch both use them and the tests need no network.

A pull request that changes anything under .github/ or tools/, or a file called registry.py or
report.py, changes the rules the next pull request is held to, and the check runs the pull
request's own copy of those files. So the report (run from the main branch, from files nobody's
pull request brought) puts the label `touches-checks` on it and sets the status `checks-gate`: a
first-time contributor's pull request stays red until an owner puts the label `checks-ok` on it
after its last commit.
"""

TOUCHES = 'touches-checks'
APPROVED = 'checks-ok'
RELIST = 'relist-ok'
STATUS = 'checks-gate'

# author_association values of people who have had a pull request merged here or work on the
# repository; everything else (and anything unknown) counts as a first-time contributor.
KNOWN = ('OWNER', 'MEMBER', 'COLLABORATOR', 'CONTRIBUTOR')
CHECK_FILES = ('registry.py', 'report.py')
CHECK_DIRS = ('.github/', 'tools/')


def touches_checks(path):
    """Whether a changed file is one of the files the checks are made of."""
    path = str(path).replace('\\', '/').lower()
    while path.startswith('./'):
        path = path[2:]
    return path.startswith(CHECK_DIRS) or path.rsplit('/', 1)[-1] in CHECK_FILES


def touched(paths):
    """The changed files that are part of the checks, sorted, once each."""
    return sorted({p for p in paths if isinstance(p, str) and touches_checks(p)})


def first_time(association):
    return association not in KNOWN


def warning(paths):
    """The words the report starts with when the pull request changes the checks ('' if not)."""
    paths = touched(paths)
    if not paths:
        return ''
    shown = ''.join('- `' + p.replace('`', "'")[:200] + '`\n' for p in paths[:20]) + (f'- and {len(paths) - 20} more\n' if len(paths) > 20 else '')
    return ('### Warning: this pull request changes the checks\n\n'
            f'It changes files the checks are made of (label `{TOUCHES}`). The check runs the pull '
            'request\'s own copy of them, so this report can\'t vouch for the pull request by itself: '
            'an owner reads these files line by line first.\n\n' + shown + '\n')


def decide(paths, association, approved):
    """(touching files, why it stays red or None). Red only for a first-time contributor whose pull
    request changes the checks, until an owner has put `checks-ok` on it (`approved`)."""
    paths = touched(paths)
    if paths and first_time(association) and not approved:
        return paths, (f'a first-time contributor\'s pull request changes the checks; an owner reads it and puts '
                       f'the label `{APPROVED}` on it, after its last commit, to let it pass')
    return paths, None


def approved_since(events, since):
    """Whether an owner's `checks-ok` came after `since` (an ISO time like 2026-12-20T10:00:00Z):
    the latest label event for it is "labeled" and later than `since`. `events` are the issue's
    events as GitHub lists them (event, label.name, created_at); a push after the label means the
    label is stale, because `since` is when the check first ran on the pull request's newest commit."""
    last = None
    for e in sorted((e for e in events if isinstance(e, dict)), key=lambda e: str(e.get('created_at', ''))):
        if e.get('event') in ('labeled', 'unlabeled') and isinstance(e.get('label'), dict) \
                and e['label'].get('name') == APPROVED:
            last = e
    return bool(last and last['event'] == 'labeled' and str(last.get('created_at', '')) > str(since or '9999'))
