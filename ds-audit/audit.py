import json, sys, statistics, subprocess, time, os
from playwright.sync_api import sync_playwright
OUT=os.path.expanduser('~/build-scratch/ds-audit'); SHOT=OUT+'/shots'; os.makedirs(SHOT,exist_ok=True)
D='https://docs.arcadedb.com/arcadedb/'
PAGES=[('docs','vector-search-concepts','https://docs.arcadedb.com/arcadedb/concepts/vector-search','prose'),
 ('docs','settings-reference','https://docs.arcadedb.com/arcadedb/reference/settings','wide table'),
 ('docs','java-select-api','https://docs.arcadedb.com/arcadedb/reference/java-api/java-select-api','code'),
 ('docs','home','https://docs.arcadedb.com/arcadedb/','landing')]
SB='http://127.0.0.1:8765/'
for n in ['index','api','support','settings']:
    PAGES.append(('studio',n,SB+n+'.html','studio'))
WIDTHS=[360,768,1280,1920]
JS=r"""
() => {
 const vis=e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!='hidden'&&s.display!='none'};
 const all=[...document.body.querySelectorAll('*')].filter(vis);
 const vw=document.documentElement.clientWidth;
 const o={vw, scrollW:document.documentElement.scrollWidth};
 o.overflow_px=Math.max(0,o.scrollW-vw);
 // tables
 const tabs=[...document.querySelectorAll('table')].filter(vis);
 let wide=0,wideNoWrap=0;
 for(const t of tabs){const r=t.getBoundingClientRect();let p=t.parentElement,wrapped=false,cont=null;
  while(p&&p!==document.body){const s=getComputedStyle(p);if(!cont)cont=p;if(/(auto|scroll)/.test(s.overflowX)){wrapped=true;break}p=p.parentElement}
  const cw=cont?cont.getBoundingClientRect().width:vw;
  const exceeds=t.scrollWidth>cont.clientWidth+1||r.right>vw+1;
  if(exceeds){wide++;if(!wrapped)wideNoWrap++}}
 o.tables=tabs.length;o.tables_exceeding=wide;o.tables_exceeding_no_scroll_wrapper=wideNoWrap;
 // chars per line
 const cpl=[];
 for(const p of document.querySelectorAll('p,li,dd')){ if(!vis(p))continue; if(p.querySelector('p,li,ul,ol,pre,table'))continue;
  const txt=p.textContent.replace(/\s+/g,' ').trim(); if(txt.length<=250)continue;
  const w=document.createTreeWalker(p,NodeFilter.SHOW_TEXT);let tops=new Set(),n;
  while(n=w.nextNode()){if(!n.textContent.trim())continue;const rg=document.createRange();rg.selectNodeContents(n);for(const rc of rg.getClientRects()){if(rc.width>0)tops.add(Math.round(rc.top/4))}}
  // distinct line tops (merge close)
  const lines=tops.size; if(lines>0)cpl.push(txt.length/lines)}
 o.prose_paragraphs_gt250=cpl.length;
 o.chars_per_line_median=cpl.length?Math.round(cpl.sort((a,b)=>a-b)[Math.floor(cpl.length/2)]*10)/10:null;
 // fonts
 const fam=new Set(),sizes=new Set(),famsz=new Set();
 for(const e of all){const hasText=[...e.childNodes].some(c=>c.nodeType==3&&c.textContent.trim());if(!hasText)continue;
  const s=getComputedStyle(e);const f=s.fontFamily.split(',')[0].replace(/["']/g,'').trim();fam.add(f);sizes.add(s.fontSize);famsz.add(f+'|'+s.fontSize)}
 o.font_families=[...fam].sort();o.font_family_count=fam.size;o.font_size_count=sizes.size;o.font_sizes=[...sizes].sort((a,b)=>parseFloat(a)-parseFloat(b));
 // spacing
 const sp=new Set();
 for(const e of all){const s=getComputedStyle(e);for(const k of ['marginTop','marginRight','marginBottom','marginLeft','paddingTop','paddingRight','paddingBottom','paddingLeft','rowGap','columnGap']){const v=s[k];if(!v||v==='normal'||v==='auto')continue;const f=parseFloat(v);if(f>0)sp.add(Math.round(f*10)/10)}}
 o.spacing_value_count=sp.size;o.spacing_values=[...sp].sort((a,b)=>a-b);
 // code
 const pres=[...document.querySelectorAll('pre')].filter(vis);let clipped=0,scroll=0,out=0;
 for(const p of pres){const s=getComputedStyle(p);const ov=p.scrollWidth>p.clientWidth+1;
  if(ov){if(/(auto|scroll)/.test(s.overflowX))scroll++;else clipped++}
  if(p.getBoundingClientRect().right>vw+1)out++}
 o.pre=pres.length;o.pre_scrollable=scroll;o.pre_clipped=clipped;o.pre_beyond_viewport=out;
 // touch targets
 const it=[...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=button],[tabindex="0"]')].filter(vis);
 let small=0,smallBlock=0;const ex=[];
 for(const e of it){const r=e.getBoundingClientRect();if(r.width<24||r.height<24){small++;const d=getComputedStyle(e).display;const inl=d==='inline'&&e.tagName==='A';if(!inl){smallBlock++;if(ex.length<5)ex.push((e.tagName+'.'+(e.className||'')).slice(0,50)+' '+Math.round(r.width)+'x'+Math.round(r.height))}}}
 o.interactive=it.length;o.targets_lt24=small;o.targets_lt24_excluding_inline_links=smallBlock;o.target_examples=ex;
 return o}
"""
FOCUS=r"""
() => { const e=document.activeElement; if(!e||e===document.body) return null; const s=getComputedStyle(e);
 const ol=s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0; const bs=s.boxShadow&&s.boxShadow!=='none';
 return {tag:e.tagName,ol,bs:!!bs,vis:ol||!!bs}}
"""
def measure(pg,theme,w):
    o=pg.evaluate(JS)
    # focus
    pg.evaluate("window.scrollTo(0,0);document.activeElement&&document.activeElement.blur()")
    tested=vis=0
    for i in range(12):
        pg.keyboard.press('Tab'); r=pg.evaluate(FOCUS)
        if r and r['tag'] in('A','BUTTON','INPUT','SELECT','TEXTAREA'):
            tested+=1; vis+= 1 if r['vis'] else 0
    o['focus_tested']=tested;o['focus_visible']=vis
    return o
