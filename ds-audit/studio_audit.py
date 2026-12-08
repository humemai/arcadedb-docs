import json, os, re, time, threading, urllib.request, http.server, socketserver
src=open(os.path.expanduser('~/build-scratch/ds-audit/audit.py')).read().split('res=[]')[0]
exec(src)
STATIC=OUT+'/studio/src/main/resources/static'
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do(self):
        if self.path.startswith('/api/'):
            ln=int(self.headers.get('Content-Length') or 0); body=self.rfile.read(ln) if ln else None
            rq=urllib.request.Request('http://127.0.0.1:2490'+self.path,data=body,method=self.command)
            for k,v in self.headers.items():
                if k.lower() not in('host','content-length'): rq.add_header(k,v)
            try: r=urllib.request.urlopen(rq)
            except urllib.error.HTTPError as e: r=e
            d=r.read(); self.send_response(r.status)
            for k,v in r.headers.items():
                if k.lower() not in('transfer-encoding','connection','content-length'): self.send_header(k,v)
            self.send_header('Content-Length',str(len(d))); self.end_headers(); self.wfile.write(d); return
        p=self.path.split('?')[0].lstrip('/') or 'index.html'
        f=os.path.join(STATIC,p)
        if not os.path.isfile(f): self.send_response(404); self.end_headers(); return
        d=open(f,'rb').read()
        if p.endswith('.html'):
            t=d.decode()
            for _ in range(3): t=re.sub(r'\$\{include:([^}]+)\}',lambda m:open(os.path.join(STATIC,m.group(1))).read(),t)
            d=t.encode()
        ct={'html':'text/html','css':'text/css','js':'application/javascript','svg':'image/svg+xml','json':'application/json','woff2':'font/woff2','png':'image/png'}.get(p.rsplit('.',1)[-1],'application/octet-stream')
        self.send_response(200); self.send_header('Content-Type',ct); self.send_header('Content-Length',str(len(d))); self.end_headers(); self.wfile.write(d)
    do_GET=do_POST=do_PUT=do_DELETE=do
class S(socketserver.ThreadingMixIn,http.server.HTTPServer): daemon_threads=True
srv=S(('127.0.0.1',8766),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
VIEWS=[('login',None),('query','tab-query-sel'),('database','tab-database-sel'),('server','tab-server-sel'),('api','tab-api-sel'),('settings','tab-settings-sel'),('support','tab-support-sel')]
res=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for theme in ['light','dark']:
        for w in WIDTHS:
            ctx=b.new_context(viewport={'width':w,'height':900},color_scheme=theme)
            ctx.add_init_script(f"localStorage.setItem('studio-theme','{theme}')")
            pg=ctx.new_page()
            for name,tab in VIEWS:
                try:
                    if name=='login':
                        pg.goto('http://127.0.0.1:8766/',wait_until='load'); pg.wait_for_timeout(2500)
                    else:
                        if name=='query':
                            pg.fill('#inputUserName','root'); pg.fill('#inputUserPassword','playwithdata123')
                            pg.keyboard.press('Enter'); pg.wait_for_timeout(3000)
                        pg.evaluate(f"document.getElementById('{tab}').click()"); pg.wait_for_timeout(2000)
                    m=measure(pg,theme,w)
                    m.update(site='studio',page=name,kind='studio',theme=theme,width=w,url='studio '+name,data_theme=pg.evaluate("document.documentElement.getAttribute('data-theme')"))
                    pg.screenshot(path=f"{SHOT}/studio-{name}-{w}-{theme}.png")
                    res.append(m); print(name,theme,w,m['interactive'],m['tables'],m['overflow_px'],flush=True)
                except Exception as e:
                    print('ERR',name,theme,w,str(e)[:200],flush=True); res.append(dict(site='studio',page=name,theme=theme,width=w,error=str(e)[:300]))
            ctx.close()
    b.close()
json.dump(res,open(OUT+'/figures-studio-raw.json','w'),indent=1)
