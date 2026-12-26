"""Four authorised service pages only. Original main text/links/functions retained; financial-only heroes."""
from pathlib import Path
import hashlib,html,re
from bespoke_design import Tree,plain
from service_artwork import decorate_service_page
PAGES={'contact/index.html':'contact','privacy/index.html':'privacy','disclaimer/index.html':'disclaimer','terms/index.html':'terms'}
LESSONS={
 'contact':('CONTACT US','The rate is only part of the cost.','A borrowing comparison needs more than an interest rate. Check the fees, repayment schedule and total amount payable over the same period.','The borrowing checklist',[('Interest rate','Check the charging basis'),('Up-front fees','Include in total cost'),('Repayment timing','Read the schedule'),('Total payable','Compare like with like')],'A lower headline rate does not necessarily mean a lower total cost. These are comparison principles, not a personal borrowing recommendation.'),
 'privacy':('PRIVACY POLICY','A price needs a date and a unit.','Two numbers are comparable only when you know what they measure. Read the currency, unit and observation date before drawing a financial conclusion.','Before comparing two prices',[('Currency','The denomination'),('Unit','What is being priced'),('Observation date','When the value applies'),('Source','Where it came from')],'A saved observation is not a live quote. A number stated per kilogram cannot be compared directly with one stated per tonne.'),
 'disclaimer':('FINANCIAL DISCLAIMER','An illustration is not a forecast.','A model shows what follows from a set of inputs and assumptions. It does not establish the probability of an outcome or what is suitable for an individual.','A hypothetical compounding example',[('Starting amount','₹10,000'),('Assumed annual growth','8%'),('After one year','₹10,800'),('After two years','₹11,664')],'Hypothetical annual compounding: ₹10,000 × 1.08². Excludes fees, taxes and inflation; not a forecast or guaranteed return.'),
 'terms':('TERMS & CONDITIONS','Read the assumption behind the answer.','The same starting amount can produce different results when timing, compounding or charges change. An educational calculation should be read with its formula.','Four assumptions worth checking',[('Cash-flow timing','Beginning or end of period'),('Compounding','How often growth is applied'),('Charges','Included or excluded'),('Inflation','Nominal or real amounts')],'Matching the inputs is only the first step. Matching the calculation convention is necessary for a meaningful comparison.')}
COMPOSITIONS={
 'contact':['address','dispatch','preparation','directory','answers','publisher'],
 'privacy':['custodian','visit','information','choices','advertising','external','providers','grounds','retention','rights','regional','children','revision'],
 'disclaimer':['rights','boundary','coverage','distinction','desk','publisher','illustrations','tools','risk','certainty','misconceptions','independence','scope','sources','liability'],
 'terms':['rights','agreement','access','use','ownership','contributions','tools','accounts','external','liability','availability','law','clauses']}

