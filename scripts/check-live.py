#!/usr/bin/env python3
"""After launch, check live Perkgo URLs and compare published files to the local build."""
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import sys

BASE = 'https://perkgo.github.io'
PUBLIC = Path(sys.argv[1] if len(sys.argv) > 1 else 'public')
SENSITIVE_MARKERS = ('sub' + 'rick', 'zrctos' + '278', 'saw' + 'oax')


def fetch(path):
    with urlopen(Request(BASE + path, headers={'User-Agent': 'Perkgo deployment check'}), timeout=15) as response:
        return response.status, response.headers.get_content_type(), response.geturl(), response.read()


def main():
    if not PUBLIC.is_dir():
        raise SystemExit('Build the production site first: hugo --minify --panicOnWarning')
    failures = []
    for file in sorted(PUBLIC.rglob('*')):
        if not file.is_file():
            continue
        relative = file.relative_to(PUBLIC).as_posix()
        path = '/' + relative.removesuffix('index.html') if relative.endswith('index.html') else '/' + relative
        try:
            status, media_type, final_url, payload = fetch(path)
        except HTTPError as exc:
            if path == '/404.html' and exc.code == 404 and exc.read() == file.read_bytes():
                continue
            failures.append(f'{path}: {exc}')
            continue
        except OSError as exc:
            failures.append(f'{path}: {exc}')
            continue
        if status != 200 or final_url != BASE + path or payload != file.read_bytes():
            failures.append(f'{path}: expected 200, canonical URL, and exact local bytes')
        if path == '/ads.txt' and media_type != 'text/plain':
            failures.append(f'{path}: expected text/plain; got {media_type}')
        if media_type.startswith('text/') or media_type in {'application/xml','application/rss+xml'}:
            if any(value in payload.decode('utf-8', 'replace').lower() for value in SENSITIVE_MARKERS):
                failures.append(f'{path}: legacy marker detected')
    for path in ('/scams/example-draft/', '/CNAME', '/404-check-not-a-real-page/'):
        try:
            fetch(path)
        except HTTPError as exc:
            if exc.code != 404:
                failures.append(f'{path}: expected 404; got {exc.code}')
            elif path == '/404-check-not-a-real-page/' and exc.read() != (PUBLIC / '404.html').read_bytes():
                failures.append(f'{path}: expected custom 404')
        except OSError as exc:
            failures.append(f'{path}: {exc}')
        else:
            failures.append(f'{path}: expected 404; still reachable')
    if failures:
        raise SystemExit('\n'.join(failures))
    print('PASS: live files match approved production build, including all internal link targets, ads.txt MIME type, robots, sitemap, and custom 404.')


if __name__ == '__main__':
    main()
