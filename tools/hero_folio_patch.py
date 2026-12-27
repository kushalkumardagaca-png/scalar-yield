"""Site-wide, reversible hero/sticky-note presentation update; everything else is invariant."""
from pathlib import Path
import re,json,hashlib,collections,html
A=Path(__file__).parent/'design-assets'/'hero-folio'
VERSION='folio-2026'
MARK='<span class="hf-mark" data-hero-decoration="true" aria-hidden="true"><svg viewBox="0 0 56 56" fill="none"><circle cx="28" cy="28" r="21"/><circle cx="28" cy="28" r="27" stroke-dasharray="1 4"/><path d="M17 31l8-10m-6 15 17-17m-5 16 8-10"/></svg></span>'
WATERMARK='<svg class="hf-note-watermark" data-hero-decoration="true" viewBox="0 0 240 160" fill="none" aria-hidden="true"><ellipse cx="120" cy="80" rx="106" ry="40" transform="rotate(-19 120 80)"/><ellipse cx="120" cy="80" rx="106" ry="40" transform="rotate(19 120 80)"/><circle cx="120" cy="80" r="55" stroke-dasharray="1 5"/></svg><i class="hf-paperclip" data-hero-decoration="true" aria-hidden="true"></i>'
GUIDE_OPEN='<section class="hero hf-guide-root"><div class="hero-in"><div class="hero-copy">'
GUIDE_NOTE='<div class="note-wrap"><aside class="note"><div class="note-top"><span class="note-kick">THE FINANCIAL FIELD NOTE</span></div><h2>A country label.<br><em>Not the whole exposure.</em></h2><p class="note-fine">Legal domicile, listing venue, business exposure and investment currency can describe different parts of the same security. Read the classification method before drawing a regional conclusion.</p><div class="note-row"><span>Identity</span><b>Check the issuer</b></div><div class="note-row"><span>Exposure</span><b>Read the business</b></div><div class="note-row"><span>Currency</span><b>Keep the unit</b></div><p class="note-fine">An educational classification guide, not a verified constituent list or a recommendation.</p></aside></div>'
GUIDE_MIDDLE='</div>'+GUIDE_NOTE+'</div></section>'
ROLES={'hero-in':'hf-inner','hero-copy':'hf-copy','ip-hero-copy':'hf-copy','lp-hero-copy':'hf-copy','note-wrap':'hf-note-wrap','note':'hf-note','ip-note':'hf-note','lp-growth-note':'hf-note'}

def strip_refresh(s):
 s=re.sub(r'<link\b[^>]*data-hero-folio="stylesheet"[^>]*>','',s)
 s=s.replace(MARK,'').replace(WATERMARK,'')
 s=re.sub(r' data-hero-folio="folio-2026"','',s)
 s=re.sub(r' data-hero-family="[^"]*"','',s)
 for cls in ['hf-hero','hf-shell','hf-direct','hf-inner','hf-copy','hf-note-wrap','hf-note']:
  s=re.sub(r' '+cls+r'(?=[\s"])','',s)
 s=s.replace(GUIDE_OPEN,'').replace(GUIDE_MIDDLE,'')
 return s

