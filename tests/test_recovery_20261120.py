"""Completed November 20 issue and immutable archive-body regression."""
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = 'a25c56f61662981bfd877a99f38d11df259f6286'
KEY = '2026-11-20'


class November20Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT/'editions.json').read_text())
        cls.by_end = {e['end']:e for e in cls.data}

    def test_preserve_history(self):
        old = json.loads(self.git_show('editions.json'))
        self.assertEqual([e for e in self.data if e['end']<KEY], old)
        for e in old:
            path = f'editions/{e["end"]}/index.html'
            strip_nav = lambda html: re.sub(r'<nav aria-label="Weekly editions">.*?</nav>', '', html, flags=re.S)
            self.assertEqual(strip_nav((ROOT/path).read_text()),strip_nav(self.git_show(path)),path)

    def git_show(self, path):
        return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)

    def test_completed_coverage_and_selection(self):
        e = self.by_end[KEY]
        self.assertEqual((e['start'],e['end'], e['status'],e['sourceCount'],len(e['cards'])),('2026-11-14',KEY,'completed',7,5))
        self.assertIn('Book Brew editorial special',e['coverage'])
        self.assertIn('did not add a standalone card',e['coverage'])
        self.assertEqual(len({c['title'] for c in e['cards']}),5)
        slugs = {'more-yachts','welcome-to-vice-city','buttloads-of-cash','her-majestys-not-so-secret-service','grounded','cue-the-music'}
        urls = {u for c in e['cards'] for u in [c['url'],*c.get('supportingUrls',[])]}
        self.assertEqual(urls,{'https://www.morningbrew.com/issues/'+slug for slug in slugs})
        for c in e['cards']:
            self.assertEqual(c['duration'],'Read time not supplied')
            self.assertLessEqual(len(c['summary'].split()),55)

    def test_archive_discloses_provenance(self):
        markup=(ROOT/f'editions/{KEY}/index.html').read_text()
        for text in ('Completed · Saturday–Friday','7 source issues considered','based only on newsletter email bodies','HTTP 403'):
            self.assertIn(text,markup)


if __name__=='__main__':
    unittest.main()
