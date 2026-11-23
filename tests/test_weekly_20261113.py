"""Weekly merge contract: frozen coverage, prior facts and bounded copy."""
import json, re, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE='23262984cd62042bf7f8cfeb0333760bf7b5ccb7'
class WeeklyMergeTests(unittest.TestCase):
 def test_merge_preserves_archives_and_prior_facts(self):
  old=json.loads(subprocess.check_output(['git','show',BASE+':editions.json'],cwd=ROOT,text=True))
  data=[e for e in json.loads((ROOT/'editions.json').read_text()) if e['end']<='2026-11-13']
  self.assertEqual(data[:-1],old[:-1])
  for e in old[:-1]:
   name=f'editions/{e["end"]}/index.html'
   remove_nav=lambda text:re.sub(r'<nav aria-label="Weekly editions">.*?</nav>','',text,flags=re.S)
   self.assertEqual(remove_nav((ROOT/name).read_text()),remove_nav(subprocess.check_output(['git','show',BASE+':'+name],cwd=ROOT,text=True)))
  e=data[-1]
  self.assertEqual((e['sourceCount'],len(e['cards']),e['status']),(3,5,'partial'))
  self.assertEqual(e['cutoff'],'2026-11-13T23:11:00+01:00')
  self.assertIn('November 8–11 are not covered',e['coverage'])
  for c in old[-1]['cards'][1:]: self.assertIn(c,e['cards'])
  merged=e['cards'][1]
  for fact in ('165,000','August–September','4.1%','5.5%','3.75 million','7%'):self.assertIn(fact,merged['summary'])
  self.assertEqual(merged['supportingUrls'],[old[-1]['cards'][0]['url']])
  for c in e['cards']:self.assertLessEqual(len(c['summary'].split()),55)
if __name__=='__main__':unittest.main()