def refresh_page(s,family):
 assert 'data-hero-folio="folio-2026"' not in s
 before=s;guide=False
 if family=='field-guide' and not re.search(r'<section\b[^>]*class="[^"]*\bhero\b',s):
  start=s.index('<p class="ed-eyebrow">');end=s.index('<h2',start);s=s[:start]+GUIDE_OPEN+s[start:end]+GUIDE_MIDDLE+s[end:];guide=True
 matches=[]
 for m in re.finditer(r'<section\b[^>]*class="([^"]+)"[^>]*>',s):
  if set(m[1].split())&{'hero','lp-hero','ip-hero','instrument-hero'}:matches.append(m)
 assert len(matches)==1,(family,len(matches));hero=matches[0];end=s.index('</section>',hero.end())+len('</section>');block=s[hero.start():end]
 shell='hero-in' in block
 def opener(m):
  tag=m[0];classes=re.search(r'class="([^"]*)"',tag)
  if not classes:return tag
  tokens=classes[1].split();add=[]
  if m.start()==0:add=['hf-hero','hf-shell' if shell else 'hf-direct']
  for token in tokens:
   if token in ROLES and ROLES[token] not in add:add.append(ROLES[token])
  if not add:return tag
  tag=tag.replace('class="'+classes[1]+'"','class="'+classes[1]+' '+' '.join(add)+'"',1)
  if 'hf-hero' in add:tag=tag[:-1]+' data-hero-folio="'+VERSION+'" data-hero-family="'+html.escape(family,quote=True)+'">'
  if 'hf-copy' in add:tag+=MARK
  if 'hf-note' in add:tag+=WATERMARK
  return tag
 block=re.sub(r'<(?:section|div|aside)\b[^>]*>',opener,block)
 assert block.count(' hf-note"')+len(re.findall(r' hf-note(?:\s)',block))==1,(family,'one note required')
 after=s[:hero.start()]+block+s[end:]
 assert strip_refresh(after)==before,(family,'Only reversible hero additions are allowed')
 assert re.findall(r'<script\b[^>]*>.*?</script>',after,re.S)==re.findall(r'<script\b[^>]*>.*?</script>',before,re.S)
 return after,guide

def apply_hero_folio(main,release,records):
 css=(A/'layout.css').read_bytes();asset='/assets/hero-folio.'+hashlib.sha256(css).hexdigest()[:12]+'.css';(main/asset.lstrip('/')).write_bytes(css);dep='<link rel="stylesheet" href="'+asset+'" data-hero-folio="stylesheet">'
 profile={x['file']:x['page_design'] for x in json.loads((main.parent/'site-design-validation.json').read_text())['pages']};lanes={r['path'].strip('/')+'/index.html':r for r in records if 'id' not in r};pages=[];counts=collections.Counter();longest={};fields=observations=0
 paths=[(p,str(p.relative_to(main)),None) for p in sorted(main.rglob('*.html'))]
 paths += [(release/r['file'],r['path'].strip('/')+'/index.html',r) for r in records if 'id' in r]
 for path,rel,r in paths:
  before=path.read_text();family='instrument-'+r['category'] if r else 'lane-'+lanes[rel]['category'] if rel in lanes else profile[rel]
  after,guide=refresh_page(before,family);after=after.replace('</head>',dep+'</head>',1);assert strip_refresh(after)==before,(rel,'Reversibility mismatch');path.write_text(after)
  if not r and rel in lanes:(release/lanes[rel]['file']).write_text(after)
  h1=re.search(r'<h1\b[^>]*>(.*?)</h1>',before,re.S)[1];title=html.unescape(re.sub('<[^>]+>',' ',h1));row={'file':rel,'path':r['path'] if r else '/'+rel.removesuffix('index.html') if rel.endswith('index.html') else '/'+rel,'family':family,'title':title,'before_sha256':hashlib.sha256(before.encode()).hexdigest(),'nonhero_and_data_preserved':True,'hero_count':1,'note_count':1,'guide_intro_wrapped':guide};counts[family]+=1
  if not r:pages.append(row)
  else:
   if family not in longest or len(title)>len(longest[family]['title']):longest[family]=row
  if sum(counts.values())%5000==0:print('Hero and sticky-note refresh:',sum(counts.values()),flush=True)
 assert len(paths)==30755 and len(pages)==299 and sum(v for k,v in counts.items() if k.startswith('instrument-'))==30456
 report={'passed':True,'pages':len(paths),'hero_cards':len(paths),'sticky_notes':len(paths),'families':dict(counts),'shared_chrome_and_all_nonhero_content_preserved':True,'all_existing_scripts_controls_and_financial_payloads_preserved':True,'assets':[asset],'noninstrument_pages':pages,'instrument_longest_title_samples':list(longest.values()),'source_files':{str(p.relative_to(A.parent.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),*sorted(A.glob('*'))]}}
 (main.parent/'hero-folio-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
