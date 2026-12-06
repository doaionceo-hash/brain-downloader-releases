import os, tempfile, json, base64,hashlib,time,threading,sys, re
from pathlib import Path
from contextlib import ExitStack
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from playwright.sync_api import sync_playwright, expect
app=Path(os.environ['LOCALAPPDATA'])/'Programs/BRAIN Download/BRAIN-Download'
assert json.loads((app/'manifest.json').read_bytes())['version']=='3.3.7'
key=hashlib.sha256(base64.b64decode(json.loads((app/'manifest.json').read_bytes())['key'])).hexdigest()[:32]
eid=''.join(chr(97+int(i,16)) for i in key)
data=b'Brain123'*1024*1024
class Fixture(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path=='/':
   self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(b'<a download href="/sample.zip">Download</a>');return
  r=self.headers.get('Range'); m=re.match(r'bytes=(\d+)-(\d*)',r or '');a=int(m[1]) if m else 0;b=int(m[2]) if m and m[2] else len(data)-1
  self.send_response(206 if r else 200);self.send_header('Content-Type','application/zip');self.send_header('Content-Disposition','attachment; filename=sample.zip');self.send_header('Content-Length',str(b-a+1));self.send_header('Accept-Ranges','bytes')
  if r:self.send_header('Content-Range',f'bytes {a}-{b}/{len(data)}')
  self.end_headers()
  try:
   for i in range(a,b+1,65536):
    self.wfile.write(data[i:min(i+65536,b+1)]);time.sleep(.02)
  except OSError:pass
with tempfile.TemporaryDirectory() as tmp,ThreadingHTTPServer(('127.0.0.1',0),Fixture) as server,ExitStack() as teardown,sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 teardown.callback(server.shutdown)
 root=Path(tmp)
 ctx=pw.chromium.launch_persistent_context(str(root/'profile'),channel=os.environ.get('BRAIN_BROWSER','chromium'),headless=True,ignore_default_args=['--disable-extensions'],args=[f'--load-extension={app}',f'--disable-extensions-except={app}'])
 script=json.loads((app/'manifest.json').read_bytes())['background']['service_worker']
 worker_url=f'chrome-extension://{eid}/{script}'
 w=next((worker for worker in ctx.service_workers if worker.url==worker_url),None)
 if w is None:
  w=ctx.wait_for_event('serviceworker',predicate=lambda worker: worker.url==worker_url)
 p=ctx.new_page();p.goto(f'http://127.0.0.1:{server.server_port}');p.locator('a + span').wait_for(state='attached');p.locator('a').click()
 for _ in range(75):
  q=w.evaluate("async()=> (await chrome.storage.local.get('queue')).queue")
  if q and q[0]['state'] in ['done','error']:break
  p.wait_for_timeout(200)
 print([(j['kind'],j['state']) for j in q or []],flush=True)
 assert q and q[0]['kind']=='file' and q[0]['state']=='done' and Path(q[0]['path']).read_bytes()==data
 assert q[0]['handoff']=='closed' and 'originalId' not in q[0]
 original=w.evaluate("async()=> await chrome.downloads.search({})")
 assert len(original)==1 and original[0]['state']=='interrupted' and original[0]['error']=='USER_CANCELED'
 print('Browser placeholder retired after verified file completion',flush=True)
 # Exercise the UI's explicit connection check via the actual browser/native host.
 panel=ctx.new_page();panel.goto(f'chrome-extension://{eid}/popup.html')
 panel.locator('#settings').click()
 browser='edge' if os.environ.get('BRAIN_BROWSER')=='msedge' else 'chromium'
 panel.locator('#connectionBrowser').select_option(browser)
 panel.locator('#verifyConnection').click()
 expect(panel.locator('#connectionResult')).to_have_text('Đã xác nhận kết nối.',timeout=15000)
 record=json.loads((Path(os.environ['LOCALAPPDATA'])/'BRAIN Download/Connections'/f'{browser}.json').read_bytes())
 assert record['extension']==record['host']=='3.3.7'
 print('Native connection UI verified:',browser,flush=True)
 ctx.close()
