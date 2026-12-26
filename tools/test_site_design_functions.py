"""Compare calculator results and working inputs against the pre-theme build."""
from pathlib import Path
import json,os,sys,datetime
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');BASELINE=Path('/home/user/.cache/sy-site-design-functions-before.json')
paths=sorted('/'+str(p.parent.relative_to(ROOT/'public'))+'/' for family in ['calculators','corporate-calculators'] for p in (ROOT/'public'/family).glob('*/index.html'))
results={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox'])
 for path in paths:
  context=b.new_context(viewport={'width':393,'height':1000},reduced_motion='reduce');page=context.new_page();page.clock.set_fixed_time(datetime.datetime(2026,11,5,tzinfo=datetime.timezone.utc));errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(BASE+path,wait_until='networkidle');root=page.locator('[data-calc]').first
  assert root.count(),path
  default=root.locator('.cl-out').inner_text();inp=root.locator('input[type=number]:visible').first;change=None
  if inp.count():
   val=float(inp.input_value() or 0);step=float(inp.get_attribute('step') or 1);maximum=float(inp.get_attribute('max') or 1e12);new=min(maximum,val+max(step,abs(val)*.1));inp.fill(str(new));inp.dispatch_event('input');change=root.locator('.cl-out').inner_text()
  currency=root.locator('select[data-cur]').first
  if currency.count():currency.select_option('USD')
  converted=root.locator('.cl-out').inner_text();assert default.strip() and converted.strip(),path;assert not errors,(path,errors);results[path]={'default':default,'changed':change,'currency':converted};context.close()
 page=b.new_page(viewport={'width':393,'height':1000},reduced_motion='reduce');page.goto(BASE+'/money-atlas/',wait_until='networkidle');page.locator('#ka-search').fill('Japan');page.wait_for_function('()=>document.querySelectorAll("#ka-body tr").length===1');assert 'Japan' in page.locator('#ka-body').inner_text();page.locator('#ka-search').fill('');page.wait_for_function('()=>document.querySelectorAll("#ka-body tr").length===186');page.locator('#ka-find').fill('Japan');page.wait_for_function('()=>document.querySelector("#ka-rank").textContent.includes("Japan")');page.locator('#ka-sorttoggle [data-dir="-1"]').click();assert 'on' in page.locator('#ka-sorttoggle [data-dir="-1"]').get_attribute('class');page.goto(BASE+'/contact/',wait_until='networkidle');faq=page.locator('.ct-faq details').nth(1);was_open=faq.get_attribute('open') is not None;faq.locator('summary').click();assert (faq.get_attribute('open') is not None)!=was_open;assert page.locator('a[href^="mailto:"]').count()>0;page.close()
 print('Money Atlas country/ranking filters and sorting, contact disclosure controls and contact links passed.')
 b.close()
assert len(results)==27
if '--capture' in sys.argv:BASELINE.write_text(json.dumps(results,indent=2));print('Captured original outputs and input/currency interactions for all 27 calculator pages.')
else:
 expected=json.loads(BASELINE.read_text());assert results==expected,[k for k in results if results[k]!=expected.get(k)];(ROOT/'.deployment/site-design-functions-validation.json').write_text(json.dumps({'passed':True,'calculator_pages_checked':27,'original_outputs_and_input_currency_changes_unchanged':True},indent=2)+'\n');print('All 27 calculator results, input changes and currency changes match the pre-theme build exactly.')
