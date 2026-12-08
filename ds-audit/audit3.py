import json, os, re, time, threading, urllib.request, http.server, socketserver, sys
exec(open(os.path.expanduser('~/build-scratch/ds-audit/studio_audit.py')).read().split('VIEWS=')[0].replace("exec(src)","exec(src)"))
WALK=r"""
() => { const e=document.activeElement; if(!e||e===document.body||e===document.documentElement) return {end:true};
 window.__seen=window.__seen||new Set(); if(window.__seen.has(e)) return {end:true};
 window.__seen.add(e); const s=getComputedStyle(e); const ol=s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0; const bs=s.boxShadow&&s.boxShadow!=='none';
 const r=e.getBoundingClientRect();
 return {vis:ol||!!bs, name:(e.tagName+(e.id?'#'+e.id:'')+(e.className&&typeof e.className==='string'?'.'+e.className.split(' ')[0]:'')).slice(0,60), shown:r.width>0&&r.height>0}}
"""
def walk(pg,cap=300):
    pg.evaluate("window.__seen=new Set();window.scrollTo(0,0);document.activeElement&&document.activeElement.blur()")
    n=v=0;bad=[];capped=False
    for i in range(cap):
        pg.keyboard.press('Tab'); r=pg.evaluate(WALK)
        if r.get('end'): break
        if not r['shown']: continue
        n+=1; v+= 1 if r['vis'] else 0
        if not r['vis'] and len(bad)<5: bad.append(r['name'])
    else: capped=True
    return dict(tab_stops=n,tab_stops_visible=v,tab_capped=capped,tab_missing=bad)
def measure2(pg):
    o=pg.evaluate(JS); o.update(walk(pg))
    o['cm_clipped']=pg.evaluate("()=>{const c=[...document.querySelectorAll('.CodeMirror-scroll')].filter(e=>e.getBoundingClientRect().width>0);return {cm:c.length,cm_overflow:c.filter(e=>e.scrollWidth>e.clientWidth+1).length,cm_clipped:c.filter(e=>e.scrollWidth>e.clientWidth+1&&!/(auto|scroll)/.test(getComputedStyle(e).overflowX)).length}}")
    return o

PANE=r"""()=>{const out={};const q=s=>document.querySelector(s);
 const pane=q('#tab-table');out.pane_w=pane?Math.round(pane.getBoundingClientRect().width):null;
 const tq=q('#tab-query');out.query_tab_w=tq?Math.round(tq.getBoundingClientRect().width):null;
 const t=[...document.querySelectorAll('#tab-table table')].filter(e=>e.getBoundingClientRect().width>0);
 out.tables=t.length; if(t.length){const big=t.sort((a,b)=>b.scrollWidth-a.scrollWidth)[0];out.table_w=big.scrollWidth;let p=big.parentElement,sc=null;while(p&&p!==document.body){if(/(auto|scroll)/.test(getComputedStyle(p).overflowX)){sc=p;break}p=p.parentElement}
  out.scroll_wrapper=!!sc;out.scroll_w=sc?sc.clientWidth:null;out.scroll_inner=sc?sc.scrollWidth:null;out.wrapper_class=sc?sc.className.slice(0,40):null}
 const j=q('#tab-json');out.json_w=j?Math.round(j.getBoundingClientRect().width):null;
 const pr=[...document.querySelectorAll('#tab-json pre,#tab-json .CodeMirror-scroll,#tab-json textarea')].filter(e=>e.getBoundingClientRect().width>0);
 out.json_blocks=pr.length;out.json_scroll=pr.filter(e=>/(auto|scroll)/.test(getComputedStyle(e).overflowX)).length;out.json_clipped=pr.filter(e=>e.scrollWidth>e.clientWidth+1&&!/(auto|scroll)/.test(getComputedStyle(e).overflowX)).length;
 const prose=[...document.querySelectorAll('p,li,div,span,small,label')].filter(e=>e.children.length==0&&e.textContent.trim().length>100&&e.getBoundingClientRect().width>0).map(e=>e.textContent.trim().length);out.text_blocks_gt100=prose.length;out.text_blocks_gt250=prose.filter(n=>n>250).length;
 return out}"""
res=[]
with sync_playwright() as p:
  b=p.chromium.launch()
  for w in WIDTHS:
    ctx=b.new_context(viewport={'width':w,'height':900}); pg=ctx.new_page()
    pg.goto('http://127.0.0.1:8766/',wait_until='load'); pg.wait_for_timeout(2500)
    pg.fill('#inputUserName','root'); pg.fill('#inputUserPassword','playwithdata123'); pg.keyboard.press('Enter'); pg.wait_for_timeout(3000)
    pg.evaluate("editor.setValue('select from Item limit 100');executeCommand()"); pg.wait_for_timeout(3500)
    for v,t in [('table','tab-table-sel'),('json','tab-json-sel')]:
        pg.evaluate(f"document.getElementById('{t}').click()"); pg.wait_for_timeout(1500)
        m=pg.evaluate(PANE); m.update(width=w,view=v); res.append(m); print(m,flush=True)
    ctx.close()
  b.close()
json.dump(res,open(OUT+'/figures-studio-pane.json','w'),indent=1)
