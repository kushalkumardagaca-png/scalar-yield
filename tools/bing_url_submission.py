"""Bing URL Submission API automation. Secrets stay exclusively in Actions.
Reads verified live .com sitemap, submits only new/changed indexable pages,
checks actual quota and persists accepted fingerprints in a separate Git branch.
"""
from pathlib import Path
from html.parser import HTMLParser
import concurrent.futures,hashlib,json,os,re,subprocess,sys,urllib.error,urllib.parse,urllib.request,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];BASE='https://scalaryield.com';SITE=BASE+'/';API='https://ssl.bing.com/webmaster/api.svc/json/';REF='refs/heads/bing-url-submission-state';REMOTE='refs/remotes/origin/bing-url-submission-state'
class SafeError(Exception):pass
_ACTIVE_VERIFICATION={};_USE_MANIFEST=False

def git(*args,input=None):
 try:return subprocess.check_output(['git',*args],cwd=ROOT,input=input,stderr=subprocess.PIPE)
 except subprocess.CalledProcessError:raise SafeError('Git state operation failed; accepted state was not discarded')from None

def eligible(url):
 u=urllib.parse.urlsplit(url)
 return u.scheme=='https'and u.netloc=='scalaryield.com'and not u.query and not u.fragment and not(u.path=='/instruments'or u.path.startswith('/instruments/'))

class Head(HTMLParser):
 def __init__(self):super().__init__();self.canon=[];self.robots=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='link'and a.get('rel','').lower()=='canonical':self.canon.append(a.get('href'))
  if tag=='meta'and a.get('name','').lower()in('robots','bingbot'):self.robots.append(a.get('content',''))

def fetch(url):
 request=urllib.request.Request(url,headers={'User-Agent':'ScalarYieldBingSubmission/1.0'})
 try:
  with urllib.request.urlopen(request,timeout=40)as r:
   if r.status!=200 or r.url!=url:raise SafeError('Live URL is not a direct HTTP 200')
   return r.headers,r.read()
 except(urllib.error.HTTPError,urllib.error.URLError,TimeoutError):raise SafeError('Live website request failed; no URLs submitted from this run')from None

def fingerprint(url,headers,body):
 if not eligible(url):raise SafeError('Ineligible URL rejected')
 text=body.decode('utf-8');head=Head();head.feed(text)
 if head.canon!=[url]or 'noindex'in (' '.join(head.robots)+' '+headers.get('X-Robots-Tag','')).lower():raise SafeError('Sitemap includes noncanonical or nonindexable page')
 # Ignore Cloudflare telemetry metadata, not website content or calculations.
 text=re.sub(r'<script\b[^>]*\bsrc=[\"\x27]https://static\.cloudflareinsights\.com/[^>]*>.*?</script>','',text,flags=re.S|re.I)
 text=re.sub(r'href="/cdn-cgi/l/email-protection#[^"]*"','href="/cdn-cgi/l/email-protection#EMAIL"',text)
 text=re.sub(r'data-cfemail="[a-fA-F0-9]+"','data-cfemail="EMAIL"',text)
 return hashlib.sha256(text.encode()).hexdigest()

def live_inventory():
 global _USE_MANIFEST
 def sitemap(url,depth=0):
  if depth>2 or not eligible(url):raise SafeError('Unsafe sitemap nesting')
  _,body=fetch(url);root=ET.fromstring(body)
  if root.tag.endswith('sitemapindex'):
   parts=[n.text for n in root.findall('.//{*}loc')]
   if len(parts)>100:raise SafeError('Too many sitemap parts')
   return [u for part in parts for u in sitemap(part,depth+1)]
  return [n.text for n in root.findall('.//{*}loc')]
 urls=sitemap(BASE+'/sitemap.xml')
 if not urls or len(urls)!=len(set(urls))or not all(eligible(u)for u in urls):raise SafeError('Unsafe sitemap inventory; no submission')
 expected=_ACTIVE_VERIFICATION.get('publication_manifest_sha256')
 if expected:
  _,raw=fetch(BASE+'/.well-known/url-publication.json')
  if hashlib.sha256(raw).hexdigest()!=expected:raise SafeError('Publication manifest does not match verified production')
  data=json.loads(raw);pages=data.get('pages',{})
  if data.get('host')!='scalaryield.com'or data.get('version')!=1 or set(pages)!=set(urls)or not all(isinstance(v,str)and re.fullmatch('[0-9a-f]{64}',v)for v in pages.values()):raise SafeError('Invalid verified publication manifest')
  _USE_MANIFEST=True;return pages
 _USE_MANIFEST=False
 def one(url):
  headers,body=fetch(url);return url,fingerprint(url,headers,body)
 with concurrent.futures.ThreadPoolExecutor(max_workers=6)as pool:return dict(pool.map(one,sorted(urls)))

