"""December 11 release: bounded newsletter coverage, immutable archives."""
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = 'c8143c15996115a20ededa0496026107066ea2cd'
KEY = '2026-12-11'

class December11Edition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT/'editions.json').read_text())
        cls.edition = next(e for e in cls.data if e['end'] == KEY)

    def test_preserve_history(self):
        before = json.loads(subprocess.check_output(['git','show',BASE+':editions.json'], cwd=ROOT, text=True))
        self.assertEqual([e for e in self.data if e['end'] < KEY], before)
        strip = lambda s: re.sub(r'<nav aria-label="Weekly editions">.*?</nav>', '', s, flags=re.S)
        for e in before:
            path = f'editions/{e["end"]}/index.html'
            self.assertEqual(strip((ROOT/path).read_text()), strip(subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)))

    def test_source_accounting_and_cutoff(self):
        e = self.edition
        self.assertEqual((e['start'],e['status'],e['sourceCount'],len(e['cards'])), ('2026-12-05','partial',2,5))
        self.assertEqual(e['cutoff'], '2026-12-11T23:10:48+01:00')
        self.assertIn('December 5–6 and December 8–10 are not covered', e['coverage'])
        covered = [e for e in self.data if e['end'] <= KEY]
        self.assertEqual((len(covered),sum(e['sourceCount'] for e in covered),sum(len(e['cards']) for e in covered)), (16,66,83))

    def test_copy_and_links(self):
        e = self.edition
        self.assertEqual({c['url'] for c in e['cards']},{'https://www.morningbrew.com/issues/call-to-account','https://www.morningbrew.com/issues/ups-and-downs'})
        self.assertEqual(len({c['title'] for c in e['cards']}),5)
        for c in e['cards']:
            self.assertLessEqual(len(c['summary'].split()),55)
            self.assertEqual(c['duration'],'Read time not supplied')
        for index, phrase in [(0,'not additional policy decisions'),(1,'did not establish a legal violation'),(2,'industry estimate'),(3,'not an irrevocable construction commitment'),(4,'do not establish direct causation')]:
            self.assertIn(phrase,e['cards'][index]['summary'])
        archive=(ROOT/f'editions/{KEY}/index.html').read_text()
        for phrase in ['Partial · Week-to-date','2 source issues considered','newsletter email bodies','HTTP 403','not independently verified']:
            self.assertIn(phrase,archive)

if __name__=='__main__':
    unittest.main()