res=[]
srv=subprocess.Popen(['python3','-m','http.server','8765','--bind','127.0.0.1','--directory',OUT+'/studio/src/main/resources/static'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for site,name,url,kind in PAGES:
      for theme in ['light','dark']:
        for w in WIDTHS:
          ctx=b.new_context(viewport={'width':w,'height':900},color_scheme=theme)
          if site=='studio':
              ctx.add_init_script(f"localStorage.setItem('studio-theme','{theme}')")
          pg=ctx.new_page()
          try:
            pg.goto(url,wait_until='load',timeout=60000); pg.wait_for_timeout(1500)
            m=measure(pg,theme,w)
            m.update(site=site,page=name,kind=kind,theme=theme,width=w,url=url,
              data_theme=pg.evaluate("document.documentElement.getAttribute('data-theme')"))
            pg.screenshot(path=f"{SHOT}/{site}-{name}-{w}-{theme}.png",full_page=(w<=768 or kind!='landing') and False)
            res.append(m); print(site,name,theme,w,m['overflow_px'],m['chars_per_line_median'],flush=True)
          except Exception as e:
            print('ERR',site,name,theme,w,e,flush=True); res.append(dict(site=site,page=name,theme=theme,width=w,error=str(e)))
          ctx.close()
    b.close()
finally: srv.terminate()
json.dump(res,open(OUT+'/figures-raw.json','w'),indent=1)