def validate_live_batch(urls):
 def check(url):
  headers,body=fetch(url);fingerprint(url,headers,body)
 with concurrent.futures.ThreadPoolExecutor(max_workers=6)as pool:list(pool.map(check,urls))

def pending(current,accepted):
 if not all(eligible(u)for u in current)or not all(eligible(u)for u in accepted):raise SafeError('Unsafe submission state')
 priority={u:i for i,u in enumerate([SITE,BASE+'/gold/',BASE+'/silver/',BASE+'/apple-inc/',BASE+'/about/',BASE+'/author/',BASE+'/calculators/',BASE+'/money-atlas/'])}
 return sorted((u for u,digest in current.items()if accepted.get(u)!=digest),key=lambda u:(priority.get(u,100),u))

def load_state():
 refs=git('ls-remote','--heads','origin',REF).decode().strip()
 if not refs:return {'version':1,'site':SITE,'accepted':{}},None
 git('fetch','--quiet','origin','+'+REF+':'+REMOTE);parent=git('rev-parse',REMOTE).decode().strip();state=json.loads(git('show',parent+':state.json'))
 if state.get('site')!=SITE or state.get('version')!=1:raise SafeError('Stored submission state is not valid for this site')
 if not all(eligible(u)for u in state['accepted']):raise SafeError('Foreign host or instrument in saved state')
 return state,parent

