"""Exercise new static search routes without JS and check responsive rendering."""
import argparse
import json
import threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from search_discovery import PROVINCES

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True);parser.add_argument('--executable');args=parser.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    origin=f'http://127.0.0.1:{server.server_port}'
    paths=[f'{kind}/{slug}.html' for kind in ('funeral-halls/provinces','burial-places') for slug in ['index',*PROVINCES.values()]]
    paths+=['index.html','cost.html','cremation-burial-guide.html','regions.html','snuh-funeral.html']
    results=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True,**({'executable_path':args.executable} if args.executable else {}))
            for width in (390,1280):
                context=browser.new_context(viewport={'width':width,'height':900})
                def route(req):
                    parsed=urlsplit(req.request.url)
                    if parsed.hostname=='www.dahamsangjo.co.kr':
                        local=ROOT/parsed.path.lstrip('/')
                        if local.is_file():req.fulfill(path=str(local));return
                    if not req.request.url.startswith(origin):req.fulfill(status=200,content_type='application/javascript',body='');return
                    req.continue_()
                context.route('**/*',route)
                for path in paths:
                    page=context.new_page();errors=[];missing=[]
                    page.on('pageerror',lambda err:errors.append(str(err)))
                    page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
                    page.on('response',lambda r:missing.append(r.url) if r.status>=400 else None)
                    response=page.goto(origin+'/'+path,wait_until='load')
                    page.evaluate('document.fonts.ready')
                    page.locator('img').evaluate_all("imgs=>Promise.all(imgs.map(i=>{i.loading='eager';return i.decode().catch(()=>{});} ))")
                    assert response.status==200,path
                    assert page.locator('h1').count()==1,path
                    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1'),path+' overflow'
                    assert not page.locator('img').evaluate_all('imgs=>imgs.some(i=>!i.complete||!i.naturalWidth)'),path+' image'
                    assert not errors,(path,errors)
                    assert not missing,(path,missing)
                    if page.locator('#hall-filter').count():
                        page.locator('#hall-filter').fill('시설명없음-test-no-match-123')
                        assert page.locator('.hall-card:visible').count()==0,path+' filter'
                        page.locator('#hall-filter').fill('')
                        assert page.locator('.hall-card:visible').count()>0,path+' reset'
                    if path in ('burial-places/gyeonggi.html','funeral-halls/provinces/seoul.html','burial-places/index.html'):
                        page.screenshot(path=str(out/(path.replace('/','-')+f'-{width}.png')))
                    results.append({'path':path,'width':width,'result':'PASS'})
                    page.close()
                context.close()
            context=browser.new_context(java_script_enabled=False)
            for path in paths[:36]:
                page=context.new_page();page.goto(origin+'/'+path)
                assert page.locator('main a').count()>0
                if not path.endswith('index.html'):assert page.locator('.hall-card').count()>0
                page.close()
            browser.close()
        (out/'report.json').write_text(json.dumps({'result':'PASS','responsive_checks':len(results),'no_js_pages':36,'checks':results},ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'result':'PASS','responsive_checks':len(results),'no_js_pages':36}))
    finally:server.shutdown()

if __name__=='__main__':main()
