import json,statistics,os
D=os.path.expanduser('~/build-scratch/ds-audit')
docs=[m for m in json.load(open(D+'/figures-raw.json')) if m['site']=='docs']
focus={(m['page'],m['theme'],m['width']):m for m in json.load(open(D+'/figures-docs-focus.json'))}
for m in docs:
    f=focus[(m['page'],m['theme'],m['width'])]; m['tab_stops']=f['tab_stops'];m['tab_stops_visible']=f['tab_stops_visible'];m['tab_capped']=f['tab_capped'];m['tab_missing']=f['tab_missing']
st=json.load(open(D+'/figures-studio2-raw.json')); errs=[m for m in st if 'error' in m]; st=[m for m in st if 'error' not in m]
pane=json.load(open(D+'/figures-studio-pane.json'))
F={'errors':[(m['page'],m['theme'],m['width']) for m in errs]}
def agg(ms):
    f={'measurements':len(ms),'pages':sorted({m['page'] for m in ms})}
    f['overflow_cells']=sum(1 for m in ms if m['overflow_px']>0)
    m3=[m for m in ms if m['width']==360 and m['theme']=='light']
    f['tables_360']=sum(m['tables'] for m in m3); f['tables_exceeding_360']=sum(m['tables_exceeding'] for m in m3); f['tables_exceeding_no_wrapper_360']=sum(m['tables_exceeding_no_scroll_wrapper'] for m in m3)
    f['tables_exceeding_no_wrapper_any']=sum(m['tables_exceeding_no_scroll_wrapper'] for m in ms)
    cp={}
    for w in [360,768,1280,1920]:
        v=[m['chars_per_line_median'] for m in ms if m['width']==w and m['theme']=='light' and m['chars_per_line_median']]
        cp[w]=round(statistics.median(v),1) if v else None
    f['chars_per_line_median_by_width']=cp; f['prose_paragraphs_max']=max(m['prose_paragraphs_gt250'] for m in ms)
    fam=set();sz=set();sp=set()
    for m in ms: fam|=set(m['font_families']);sz|=set(m['font_sizes']);sp|=set(m['spacing_values'])
    f.update(font_families=sorted(fam),font_family_count=len(fam),font_size_count=len(sz),spacing_count=len(sp))
    f['tab_stops']=sum(m['tab_stops'] for m in ms); f['tab_stops_visible']=sum(m['tab_stops_visible'] for m in ms); f['tab_capped_cells']=sum(1 for m in ms if m['tab_capped'])
    f['tab_missing_examples']=sorted({x for m in ms for x in m['tab_missing']})[:8]
    f['interactive_360']=sum(m['interactive'] for m in m3); f['targets_lt24_noninline_360']=sum(m['targets_lt24_excluding_inline_links'] for m in m3)
    f['pre_total_360']=sum(m['pre'] for m in m3); f['pre_clipped_any']=sum(m['pre_clipped'] for m in ms)
    return f
F['docs']=agg(docs); F['studio']=agg(st)
s=F['studio']
cm=[m for m in st if m['page'] in('editor-long-query','result-table','result-json','result-graph','query')]
s['codemirror_blocks']=sum(m['cm_clipped']['cm'] for m in cm); s['codemirror_clipped']=sum(m['cm_clipped']['cm_clipped'] for m in cm)
s['json_blocks']=sum(p.get('json_blocks',0) for p in pane); s['json_clipped']=sum(p.get('json_clipped',0) for p in pane)
s['result_grid_width_px']=pane[0].get('table_w'); s['result_grid_wrapper_widths']={p['width']:p['scroll_w'] for p in pane if p['view']=='table'}
s['result_pane_widths']={p['width']:p['pane_w'] for p in pane if p['view']=='table'}
s['result_grid_in_scroll_wrapper']=all(p.get('scroll_wrapper') for p in pane if p['view']=='table')
s['text_blocks_gt250_pane']=sum(p['text_blocks_gt250'] for p in pane)
json.dump(F,open(D+'/figures.json','w'),indent=1)
d=F['docs']
def cps(f): 
    v=f['chars_per_line_median_by_width']; return ' / '.join(str(v[w]) if v[w] else 'n/a' for w in [360,768,1280,1920])
rw=s['result_pane_widths']
rows=[
(f"Page scrolls sideways (cells: {d['measurements']} docs, {s['measurements']} Studio)",d['overflow_cells'],s['overflow_cells'],"Keep it at zero with a shared layout check at the four widths"),
("Tables at 360 px: wider than their box, of which without a scroll wrapper",f"{d['tables_exceeding_360']} of {d['tables_360']}, {d['tables_exceeding_no_wrapper_360']} unwrapped",f"{s['tables_exceeding_360']} of {s['tables_360']}, {s['tables_exceeding_no_wrapper_360']} unwrapped (result grid {s['result_grid_width_px']} px wide, scrolls in a wrapper at all four widths)","One table rule: a named, keyboard-focusable scroll wrapper"),
("Code blocks clipped (docs `pre`; Studio editor and JSON view)",f"{d['pre_clipped_any']} of {d['pre_total_360']}",f"{s['codemirror_clipped']+s['json_clipped']} of {s['codemirror_blocks']+s['json_blocks']}","One code block rule: scroll inside the block"),
("Characters per line, prose over 250 chars, at 360 / 768 / 1280 / 1920 px",cps(d),"n/a (no paragraph over 250 chars in any of 15 views)","A line length cap (about 80) and a page container"),
("Width of the query result pane at 360 / 768 / 1280 / 1920 px","n/a",' / '.join(f"{rw[w]} px" for w in [360,768,1280,1920]),"Breakpoints: below a set width the side rails collapse"),
("Font families in use",d['font_family_count'],s['font_family_count'],"One type family pair as tokens"),
("Distinct font sizes in use",d['font_size_count'],s['font_size_count'],"A type scale as tokens"),
("Distinct spacing values in use",d['spacing_count'],s['spacing_count'],"A spacing scale as tokens"),
(f"Tab stops with a visible focus ring (every stop, cap 300 per page; {d['tab_capped_cells']} docs and {s['tab_capped_cells']} Studio cells hit the cap)",f"{d['tab_stops_visible']} of {d['tab_stops']}",f"{s['tab_stops_visible']} of {s['tab_stops']}","The focus ring token, written once"),
("Touch targets under 24 px at 360 px (inline links excluded)",f"{d['targets_lt24_noninline_360']} of {d['interactive_360']}",f"{s['targets_lt24_noninline_360']} of {s['interactive_360']}","A minimum target size rule"),
]
md="| Item | Docs site | Studio | Suggestion |\n|---|---|---|---|\n"+"\n".join("| "+" | ".join(str(c) for c in r)+" |" for r in rows)+"\n"
open(D+'/table.md','w').write(md); print(md); print(F['errors'],s['tab_missing_examples'],d['tab_missing_examples'],s['codemirror_blocks'],s['json_blocks'])
