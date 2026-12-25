"""December 25 release: explicit gaps, policy caveats, preserved history."""
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = 'b7d5d5fbcb829eb0e2dad886c22849998ee96dcf'
KEY = '2026-12-25'
NAV = re.compile(r'<nav aria-label="Weekly editions">.*?</nav>', re.S)


class December25Edition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / 'editions.json').read_text())
        cls.edition = next(e for e in cls.data if e['end'] == KEY)

    def test_preserve_archive_facts(self):
        old = json.loads(subprocess.check_output(['git', 'show', BASE + ':editions.json'], cwd=ROOT, text=True))
        self.assertEqual([e for e in self.data if e['end'] < KEY], old)
        for e in old:
            name = f'editions/{e["end"]}/index.html'
            before = subprocess.check_output(['git', 'show', BASE + ':' + name], cwd=ROOT, text=True)
            self.assertEqual(NAV.sub('', before), NAV.sub('', (ROOT / name).read_text()))

    def test_source_coverage(self):
        e = self.edition
        self.assertEqual((e['start'], e['status'], e['sourceCount'], len(e['cards'])), ('2026-12-19', 'partial', 4, 5))
        self.assertEqual(e['cutoff'], '2026-12-25T23:10:53+01:00')
        for text in ('not a completed week', 'Toy Brew editorial special', 'December 19 and 21 are not covered', 'no newsletter on December 25'):
            self.assertIn(text, e['coverage'])
        through = [e for e in self.data if e['end'] <= KEY]
        self.assertEqual((len(through), sum(e['sourceCount'] for e in through), sum(len(e['cards']) for e in through)), (18, 77, 93))

    def test_links_copy_and_caveats(self):
        cards = self.edition['cards']
        base = 'https://www.morningbrew.com/issues/'
        self.assertEqual([c['url'] for c in cards], [base + slug for slug in ('harry-potter-and-the-corporate-behemoth', 'harry-potter-and-the-corporate-behemoth', 'you-may-kiss-the-bot', 'low-key-giving-slop', 'toy-brew')])
        self.assertEqual(cards[0]['supportingUrls'], [base + 'low-key-giving-slop', base + 'you-may-kiss-the-bot'])
        for c in cards:
            self.assertLessEqual(len(c['summary'].split()), 55)
            self.assertEqual(c['duration'], 'Read time not supplied')
        for index, text in ((0, 'not yet an enacted export ban'), (1, '3.4%'), (2, 'not an implemented benefit'), (3, 'not a court finding'), (4, 'childless households')):
            self.assertIn(text, cards[index]['summary'])
        self.assertEqual(len({c['title'] for c in cards}), 5)

    def test_render_and_disclosure(self):
        archive = (ROOT / f'editions/{KEY}/index.html').read_text()
        if self.data[-1]['end'] == KEY:
            root = (ROOT / 'index.html').read_text()
            self.assertEqual(root.replace('./styles.css', '../../styles.css').replace('href="./editions/', 'href="../../editions/'), archive)
        for text in ('Partial · Week-to-date', '4 source issues considered', 'newsletter email bodies', 'HTTP 403', 'not independently verified'):
            self.assertIn(text, archive)
