"""Scoped Money Atlas observatory: original financial text, controls and URLs preserved."""
from pathlib import Path
import hashlib,html,json,re
A=Path(__file__).parent/'design-assets/atlas'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invariant(s):
 s=re.sub(r'<(?:script|style)\b.*?</(?:script|style)>','',s,flags=re.S)
 s=re.sub(r'<[^>]+>',' ',s);return re.sub(r'\s+([,.;:])',r'\1',' '.join(html.unescape(s).split()))
def apply_atlas_design(main,root=None):
 root=root or Path(__file__).resolve().parents[1];rows=json.loads((root/'public/assets/atlas-countries.json').read_text());lookup={r['slug']:r for r in rows};assets=[]
 for font in ['syne','bodoni']:(main/'assets'/('atlas-'+font+'.woff2')).write_bytes((A/(font+'.woff2')).read_bytes())
 for ext in ['css','js']:
  blob=(A/('observatory.'+ext)).read_bytes();url='/assets/atlas-observatory.'+hashlib.sha256(blob).hexdigest()[:12]+'.'+ext;(main/url.lstrip('/')).write_bytes(blob);assets.append(url)
 deps='<link rel="stylesheet" href="'+assets[0]+'" data-atlas-design="true"><script defer src="'+assets[1]+'" data-atlas-design="true"></script>'
 pages=[]
 for p in sorted((main/'money-atlas').rglob('*.html')):
  before=p.read_text()
  if 'data-atlas-observatory="true"'in before:raise AssertionError('Already styled: '+str(p))
  slug=p.parent.name;row=lookup.get(slug);code=row['iso2'] if row else 'WORLD';currency=row['cur'] if row else '186 ECONOMIES';region=row['r'] if row else 'A global money observatory';accent={'india':'#b9ec72','japan':'#ffadb8','united-states':'#a5c9ff','china':'#f4c171','united-kingdom':'#c6b2ff','france':'#a4c7ff','germany':'#e9c36f','brazil':'#b9ec72','south-africa':'#7edbcc','australia':'#f2c376'}.get(slug,['#9ce1d3','#b8d2ff','#cfb9fa','#eac782','#b9dc9a'][sum(map(ord,slug))%5])
  def main_tag(m):
   tag=m[0]
   if 'class="' in tag:tag=tag.replace('class="','class="atlas-new ',1)
   else:tag=tag[:-1]+' class="atlas-new">'
   return tag[:-1]+' data-atlas-observatory="true" style="--ax-accent:'+accent+'">'
  after=re.sub(r'<main\b[^>]*>',main_tag,before,count=1)
  if slug=='directory':
   main_tag=re.search(r'<main\b[^>]*>',after)[0];start=after.index(main_tag);hero=after.index('<section class="hero')
   if hero<start:
    tag=main_tag.replace('about-wrap ','').replace('ab-wrap ','')
    after=after[:start]+'<div class="about-wrap ab-wrap">'+after[start+len(main_tag):]
    after=after[:hero]+tag+after[hero:];after=after.replace('</main>','</div></main>',1)
  # A dedicated display line; keep every original word in the h1.
  after=re.sub(r'(<h1\b[^>]*>)(.*?)(</h1>)',lambda m:m[1]+'<span class="ax-title">'+m[2].split(',',1)[0]+'</span><span class="ax-subtitle"><span class="ax-comma">,</span>'+m[2].split(',',1)[1]+'</span>'+m[3] if row and ','in m[2] else m[0],after,count=1,flags=re.S)
  # No invented maps, rates or live signals: the armillary is decorative cartographic linework.
  art='<div class="ax-armillary" aria-hidden="true"><svg viewBox="0 0 500 500" fill="none"><defs><radialGradient id="axGlow"><stop stop-color="currentColor" stop-opacity=".18"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></radialGradient></defs><circle cx="250" cy="250" r="245" fill="url(#axGlow)"/><g class="ax-globe"><circle cx="250" cy="250" r="184"/><ellipse cx="250" cy="250" rx="115" ry="184"/><ellipse cx="250" cy="250" rx="43" ry="184"/><ellipse cx="250" cy="250" rx="184" ry="65"/><ellipse cx="250" cy="250" rx="184" ry="130"/><path d="M66 250h368M250 66v368"/></g><g class="ax-orbit"><ellipse cx="250" cy="250" rx="231" ry="89" transform="rotate(-28 250 250)"/><circle cx="453" cy="143" r="5" fill="currentColor"/><circle cx="49" cy="361" r="3" fill="currentColor"/></g><circle cx="250" cy="250" r="217" stroke-dasharray="1 14"/><text x="250" y="261" text-anchor="middle">'+html.escape(code)+'</text></svg><div class="ax-coordinates">'+html.escape(currency)+'<span>THE MONEY ATLAS</span></div></div>'
  after=re.sub(r'(<div class="hero-copy[^\"]*">)',lambda m:m[1]+art,after,count=1)
  toolbar='<div class="ax-toolbar"><a href="/money-atlas/">MONEY ATLAS <span>↗</span></a><span class="ax-location">'+html.escape(region)+'</span><button type="button" class="ax-motion" aria-pressed="false">Pause motion <span aria-hidden="true">Ⅱ</span></button></div>'
  after=re.sub(r'(<main\b[^>]*>)',lambda m:m[1]+toolbar,after,count=1)
  # New art is aria-hidden. Existing original content and every financial/source attribute stay intact.
  base=invariant(before);test=invariant(after.replace(art,'').replace(toolbar,''));assert base==test,(p,'copy changed')
  after=after.replace('</head>',deps+'</head>',1);p.write_text(after);pages.append({'path':'/'+p.relative_to(main).as_posix().removesuffix('index.html'),'sha256':sha(p),'country':bool(row),'code':code})
 report={'passed':True,'pages':pages,'country_pages':sum(p['country'] for p in pages),'assets':assets,'preserved_all_original_text':True,'source_files':{str(p.relative_to(root/'tools')):sha(p) for p in [Path(__file__),A/'observatory.css',A/'observatory.js',A/'syne.woff2',A/'bodoni.woff2']}}
 (main.parent/'atlas-observatory-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1];print(json.dumps(apply_atlas_design(root/'.deployment/main',root),indent=2))