def save_state(state,parent,report):
 entries=[]
 for name,value in [('state.json',state),('last-run.json',report)]:
  data=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode();blob=git('hash-object','-w','--stdin',input=data).decode().strip();entries.append('100644 blob '+blob+'\t'+name+'\n')
 tree=git('mktree',input=''.join(sorted(entries)).encode()).decode().strip()
 env=dict(os.environ,GIT_AUTHOR_NAME='Scalar Yield Bing submissions',GIT_AUTHOR_EMAIL='deployment@users.noreply.github.com',GIT_COMMITTER_NAME='Scalar Yield Bing submissions',GIT_COMMITTER_EMAIL='deployment@users.noreply.github.com')
 try:
  commit=subprocess.check_output(['git','commit-tree',tree]+(['-p',parent]if parent else[]),cwd=ROOT,env=env,input=b'Record Bing submission results [skip ci]\n',stderr=subprocess.PIPE).decode().strip()
  subprocess.run(['git','push','--quiet','origin',commit+':'+REF],cwd=ROOT,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 except subprocess.CalledProcessError:raise SafeError('Could not save accepted URLs; next run may safely repeat those notifications')from None
 return commit

def bing(method,key,payload=None):
 if not key:raise SafeError('BING_WEBMASTER_API_KEY secret is missing or unavailable')
 params={'apikey':key}
 if payload is None:params['siteUrl']=SITE
 url=API+method+'?'+urllib.parse.urlencode(params)
 request=urllib.request.Request(url,data=json.dumps(payload).encode()if payload is not None else None,headers={'Content-Type':'application/json; charset=utf-8','User-Agent':'ScalarYieldBingSubmission/1.0'})
 try:
  with urllib.request.urlopen(request,timeout=45)as r:
   if r.status!=200:raise SafeError('Bing API did not accept the request')
   result=json.load(r)
 except urllib.error.HTTPError as e:raise SafeError('Bing API HTTP '+str(e.code)+'; check key, site ownership and available quota')from None
 except(urllib.error.URLError,TimeoutError):raise SafeError('Bing API connection failed; run will retry on the next trigger')from None
 except(ValueError,TypeError):raise SafeError('Unexpected Bing API response')from None
 if not isinstance(result,dict)or 'd'not in result:raise SafeError('Bing API returned an error instead of a success result')
 return result['d']

def quota(key):
 value=bing('GetUrlSubmissionQuota',key)
 if not isinstance(value,dict)or type(value.get('DailyQuota'))is not int:raise SafeError('Bing did not provide a valid submission quota')
 remaining=max(0,value['DailyQuota'])
 if type(value.get('MonthlyQuota'))is int:remaining=min(remaining,max(0,value['MonthlyQuota']))
 return remaining

def submit(key,urls):
 if not 0<len(urls)<=500 or not all(eligible(u)for u in urls):raise SafeError('Invalid Bing submission batch')
 result=bing('SubmitUrlbatch',key,{'siteUrl':SITE,'urlList':urls})
 if result is not None:raise SafeError('Bing did not confirm batch acceptance')

def verified_production():
 global _ACTIVE_VERIFICATION
 git('fetch','--quiet','origin','+refs/heads/selected-deployment-status:refs/remotes/origin/selected-deployment-status')
 report=json.loads(git('show','refs/remotes/origin/selected-deployment-status:deployment-status/latest.json'))
 if report.get('status')!='SUCCESS'or not report.get('production_verified'):raise SafeError('Latest production release is not verified; submission deferred')
 _ACTIVE_VERIFICATION=report.get('production_verification',{});return report['commit']

def run(key):
 production=verified_production();current=live_inventory();state,parent=load_state();accepted={u:h for u,h in state['accepted'].items()if u in current};todo=pending(current,accepted);remaining=quota(key)if todo else None
 if verified_production()!=production:raise SafeError('Production changed during checks; submission deferred to next run')
 selected=todo[:remaining]if remaining is not None else[]
 report={'status':'NO_CHANGES'if not todo else'PENDING_QUOTA','production_commit':production,'eligible_urls':len(current),'submitted_this_run':0,'pending_urls':len(todo),'available_quota_at_start':remaining,'submission_api':'Bing URL Submission API','current_named_instruments_included':_USE_MANIFEST,'legacy_instrument_urls_excluded':True,'pages_dev_excluded':True,'accepted_does_not_guarantee_indexing':True,'trigger':os.environ.get('GITHUB_EVENT_NAME','manual'),'workflow_run':os.environ.get('GITHUB_RUN_ID'),'automation_commit':os.environ.get('GITHUB_SHA')}
 for offset in range(0,len(selected),500):
  batch=selected[offset:offset+500]
  if _USE_MANIFEST:validate_live_batch(batch)
  submit(key,batch)
  accepted.update({u:current[u]for u in batch});report['submitted_this_run']+=len(batch);report['pending_urls']=len(todo)-report['submitted_this_run'];report['status']='PARTIAL'if report['pending_urls']else'ACCEPTED'
  # Save each accepted batch before attempting another: quota/network failures
  # cannot discard the successful batches from this run.
  state['accepted']=accepted;parent=save_state(state,parent,report)
 state['accepted']=accepted
 if not selected:parent=save_state(state,parent,report)
 report['state_saved']=True
 return report
def persist_failure(report):
 # Publish a non-secret diagnostic while retaining every accepted fingerprint,
 # including batches accepted before a later API failure.
 try:
  state,parent=load_state();save_state(state,parent,report)
 except Exception:pass

if __name__=='__main__':
 target=ROOT/'bing-submission-report.json'
 try:
  result=run(os.environ.get('BING_WEBMASTER_API_KEY','').strip());target.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
 except SafeError as e:
  result={'status':'FAILED','error':str(e),'secret_exposed':False,'workflow_run':os.environ.get('GITHUB_RUN_ID'),'automation_commit':os.environ.get('GITHUB_SHA')};persist_failure(result);target.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));sys.exit(1)
 except Exception:
  # Never print request objects, raw API bodies or exceptions containing URLs
  # because the authenticated Bing request URL contains the secret.
  result={'status':'FAILED','error':'Unexpected submission error; no secret details logged','workflow_run':os.environ.get('GITHUB_RUN_ID'),'automation_commit':os.environ.get('GITHUB_SHA')};persist_failure(result);target.write_text(json.dumps(result)+'\n');print('Bing submission failed without exposing secret details');sys.exit(1)
