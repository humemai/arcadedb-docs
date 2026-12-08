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
which=sys.argv[1]
res=[]
LONGQ="SELECT property_number_00, property_number_01, property_number_02, property_number_03, property_number_04, property_number_05, property_number_06, property_number_07, property_number_08, property_number_09,\\n property_number_10, property_number_11, property_number_12, property_number_13, property_number_14, property_number_15, property_number_16, property_number_17, property_number_18, property_number_19\\nFROM Item\\nWHERE property_number_10 > 1000 AND property_number_11 < 900000 AND property_number_12 > 0.5 AND property_number_00 LIKE 'value 1%' AND property_number_16 = true\\nORDER BY property_number_10 DESC, property_number_12 ASC\\nLIMIT 100"
VIEWS=[('login',None,None),('query',None,None),
 ('editor-long-query',None,f"editor.setValue(\"{LONGQ}\")"),
 ('result-table','tab-table-sel',"editor.setValue('select from Item limit 100');executeCommand()"),
 ('result-json','tab-json-sel',None),
 ('result-graph','tab-graph-sel',"editor.setValue('select from Item limit 40');executeCommand()"),
 ('database','tab-database-sel',None),('server','tab-server-sel',None),('profiler','tab-profiler-sel',None),('security','tab-security-sel',None),('cluster','tab-cluster-sel',None),('api','tab-api-sel',None),('info','tab-resources-sel',None),('settings','tab-settings-sel',None),('support','tab-support-sel',None)]
with sync_playwright() as p:
  b=p.chromium.launch()
  if which=='docs':
    for site,name,url,kind in PAGES[:4]:
      for theme in ['light','dark']:
        for w in WIDTHS:
          ctx=b.new_context(viewport={'width':w,'height':900},color_scheme=theme); pg=ctx.new_page()
          try:
            pg.goto(url,wait_until='load',timeout=60000); pg.wait_for_timeout(1000)
            m=walk(pg); m.update(site='docs',page=name,theme=theme,width=w); res.append(m); print(name,theme,w,m['tab_stops'],m['tab_stops_visible'],m['tab_capped'],flush=True)
          except Exception as e: print('ERR',name,e,flush=True)
          ctx.close()
    json.dump(res,open(OUT+'/figures-docs-focus.json','w'),indent=1)
  else:
    for theme in ['light','dark']:
      for w in WIDTHS:
        ctx=b.new_context(viewport={'width':w,'height':900},color_scheme=theme)
        ctx.add_init_script(f"localStorage.setItem('studio-theme','{theme}')"); pg=ctx.new_page()
        pg.goto('http://127.0.0.1:8766/',wait_until='load'); pg.wait_for_timeout(2500)
        for name,tab,pre in VIEWS:
          try:
            if name=='login': pass
            else:
              if name=='query':
                pg.fill('#inputUserName','root'); pg.fill('#inputUserPassword','playwithdata123'); pg.keyboard.press('Enter'); pg.wait_for_timeout(3000)
              if name.startswith('result') or name=='editor-long-query': pg.evaluate("document.getElementById('tab-query-sel').click()"); pg.wait_for_timeout(500)
              if pre: pg.evaluate(pre); pg.wait_for_timeout(3500)
              if tab: pg.evaluate(f"document.getElementById('{tab}').click()"); pg.wait_for_timeout(2000)
            m=measure2(pg)
            m.update(site='studio',page=name,theme=theme,width=w,kind='studio')
            pg.screenshot(path=f"{SHOT}/studio2-{name}-{w}-{theme}.png")
            res.append(m); print(name,theme,w,m['tables'],m['tab_stops'],m['tab_stops_visible'],m['tab_capped'],flush=True)
          except Exception as e:
            print('ERR',name,theme,w,str(e)[:200],flush=True); res.append(dict(site='studio',page=name,theme=theme,width=w,error=str(e)[:300]))
        ctx.close()
    json.dump(res,open(OUT+'/figures-studio2-raw.json','w'),indent=1)
  b.close()
