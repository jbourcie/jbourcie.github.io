import hashlib
import html
import json
import subprocess
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from scripts.build_site import route
from scripts.localization import localize_html
from scripts.refresh_bibliography import citation_id, title_key

ROOT = Path(__file__).resolve().parents[1]
PAGES = json.loads((ROOT / 'data/pages.json').read_text())
SLUGS = [p['slug'] for p in PAGES]
NAV_SLUGS = [p['slug'] for p in sorted((p for p in PAGES if 'nav_order' in p), key=lambda p: p['nav_order'])]
PARENTS = {p['slug']: p['nav_parent'] for p in PAGES if 'nav_parent' in p}
PATHS = [route(slug, lang).strip('/') for lang in ['en', 'fr'] for slug in SLUGS]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.assets = []
        self.canonical = None
        self.current = []
        self.h1 = 0
        self.images = []
        self.description = ''
        self.lang = ''
        self.alternates = {}
        self.language_links = {}
        self.citations = []
        self.citation_groups = []
        self.in_bibliography = False
        self.in_language_nav = False
        self.in_main_nav = False
        self.nav_links = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'html':
            self.lang = a.get('lang')
        if tag == 'nav':
            self.in_language_nav = a.get('class') == 'language-nav'
            self.in_main_nav = a.get('class') == 'main-nav'
        if tag == 'a':
            self.links.append(a.get('href', ''))
            if self.in_language_nav:
                self.language_links[a.get('hreflang')] = a.get('href')
            if self.in_main_nav:
                self.nav_links.append(a.get('href'))
                if a.get('aria-current') in ('page', 'location'):
                    self.current.append(a.get('href'))
        if tag == 'ol' and a.get('class') == 'bibliography':
            self.citation_groups.append([])
            self.in_bibliography = True
        if tag == 'li' and 'data-citation' in a:
            self.citations.append(a['data-citation'])
            if self.in_bibliography:
                self.citation_groups[-1].append(a['data-citation'])
        if tag == 'h1':
            self.h1 += 1
        if tag == 'img':
            self.images.append(a)
            self.assets.append(a['src'])
        if tag == 'link':
            if a.get('rel') == 'canonical':
                self.canonical = a.get('href')
            elif a.get('rel') == 'alternate':
                self.alternates[a['hreflang']] = a['href']
            else:
                self.assets.append(a.get('href', ''))
        if tag == 'meta' and a.get('name') == 'description':
            self.description = a.get('content')

    def handle_endtag(self, tag):
        if tag == 'nav':
            self.in_language_nav = self.in_main_nav = False
        if tag == 'ol':
            self.in_bibliography = False


def parse(path):
    page = Page()
    page.feed(path.read_text())
    return page


