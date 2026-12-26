#!/usr/bin/env python3
"""Check production. Optionally check every draft using --draft-output DIR."""
import argparse
import base64
from datetime import datetime
import gzip
import hashlib
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree
import json
import re
import sys

BASE = 'https://perkgo.github.io'
VERIFY_FILES = {'/googleb403ab28aa8c2b3e.html', '/BingSiteAuth.xml'}
MEASUREMENT_ID = 'G-27GF34BG0E'
CASHBACK_EXPANSION = {
    '/cashback/topcashback-lyca-mobile-us/': {
        'region': 'us',
        'sources': {'www.topcashback.com', 'www.lycamobile.us'},
    },
    '/cashback/topcashback-lebara-uk-sim/': {
        'region': 'uk',
        'sources': {'www.topcashback.co.uk', 'www.lebara.co.uk', 'www.uswitch.com', 'www.confused.com'},
    },
    '/cashback/topcashback-asda-mobile-uk-esim/': {
        'region': 'uk',
        'sources': {'www.topcashback.co.uk', 'mobile.asda.com', 'www.confused.com', 'www.uswitch.com'},
    },
}
REFERRAL_URLS = {
    'us': 'https://www.topcashback.com/ref/trzosv',
    'uk': 'https://www.topcashback.co.uk/ref/aisuvx',
}
DISCLOSURE = ('Disclosure: this is our TopCashback referral link. If you join through it, '
              'we may get a referral bonus. Your cashback and price stay the same.')
REQUIRED = {'/', '/about/', '/contact/', '/privacy/', '/terms/', '/editorial-policy/', '/report/', '/guides/', '/cashback/', '/scams/', '/platform/', '/scam-type/', '/ads.txt', '/robots.txt', '/sitemap.xml', '/404.html'}
CANONICAL_OVERRIDES = {'/scam-type/fake-job/': '/scam-type/task-scam/'}
REQUIRED |= set(CASHBACK_EXPANSION) | {'/affiliate-disclosure/', '/checks/', '/authors/rob/', '/cashback/region/', '/cashback/region/uk/', '/cashback/region/us/'}
REQUIRED |= CANONICAL_OVERRIDES.keys() | CANONICAL_OVERRIDES.values()
LEGACY = ('sub' + 'rick', 'zrctos' + '278', 'saw' + 'oax')
WORD = re.compile(r"\b[^\W_]+(?:[’'-][^\W_]+)*\b")

CASE_ROUTE = re.compile(r'/scams/[a-z0-9-]+/')
CHECK_ROUTE = re.compile(r'/checks/[a-z0-9-]+/')
CHECK_VERDICTS = {
    'real-with-caveats': 'Real platform, with caveats',
    'not-verified': 'Not verified',
    'avoid': 'Avoid',
}
CHECK_OFFICIAL_HOSTS = {
    '/checks/is-outlier-ai-legit/': {'outlier.ai', 'app.outlier.ai', 'scale.com'},
    '/checks/is-dataannotation-tech-legit/': {'www.dataannotation.tech', 'app.dataannotation.tech'},
    '/checks/is-pi-datalab-legit/': {'minepi.com', 'tasks.datalab.minepi.com'},
    '/checks/is-prolific-legit/': {'www.prolific.com', 'prolific.notion.site', 'participant-help.prolific.com', 'researcher-help.prolific.com'},
}
SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\s+|\n+")
CASE_BLOCKS = {'p','ul','ol','li','section','h2','h3','h4','blockquote','div'}


