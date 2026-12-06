import json
from pathlib import Path
import re
import subprocess
import unittest
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
BASE = '4f4a041fb4024c55ac4e032b643067f7fc7d51ad'
KEY = '2026-12-04'
NAV = re.compile(r'<nav aria-label="Weekly editions">.*?</nav>', re.S)


def baseline(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)


class December4Edition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT/'editions.json').read_text())
        cls.edition = next(e for e in cls.data if e['end'] == KEY)

    def test_baseline_editions_and_archive_bodies_unchanged(self):
        old = json.loads(baseline('editions.json'))
        self.assertEqual([e for e in self.data if e['end'] < KEY], old)
        for e in old:
            path = f"editions/{e['end']}/index.html"
            self.assertEqual(NAV.sub('', (ROOT/path).read_text()), NAV.sub('', baseline(path)), path)

    def test_completed_week_covers_seven_issues_without_forcing_seven_cards(self):
        e = self.edition
        self.assertEqual((e['start'], e['status'], e['sourceCount'], len(e['cards'])), ('2026-11-28', 'completed', 7, 5))
        self.assertIn('one for each day', e['coverage'])
        self.assertIn('Traffic Brew and Cooking Brew', e['coverage'])
        self.assertIn('did not add standalone cards', e['coverage'])
        self.assertEqual(len({c['title'] for c in e['cards']}), 5)
        covered = [x for x in self.data if x['end'] <= KEY]
        self.assertEqual((len(covered), sum(x['sourceCount'] for x in covered), sum(len(x['cards']) for x in covered)), (15, 64, 78))

    def test_link_paths_deduplication_and_copy_bounds(self):
        allowed = {'out-of-pocket', 'a-grill-on-the-hill', 'warren-buffett-dies', 'reshaping-the-us', 'trifecta-of-transgressions'}
        urls = set()
        for c in self.edition['cards']:
            for u in [c['url'], *c.get('supportingUrls', [])]:
                parsed = urlsplit(u)
                self.assertEqual((parsed.scheme, parsed.netloc, parsed.query, parsed.fragment), ('https', 'www.morningbrew.com', '', ''))
                self.assertRegex(parsed.path, r'^/issues/[a-z0-9-]+$')
                urls.add(parsed.path.split('/')[-1])
            self.assertLessEqual(len(c['summary'].split()), 55)
            self.assertEqual(c['duration'], 'Read time not supplied')
        self.assertEqual(urls, allowed)
        nvidia = [c for c in self.edition['cards'] if 'Nvidia' in c['title']]
        self.assertEqual(len(nvidia), 1)
        self.assertEqual(nvidia[0]['supportingUrls'], ['https://www.morningbrew.com/issues/a-grill-on-the-hill'])
        self.assertNotIn('Buffett', ' '.join(c['title'] + c['summary'] for c in self.edition['cards']))

    def test_public_disclosure_and_root_when_current(self):
        archive = (ROOT/f'editions/{KEY}/index.html').read_text()
        if self.data[-1]['end'] == KEY:
            root = (ROOT/'index.html').read_text()
            self.assertEqual(root.replace('./styles.css', '../../styles.css').replace('href="./editions/', 'href="../../editions/'), archive)
        for snippet in ('Completed · Saturday–Friday', '7 source issues considered', 'newsletter email bodies', 'HTTP 403', 'not independently verified'):
            self.assertIn(snippet, archive)
        self.assertNotIn('2026-12-11', NAV.sub('', archive))


if __name__ == '__main__':
    unittest.main()
