"""Local read-only preview of prepared Pages assets plus exact detail-Worker ownership."""
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import json,mimetypes,urllib.parse,os
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';records=json.loads((OUT/'release/route-manifest.json').read_text())['records'];owners={r['path']:(OUT/f'details-{r["worker"]}'/'assets'/r['path'].lstrip('/')/'index.html') for r in records if 'id' in r}
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  path=urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
  redirects=OUT/'meaningful-taxonomy-validation.json'
  if redirects.exists():
   mapping=json.loads(redirects.read_text()).get('redirects',{});target=mapping.get(path) or mapping.get(path.removesuffix('index.html').rstrip('/')+'/')
   if target:self.send_response(301);self.send_header('Location',target);self.end_headers();return
  file=owners.get(path)
  if file is None:
   file=(OUT/'main'/path.lstrip('/')).resolve()
   if not file.is_relative_to((OUT/'main').resolve()):self.send_error(403);return
   if file.is_dir():file=file/'index.html'
  if not file.is_file():self.send_error(404);return
  data=file.read_bytes();self.send_response(200)
  if path in owners:self.send_header('X-Robots-Tag','noindex, nofollow')
  self.send_header('Content-Type',mimetypes.guess_type(file.name)[0] or 'application/octet-stream');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def log_message(self,*args):pass
port=int(os.environ.get('SY_PREVIEW_PORT','8790'));print('Read-only prepared release preview on',port,flush=True);ThreadingHTTPServer(('0.0.0.0',port),Handler).serve_forever()