def case_sentences(parts):
    text = ''.join(parts)
    # Do not mistake decimal points, defanged domains or the U.S. abbreviation for sentence breaks.
    sentences = set()
    for paragraph in text.split('\n'):
        prepared = re.sub(r"\b(?:[A-Za-z]\.){2,}(?=\s)", lambda m: m[0].replace('.', ''), paragraph)
        for sentence in SENTENCE_BOUNDARY.split(prepared):
            words = WORD.findall(sentence.casefold())
            if len(words) >= 12:
                sentences.add(tuple(words))
    return sentences


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta, self.links, self.ids, self.schemas = {}, [], set(), []
        self.titles, self.descriptions = [], []
        self.in_title = self.is_redirect = False
        self.scripts, self.ad_slots, self.body_words, self.headers = [], [], [], []
        self.ad_template_count = 0
        self.in_ad_template = False
        self.canonical = self.lang = ''
        self.referrals, self.footer_links, self.disclosures = [], [], []
        self.in_footer = self.in_disclosure = False
        self.in_main, self.main_links = False, []
        self.section = None
        self.in_head = self.in_schema = self.in_article = self.in_body_copy = False
        self.paragraphs = 0
        self.correction = False
        self.case_copy = []
        self.case_depth = 0
        self.check_verdicts, self.check_sources = [], []
        self.check_verdict_text = None
        self.check_verdict_depth = 0
        self.search_bodies = 0
        self.article_navigation = None

    def handle_starttag(self, tag, attributes):
        a = dict(attributes)
        if tag == 'head':
            self.in_head = True
        if tag == 'html':
            self.lang = a.get('lang')
        if self.in_head and tag == 'title':
            self.titles.append('')
            self.in_title = True
        if tag == 'meta':
            self.meta[a.get('name') or a.get('property')] = a.get('content', '')
            if self.in_head:
                if (a.get('name') or '').strip().casefold() == 'description':
                    # HTMLParser already decodes character references in attribute values.
                    self.descriptions.append(a.get('content') or '')
                if (a.get('http-equiv') or '').strip().casefold() == 'refresh' and re.fullmatch(
                    r'0\s*;\s*url\s*=\s*\S.*', (a.get('content') or '').strip(), re.IGNORECASE
                ):
                    self.is_redirect = True
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href')
        if tag == 'script':
            if a.get('type') == 'application/ld+json':
                self.in_schema = True
                self.schemas.append('')
            else:
                self.scripts.append((a, self.in_head))
        if tag == 'footer':
            self.in_footer = True
        if tag == 'main':
            self.in_main = True
        if tag == 'template' and 'data-perkgo-ad-slot' in a:
            self.ad_template_count += 1
            self.in_ad_template = True
        if tag in {'a', 'link', 'img'}:
            link = a.get('href') or a.get('src')
            if link:
                self.links.append(link)
                if tag == 'a' and self.in_main:
                    self.main_links.append(link)
                if tag == 'a' and self.in_footer:
                    self.footer_links.append(link)
                if tag == 'a' and '/ref/' in urlsplit(link).path:
                    self.referrals.append((link, set((a.get('rel') or '').split()),
                                           (a.get('class') or '').split(), self.section))
        if 'id' in a:
            self.ids.add(a['id'])
        if 'data-pagefind-body' in a:
            self.search_bodies += 1
        c = (a.get('class') or '').split()
        if (tag == 'nav' and 'article-toc' in c) or (tag == 'p' and 'toc-back' in c):
            self.article_navigation = tag
        if tag == 'div':
            if self.check_verdict_depth:
                self.check_verdict_depth += 1
            elif 'verdict' in c and 'data-check-verdict' in a:
                self.check_verdicts.append(a['data-check-verdict'])
                self.check_verdict_text = []
                self.check_verdict_depth = 1
        if tag == 'a' and a.get('data-check-source') == 'official':
            self.check_sources.append(a.get('href', ''))
        if tag == 'div' and ('data-case-copy' in a or self.case_depth):
            self.case_depth += 1
        if self.case_depth and tag in CASE_BLOCKS:
            self.case_copy.append('\n')
        if tag == 'article':
            self.in_article = self.in_body_copy = True
        if tag == 'p' and self.in_article:
            self.paragraphs += 1
            if 'referral-disclosure' in c:
                self.in_disclosure = True
                self.disclosures.append('')
        if 'ad-slot' in c:
            self.ad_slots.append((c, self.paragraphs, self.in_ad_template))
        if 'correction' in c:
            self.correction = True
            self.in_body_copy = False
        if tag in {'h2','h3'} and self.in_article:
            self.section = a.get('id')
            self.headers.append(self.section)
            if (self.section or '').startswith(('sources', 'official-sources', 'official-topcashback')):
                self.in_body_copy = False

    def handle_endtag(self, tag):
        if tag == self.article_navigation:
            self.article_navigation = None
        if tag == 'template':
            self.in_ad_template = False
        if tag == 'div' and self.check_verdict_depth:
            self.check_verdict_depth -= 1
        if tag == 'footer':
            self.in_footer = False
        if tag == 'main':
            self.in_main = False
        if tag == 'p':
            self.in_disclosure = False
        if self.case_depth and tag in CASE_BLOCKS:
            self.case_copy.append('\n')
        if self.case_depth and tag == 'div':
            self.case_depth -= 1
        if tag in {'title', 'head'}:
            self.in_title = False
        if tag == 'head':
            self.in_head = False
        if tag == 'script':
            self.in_schema = False
        if tag == 'article':
            self.in_article = self.in_body_copy = False

    def handle_data(self, text):
        if self.in_title:
            # HTMLParser also decodes character references in title text.
            self.titles[-1] += text
        if self.check_verdict_depth:
            self.check_verdict_text.append(text)
        if self.in_disclosure:
            self.disclosures[-1] += text
        if self.case_depth and not self.in_schema:
            self.case_copy.append(text)
        if self.in_schema:
            self.schemas[-1] += text
        if self.in_body_copy and not self.article_navigation:
            self.body_words.extend(WORD.findall(text))


