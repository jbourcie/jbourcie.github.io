import hashlib
import json
import subprocess
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PATHS = ['', 'research/', 'phd/', 'publications/', 'teaching/', 'leadership/', 'service/', 'about/']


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

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a':
            self.links.append(a.get('href', ''))
            if a.get('aria-current') == 'page':
                self.current.append(a.get('href'))
        if tag == 'h1':
            self.h1 += 1
        if tag == 'img':
            self.images.append(a)
            self.assets.append(a['src'])
        if tag == 'link':
            if a.get('rel') == 'canonical':
                self.canonical = a.get('href')
            else:
                self.assets.append(a.get('href', ''))
        if tag == 'meta' and a.get('name') == 'description':
            self.description = a.get('content')


def parse(path):
    page = Page()
    page.feed(path.read_text())
    return page


class SiteTests(unittest.TestCase):
    def test_ads(self):
        self.assertEqual(hashlib.sha256((ROOT / 'app-ads.txt').read_bytes()).hexdigest(), '92771cbe86a8a453d504ced661d38c415a9197d2eeea5969c9bf9da357ec3ead')

    def test_pages(self):
        for path in PATHS:
            with self.subTest(path=path):
                file = ROOT / path / 'index.html'
                p = parse(file)
                self.assertEqual(p.canonical, 'https://jbourcie.github.io/' + path)
                self.assertEqual(p.current, ['/' + path])
                self.assertEqual(p.h1, 1)
                self.assertEqual(len(p.ids), len(set(p.ids)))
                self.assertTrue(p.description)
                self.assertIn('/baskwave.studio/', p.links)
                self.assertIn('lang="en"', file.read_text())
                for link in p.links:
                    url = urlsplit(link)
                    if link.startswith('#'):
                        self.assertIn(url.fragment, p.ids)
                    elif link.startswith('/') and url.path != '/baskwave.studio/':
                        target = ROOT / url.path.strip('/') / 'index.html'
                        self.assertTrue(target.is_file(), link)
                        if url.fragment:
                            self.assertIn(url.fragment, parse(target).ids, link)
                for asset in p.assets:
                    self.assertTrue(asset.startswith('/'), asset)
                    self.assertTrue((ROOT / asset.lstrip('/')).is_file(), asset)
                for image in p.images:
                    for attr in ['alt', 'width', 'height']:
                        self.assertTrue(image.get(attr), image)
        profile = json.loads((ROOT / 'index.html').read_text().split('<script type="application/ld+json">')[1].split('</script>')[0])
        self.assertEqual(profile['mainEntity']['name'], 'Johann Bourcier')
        self.assertIn('lang="fr"', (ROOT / 'about/index.html').read_text())

    def test_sitemap(self):
        root = ET.parse(ROOT / 'sitemap.xml').getroot()
        urls = [e.text for e in root.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertEqual(set(urls), {'https://jbourcie.github.io/' + p for p in PATHS})
        self.assertIn('https://jbourcie.github.io/sitemap.xml', (ROOT / 'robots.txt').read_text())

    def test_generated_files_current(self):
        subprocess.run(['python3', 'scripts/build_site.py', '--check'], cwd=ROOT, check=True)

    def test_unique_bibliography(self):
        source = (ROOT / 'publications/index.html').read_text()
        titles = [r['title'] for r in json.loads((ROOT / 'data/selected-publications.json').read_text())]
        import html
        for title in titles:
            self.assertEqual(source.count('>' + html.escape(title, quote=True) + '</a>'), 1, title)


if __name__ == '__main__':
    unittest.main()
