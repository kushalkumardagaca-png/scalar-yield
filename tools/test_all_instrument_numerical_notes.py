"""All 30,456 source notes, immutable remaining markup, and 18 responsive templates."""
from pathlib import Path
import sys,json,re,hashlib,os,time
from all_instrument_numerical_notes import instrument_lesson,normalize_outside_note,validate_instrument_arithmetic
from financial_sticky_lessons import render
R=Path(__file__).resolve().parents[1];O=R/'.deployment'
def sha(b):return hashlib.sha256(b).hexdigest()
def static():
 proof=json.loads((O/'all-instrument-numerical-notes-validation.json').read_text());assert proof['source_sha256']==sha((R/'tools/all_instrument_numerical_notes.py').read_bytes());assert validate_instrument_arithmetic()
 manifest=O/'release/route-manifest.json';records={x['path']:x for x in json.loads(manifest.read_text())['records']if'id'in x};assert len(records)==proof['all_instrument_pages']==30456;assert len(proof['categories'])==18
 for i,item in enumerate(proof['pages']):
  r=records[item['path']];s=(O/'release'/r['file']).read_text();note=re.search(r'<aside\b[^>]*data-financial-lesson="worked-example"[^>]*>.*?</aside>',s,re.S);assert note,(r['id'],'Missing numerical note')
  expected=instrument_lesson(item['category'],item['name']);assert note[0]==render(expected,instrument=True),(r['id'],'Incorrect numerical lesson')
  assert note[0].count('class="note-row"')==4 and all(re.search(r'\d',v)for _,v in expected['rows'])
  assert sha(normalize_outside_note(s).encode())==item['outside_note_sha256'],(r['id'],'Non-note content changed')
  if (i+1)%10000==0:print('Exact numerical notes and non-note invariance verified:',i+1,flush=True)
 result={'passed':True,'all_instrument_pages':len(records),'categories':18,'all_four_numerical_rows':True,'original_non_note_markup_unchanged':True,'arithmetic_verified':True,'manifest_sha256':sha(manifest.read_bytes()),'source_sha256':proof['source_sha256']};(O/'all-instrument-numerical-notes-static-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
def browser():
 from playwright.sync_api import sync_playwright
 proof=json.loads((O/'all-instrument-numerical-notes-validation.json').read_text());BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8802');checks=[];rendered="el=>{const read=n=>{if(n.nodeType===3)return n.data;if(n.nodeType!==1)return '';if(n.shadowRoot)return [...n.shadowRoot.childNodes].map(read).join('');return [...n.childNodes].map(read).join('')};return read(el)}"
 fixture={'available':True,'country':'IN','suggestedCurrency':'INR','base':'USD','rates':{'USD':1,'INR':80,'EUR':.9,'JPY':150,'AUD':1.5},'timestamp':int(time.time()),'asOf':time.strftime('%Y-%m-%d',time.gmtime())}
 with sync_playwright()as p:
  b=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
  for i,item in enumerate(proof['longest_name_samples']):
   print('Browser',i+1,18,item['category'],item['path'],flush=True);c=b.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');c.route('**/api/display-currency',lambda r:r.fulfill(content_type='application/json',body=json.dumps(fixture)));g=c.new_page();errors=[];g.on('pageerror',lambda e:errors.append(str(e)));assert g.goto(BASE+item['path'],wait_until='domcontentloaded').status==200;g.locator('.hf-note').wait_for();g.evaluate('()=>document.fonts.ready')
   assert g.locator('[data-financial-lesson=worked-example]').count()==1 and g.locator('.hf-note .note-row').count()==4;assert g.locator('.hf-note h2').text_content()==item['lesson_title']
   for w in [320,393,768,1024,1440]:
    g.set_viewport_size({'width':w,'height':1000});g.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');data=g.locator('.hf-note').evaluate('n=>({size:parseFloat(getComputedStyle(n.querySelector(".note-row>span")).fontSize),right:n.getBoundingClientRect().right,overflow:document.documentElement.scrollWidth>innerWidth+1})');assert data['size']>=22 and data['right']<=w+2 and not data['overflow'],(item,w,data);checks.append({'category':item['category'],'path':item['path'],'width':w,'passed':True})
   g.wait_for_function('()=>window.ScalarCurrencyPreference?.getState().ready===true');g.evaluate("()=>ScalarCurrencyPreference.setCurrency('USD')");g.wait_for_timeout(100);assert '₹'not in g.locator('.hf-note').evaluate(rendered),(item['category'],'Source currency still shown');assert not errors,errors;c.close()
  b.close()
 result={'passed':True,'categories':18,'browser_pages':18,'viewport_checks':len(checks),'verified_widths':[320,393,768,1024,1440],'all_have_numeric_notes':True,'selected_currency_passed':True,'no_overflow':True,'source_sha256':proof['source_sha256'],'checks':checks};(O/('all-instrument-numerical-notes-live-validation.json'if BASE.startswith('https://')else'all-instrument-numerical-notes-browser-validation.json')).write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items()if k!='checks'},flush=True)
if __name__=='__main__':
 if '--browser-only'not in sys.argv:static()
 if '--static-only'not in sys.argv:browser()
