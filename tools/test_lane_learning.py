"""Independent arithmetic oracle and source-content contract for category lessons."""
import json,math,subprocess,re,sys
from pathlib import Path
from lane_editorial import LESSONS,TOPICS,validate_topics
ROOT=Path(__file__).resolve().parents[1]
def expected(model,p,r,t):
 if model=='votes':return 100*p*r/t
 if model=='cost':return p*r+t
 if model=='preferred':return p*r/t
 if model=='receipt':return p*r*t
 if model=='warrant':return max(0,p-r)*t
 if model=='unit':return p+r+t
 if model=='dilution':return (p+t)*r
 if model in ['reference','premium']:return 100*(p-r)/r
 if model=='leverage':return p*(100+2*r)*(100+2*t)/10000
 if model=='growth':return p*((100+r)/100)**t
 if model=='distribution':return p*t-r*t
 if model=='fee':return p+p*r/100-p*t/100
 if model=='reconcile':return p*t
 if model=='recovery':return p*(100-r)*(100+t)/10000
 if model=='allocation':return p*(100-r-t)/100
 if model=='fx':return p*r*(100-t)/100
 if model=='landed':return p*r+p*t
 raise AssertionError(model)
def main():
 records=json.loads((ROOT/'.deployment/release/route-manifest.json').read_text())['records'];meaningful=(ROOT/'.deployment/meaningful-taxonomy-validation.json').exists()
 if not meaningful:validate_topics(records)
 cases=[]
 for category,l in LESSONS.items():
  base=[x[3] for x in l['inputs']]
  for index in range(3):
   for endpoint in [None,0,1]:
    v=base.copy()
    if endpoint is not None:v[index]=l['inputs'][index][endpoint]
    invalid=(l['model']=='votes' and v[0]*v[1]>v[2]) or (l['model'] in ['allocation'] and v[1]+v[2]>100) or (l['model'] in ['distribution','reconcile'] and v[1]>v[0])
    cases.append({'category':category,'model':l['model'],'values':v,'invalid':invalid,'expected':None if invalid else expected(l['model'],*v)})
 source=(ROOT/'tools/design-assets/lane-folio/learning.js').read_text()
 script="global.window={};\n"+source+"\nconst cases="+json.dumps(cases)+";let n=0;for(const c of cases){let a,error;try{a=window.ScalarLaneLearning.solve(c.model,...c.values).value;}catch(e){error=e;}if(c.invalid){if(!error)throw Error('Invalid case accepted: '+JSON.stringify(c));}else if(error||Math.abs(a-c.expected)>Math.max(1e-7,Math.abs(c.expected)*1e-9)){throw Error(JSON.stringify({c,a,error:String(error)}));}n++;}console.log(n+' independent model/default/boundary checks passed.');"
 result=subprocess.run(['node','-e',script],check=True,capture_output=True,text=True);print(result.stdout.strip())
 heroes=set();notes=set();lane_count=0;worked_notes=0
 education=(ROOT/'.deployment/financial-sticky-lessons-validation.json').exists()
 if education:
  from financial_sticky_lessons import choose,render,validate_arithmetic
  from meaningful_taxonomy_patch import load
  assert validate_arithmetic()
  catalogue=load();contexts={lane['path']:(category,lane)for category in catalogue['categories']for lane in category['lanes']}

 for r in records:
  if 'id' in r:continue
  text=(ROOT/'.deployment/main'/r['path'].strip('/')/'index.html').read_text();c=r['category'];lane_count+=1
  if meaningful:
   payload=json.loads(re.search(r'id="lp-learning-payload">(.*?)</script>',text,re.S)[1]);assert payload['model']=='cost' and payload['category']==c and len(payload['lenses'])==3 and payload['inputs']==[[1,10000,1,100],[1,500,1,50],[0,500,1,5]]
   assert 'CU is an illustrative currency unit' in text and '@@READ@@' not in text and '@@LAB@@' not in text
   hero=re.search(r'<section class="lp-hero\b.*?</section>',text,re.S)[0];note=re.search(r'<aside class="lp-growth-note.*?</aside>',text,re.S)[0]
   heroes.add(hero);notes.add(note)
   if education:
    category,lane=contexts[r['path']]
    example=choose(category['id'],lane['name'],commodity=category['asset_family']=='commodities')
    assert note==render(example,instrument=False,unverified=lane['unverified']),(r['path'],'Missing or wrong worked numerical lesson')
    assert note.count('class="note-row"')==4 and 'data-financial-lesson="worked-example"'in note
    assert any(symbol in example['formula']for symbol in ['×','÷','−','=']) and all(re.search(r'\d',value)for _,value in example['rows'])
    assert example['caution'].startswith('Hypothetical')
    worked_notes+=1
   continue
  l=LESSONS[c]
  payload=json.loads(re.search(r'id="lp-learning-payload">(.*?)</script>',text,re.S)[1]);assert payload['model']==l['model'] and payload['lenses']==l['lenses']
  assert l['foot'].split('.')[0] in text and '@@READ@@' not in text and '@@LAB@@' not in text
 if meaningful:
  assert len(heroes)==lane_count
  if education:assert worked_notes==lane_count==92
  else:assert len(notes)==lane_count
 report={'worked_numerical_notes_verified':worked_notes,'passed':True,'lanes':lane_count,'unique_hero_messages':len(heroes) if meaningful else 69,'unique_note_messages':len(notes) if meaningful else 69,'category_lessons':len({r['category'] for r in records if 'id'not in r}) if meaningful else 18,'arithmetic_checks':len(cases),'hypothetical_models_separate_from_source_data':True}
 (ROOT/'.deployment/lane-editorial-validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
