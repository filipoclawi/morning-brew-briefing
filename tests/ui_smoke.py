"""Exercise every edition locally or with BASE_URL against the deployment."""
import json, sys, re, os
from pathlib import Path
from playwright.sync_api import sync_playwright
r = Path(__file__).resolve().parents[1]
data = json.loads((r/'editions.json').read_text())
paths = {'index.html': data[-1], **{f'editions/{e["end"]}/index.html': e for e in data}}
base = os.environ.get('BASE_URL') or (sys.argv[1] if len(sys.argv)>1 else r.as_uri()+'/')
screens = Path(os.environ.get('SCREENSHOT_DIR', str(r)))
screens.mkdir(parents=True, exist_ok=True)
results = []
with sync_playwright() as p:
 b = p.chromium.launch(headless=True, args=['--no-sandbox'])
 for width in [390, 1440]:
  page = b.new_page(viewport={'width':width, 'height':900}); errors=[]
  page.on('pageerror', lambda e: errors.append(str(e)))
  page.on('console', lambda m: errors.append(m.text) if m.type=='error' else None)
  for path,e in paths.items():
   response = page.goto(base+path, wait_until='load')
   if base.startswith('http'): assert response is not None and response.status == 200, path
   assert page.locator('article').count() == len(e['cards'])
   assert page.locator('article h2').all_text_contents() == [c['title'] for c in e['cards']]
   assert page.locator('article p').all_text_contents() == [c['summary'] for c in e['cards']]
   assert page.locator('nav a').count() == len(data)
   assert page.locator('nav a[aria-current="page"]').text_content() == e['end']
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), path
   assert page.evaluate("[...document.styleSheets].some(s => s.href?.endsWith('/styles.css'))"), path
   assert not errors, errors
   urls = [a.get_attribute('href') for a in page.locator('article a').all()]
   assert urls == [url for c in e['cards'] for url in [c['url'],*c.get('supportingUrls',[])]]
   assert all(re.fullmatch(r'https://www\.morningbrew\.com/issues/[a-z0-9-]+', url or '') for url in urls)
   assert page.locator('article').evaluate_all("""cards => cards.every(card => {
    const links = [...card.querySelectorAll('a')].map(a => a.getBoundingClientRect());
    return links.every((box, i) => i === 0 || box.top >= links[i-1].bottom + 7);
   })"""), 'Supporting source links must have visible vertical separation'
   if e.get('status'):
    assert ('Partial · Week-to-date' if e['status']=='partial' else 'Completed · Saturday–Friday') in (page.locator('header').text_content() or '')
    assert f'{e["sourceCount"]} source issues considered' in page.locator('header').text_content()
    assert not page.locator('details').evaluate('(e)=>e.open')
    page.locator('details summary').click()
    assert e['coverage'] in page.locator('details').text_content()
    assert page.locator('details').evaluate('(e)=>e.open')
    page.locator('details summary').click()
   target=page.locator('nav a[aria-current="page"]').evaluate('(a)=>a.href')
   navigated = page.goto(target+('index.html' if base.startswith('file:') else ''), wait_until='load')
   if base.startswith('http'): assert navigated and navigated.status==200
   assert page.locator('article').count()==len(e['cards'])
   # Follow a distinct edition and return; all editions remain reachable.
   page.locator('nav a:not([aria-current])').first.click()
   if base.startswith('file:'): page.goto(page.url+'index.html', wait_until='load')
   else: page.wait_for_load_state('load')
   other = data[-2] if e == data[-1] else data[-1]
   assert page.locator('nav a[aria-current="page"]').text_content() == other['end']
   assert page.locator('article').count() == len(other['cards'])
   page.goto(base+path,wait_until='load'); page.evaluate('scrollTo(0,0)')
   assert not errors, errors
   page.screenshot(path=str(screens/f'{e["end"]}-{width}.png'),full_page=True)
   results.append({'path':path,'width':width,'cards':len(e['cards']),'http':response.status if response else None,'errors':list(errors),'overflow':False})
  page.close()
 b.close()
for f in [r/'index.html',r/'editions.json',r/'styles.css',r/'README.md',*r.glob('editions/*/index.html')]:
 assert not re.search(r'@|Label_\d+|mbuuid|mbcid|utm_|/home/|kid=|ce0ae909|Armin|Hermes',f.read_text(),re.I),f
assert len(data)==len({e['end'] for e in data})
(screens/'ui-results.json').write_text(json.dumps(results,indent=2)+'\n')
print(f'PASS: {len(results)} page/viewport checks; root and {len(data)} archives; 390/1440px; {sum(len(e["cards"]) for e in data)} unique cards; {sum(e["sourceCount"] for e in data)} source issues; navigation, disclosures, links, privacy; no errors or overflow')