def apply_service_design(text,rel,main):
 kind=PAGES[rel];assert 'data-service-design=' not in text,'Service design already applied'
 # Self-hosted OFL display families are scoped to this authorised four-page design.
 (main/'fonts').mkdir(exist_ok=True)
 for face in ['italiana','unbounded']:
  for suffix in ['.ttf','-OFL.txt']:
   (main/'fonts'/('service-'+face+suffix)).write_bytes((Path(__file__).parent/'design-assets'/(face+suffix)).read_bytes())

 before=text
 # Explicit authorisation: remove the redundant in-page legal navigation tabs, not the shared header.
 removed_tabs=[]
 for tab in [n for n in Tree(text).nodes if n['attrs'].get('class')=='lg-tabs']:
  removed_tabs.append(text[tab['start']:tab['end']])
 for fragment in removed_tabs:text=text.replace(fragment,'',1)
 if kind=='contact':text=text.replace('<h2>Six routes, one inbox</h2>','<h2>Five routes, one inbox</h2>')
 tree=Tree(text);hero=next(n for n in tree.nodes if n['tag']=='section' and 'hero' in n['attrs'].get('class','').split());label,title,lede,note,rows,fine=LESSONS[kind];e=lambda x:html.escape(x,quote=True)
 review=re.search(r'<li><b>Reviewed</b><span>(.*?)</span></li>',text[hero['start']:hero['end']],re.S);review_html='<p class="ps-page-review">Reviewed: '+review[1]+'</p>' if review else ''
 row_html=''.join('<div class="ps-note-row"><span>'+e(a)+'</span><b>'+e(b)+'</b></div>' for a,b in rows)
 newhero='<section class="hero legal ps-hero" data-service-lesson="'+kind+'"><div class="hero-in"><div class="hero-copy"><p class="hero-badge"><i aria-hidden="true"></i>A financial reading principle</p><h1>'+e(title)+'</h1><p class="hero-lede">'+e(lede)+'</p><p class="ps-hero-foot">CONTEXT BEFORE CONCLUSIONS</p></div><div class="note-wrap"><aside class="note legal ps-financial-note" aria-label="Financial learning note"><span class="ps-note-label">FINANCIAL FIELD NOTE</span><h2>'+e(note)+'</h2>'+row_html+'<p class="note-fine">'+e(fine)+'</p></aside></div></div></section>'
 text=text[:hero['start']]+newhero+text[hero['end']:]
 tree=Tree(text);sections=[n for n in tree.nodes if n['tag']=='section' and 'sy-scene' in n['attrs'].get('class','').split()];assert len(sections)==len(COMPOSITIONS[kind]),(kind,len(sections))
 links=[];edits=[]
 for i,n in enumerate(sections):
  heading=next(c for c in tree.nodes if c['tag']=='h2' and n['open_end']<=c['start']<n['close_start']);title=plain(text[heading['open_end']:heading['close_start']]);anchor='ps-'+kind+'-'+str(i+1);links.append((anchor,title));tag=text[n['start']:n['open_end']];tag=tag[:-1]+' id="'+anchor+'" data-service-section="'+COMPOSITIONS[kind][i]+'" data-chapter="'+str(i+1).zfill(2)+'">';edits.append((n['start'],n['open_end'],tag))
 for a,b,repl in sorted(edits,reverse=True):text=text[:a]+repl+text[b:]
 # The contact FAQ is fully readable by default, including with JavaScript disabled.
 if kind=='contact':
  faq=next(n for n in Tree(text).nodes if n['attrs'].get('data-service-section')=='answers');fragment=text[faq['start']:faq['end']];fragment=re.sub(r'<details(?![^>]*\bopen\b)([^>]*)>',r'<details open\1>',fragment);text=text[:faq['start']]+fragment+text[faq['end']:]
 nav='<div class="ps-page-intro" data-service-insert="true"><div><span class="ps-page-kicker">SCALAR YIELD / '+e(label)+'</span><p class="ps-page-title">'+{'contact':'A direct line to the desk.','privacy':'Your information. Your choices.','disclaimer':'Understand the boundary.','terms':'The conditions, clearly set out.'}[kind]+'</p>'+review_html+'</div><span class="ps-page-mark" aria-hidden="true">'+{'contact':'↗','privacy':'◎','disclaimer':'≠','terms':'§'}[kind]+'</span></div><nav class="ps-contents" aria-label="'+e(label)+' sections" data-service-insert="true"><span class="ps-contents-label">ON THIS PAGE</span><ol>'+''.join('<li><a href="#'+anchor+'"><span aria-hidden="true">'+str(i+1).zfill(2)+'</span>'+e(title)+'</a></li>' for i,(anchor,title) in enumerate(links))+'</ol></nav>'
 nav=nav.split('<nav class="ps-contents"',1)[0]
 text,n=re.subn(r'(<div class="about-wrap[^\"]*">)',lambda m:m[0]+nav,text,count=1);assert n==1
 if kind=='privacy':
  marker='data-service-section="choices"';tree=Tree(text);section=next(n for n in tree.nodes if n['attrs'].get('data-service-section')=='choices');text=text[:section['close_start']]+'<div class="ps-privacy-actions" data-service-insert="true"><button type="button" data-ps-privacy hidden>Review privacy choices</button><p>Opens the existing consent controls. Reading this policy does not change your choice.</p></div>'+text[section['close_start']:]
 text=decorate_service_page(text,kind)
 # Header/footer and every original main paragraph/link/script remain untouched.
 for pattern in [r'<div class="topbar".*?</nav>',r'<footer class="site-footer">.*?</footer>']:
  assert re.search(pattern,before,re.S)[0]==re.search(pattern,text,re.S)[0],(kind,'Shared chrome altered')
 for script in re.findall(r'<script\b[^>]*>.*?</script>',before,re.S):assert script in text,(kind,'Original script changed')
 oldmain=re.search(r'<main\b.*?</main>',before,re.S)[0];newmain=re.search(r'<main\b.*?</main>',text,re.S)[0]
 for para in re.findall(r'<p\b[^>]*>.*?</p>',oldmain,re.S):assert para in newmain,(kind,'Policy paragraph changed')
 for fragment in removed_tabs:oldmain=oldmain.replace(fragment,'',1)
 for a in re.findall(r'<a\b[^>]*>.*?</a>',oldmain,re.S):assert a in newmain,(kind,'Original link changed')
 for ext in ['css','js']:
  blob=(Path(__file__).parent/'design-assets'/('service-pages.'+ext)).read_bytes();asset='service-pages.'+hashlib.sha256(blob).hexdigest()[:12]+'.'+ext;(main/'assets'/asset).write_bytes(blob)
  dep='<link rel="stylesheet" href="/assets/'+asset+'" data-service-design="'+kind+'">' if ext=='css' else '<script defer src="/assets/'+asset+'" data-service-design="'+kind+'"></script>';tag='</head>' if ext=='css' else '</body>';text=text.replace(tag,dep+tag,1)
 return text
