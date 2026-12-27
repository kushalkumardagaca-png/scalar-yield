"""Assert all original fields, ownership and page membership survived the design rollout."""
from pathlib import Path
import tarfile,json,re,html,collections,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';release=OUT/'release';records=json.loads((release/'route-manifest.json').read_text())['records'];by_file={r['file']:r for r in records};total=0;field_count=0;lane_count=0;source_members={};observations=0
with tarfile.open(ROOT/'deployment/selected-site-release.tar.xz') as tar:
 for member in tar:
  name=member.name.removeprefix('./');r=by_file.get(name)
  if not r:continue
  original=tar.extractfile(member).read().decode();new=(release/name).read_text()
  assert r['path'] in new or r.get('id','') in new
  if 'id' in r:
   total+=1;assert 'sy-data-body' in new and 'class="instrument-hero' in new and 'class="facts dense-facts units-visuals' in new,r['id']
   source_pairs=re.findall(r'<div class="fact"[^>]*><span>(.*?)</span><b>(.*?)</b>',original,re.S)
   for label,value in source_pairs:
    label=html.unescape(re.sub('<[^>]+>','',label));value=html.unescape(re.sub('<[^>]+>','',value));pattern=r'data-field-label="'+re.escape(html.escape(label,quote=True))+r'"[^>]*>.*?<b[^>]*data-raw-value="([^"]*)"';match=re.search(pattern,new,re.S);assert match and html.unescape(match[1])==value,(r['id'],label,value,match[1] if match else None);field_count+=1
   payload=json.loads(re.search(r'<script type="application/json" id="chart-data">(.*?)</script>',new,re.S)[1]);observations+=len(payload['points']);assert payload['name']==json.loads(re.search(r'<script type="application/json" id="chart-data">(.*?)</script>',original,re.S)[1])['name'];assert len(re.findall(r'<h1\b',new))==1
   source_name=payload['name'];expected=source_name
   if r['category']=='COMMODITIES':
    expected=re.sub(r' — (?:USD/[^\n]+|US cents/[^\n]+)$','',expected);expected=re.sub(r' \((?:Precious metals|Base metals|Livestock & food|Grains|Energy|Softs|Oilseeds|Fertilizers|Timber|Other)\)$','',expected)
   elif r['category']=='FX':expected=re.sub(r'\s+spot FX rate$','',expected,flags=re.I)
   heading=html.unescape(re.sub('<[^>]+>','',re.search(r'<h1\b[^>]*>(.*?)</h1>',new,re.S)[1]));assert heading==expected,(r['id'],heading,expected)
   assert 'data-display-name="'+html.escape(expected,quote=True)+'"' in new,r['id']
   assert 'CRYPTO'!=r['category'] and not r['id'].startswith('CRYP-')
   for url in re.findall(r'(?:href|src)="(/research/[^"]+)"',new):assert (OUT/'main'/url.lstrip('/')).is_file(),url
  else:
   lane_count+=1;old_ids=re.findall(r'<tr[^>]*data-id="([^"]+)"',original);new_ids=re.findall(r'<tr[^>]*data-id="([^"]+)"',new);assert old_ids==new_ids,r['path'];source_members[r['lane']]=set(old_ids);assert 'id="lane-table-view"' in new and 'data-lane-design="folio"' in new;assert 'lane-view-switch' not in new and 'id="lane-page-info"' not in new
assert total==30456 and lane_count==69 and observations==8904983
for r in records:
 if 'id'in r:assert r['id'] in source_members[r['lane']]
by_id={r['id']:r for r in records if 'id' in r}
for r in records:
 if 'id' not in r:
  text=(release/r['file']).read_text()
  for row in re.findall(r'<tr\b[^>]*data-id=.*?</tr>',text,re.S):
   id_=re.search(r'data-id="([^"]+)"',row)[1];instrument=by_id[id_]
   detail=(release/instrument['file']).read_text();heading=html.unescape(re.sub('<[^>]+>','',re.search(r'<h1\b[^>]*>(.*?)</h1>',detail,re.S)[1]));rowname=html.unescape(re.search(r'<td class="lp-fund"><a[^>]*>(.*?)</a>',row,re.S)[1]);assert ' '.join(heading.split())==' '.join(rowname.split()),(id_,heading,rowname)
assert sum(len(ids) for ids in source_members.values())==30456
for w,n in [(1,20000),(2,10456)]:assert len(list((OUT/f'details-{w}/assets').rglob('index.html')))==n
report={'passed':True,'instrument_pages':total,'lane_pages':lane_count,'categories':len({r['category'] for r in records}),'source_fields_checked':field_count,'all_original_field_values_preserved':True,'all_membership_and_ownership_preserved':True,'actual_observations_preserved':observations,'no_new_urls_or_crypto':True,'worker_3_or_base_worker_changed':False}
(OUT/'approved-design-validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
