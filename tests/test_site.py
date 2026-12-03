import unittest
from pathlib import Path
from html.parser import HTMLParser
import json
import xml.etree.ElementTree as ET
from scripts.refresh_bibliography import merge, render
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=set(); self.links=[]; self.canonical=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        if tag=='a': self.links.append(a.get('href',''))
        if tag=='link' and a.get('rel')=='canonical': self.canonical=a.get('href')
class SiteTests(unittest.TestCase):
    def test_ads(self):
        self.assertEqual((ROOT/'app-ads.txt').read_bytes(),b'google.com, pub-1349021183742894, DIRECT, f08c47fec0942fa0\n')
    def test_pages(self):
        for path in ['', 'research/', 'phd/', 'publications/', 'teaching/', 'leadership/', 'service/', 'about/']:
            with self.subTest(path=path):
                source=(ROOT/path/'index.html').read_text(); p=Page(); p.feed(source)
                self.assertEqual(p.canonical,'https://jbourcie.github.io/'+path)
                self.assertIn('/baskwave.studio/',p.links)
                for link in p.links:
                    if link.startswith('#'): self.assertIn(link[1:],p.ids)
                    elif link.startswith('/') and link!='/baskwave.studio/':
                        self.assertTrue((ROOT/link.strip('/')/'index.html').is_file(),link)
                self.assertNotIn('http-equiv="refresh"',source)
        self.assertTrue((ROOT/'assets/site.css').is_file())
        source=(ROOT/'index.html').read_text()
        json.loads(source.split('<script type="application/ld+json">')[1].split('</script>')[0])
    def test_sitemap(self):
        root=ET.parse(ROOT/'sitemap.xml').getroot()
        self.assertEqual(len(root.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')),8)
        self.assertIn('https://jbourcie.github.io/sitemap.xml',(ROOT/'robots.txt').read_text())
    def test_dedup(self):
        a={"title":"Test","doi":"10.1/test","year":2024,"source":"HAL"}
        b={"title":"Other","doi":"https://doi.org/10.1/TEST","year":2024}
        self.assertEqual(merge([a,b]),[a])
        self.assertIn('&lt;script&gt;',render([{"title":"<script>","year":2024}]))
if __name__=='__main__': unittest.main()
