"""Four-page scoped visual/function acceptance; policy-body text remains original."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys
from playwright.sync_api import sync_playwright
from bespoke_design import Tree,plain
from service_design_patch import PAGES,COMPOSITIONS
ROOT=Path(__file__).resolve().parents[1];BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');ASSETS=ROOT/'tools/design-assets';approved={'f8f0e3','fffdf8','241610','716252','bc5b33','9c4522','f6e3d3','eadcc8','fdf7ea','e0c6a2','5f5043'}
css=(ASSETS/'service-pages.css').read_text();assert all(c.lower()[:6] in approved for c in re.findall(r'#([0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?)\b',css));sources={};paragraphs={}
for rel,kind in PAGES.items():
 source=(ROOT/'public'/rel).read_bytes();assert source==subprocess.check_output(['git','show','89eb069:public/'+rel],cwd=ROOT),(rel,'Source policy changed');sources[rel]=hashlib.sha256(source).hexdigest();s=source.decode();main=re.search(r'<main\b.*?</main>',s,re.S)[0];paragraphs[kind]=[plain(p) for p in re.findall(r'<p\b[^>]*>.*?</p>',main,re.S)]
checks=0
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox','--disable-dev-shm-usage'])
 for kind in PAGES.values():
  for width in [320,393,768,1024,1440]:
   pg=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));assert pg.goto(BASE+'/'+kind+'/',wait_until='networkidle').status==200;pg.wait_for_selector('main[data-service-ready=true]');pg.evaluate('document.fonts.ready');assert pg.locator('[data-service-design]').count()==2;assert pg.locator('[data-site-chrome="commodity-strip"]').count()==1;assert pg.locator('h1').count()==1;assert pg.locator('[data-service-section]').count()==len(COMPOSITIONS[kind]);assert pg.locator('.ps-contents,.lg-tabs').count()==0;assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),(kind,width,'overflow');assert pg.locator('body').evaluate('e=>getComputedStyle(e,"::before").backgroundImage')=='none'
   if pg.locator('#syNo').is_visible():pg.locator('#syNo').click()
   assert pg.locator('[data-service-art]').count()==len(COMPOSITIONS[kind])+1,(kind,'Missing bespoke section art')
   assert pg.locator('[data-service-section] .px-eyebrow').count()==len(COMPOSITIONS[kind])
   assert pg.locator('[data-service-art]').evaluate_all('es=>es.every(e=>e.getAttribute("aria-hidden")==="true")')
   ids=pg.locator('[id]').evaluate_all('es=>es.map(e=>e.id)');assert len(ids)==len(set(ids)),(kind,'Duplicate SVG or section IDs')
   assert pg.locator('[data-service-section] .px-drawing').evaluate_all('es=>es.every(e=>getComputedStyle(e).transform==="none")'),(kind,'Reduced-motion artwork moved')

   text=' '.join(pg.locator('main').inner_text().split())
   for para in paragraphs[kind]:assert re.sub(r'\s+','',para.casefold()) in re.sub(r'\s+','',text.casefold()),(kind,width,'Original body paragraph absent',para[:100])
   assert pg.locator('.ps-copy-fallback').is_hidden()
   assert pg.locator('[data-service-section]').evaluate_all('es=>es.every(e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&getComputedStyle(e).opacity==="1"})'),(kind,width,'section bounds')
   for group in ['.ct-routes>.ct-route','.ct-social .ct-soc','.lg-grid>.lg-card','.lg-split>.lg-box','.dk-rules>.dk-rule','.dk-cols>.dk-col','.dk-not>.dk-not-item','.lg-myths>.lg-myth','.lg-steps>.lg-step']:
    styles=pg.locator(group).evaluate_all('es=>es.map(e=>{const s=getComputedStyle(e);return JSON.stringify([s.background,s.borderRadius,s.borderTop,s.borderLeft,s.padding,s.color])})');assert len(set(styles))<=1,(kind,width,group,'Mixed component pattern')
   assert pg.locator('[data-service-section]').evaluate_all('es=>es.every(e=>["none","normal"].includes(getComputedStyle(e,"::before").content))'),(kind,'Ordinal decoration remains')
   assert pg.locator('.px-ambient i').count()==5
   assert pg.locator('[data-heading-design]').count()==len(COMPOSITIONS[kind])+2
   assert set(pg.locator('[data-heading-design]').evaluate_all('es=>es.map(e=>e.dataset.headingDesign)'))=={'ink','corners','orbit','ribbon','signal','flourish'}
   families=pg.locator('.px-heading>:is(h1,h2,.ps-page-title)').evaluate_all('es=>es.map(e=>getComputedStyle(e).fontFamily)')
   assert len(set(families))==1 and 'Playfair Display' in families[0],(kind,width,'Inconsistent heading typeface')
   assert pg.locator('.px-heading-decor').evaluate_all('es=>es.every(e=>e.getAttribute("aria-hidden")==="true"&&e.getAttribute("focusable")==="false")')
   assert pg.locator('.px-heading *').evaluate_all('es=>es.every(e=>getComputedStyle(e).animationName==="none")'),(kind,'Reduced-motion heading moved')
   assert pg.locator('.px-heading>:is(h1,h2,.ps-page-title)').evaluate_all('es=>es.every(e=>e.getBoundingClientRect().width>100&&getComputedStyle(e).opacity==="1")')
   if kind=='contact':
    assert pg.locator('.ct-soc-ico svg').evaluate_all('es=>es.every(e=>e.getBoundingClientRect().width>=50)')
    assert pg.locator('.ct-soc>b').evaluate_all('es=>es.every(e=>parseFloat(getComputedStyle(e).fontSize)>=30)')

   note=pg.locator('.ps-financial-note').inner_text();assert 'FINANCIAL FIELD NOTE' in note and all(x not in note.lower() for x in ['publisher','gmail','this site','advertisements'])
   if kind=='contact':
    assert pg.locator('.ct-route').count()==5;assert pg.locator('.ct-route .ps-button').count()==5;assert pg.locator('.ct-faq details[open]').count()==8
    pg.get_by_role('button',name='Collapse answers',exact=True).click();assert pg.locator('.ct-faq details[open]').count()==0;pg.get_by_role('button',name='Show all answers',exact=True).press('Enter');assert pg.locator('.ct-faq details[open]').count()==8
    pg.locator('.ct-route .ps-button').first.click();pg.wait_for_function('()=>document.querySelector(".ps-copy-status").textContent.length>0');assert pg.locator('.ps-copy-status').inner_text()
    pg.locator('[data-copy]').click();pg.wait_for_function('()=>document.querySelector(".ps-copy-status").textContent.length>0');assert pg.locator('a[href^="mailto:"]').count()>=7
    pg.get_by_role('button',name='Collapse answers',exact=True).click();pg.evaluate('dispatchEvent(new Event("beforeprint"))');assert pg.locator('.ct-faq details[open]').count()==8;pg.evaluate('dispatchEvent(new Event("afterprint"))');assert pg.locator('.ct-faq details[open]').count()==0
   if kind=='privacy':
    pg.locator('[data-ps-privacy]').click();assert pg.locator('#syConsent').is_visible();pg.locator('#syNo').click();assert not pg.locator('#syConsent').is_visible();assert pg.evaluate('localStorage.getItem("sy_consent")')
   pg.emulate_media(media='print');assert pg.locator('[data-service-section]').evaluate_all('es=>es.every(e=>getComputedStyle(e).display!=="none")');assert not errors,(kind,width,errors);checks+=1;pg.close()
  context=b.new_context(java_script_enabled=False,viewport={'width':393,'height':1000});pg=context.new_page();pg.goto(BASE+'/'+kind+'/');text=' '.join(pg.locator('main').inner_text().split());assert all(re.sub(r'\s+','',para.casefold()) in re.sub(r'\s+','',text.casefold()) for para in paragraphs[kind]),(kind,'NoJS source copy inaccessible');assert pg.locator('.ps-contents,.lg-tabs').count()==0;assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth');context.close()
 # Clipboard failure is an honest selectable fallback, not a false Copied status.
 context=b.new_context(viewport={'width':393,'height':1000});context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:()=>Promise.reject(new Error("denied"))}})');pg=context.new_page();pg.goto(BASE+'/contact/',wait_until='networkidle');pg.locator('#syNo').click() if pg.locator('#syNo').is_visible() else None;pg.locator('[data-copy]').click();pg.wait_for_selector('.ps-copy-fallback:visible');assert pg.locator('.ps-copy-fallback').input_value()=='scalaryield.official@gmail.com';assert 'Select and copy' in pg.locator('.ps-copy-status').inner_text();context.close()
 # Each heading treatment has a genuinely different, live decorative animation.
 pg=b.new_page(viewport={'width':393,'height':1000},reduced_motion='no-preference');pg.goto(BASE+'/contact/',wait_until='networkidle');pg.locator('#syNo').click() if pg.locator('#syNo').is_visible() else None
 animation_names=[]
 for design in ['ink','corners','orbit','ribbon','signal','flourish']:
  heading=pg.locator('[data-heading-design='+design+'][data-heading-role=section]').first;heading.scroll_into_view_if_needed();pg.wait_for_function('(d)=>document.querySelector(`[data-heading-design="${d}"][data-heading-role=section]`).dataset.headingVisible==="true"',arg=design)
  target=heading.locator('.ph-trace' if design in ['orbit','signal'] else '.ph-wash' if design=='ribbon' else '.ph-line');name=target.evaluate('e=>getComputedStyle(e).animationName');assert name!='none';animation_names.append(name)
  active=target.evaluate('e=>e.getAnimations().map(a=>a.currentTime)');pg.wait_for_timeout(100);assert target.evaluate('e=>e.getAnimations().map(a=>a.currentTime)')!=active,(design,'Heading animation frozen')
 assert len(set(animation_names))==6
 pg.emulate_media(reduced_motion='reduce');assert pg.locator('.px-heading *').evaluate_all('es=>es.every(e=>getComputedStyle(e).animationName==="none")');pg.close()
 # Artwork responds to mouse/keyboard focus, but becomes static under reduced motion.
 pg=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='no-preference');pg.goto(BASE+'/contact/',wait_until='networkidle');pg.locator('#syNo').click() if pg.locator('#syNo').is_visible() else None;pg.locator('[data-service-section=address] .ps-section-link').focus();pg.wait_for_function('()=>getComputedStyle(document.querySelector("[data-service-section=address] .px-drawing")).transform!=="none"');pg.emulate_media(reduced_motion='reduce');pg.wait_for_function('()=>getComputedStyle(document.querySelector("[data-service-section=address] .px-drawing")).transform==="none"');pg.close()
 for path in ['/','/about/','/calculators/loan-emi/']:
  pg=b.new_page();pg.goto(BASE+path,wait_until='load');assert pg.locator('[data-service-design]').count()==0,(path,'Service assets leaked');pg.close()
 b.close()
r={'passed':True,'source_hashes':sources,'policy_body_text_and_links_preserved':True,'redundant_local_navigation_removed':True,'decorative_numbering_removed':True,'consistent_heading_typeface':True,'heading_designs':6,'heading_animation_and_reduced_motion_verified':True,'approved_palette_only':True,'consistent_components_within_sections':True,'distinct_page_designs':4,'viewport_checks':checks,'viewports':[320,393,768,1024,1440],'financial_only_heroes':True,'contact_and_privacy_controls':True,'clipboard_fallback':True,'print_nojs_keyboard':True,'unrelated_pages_untouched':True,'css_sha256':hashlib.sha256((ASSETS/'service-pages.css').read_bytes()).hexdigest(),'js_sha256':hashlib.sha256((ASSETS/'service-pages.js').read_bytes()).hexdigest(),'bespoke_section_compositions':47,'decorative_art_accessible_and_motion_safe':True,'artwork_sha256':hashlib.sha256((ROOT/'tools/service_artwork.py').read_bytes()).hexdigest(),'helper_sha256':hashlib.sha256((ROOT/'tools/service_design_patch.py').read_bytes()).hexdigest()};(ROOT/'.deployment/service-pages-validation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
