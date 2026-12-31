"""Final metadata-only publication overlay; never changes research or financial content.

Applied AFTER the original exhaustive content gates, preserving their immutable
baseline proofs. Only current taxonomy pages become indexable. Instruments stay
noindex and absent from discovery. The duplicate Commodity entry canonicalizes
to its original complete lane, while retaining its existing usable page.
"""
from pathlib import Path
import hashlib,json,re,xml.etree.ElementTree as ET
from urllib.parse import urlsplit
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[1];BASE='https://scalaryield.com'
ROBOTS='<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large,max-video-preview:-1">'
META=re.compile(r'<meta\b(?=[^>]*\bname=[\"\x27]robots[\"\x27])[^>]*>',re.I)
CANON=re.compile(r'<link\b(?=[^>]*\brel=[\"\x27]canonical[\"\x27])[^>]*>',re.I)
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def without_metadata(s):return CANON.sub('',META.sub('',s))
def metadata(s,canonical):
 assert len(META.findall(s))==1,'Expected one explicit robots tag'
 s=META.sub(ROBOTS,s)
 tag='<link rel="canonical" href="'+BASE+canonical+'">'
 assert len(CANON.findall(s))<=1
 return CANON.sub(tag,s) if CANON.search(s) else s.replace('</head>',tag+'</head>',1)
def plan(out):
 main=out/'main';records=json.loads((out/'release/route-manifest.json').read_text())['records'];tax=json.loads((out/'meaningful-taxonomy-validation.json').read_text());direct=json.loads((out/'commodity-direct-validation.json').read_text())
 lanes={r['path']for r in records if 'id'not in r};markets=set(tax['category_pages'])|{'/market/','/market/methodology/'};current=lanes|markets
 assert len(lanes)==92 and len(markets)==20 and len(current)==112
 retired=set(tax['redirects']);assert not current&retired
 old=[n.text for n in ET.parse(main/'sitemap.xml').findall('.//{*}loc')]
 assert len(old)==len(set(old))
 kept={urlsplit(u).path for u in old if not urlsplit(u).path.startswith(('/lanes/','/market/','/instruments'))}
 assert len(kept)==228 and all(urlsplit(u).netloc=='scalaryield.com'for u in old)
 alias=direct['entry_path'];target=direct['original_lane_path'];assert alias in markets and target in lanes
 paths=sorted((kept|current)-{alias});assert len(paths)==339 and not set(paths)&retired
 assert not any(p.startswith('/instruments')for p in paths)
 updates={};proof=[]
 for path in sorted(current):
  file=main/path.strip('/')/'index.html';before=file.read_text();canonical=target if path==alias else path;after=metadata(before,canonical)
  assert without_metadata(before)==without_metadata(after),(path,'non-metadata changed')
  assert metadata(after,canonical)==after,(path,'not idempotent')
  assert '<body' in after and before[before.index('<body'):]==after[after.index('<body'):]
  updates[file]=after;proof.append({'path':path,'canonical':canonical,'before_sha256':digest(before),'after_sha256':digest(after),'metadata_only':True})
 assert updates[main/alias.strip('/')/'index.html']==updates[main/target.strip('/')/'index.html'],'Commodity entry must retain the exact complete lane'
 for path in paths:
  text=updates.get(main/path.strip('/')/'index.html')
  if text is None:text=(main/path.strip('/')/'index.html').read_text()
  assert 'noindex'not in ''.join(META.findall(text)).lower(),path
  assert CANON.search(text) and 'href="'+BASE+path+'"'in CANON.search(text)[0],(path,'noncanonical sitemap entry')
 sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+escape(BASE+p)+'</loc></url>\n'for p in paths)+'</urlset>\n'
 updates[main/'sitemap.xml']=sitemap
 report={'passed':True,'sitemap_urls':len(paths),'current_lane_urls':len(lanes),'market_urls':len(markets)-1,'other_urls':len(kept),'metadata_pages':len(proof),'no_instruments_added':True,'old_lane_urls_absent':True,'obsolete_routes_return_gone':True,'all_bodies_scripts_values_unchanged':True,'commodity_alias':alias,'commodity_canonical':target,'pages':proof,'sitemap_sha256':digest(sitemap),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 return updates,report
def apply(out):
 updates,report=plan(out)
 for p,s in updates.items():p.write_text(s)
 from retired_routes import apply as apply_retired_routes
 report['retired_routes']=apply_retired_routes(out)
 (out/'sitemap-publication-validation.json').write_text(json.dumps(report,indent=2)+'\n')
 return report
if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');args=parser.parse_args();out=ROOT/'.deployment'
 if args.apply:r=apply(out)
 else:
  _,r=plan(out);(out/'sitemap-publication-plan-validation.json').write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps({k:v for k,v in r.items()if k!='pages'},indent=2))