def route(path, root):
    rel = path.relative_to(root).as_posix()
    return '/' + (rel.removesuffix('index.html') if rel.endswith('index.html') else rel)


def check_seo(pages, check):
    seen = {'title': {}, 'description': {}}
    checked = 0
    for path, page in sorted(pages.items()):
        if path == '/404.html' or page.is_redirect:
            continue
        checked += 1
        for field, limit, values in (('title', 60, page.titles), ('description', 155, page.descriptions)):
            check(len(values) == 1, f'{path}: SEO expected one {field}, found {len(values)}')
            if len(values) != 1:
                continue
            text = values[0].strip()
            check(bool(text), f'{path}: SEO {field} is empty')
            if not text:
                continue
            check(len(text) <= limit, f'{path}: SEO {field} is {len(text)} characters (maximum {limit})')
            key = ' '.join(text.split()).casefold()
            previous = seen[field].setdefault(key, path)
            check(previous == path, f'{path}: SEO duplicate {field} (also on {previous})')
    check(checked > 0, 'SEO: no content HTML pages found')
    return checked


def check_search_index(root, article_paths, check):
    bundle = root / 'pagefind'
    check((bundle / 'pagefind.js').is_file(), 'Search: missing Pagefind module')
    try:
        manifest = json.loads((bundle / 'pagefind-entry.json').read_text())
        check(sum(lang['page_count'] for lang in manifest['languages'].values()) == len(article_paths),
              'Search: manifest count differs from the published article count')
        # The locked Pagefind build writes a gzipped JSON with a format marker fragment per article.
        fragments = []
        for file in (bundle / 'fragment').glob('*.pf_fragment'):
            data = gzip.decompress(file.read_bytes())
            if not data.startswith(b'pagefind_dcd'):
                raise ValueError(f'unknown fragment format: {file.name}')
            fragment = json.loads(data.removeprefix(b'pagefind_dcd'))
            check(bool(fragment.get('meta', {}).get('title')), f'Search: missing title in {file.name}')
            fragments.append(fragment['url'])
        check(sorted(fragments) == sorted(article_paths), 'Search: indexed URLs differ from published article routes')
    except (OSError, KeyError, TypeError, ValueError) as exc:
        check(False, f'Search: cannot read Pagefind index: {exc}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output_dir', nargs='?', default='public', type=Path)
    parser.add_argument('--draft-output', type=Path)
    parser.add_argument('--require-search', action='store_true', help='Require and verify the built Pagefind index')
    args = parser.parse_args()
    root = args.output_dir
    ad_placeholders = bool(re.search(r"(?m)^[ \t]*showAdPlaceholders[ \t]*=[ \t]*true[ \t]*(?:#.*)?$", Path("hugo.toml").read_text()))
    pages = {}
    errors = []
    checks = 0
    for file in sorted(root.rglob('*.html')):
        if route(file, root) in VERIFY_FILES:
            continue
        page = Page()
        with file.open(encoding='utf-8') as markup:
            page.feed(markup.read())
            page.close()
        pages[route(file, root)] = page
    files = {route(file, root): file for file in root.rglob('*') if file.is_file()}

    def check(ok, message):
        nonlocal checks
        checks += 1
        if not ok:
            errors.append(message)

    def check_cases(case_pages):
        prior_sentences = {}
        for path, case in sorted(case_pages.items()):
            if path == '/scams/example-draft/' or not CASE_ROUTE.fullmatch(path):
                continue
            word_count = len(WORD.findall(''.join(case.case_copy)))
            check(450 <= word_count <= 700, f'{path}: case body must be 450-700 words (found {word_count})')
            print(f'{path} {word_count} words (case body and FAQ; excludes verdict, glance, identifiers, related, sources)')
            for sentence in sorted(case_sentences(case.case_copy)):
                previous = prior_sentences.setdefault(sentence, path)
                if previous != path:
                    check(False, f'{previous} and {path}: duplicate case sentence with {len(sentence)} words: {" ".join(sentence)}')

    seo_pages = check_seo(pages, check)
    # Hugo aliases are redirect documents, not content pages or sitemap entries.
    pages = {path: page for path, page in pages.items() if not page.is_redirect}
    required = REQUIRED | VERIFY_FILES
    check(required <= files.keys(), f'Missing required output: {required - files.keys()}')
    if required - files.keys():
        raise SystemExit(errors[-1])
    check('Sitemap: ' + BASE + '/sitemap.xml' in files['/robots.txt'].read_text(), 'robots.txt sitemap missing')
    expected = b'google.com, pub-6092071115962598, DIRECT, f08c47fec0942fa0\n'
    check(Path('ads.txt').read_bytes() == Path('static/ads.txt').read_bytes() == files['/ads.txt'].read_bytes() == expected, 'ads.txt differs')
    check('/scams/example-draft/' not in pages, 'draft leaked to production')
    for verifier in VERIFY_FILES:
        check(files[verifier].read_bytes() == (Path('static') / verifier[1:]).read_bytes(), f'{verifier}: verification bytes differ')
    check(files['/googleb403ab28aa8c2b3e.html'].read_bytes().strip() == b'google-site-verification: googleb403ab28aa8c2b3e.html', 'Wrong Google verifier')
    check(ElementTree.parse(files['/BingSiteAuth.xml']).findtext('user') == 'C700C425CF72489967E11AE748672D10', 'Wrong Bing verifier')
    check(not Path('CNAME').exists() and '/CNAME' not in files, 'CNAME must not exist')
    link_count = 0
    article_paths = set()
    guides = 0
    cashback = 0
    for path, page in pages.items():
        check(page.footer_links.count('/affiliate-disclosure/') == 1, f'{path}: affiliate disclosure missing from footer')
        check(path in {'/', '/404.html'} or re.fullmatch(r'/(?:[a-z0-9-]+/)+', path), f'Invalid HTML route: {path}')
        canonical = BASE + CANONICAL_OVERRIDES.get(path, path)
        check(page.lang == 'en-US' and page.canonical == canonical, f'{path}: incorrect language or canonical')
        check(all(page.meta.get(key) for key in ('description','og:title','og:description','og:type','og:image','og:image:alt')), f'{path}: metadata missing')
        check(page.meta.get('twitter:card') == 'summary_large_image', f'{path}: Twitter card missing')
        check(page.meta.get('og:url') == canonical and page.meta.get('og:locale') == 'en_US', f'{path}: OG url/locale differs')
        check(urlsplit(page.meta.get('og:image', '')).path in files, f'{path}: OG image missing')
        schema = {node['@type']: node for item in page.schemas for node in json.loads(item)['@graph']}
        check({'Organization','BreadcrumbList'} <= schema.keys(), f'{path}: Organization or BreadcrumbList missing')
        is_article = path != '/cashback/region/' and path.count('/') == 3 and path.startswith(('/guides/','/cashback/','/scams/'))
        indexed_article = is_article or bool(CHECK_ROUTE.fullmatch(path))
        if indexed_article:
            article_paths.add(path)
            author = schema.get('Article', {}).get('author', {})
            check(author.get('@type') == 'Person' and author.get('name') == 'Rob' and
                  author.get('url') == BASE + '/authors/rob/' and author.get('@id') == BASE + '/authors/rob/#person', f'{path}: invalid article author')
            check('/authors/rob/' in page.main_links, f'{path}: byline must link to author profile')
        if path == '/authors/rob/':
            person = schema.get('ProfilePage', {}).get('mainEntity', {})
            check(person.get('@type') == 'Person' and person.get('@id') == BASE + path + '#person' and
                  person.get('name') == 'Rob' and 'person' in page.ids, f'{path}: invalid author profile')
        check(page.search_bodies == int(indexed_article), f'{path}: incorrect search index opt-in')
        expected_scripts = ('analytics', 'menu', 'feedback')
        if path in {'/', '/scams/'}:
            expected_scripts += ('archive-search',)
            check({'site-search', 'search-term'} <= page.ids, f'{path}: article search form missing')
        if 'contents' in page.ids:
            expected_scripts += ('article-toc',)
        if ad_placeholders and is_article:
            expected_scripts += ('ad-slots',)
        for script_name in expected_scripts:
            pattern = rf'/js/{script_name}\.min\.[a-f0-9]+\.js'
            scripts = [(script, in_head) for script, in_head in page.scripts
                       if re.fullmatch(pattern, script.get('src', ''))]
            check(len(scripts) == 1, f'{path}: expected one local {script_name} controller')
            for script, in_head in scripts:
                script_file = files.get(script['src'])
                check(in_head and 'defer' in script and script_file, f'{path}: {script_name} must be deferred from head and local')
                if script_file:
                    digest = hashlib.sha256(script_file.read_bytes()).digest()
                    integrity = 'sha256-' + base64.b64encode(digest).decode('ascii')
                    check(script.get('integrity') == integrity and script['src'].endswith(digest.hex() + '.js'),
                          f'{path}: {script_name} fingerprint or integrity mismatch')
                    if script_name == 'analytics':
                        content = script_file.read_text()
                        check(all(phrase in content for phrase in ('https://www.googletagmanager.com/gtag/js?id=', 'allow_google_signals', 'ad_personalization', 'analytics_storage')), f'{path}: analytics controller options missing')
                    if script_name == 'ad-slots':
                        check(BASE in script_file.read_text(), f'{path}: slot controller must target production origin')
        check(len(page.scripts) == len(expected_scripts), f'{path}: unexpected script')
        page_markup = files[path].read_text()
        if indexed_article:
            check(all(label in page_markup for label in ('data-article-byline', 'First published:', 'Updated:')), f'{path}: incomplete visible byline')
        check('data-analytics-settings=' + MEASUREMENT_ID in page_markup and all(marker in page_markup for marker in ('data-analytics-control', 'data-analytics-off', 'data-analytics-decline', 'data-analytics-allow', 'data-analytics-dismiss')),
              f'{path}: consent UI or measurement ID missing')
        check('feedback-dialog' in page.ids and 'feedback-message' in page.ids and 'feedback-email' in page.ids,
              f'{path}: feedback form markup missing')
        check('adsbygoogle.js' not in page_markup and 'www.googletagmanager.com' not in page_markup, f'{path}: tag must not load directly in page markup')
        check(page.ad_template_count == (3 if ad_placeholders and is_article else 0), f'{path}: unexpected inert slot templates')
        if is_article:
            article = schema.get('Article', {})
            check(all(re.fullmatch(r'\d{4}-\d{2}-\d{2}', article.get(key,'')) for key in ('datePublished','dateModified')), f'{path}: article dates missing')
            if ad_placeholders:
                # A case verdict is in the header, not in the article paragraph count.
                intro_paragraphs = 1 if path.startswith('/scams/') else 2
                check(len(page.ad_slots) == 3 and 'ad-inline' in page.ad_slots[0][0] and page.ad_slots[0][1] == intro_paragraphs, f'{path}: incorrect ad placeholders')
                check(all(slot[2] for slot in page.ad_slots), f'{path}: slot markup must remain inert until the origin check')
            else:
                check(not page.ad_slots, f'{path}: ad placeholders must be absent while disabled')
            check(page.correction and '/contact/' in page.links, f'{path}: correction link missing')
            if path.startswith('/guides/'):
                guides += 1
                check(1200 <= len(page.body_words) <= 2000, f'{path}: word count outside 1200–2000')
            if path.startswith('/cashback/'):
                cashback += 1
                external = [link for link in page.links if urlsplit(link).netloc and urlsplit(link).netloc != 'perkgo.github.io']
                if path in CASHBACK_EXPANSION:
                    rules = CASHBACK_EXPANSION[path]
                    check(all(urlsplit(link).scheme == 'https' and urlsplit(link).netloc in rules['sources']
                              for link in external), f'{path}: non-official outbound source')
                    check(700 <= len(page.body_words) <= 1200, f'{path}: word count outside 700–1200')
                    check(page.disclosures == [DISCLOSURE], f'{path}: disclosure differs or repeats')
                    check(len(page.referrals) == 1 and all(
                          link == REFERRAL_URLS[rules['region']] and rel == {'sponsored', 'nofollow'}
                          and 'button' in classes and section == 'step-1-sign-up'
                          for link, rel, classes, section in page.referrals), f'{path}: incorrect referral link')
                    related = (set(CASHBACK_EXPANSION) - {path}) | {
                        '/cashback/topcashback-missing-cashback-claim/',
                        '/cashback/topcashback-payout-methods-times/',
                    }
                    check(related <= set(page.links), f'{path}: related cashback links missing')
                else:
                    check(all(link.startswith('https://www.topcashback.com/help/') for link in external), f'{path}: non-official outbound source')
            if not path.startswith('/scams/'):
                print(f'{path} {len(page.body_words)} words (body including subheads, excluding source list)')
            else:
                faq = schema.get('FAQPage', {}).get('mainEntity', [])
                check(2 <= len(faq) <= 3 and all(q.get('@type') == 'Question' and q.get('name') and q.get('acceptedAnswer', {}).get('text') for q in faq), f'{path}: FAQPage schema missing or invalid')
        elif CHECK_ROUTE.fullmatch(path):
            verdicts = page.check_verdicts
            verdict_label = CHECK_VERDICTS.get(verdicts[0], '') if len(verdicts) == 1 else ''
            check(verdict_label and verdict_label in ''.join(page.check_verdict_text or []),
                  f'{path}: expected one rendered verdict box with an approved label')
            official = set()
            for link in page.check_sources:
                url = urlsplit(link)
                if url.scheme == 'https' and url.netloc in CHECK_OFFICIAL_HOSTS.get(path, set()):
                    official.add((url.netloc.removeprefix('www.'), url.path.rstrip('/')))
                else:
                    check(False, f'{path}: official source host is not approved: {link}')
            check(len(official) >= 2, f'{path}: expected at least two distinct official sources')
            check(900 <= len(page.body_words) <= 1400, f'{path}: word count outside 900-1400')
            check(not page.referrals and not page.ad_slots, f'{path}: platform checks must not contain referrals or ad slots')
            check(page.correction and {'/contact/', '/report/'} <= set(page.links), f'{path}: correction or report link missing')
            info = schema.get('Article', {})
            check(page.meta.get('og:type') == 'article' and all(re.fullmatch(r'\d{4}-\d{2}-\d{2}', info.get(key, ''))
                  for key in ('datePublished', 'dateModified')), f'{path}: article metadata or dates missing')
            faq = schema.get('FAQPage', {}).get('mainEntity', [])
            check(3 <= len(faq) <= 4 and all(q.get('@type') == 'Question' and q.get('name') and q.get('acceptedAnswer', {}).get('text')
                  for q in faq), f'{path}: FAQPage schema missing or invalid')
            print(f'{path} {len(page.body_words)} words; {len(official)} official sources')
        else:
            check(not page.ad_slots, f'{path}: ad space outside article')
        for link in page.links:
            parts = urlsplit(urljoin(BASE + path, link))
            if parts.netloc != 'perkgo.github.io':
                continue
            target, fragment = unquote(parts.path), unquote(parts.fragment)
            link_count += 1
            check(target in files, f'{path}: broken internal link {link}')
            check(target not in CANONICAL_OVERRIDES or link.startswith('#'), f'{path}: use the primary URL instead of {link}')
            if fragment and target in pages:
                check(fragment in pages[target].ids, f'{path}: broken fragment {link}')
    check(guides >= 5 and cashback >= 2, 'First content batch is incomplete')
    sitemap_xml = ElementTree.parse(files['/sitemap.xml'])
    sitemap = {e.text for e in sitemap_xml.findall('.//{*}loc')}
    lastmods = [e.text or '' for e in sitemap_xml.findall('.//{*}lastmod')]
    check(bool(lastmods), 'Sitemap lastmod values missing')
    for lastmod in lastmods:
        try:
            stamp = datetime.fromisoformat(lastmod)
            valid = stamp.tzinfo is not None and stamp.isoformat(timespec='seconds') == lastmod
        except ValueError:
            valid = False
        check(valid, f'Sitemap invalid W3C timestamp {lastmod!r}')
    indexable = pages.keys() - CANONICAL_OVERRIDES.keys() - {'/404.html'}
    check({BASE + path for path in indexable} == sitemap, 'Sitemap does not match the canonical public HTML routes')
    for duplicate, primary in CANONICAL_OVERRIDES.items():
        check(duplicate in pages, f'{duplicate}: retained route must serve HTML, not a redirect')
        check(primary in indexable, f'{primary}: primary route must be indexable')
        if duplicate in pages and primary in pages:
            check('noindex' not in pages[duplicate].meta.get('robots', '').lower(),
                  f'{duplicate}: consolidation must use canonical, not noindex')
            primary_cases = [link for link in pages[primary].main_links if CASE_ROUTE.fullmatch(link)]
            retained_cases = [link for link in pages[duplicate].main_links if CASE_ROUTE.fullmatch(link)]
            check(bool(primary_cases) and retained_cases == primary_cases,
                  f'{duplicate}: case list differs from {primary}; review whether these should still consolidate')
            check(primary in pages[duplicate].main_links, f'{duplicate}: link to primary route missing')
            check(primary in pages['/scam-type/'].main_links, f'/scam-type/: link to {primary} missing')
    for path, file in files.items():
        if file.suffix in {'.html','.xml','.txt','.css','.svg'}:
            check(not any(value in file.read_text().lower() for value in LEGACY), f'{path}: legacy site marker')
    check_cases(pages)
    if args.require_search:
        check_search_index(root, article_paths, check)
    if args.draft_output:
        draft_pages = {}
        for file in (args.draft_output / 'scams').glob('*/index.html'):
            case = Page()
            case.feed(file.read_text())
            draft_pages[route(file, args.draft_output)] = case
        check({path for path in pages if CASE_ROUTE.fullmatch(path)} <= draft_pages.keys(), 'Draft build is missing production cases')
        check(all(case.search_bodies == int(path in article_paths) for path, case in draft_pages.items()),
              'Search: a draft case leaked into the index scope')
        print('Checking full archive including drafts:')
        check_cases(draft_pages)
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        raise SystemExit(1)
    print(f'PASS: SEO metadata on {seo_pages} content HTML pages')
    print(f'PASS: {len(pages)} HTML pages, {link_count} internal reference occurrences, {checks} checks')


if __name__ == '__main__':
    main()
