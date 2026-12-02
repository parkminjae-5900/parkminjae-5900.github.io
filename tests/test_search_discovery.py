import json
import re
import sys
import unittest
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from search_discovery import PROVINCES, APP
from funeral_hall_photos import load_inputs

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.hrefs=[]; self.ids=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'href' in d:self.hrefs.append(d['href'])
        if 'id' in d:self.ids.append(d['id'])

class DiscoveryTests(unittest.TestCase):
    def test_static_coverage(self):
        seen=[]; burial_seen=[]
        sitemap=(ROOT/'sitemap.xml').read_text(encoding='utf-8')
        for kind, attribute, collected in [('funeral-halls/provinces','data-facility-id',seen),('burial-places','data-burial-id',burial_seen)]:
            for slug in PROVINCES.values():
                path=f'{kind}/{slug}.html'; source=(ROOT/path).read_text(encoding='utf-8')
                self.assertIn('https://www.dahamsangjo.co.kr/'+path,sitemap)
                self.assertNotIn('noindex',source)
                self.assertEqual(source.count('<h1>'),1)
                self.assertIn(APP,source)
                collected.extend(re.findall(attribute+'="([^"]+)"',source))
                parser=Links();parser.feed(source)
                self.assertEqual(len(parser.ids),len(set(parser.ids)))
                for href in parser.hrefs:
                    if href.startswith('#'):self.assertIn(href[1:],parser.ids)
                    if href.startswith('/'):
                        target=ROOT/unquote(urlsplit(href).path.lstrip('/'))
                        self.assertTrue(target.exists(),href)
                for schema in re.findall(r'<script type="application/ld\+json">(.*?)</script>',source,re.S):
                    graph=json.loads(schema)['@graph']
                    for entry in graph:
                        if entry['@type']=='ItemList':
                            for item in entry['itemListElement']:
                                self.assertIn(item['url'].split('#')[-1],parser.ids)
        raw,records,ev,pages,holds=load_inputs(ROOT)
        self.assertEqual(set(seen),set(records));self.assertEqual(len(seen),len(records))
        dataset=json.loads((ROOT/'data/burial-discovery.json').read_text(encoding='utf-8'))
        self.assertEqual(set(burial_seen),{r['id'] for r in dataset['items']})
        self.assertEqual(len(burial_seen),len(dataset['items']))

    def test_noindex_preserved(self):
        reviews=json.loads((ROOT/'data/funeral-hall-content-reviews.json').read_text(encoding='utf-8'))
        for entry in reviews['entries']:
            if not entry.get('index_candidate'):
                self.assertIn('noindex',(ROOT/entry['page']).read_text(encoding='utf-8'))

if __name__=='__main__':unittest.main()
