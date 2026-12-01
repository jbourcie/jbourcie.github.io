import unittest
from pathlib import Path
from html.parser import HTMLParser
import json
import xml.etree.ElementTree as ET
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
    def test_home(self):
        html=(ROOT/'index.html').read_text(); p=Page(); p.feed(html)
        self.assertNotIn('http-equiv="refresh"',html)
        self.assertIn('/baskwave.studio/',p.links)
        self.assertEqual(p.canonical,'https://jbourcie.github.io/')
        for link in p.links:
            if link.startswith('#'): self.assertIn(link[1:],p.ids)
        self.assertTrue((ROOT/'assets/site.css').is_file())
        json.loads(html.split('<script type="application/ld+json">')[1].split('</script>')[0])
    def test_sitemap(self):
        root=ET.parse(ROOT/'sitemap.xml').getroot()
        self.assertEqual(root.find('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc').text,'https://jbourcie.github.io/')
        self.assertIn('https://jbourcie.github.io/sitemap.xml',(ROOT/'robots.txt').read_text())
if __name__=='__main__': unittest.main()
