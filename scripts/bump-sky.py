#!/usr/bin/env python3
"""Move the app to another Sky release in one command.

    python3 -I scripts/bump-sky.py 0.34.5

It reads the current version from the `version=` line of
scripts/ci-install-sky.sh, writes the new one everywhere the old one is pinned
(the CI installer, the backend -ldflags stamp in ci.yml, deploy/setup-remote.sh,
the README, the compiler-version checks of the CI and production-smoke
scripts, in plain and regex-escaped form), and then re-pins every
sourceAuthority hash in scripts/ci-site-policy.json that no longer matches.
Run it, review `git diff`, commit, open the PR.
"""
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = [
    '.github/workflows/ci.yml',
    'README.md',
    'deploy/setup-remote.sh',
    'scripts/ci-artifacts.py',
    'scripts/ci-install-sky.sh',
    'scripts/production-http.py',
    'scripts/site-browser.cjs',
]
POLICY = ROOT / 'scripts/ci-site-policy.json'


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r'\d+\.\d+\.\d+', sys.argv[1]):
        sys.exit('usage: scripts/bump-sky.py <x.y.z>')
    new = sys.argv[1]
    pin = (ROOT / 'scripts/ci-install-sky.sh').read_text()
    m = re.search(r'^version=(\d+\.\d+\.\d+)\s*$', pin, re.M)
    if not m:
        sys.exit('no version= line in scripts/ci-install-sky.sh')
    old = m.group(1)
    if old == new:
        print(f'already on Sky {new}; re-pinning hashes only')
    # (?<![0-9.]) / (?![0-9]) keep 0.34.4 from matching inside 10.34.45.
    plain = re.compile(r'(?<![0-9.])' + re.escape(old) + r'(?![0-9])')
    esc_old = old.replace('.', r'\.')
    esc_new = new.replace('.', r'\.')
    for rel in FILES:
        p = ROOT / rel
        if not p.exists():
            continue
        s = p.read_text()
        t = s.replace(esc_old, esc_new)
        t = plain.sub(new, t)
        if t != s:
            p.write_text(t)
            print(f'{rel}: {old} -> {new}')
    policy_text = POLICY.read_text()
    policy = json.loads(policy_text)
    for rel, pinned in policy['sourceAuthority'].items():
        now = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        if now != pinned:
            policy_text = policy_text.replace(pinned, now)
            print(f'policy: re-pinned {rel}')
    POLICY.write_text(policy_text)
    left = [rel for rel in FILES if (ROOT / rel).exists() and plain.search((ROOT / rel).read_text())]
    if old != new and left:
        sys.exit(f'old version still present in: {left}')


if __name__ == '__main__':
    main()
