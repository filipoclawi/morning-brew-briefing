"""Frozen recovery contract without exposing source-message identities."""
import json, re, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASELINE='a01e48fe51459a41c9f69b6a4339cab595ddc8d5'
class NovemberRecoveryTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.old=json.loads(subprocess.check_output(['git','show',BASELINE+':editions.json'],cwd=ROOT,text=True))
  cls.data=json.loads((ROOT/'editions.json').read_text())
  cls.by_end={e['end']:e for e in cls.data}
 def test_all_prior_editions_and_cards_preserved(self):
  self.assertEqual(self.data[:len(self.old)],self.old)
  for e in self.old:
   path=f'editions/{e["end"]}/index.html'
   before=subprocess.check_output(['git','show',BASELINE+':'+path],cwd=ROOT,text=True)
   after=(ROOT/path).read_text()
   remove_nav=lambda text:re.sub(r'<nav aria-label="Weekly editions">.*?</nav>','',text,flags=re.S)
   self.assertEqual(remove_nav(before),remove_nav(after))
 def test_reviewed_counts_and_condensed_selection(self):
  recovered=[e for e in self.data if e['end']<='2026-11-13']
  self.assertEqual(len(recovered),12)
  self.assertEqual(sum(e['sourceCount'] for e in recovered),48)
  self.assertEqual(sum(len(e['cards']) for e in recovered),63)
  complete=self.by_end['2026-11-06'];partial=self.by_end['2026-11-13']
  self.assertEqual((complete['sourceCount'],len(complete['cards']),complete['status']),(7,5,'completed'))
  self.assertEqual((partial['sourceCount'],len(partial['cards']),partial['status']),(3,5,'partial'))
  self.assertIn('reviewed but adds no standalone card',complete['coverage'])
  self.assertIn('November 4',complete['coverage'])
  self.assertIn('not a completed',partial['coverage'])
 def test_new_links_and_copy_are_bounded(self):
  permitted={'panicky-vibes','blue-tsunami','more-mustard','downvoting-data-centers','putting-it-to-a-vote','so-long-cybertruck','jensens-out'}
  for e in (self.by_end['2026-11-06'],self.by_end['2026-11-13']):
   self.assertEqual(len({c['title'] for c in e['cards']}),len(e['cards']))
   for c in e['cards']:
    self.assertIn(c['url'].rsplit('/',1)[-1],permitted)
    self.assertLessEqual(len(c['summary'].split()),55)
    self.assertEqual(c['duration'],'Read time not supplied')
if __name__=='__main__':unittest.main()
