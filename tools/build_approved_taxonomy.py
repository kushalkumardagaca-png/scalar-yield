"""Reproduce the approved 18-category/92-lane plan from frozen, reviewed memberships.
No network, price imports or fresh issuer-name inference. Evidence and source identity are retained.
"""
from pathlib import Path
import collections,copy,gzip,json,re,unicodedata
D=Path(__file__).resolve().parent/'taxonomy-data'
def slug(s):return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('-')
def build():
 source=json.loads(gzip.decompress((D/'source-taxonomy-v1.json.gz').read_bytes()));approved=json.loads(gzip.decompress((D/'approved-membership.json.gz').read_bytes()));plan=[]
 for line in (D/'approved-plan.md').read_text().splitlines():
  m=re.match(r'\| \*\*(\d+)\. (.*?)\*\* \| \*\*([\d,]+)\*\*',line)
  if m:plan.append({'number':int(m[1]),'name':m[2],'count':int(m[3].replace(',','')),'lanes':[]});continue
  m=re.match(r'\| (\d+)\.(\d+) (.*?) \| ([\d,]+)',line)
  if m:plan[-1]['lanes'].append({'number':m[1]+'.'+m[2],'name':m[3],'count':int(m[4].replace(',',''))})
 assert len(plan)==18 and sum(len(c['lanes']) for c in plan)==92
 families={**{i:'equities' for i in range(1,7)},7:'etfs',8:'etfs',**{i:'mutual-funds' for i in range(9,16)},16:'foreign-exchange',17:'commodities',18:'review'}
 bases={1:'Reported issuer industry group.',2:'Reported consumer business family; staples and discretionary businesses remain distinguished by lane.',3:'Reported financial business model or property-sector industry group. Mortgage financing remains in financial services, not equity-property REITs.',4:'Reported healthcare business family.',5:'Reported industrial business group or utilities sector.',6:'Reported energy or materials business family.',7:'Primary reported equity-exposure mandate. Geographic/allocation mandates and size/style/factor mandates are grouped separately.',8:'Primary reported income, commodity, alternative or trading-strategy mandate; this is not a common risk class.',9:'AMFI-reported active equity mandate; separate plans and distribution options remain separate records.',10:'AMFI sectoral/thematic scheme family, refined using explicit retained scheme-name terms. Cross-sector and other mandates retain the source grouping.',11:'AMFI index scheme family, refined by explicit index-name terms. Priority: mixed-allocation, debt, style/factor, sector/thematic, market-cap segment, then broad-market indices.',12:'AMFI-reported open-ended debt mandate or legacy income category. Duration and credit groupings describe the reported mandate, not remaining maturity.',13:'AMFI-reported closed-ended/interval debt structure; explicit original scheme-name tenors, not remaining maturity. Day, month and year terms are normalised; unstated tenors remain unknown.',14:'AMFI-reported hybrid or multi-asset strategy; portfolio weights are not inferred.',15:'AMFI-reported solution-oriented, fund-of-funds or legacy growth-labelled scheme family.',16:'Geographic region of the explicitly recorded base currency; each retained pair is assigned once, regardless of its quote currency.',17:'All retained commodity benchmarks in one lane; their separate units, grades, locations and original commodity-family evidence remain unchanged.',18:'Review routing by retained record scope and evidence gap. Legacy leveraged labels prioritise review only; they do not verify exposure. No business sector or mandate is invented.'}
 categories=[];assignments={};seen=set()
 for c in plan:
  n=c['number'];cid=slug(c['name']);c.update(id=cid,path='/market/'+cid+'/',asset_family=families[n],basis=bases[n],description=c['name']+'. '+bases[n]);members_by_name=approved['groups'][str(n)]
  for l in c['lanes']:
   key=l['name'];key='Retail' if key=='Discretionary retail' else key
   ids=members_by_name[key];assert len(ids)==l['count'] and not seen.intersection(ids),(n,l['name']);seen.update(ids)
   lid=cid+'--'+slug(l['name']);path='/lanes/'+cid+'-'+slug(l['name'])+'/'
   for rid in ids:
    a=copy.deepcopy(source['assignments'][rid]);a['original_asset_family']=a['category'];a['prior_lane']=a['lane'];a['prior_path']=a['path'];a['prior_classification_status']=a['classification_status'];a.update(category=cid,lane=lid,lane_name=l['name'],path=path,allocation_basis=bases[n],approved_lane_number=l['number'])
    if n==18:a['classification_status']='unverified'
    assignments[rid]=a
   ids.sort(key=lambda rid:(assignments[rid]['name'].casefold(),rid));l.update(id=lid,category=cid,path=path,members=ids,basis=bases[n],unverified=sum(assignments[rid]['classification_status']=='unverified' for rid in ids))
  assert sum(l['count'] for l in c['lanes'])==c['count']
  if n!=17:assert len(c['lanes'])>=4 and min(l['count'] for l in c['lanes'])>=80
  c['name']={17:'Commodity',18:'Other Instruments'}.get(n,c['name'])
  if n in (17,18):c['description']=c['name']+'. '+bases[n]
  categories.append(c)
 assert seen==set(source['assignments']) and len(seen)==30456
 redirects={}
 for c in source['categories']:
  for l in c['lanes']:
   targets={assignments[rid]['category'] for rid in l['members']};redirects[l['path']]='/market/'+next(iter(targets))+'/' if len(targets)==1 else '/market/'
  targets={assignments[rid]['category'] for l in c['lanes'] for rid in l['members']};redirects[c['path']]='/market/'+next(iter(targets))+'/' if len(targets)==1 else '/market/'
 data={**source,'version':'approved-18-v2','categories':categories,'assignments':assignments,'prior_taxonomy_redirects':redirects,'limitations':source['limitations']+['The 18-category plan uses approved logical combinations, not balanced-size batches. Some lanes explicitly combine related sectors or source mandates.','Index/thematic subgroups use explicit fund/index names, not a current holdings audit. Original-tenor ranges are not remaining-maturity estimates.','Classification Review is an unresolved work queue, not verified investment exposure.']}
 (D/'meaningful-taxonomy.json.gz').write_bytes(gzip.compress(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
 summary={'instruments':len(assignments),'categories':len(categories),'lanes':92,'unverified':sum(a['classification_status']=='unverified' for a in assignments.values()),'category_lanes':{c['name']:[(l['name'],l['count']) for l in c['lanes']] for c in categories},'approved_plan':'approved-plan.md','all_records_once':True,'min_noncommodity_lane':min(l['count'] for c in categories if c['number']!=17 for l in c['lanes'])}
 (D/'classification-audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');print('Approved taxonomy:',len(categories),'categories, 92 lanes,',len(assignments),'records assigned once.')
if __name__=='__main__':build()