class SiteTests(unittest.TestCase):
    def test_ads_and_original_assets(self):
        self.assertEqual(hashlib.sha256((ROOT / 'app-ads.txt').read_bytes()).hexdigest(), '92771cbe86a8a453d504ced661d38c415a9197d2eeea5969c9bf9da357ec3ead')
        for asset in json.loads((ROOT / 'data/asset-sources.json').read_text()):
            self.assertEqual(hashlib.sha256((ROOT / asset['file']).read_bytes()).hexdigest(), asset['sha256'])

    def test_all_pages_and_links(self):
        for path in PATHS:
            with self.subTest(path=path):
                file = ROOT / path / 'index.html'
                p = parse(file)
                url = '/' + (path + '/' if path else '')
                lang = 'fr' if path.startswith('fr') else 'en'
                self.assertEqual(p.canonical, 'https://jbourcie.github.io' + url)
                slug = path.removeprefix('fr/').strip('/') if path != 'fr' else ''
                self.assertEqual(p.current, [route(PARENTS.get(slug, slug), lang)])
                self.assertEqual(p.h1, 1)
                self.assertEqual(len(p.ids), len(set(p.ids)))
                self.assertTrue(p.description)
                self.assertEqual(p.lang, lang)
                self.assertIn('/baskwave.studio/', p.links)
                self.assertEqual(p.nav_links, [route(slug, lang) for slug in NAV_SLUGS])
                for link in p.links:
                    link_url = urlsplit(link)
                    if link.startswith('#'):
                        self.assertIn(link_url.fragment, p.ids)
                    elif link.startswith('/') and link_url.path != '/baskwave.studio/':
                        target = ROOT / link_url.path.strip('/')
                        target = target if target.suffix == '.bib' else target / 'index.html'
                        self.assertTrue(target.is_file(), link)
                        if link_url.fragment:
                            self.assertIn(link_url.fragment, parse(target).ids, link)
                for asset in p.assets:
                    self.assertTrue(asset.startswith('/'), asset)
                    self.assertTrue((ROOT / asset.lstrip('/')).is_file(), asset)
                for image in p.images:
                    for attr in ['alt', 'width', 'height']:
                        self.assertTrue(image.get(attr), image)

    def test_reciprocal_language_switch_and_hreflang(self):
        for slug in SLUGS:
            for lang in ['en', 'fr']:
                p = parse(ROOT / route(slug, lang).strip('/') / 'index.html')
                self.assertEqual(p.language_links, {code: route(slug, code) for code in ['en', 'fr']})
                self.assertEqual(p.alternates, {code: 'https://jbourcie.github.io' + route(slug, 'en' if code == 'x-default' else code) for code in ['en', 'fr', 'x-default']})

    def test_bilingual_profile_data(self):
        for lang in ['en', 'fr']:
            source = (ROOT / route(lang=lang).strip('/') / 'index.html').read_text()
            profile = json.loads(source.split('<script type="application/ld+json">')[1].split('</script>')[0])
            self.assertEqual(profile['mainEntity']['name'], 'Johann Bourcier')
            self.assertEqual(profile['inLanguage'], lang)
            self.assertEqual(profile['url'], 'https://jbourcie.github.io' + route(lang=lang))

    def test_sitemap(self):
        root = ET.parse(ROOT / 'sitemap.xml').getroot()
        entries = root.findall('{http://www.sitemaps.org/schemas/sitemap/0.9}url')
        self.assertEqual(len(entries), len(PATHS))
        urls = [e.find('{http://www.sitemaps.org/schemas/sitemap/0.9}loc').text for e in entries]
        self.assertEqual(set(urls), {'https://jbourcie.github.io/' + (p + '/' if p else '') for p in PATHS})
        for e in entries:
            self.assertEqual({a.attrib['hreflang'] for a in e.findall('{http://www.w3.org/1999/xhtml}link')}, {'en', 'fr', 'x-default'})
        self.assertIn('https://jbourcie.github.io/sitemap.xml', (ROOT / 'robots.txt').read_text())

    def test_generated_files_current(self):
        subprocess.run(['python3', 'scripts/build_site.py', '--check'], cwd=ROOT, check=True)

    def test_shared_bibliography_and_exports(self):
        selected = json.loads((ROOT / 'data/selected-publications.json').read_text())
        for slug, count in [('', 6), ('publications', 10)]:
            en = parse(ROOT / route(slug).strip('/') / 'index.html')
            fr = parse(ROOT / route(slug, 'fr').strip('/') / 'index.html')
            self.assertEqual(en.citations, fr.citations)
            self.assertEqual(len(en.citation_groups[0]), count)
            self.assertEqual(len(en.citations), len(set(en.citations)))
        for lang in ['en', 'fr']:
            source = (ROOT / route('publications', lang).strip('/') / 'index.html').read_text()
            for r in selected:
                self.assertEqual(source.count('>' + html.escape(r['title'], quote=True) + '.</span>'), 1)
                export = (ROOT / 'publications/bibtex' / (citation_id(r) + '.bib')).read_text()
                self.assertIn('doi = {' + r['doi'].lower() + '}', export)
                for name in ['Johann Bourcier', 'Johan Bourcier']:
                    if name in r['authors']:
                        self.assertIn('<strong>' + name + '</strong>', source)

    def test_no_silent_fallback_for_untranslated_prose(self):
        with self.assertRaisesRegex(ValueError, 'Missing French translation'):
            localize_html('<p>A new paragraph without a translation</p>', 'fr', {})
        self.assertEqual(localize_html('<p>Research &amp; education</p>', 'fr', {'Research & education': 'Recherche et formation'}), '<p>Recherche et formation</p>')

    def test_verified_project_structure(self):
        projects = json.loads((ROOT / 'data/projects.json').read_text())
        self.assertEqual(len(projects['historical']), 9)
        self.assertEqual([r['name'] for r in projects['featured']['doctoral']], ['Jad El Khazzaka', 'Adam Dhainy'])
        for r in projects['historical']:
            self.assertTrue(r['url'].startswith('https://'))
            self.assertTrue(r['context']['fr'])
        en = (ROOT / 'research/index.html').read_text()
        fr = (ROOT / 'fr/research/index.html').read_text()
        for source in [en, fr]:
            self.assertIn('Interface for Hybridization(s)', source)
            self.assertIn('PC2 — DTCOMPOSE', source)
            self.assertIn('https://verdinum.com/', source)
            self.assertIn('https://docs.hydromodpy.fr/main/', source)


if __name__ == '__main__':
    unittest.main()
