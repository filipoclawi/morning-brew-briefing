"""December 18 release: complete week, five distinct stories, intact archives."""
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = '4fc066b979358173f9cb8062f655d926f037d805'
KEY = '2026-12-18'
NAV = re.compile(r'<nav aria-label="Weekly editions">.*?</nav>', re.S)


def baseline(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)


class December18Edition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / 'editions.json').read_text())
        cls.edition = next(e for e in cls.data if e['end'] == KEY)

    def test_history_unchanged_outside_navigation(self):
        old = json.loads(baseline('editions.json'))
        self.assertEqual([e for e in self.data if e['end'] < KEY], old)
        for e in old:
            path = f'editions/{e["end"]}/index.html'
            self.assertEqual(NAV.sub('', (ROOT / path).read_text()), NAV.sub('', baseline(path)), path)

    def test_coverage(self):
        e = self.edition
        self.assertEqual((e['start'], e['status'], e['sourceCount'], len(e['cards'])), ('2026-12-12', 'completed', 7, 5))
        self.assertIn('one for each day', e['coverage'])
        self.assertIn('Last-Minute Gifts Brew editorial special', e['coverage'])
        self.assertIn('did not add a standalone business story', e['coverage'])
        through_release = [e for e in self.data if e['end'] <= KEY]
        self.assertEqual((len(through_release), sum(e['sourceCount'] for e in through_release), sum(len(e['cards']) for e in through_release)), (17, 73, 88))

    def test_copy_and_links(self):
        cards = self.edition['cards']
        url = 'https://www.morningbrew.com/issues/'
        expected = ['frozen-like-elsa', 'going-dutch', 'lutnicks-defense', 'love-da-movies', 'lutnicks-defense']
        self.assertEqual([c['url'] for c in cards], [url + slug for slug in expected])
        self.assertEqual([c.get('supportingUrls', []) for c in cards], [[], [url + 'digitally-conflicted'], [], [], [url + 'primed-for-change']])
        self.assertEqual(len({c['title'] for c in cards}), 5)
        for c in cards:
            self.assertEqual(c['duration'], 'Read time not supplied')
            self.assertLessEqual(len(c['summary'].split()), 55)
        for c, caveat in zip(cards, ('that is a forecast', 'The proposal', 'did not restrict sales', 'not evidence that banks were failing', 'had yet to sign it')):
            self.assertIn(caveat, c['summary'])

    def test_rendered_edition(self):
        archive = (ROOT / f'editions/{KEY}/index.html').read_text()
        if self.data[-1]['end'] == KEY:
            root = (ROOT / 'index.html').read_text()
            self.assertEqual(root.replace('./styles.css', '../../styles.css').replace('href="./editions/', 'href="../../editions/'), archive)
        for text in ('Completed · Saturday–Friday', '7 source issues considered', 'newsletter email bodies', 'HTTP 403', 'not independently verified'):
            self.assertIn(text, archive)
