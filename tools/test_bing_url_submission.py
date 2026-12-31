"""Offline Bing API safety and automatic-submission tests. No network/secrets."""
import io,json,tempfile,unittest,urllib.error
from pathlib import Path
from unittest.mock import MagicMock,patch
import bing_url_submission as b
class Tests(unittest.TestCase):
 def test_scope(self):
  for u in ['https://scalar-yield.pages.dev/','https://www.scalaryield.com/','http://scalaryield.com/','https://scalaryield.com/instruments/equi-000001/','https://scalaryield.com/?x=1','https://scalaryield.com.evil.test/']:
   self.assertFalse(b.eligible(u),u)
  self.assertTrue(b.eligible(b.BASE+'/lanes/current/'))
 def test_fingerprint_eligibility(self):
  text=('<html><head><meta name="robots" content="index,follow"><link rel="canonical" href="'+b.SITE+'"></head><body>100</body></html>').encode()
  first=b.fingerprint(b.SITE,{},text);self.assertNotEqual(first,b.fingerprint(b.SITE,{},text.replace(b'100',b'101')))
  for body,headers in [(text.replace(b'index,follow',b'noindex,follow'),{}),(text,{'X-Robots-Tag':'noindex'}),(text.replace(b'href="'+b.SITE.encode()+b'"',b'href="https://other.test/"'),{})]:
   with self.assertRaises(b.SafeError):b.fingerprint(b.SITE,headers,body)
 def test_pending_changed_only(self):
  self.assertEqual(b.pending({b.SITE:'x'},{b.SITE:'x'}),[])
  self.assertEqual(b.pending({b.SITE:'y'},{b.SITE:'x'}),[b.SITE])
  with self.assertRaises(b.SafeError):b.pending({'https://bad.test/':'x'},{})
 def test_quota(self):
  for reply,expected in [({'DailyQuota':10,'MonthlyQuota':100},10),({'DailyQuota':10,'MonthlyQuota':3},3),({'DailyQuota':0},0)]:
   with patch.object(b,'bing',return_value=reply):self.assertEqual(b.quota('secret'),expected)
  with patch.object(b,'bing',return_value={'ErrorCode':1}):
   with self.assertRaises(b.SafeError):b.quota('secret')
 def test_submit_contract(self):
  with patch.object(b,'bing',return_value=None)as api:
   b.submit('secret',[b.SITE]);api.assert_called_once_with('SubmitUrlbatch','secret',{'siteUrl':b.SITE,'urlList':[b.SITE]})
  for urls in [[],['https://scalar-yield.pages.dev/'],[b.SITE]*501]:
   with self.assertRaises(b.SafeError):b.submit('secret',urls)
 def test_key_never_in_error(self):
  key='DO_NOT_EXPOSE_API_SECRET'
  with patch.object(b.urllib.request,'urlopen',side_effect=urllib.error.HTTPError('https://example.test/?apikey='+key,403,'bad '+key,{},None)):
   try:b.bing('GetUrlSubmissionQuota',key)
   except b.SafeError as e:self.assertNotIn(key,str(e));self.assertIn('403',str(e))
   else:self.fail('Expected a safe API error')
 def test_run_initial_partial_then_unchanged(self):
  current={b.SITE:'a',b.BASE+'/about/':'b',b.BASE+'/contact/':'c'}
  with patch.object(b,'verified_production',return_value='verified'),patch.object(b,'live_inventory',return_value=current),patch.object(b,'load_state',return_value=({'version':1,'site':b.SITE,'accepted':{}},None)),patch.object(b,'quota',return_value=2),patch.object(b,'submit')as submit,patch.object(b,'save_state',return_value='state')as save:
   r=b.run('secret');self.assertEqual(r['submitted_this_run'],2);self.assertEqual(r['pending_urls'],1);self.assertEqual(r['status'],'PARTIAL');self.assertEqual(len(submit.call_args.args[1]),2);self.assertEqual(len(save.call_args.args[0]['accepted']),2)
  with patch.object(b,'verified_production',return_value='verified'),patch.object(b,'live_inventory',return_value=current),patch.object(b,'load_state',return_value=({'version':1,'site':b.SITE,'accepted':current.copy()},'state')),patch.object(b,'quota')as quota,patch.object(b,'submit')as submit,patch.object(b,'save_state',return_value='state'):
   r=b.run('secret');self.assertEqual(r['status'],'NO_CHANGES');quota.assert_not_called();submit.assert_not_called()
 def test_failed_submission_not_recorded(self):
  with patch.object(b,'verified_production',return_value='verified'),patch.object(b,'live_inventory',return_value={b.SITE:'a'}),patch.object(b,'load_state',return_value=({'version':1,'site':b.SITE,'accepted':{}},None)),patch.object(b,'quota',return_value=10),patch.object(b,'submit',side_effect=b.SafeError('Rejected')),patch.object(b,'save_state')as save:
   with self.assertRaises(b.SafeError):b.run('secret')
   save.assert_not_called()
 def test_changed_production_defers(self):
  with patch.object(b,'verified_production',side_effect=['one','two']),patch.object(b,'live_inventory',return_value={b.SITE:'a'}),patch.object(b,'load_state',return_value=({'version':1,'site':b.SITE,'accepted':{}},None)),patch.object(b,'quota',return_value=10),patch.object(b,'submit')as submit:
   with self.assertRaises(b.SafeError):b.run('secret')
   submit.assert_not_called()
 def test_nested_sitemaps_verified_manifest(self):
  import hashlib
  pages={b.SITE:'a'*64,b.BASE+'/gold/':'b'*64};raw=json.dumps({'version':1,'host':'scalaryield.com','pages':pages}).encode()
  contents={b.BASE+'/sitemap.xml':b'<sitemapindex><sitemap><loc>https://scalaryield.com/sitemaps/part.xml</loc></sitemap></sitemapindex>',b.BASE+'/sitemaps/part.xml':('<urlset>'+''.join('<url><loc>'+u+'</loc></url>'for u in pages)+'</urlset>').encode(),b.BASE+'/.well-known/url-publication.json':raw}
  with patch.object(b,'_ACTIVE_VERIFICATION',{'publication_manifest_sha256':hashlib.sha256(raw).hexdigest()}),patch.object(b,'_USE_MANIFEST',False),patch.object(b,'fetch',side_effect=lambda u:({},contents[u])):
   self.assertEqual(b.live_inventory(),pages);self.assertTrue(b._USE_MANIFEST)
  with patch.object(b,'_ACTIVE_VERIFICATION',{'publication_manifest_sha256':'0'*64}),patch.object(b,'fetch',side_effect=lambda u:({},contents[u])):
   with self.assertRaises(b.SafeError):b.live_inventory()
 def test_untrusted_sitemap_part_rejected(self):
  with patch.object(b,'fetch',return_value=({},b'<sitemapindex><sitemap><loc>https://evil.test/map.xml</loc></sitemap></sitemapindex>'))as fetch:
   with self.assertRaises(b.SafeError):b.live_inventory()
   self.assertEqual(fetch.call_count,1)
 def test_named_instruments_eligible_not_legacy(self):
  self.assertTrue(b.eligible(b.BASE+'/gold/'));self.assertTrue(b.eligible(b.BASE+'/apple-inc/'))
  self.assertFalse(b.eligible(b.BASE+'/instruments/'));self.assertFalse(b.eligible(b.BASE+'/instruments/equi-000025/'))
 def test_manifest_batches_checked_before_submission(self):
  text=('<meta name="robots" content="index,follow"><link rel="canonical" href="'+b.BASE+'/gold/">').encode()
  with patch.object(b,'fetch',return_value=({},text)):b.validate_live_batch([b.BASE+'/gold/'])
  with patch.object(b,'fetch',return_value=({'X-Robots-Tag':'noindex'},text)):
   with self.assertRaises(b.SafeError):b.validate_live_batch([b.BASE+'/gold/'])
 def test_workflow_wiring(self):
  w=(b.ROOT/'.github/workflows/bing-url-submission.yml').read_text()
  for required in ['workflow_run:','schedule:','workflow_dispatch:','secrets.BING_WEBMASTER_API_KEY','python tools/bing_url_submission.py','cancel-in-progress: false','contents: write']:
   self.assertIn(required,w)
  self.assertNotIn('secrets.CLOUDFLARE_API_TOKEN',w)
if __name__=='__main__':unittest.main(verbosity=2)
