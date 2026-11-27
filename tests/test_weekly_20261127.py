"""November 27 source coverage and immutable-history release contract."""
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = '009d6f42412255bddb4d5e6f7f62df1c3ea07d37'
KEY = '2026-11-27'


class November27Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT/'editions.json').read_text())
        cls.edition = next(e for e in cls.data if e['end'] == KEY)

    def test_history_unchanged_except_navigation(self):
        old = json.loads(subprocess.check_output(['git','show',BASE+':editions.json'],cwd=ROOT,text=True))
        self.assertEqual([e for e in self.data if e['end'] < KEY], old)
        strip_nav = lambda text: re.sub(r'<nav aria-label="Weekly editions">.*?</nav>','',text,flags=re.S)
        for e in old:
            name = f'editions/{e["end"]}/index.html'
            before = subprocess.check_output(['git','show',BASE+':'+name],cwd=ROOT,text=True)
            self.assertEqual(strip_nav(before),strip_nav((ROOT/name).read_text()))

    def test_partial_coverage_and_bounded_copy(self):
        e = self.edition
        self.assertEqual((e['start'],e['status'],e['sourceCount'],len(e['cards'])),('2026-11-21','partial',2,5))
        self.assertEqual(e['cutoff'],'2026-11-27T23:11:25+01:00')
        self.assertIn('November 21–24 are not covered',e['coverage'])
        self.assertIn('Shipping & Handling editorial special',e['coverage'])
        self.assertEqual(len({c['title'] for c in e['cards']}),5)
        urls = {c['url'] for c in e['cards']}
        self.assertEqual(urls,{'https://www.morningbrew.com/issues/another-one','https://www.morningbrew.com/issues/shipping-and-handling-brew'})
        for c in e['cards']:
            self.assertEqual(c['duration'],'Read time not supplied')
            self.assertLessEqual(len(c['summary'].split()),55)
        self.assertIn('not yet an implemented increase',e['cards'][0]['summary'])
        self.assertIn('not a completed takeover',e['cards'][2]['summary'])
        self.assertIn('forecast rather than realised revenue',e['cards'][3]['summary'])

    def test_disclosure_and_manifest_totals(self):
        page = (ROOT/f'editions/{KEY}/index.html').read_text()
        for text in ('Partial · Week-to-date','2 source issues considered','based only on newsletter email bodies','HTTP 403'):
            self.assertIn(text,page)
        covered = [e for e in self.data if e['end'] <= KEY]
        self.assertEqual((len(covered),sum(e['sourceCount'] for e in covered),sum(len(e['cards']) for e in covered)),(14,57,73))


if __name__ == '__main__':
    unittest.main()
