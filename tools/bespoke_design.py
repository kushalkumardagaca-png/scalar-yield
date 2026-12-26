"""Content-led compositions for existing pages; exact copy and controls are invariant."""
from html.parser import HTMLParser
import html,re,collections
VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
class Tree(HTMLParser):
 def __init__(self,text):
  super().__init__(convert_charrefs=False);self.text=text;self.lines=[0];self.lines += [m.end() for m in re.finditer('\n',text)];self.stack=[];self.nodes=[];self.feed(text)
 def pos(self):
  line,col=self.getpos();return self.lines[line-1]+col
 def handle_starttag(self,tag,attrs):
  start=self.pos();node={'tag':tag,'attrs':dict(attrs),'start':start,'open_end':start+len(self.get_starttag_text()),'parent':self.stack[-1] if self.stack else None};self.nodes.append(node)
  if tag not in VOID:self.stack.append(node)
  else:node.update(close_start=node['open_end'],end=node['open_end'])
 def handle_startendtag(self,tag,attrs):
  start=self.pos();self.nodes.append({'tag':tag,'attrs':dict(attrs),'start':start,'open_end':start+len(self.get_starttag_text()),'close_start':start+len(self.get_starttag_text()),'end':start+len(self.get_starttag_text()),'parent':self.stack[-1] if self.stack else None})
 def handle_endtag(self,tag):
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i]['tag']==tag:
    node=self.stack[i];node['close_start']=self.pos();node['end']=self.text.index('>',self.pos())+1;del self.stack[i:];break

def plain(text):return ' '.join(html.unescape(re.sub('<[^>]+>',' ',text)).split())
def add_attrs(tag,classes='',**attrs):
 if classes:
  if re.search(r'\bclass=',tag):tag=re.sub(r'\bclass=([\"\'])(.*?)\1',lambda m:'class='+m[1]+m[2]+' '+classes+m[1],tag,count=1)
  else:tag=tag[:-1]+' class="'+classes+'">'
 for key,value in attrs.items():tag=tag[:-1]+' '+key.replace('_','-')+'="'+html.escape(str(value),quote=True)+'">'
 return tag
PROFILES={
 'privacy':['byline','journey','ledger','choice','margin-note','service-map','network','statute','retention','rights','regional','age','footnotes'],
 'terms':['protection','preamble','access','comparison','licence','correspondence','tools','identity','external','limitations','change','law','closing'],
 'disclaimer':['protection','preamble','scope','distinction','boundaries','byline','projection','tools','risk','uncertainty','misconceptions','independence','directory','sources','law'],
 'contact':['dispatch','routes','preflight','channels','questions','signature'],
 'news':['editorial','workflow','directory','expectations','standards','archive'],
 'articles':['reading','structure','directory','boundaries','standards','archive'],
 'home':['orientation','directory'],
 'sitemap':['orientation','directory','personal-index','corporate-index','atlas-index','channels','dispatch','colophon'],
 'author':['byline','portrait-type','standards','independence','sources'],
 'editorial-standards':['preamble','sources','workflow','verification','corrections','independence','licence','footnotes'],
}
def family_for(rel):
 if rel=='index.html':return 'home'
 if rel=='404.html':return 'recovery'
 section=rel.split('/')[0]
 if section in {'calculators','corporate-calculators'}:return ('personal' if section=='calculators' else 'corporate')+('-hub' if rel.count('/')==1 else '-tool')
 if section=='money-atlas':return 'atlas-hub' if rel.count('/')==1 else 'country-dossier'
 if section=='categories':return 'field-guide'
 return section

def composition(family,heading,index,inner):
 if family in PROFILES:return PROFILES[family][index] if index<len(PROFILES[family]) else 'appendix-'+str(index+1)
 h=heading.lower()
 if family.endswith('-tool'):
  if 'formula' in h:return 'formula'
  if 'numbers' in h or 'working' in h:return 'anatomy'
  if 'before' in h:return 'decision-notes'
  if 'related' in h:return 'next-desks'
  return 'workbench-'+str(index+1)
 if family.endswith('-hub') and family!='atlas-hub':
  if 'every' in h or index==0:return 'directory'
  if any(x in h for x in ['borrow','repay']):return 'borrowing'
  if any(x in h for x in ['save','invest']):return 'investing'
  if any(x in h for x in ['plan','income']):return 'income'
  return 'desk-group-'+str(index+1)
 if family=='country-dossier':
  if 'macro' in h:return 'macro'
  if 'tax' in h:return 'tax'
  if 'take-home' in h or 'salary' in h:return 'payslip'
  if 'measure' in h:return 'indicator-register'
  if 'leave' in h:return 'limitations'
  if 'source' in h:return 'sources'
  return 'regional-directory'
 return 'chapter-'+str(index+1)

def restyle_content(text,rel):
 tree=Tree(text);main=next(n for n in tree.nodes if n['tag']=='main');family=family_for(rel);edits=[];counts=collections.Counter()
 sections=[n for n in tree.nodes if n['tag']=='section' and 'ab-sec' in n['attrs'].get('class','').split() and main['open_end']<=n['start']<main['close_start']]
 for index,node in enumerate(sections):
  heading=next((n for n in tree.nodes if n['tag']=='h2' and n['parent'] is node),None);inner=text[node['open_end']:node['close_start']];title=plain(text[heading['open_end']:heading['close_start']]) if heading else plain(inner)[:100]
  kind='about-'+str(index+1) if family=='about' else composition(family,title,index,inner);counts[kind]+=1;tag=text[node['start']:node['open_end']];classes='sy-scene sy-module-'+kind
  if family=='about':classes+=' scene scene-'+str(index+1)
  tag=add_attrs(tag,classes,data_composition=kind)
  if family!='about' and heading:
   inner=text[node['open_end']:heading['start']]+'<div class="sy-scene-heading">'+text[heading['start']:heading['end']]+'</div><div class="sy-scene-content">'+text[heading['end']:node['close_start']]+'</div>'
  assert plain(inner)==plain(text[node['open_end']:node['close_start']]),(rel,index,'content changed')
  edits.append((node['start'],node['end'],tag+inner+text[node['close_start']:node['end']]))
 edits.append((main['start'],main['open_end'],add_attrs(text[main['start']:main['open_end']],'sy-bespoke sy-bespoke-'+family+(' about-story' if family=='about' else ''),data_page_design=family)))
 for start,end,value in sorted(edits,reverse=True):text=text[:start]+value+text[end:]
 return text,{'page_design':family,'content_compositions':dict(counts),'sections':len(sections)}
