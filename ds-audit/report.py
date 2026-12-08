import json,statistics,os
D=os.path.expanduser('~/build-scratch/ds-audit')
raw=json.load(open(D+'/figures-raw.json'))+json.load(open(D+'/figures-studio-raw.json'))
ok=[m for m in raw if 'error' not in m]; errs=[m for m in raw if 'error' in m]
F={'errors':[(m['site'],m['page'],m['theme'],m['width']) for m in errs]}
def sel(site,**k): return [m for m in ok if m['site']==site and all(m.get(a)==b for a,b in k.items())]
for site in ['docs','studio']:
    ms=sel(site); f={}
    f['measurements']=len(ms); f['pages']=sorted({m['page'] for m in ms})
    f['overflow_cells']=sum(1 for m in ms if m['overflow_px']>0)
    f['overflow_max_px']=max(m['overflow_px'] for m in ms)
    m3=[m for m in ms if m['width']==360]
    f['tables_360']=sum(m['tables'] for m in m3)//2
    f['tables_exceeding_360']=sum(m['tables_exceeding'] for m in m3)//2
    f['tables_exceeding_no_wrapper_360']=sum(m['tables_exceeding_no_scroll_wrapper'] for m in m3)//2
    f['tables_exceeding_no_wrapper_any']=sum(m['tables_exceeding_no_scroll_wrapper'] for m in ms)
    cp={}
    for w in [360,768,1280,1920]:
        v=[m['chars_per_line_median'] for m in ms if m['width']==w and m['theme']=='light' and m['chars_per_line_median']]
        cp[w]=round(statistics.median(v),1) if v else None
    f['chars_per_line_median_by_width']=cp
    f['prose_paragraphs_max']=max(m['prose_paragraphs_gt250'] for m in ms)
    fam=set();sz=set();sp=set()
    for m in ms: fam|=set(m['font_families']);sz|=set(m['font_sizes']);sp|=set(m['spacing_values'])
    f['font_families']=sorted(fam);f['font_family_count']=len(fam);f['font_size_count']=len(sz);f['spacing_count']=len(sp)
    f['focus_tested']=sum(m['focus_tested'] for m in ms);f['focus_visible']=sum(m['focus_visible'] for m in ms)
    f['interactive_360']=sum(m['interactive'] for m in m3)//2
    f['targets_lt24_360']=sum(m['targets_lt24'] for m in m3)//2
    f['targets_lt24_noninline_360']=sum(m['targets_lt24_excluding_inline_links'] for m in m3)//2
    f['pre_total_360']=sum(m['pre'] for m in m3)//2
    f['pre_clipped_any']=sum(m['pre_clipped'] for m in ms)
    f['pre_beyond_viewport_any']=sum(m['pre_beyond_viewport'] for m in ms)
    f['pre_scrollable_360']=sum(m['pre_scrollable'] for m in m3)//2
    F[site]=f
json.dump(F,open(D+'/figures.json','w'),indent=1)
d,s=F['docs'],F['studio']
def cp(f): return ' / '.join(str(f['chars_per_line_median_by_width'][w]) if f['chars_per_line_median_by_width'][w] else 'n/a' for w in [360,768,1280,1920])
rows=[
("Page scrolls sideways (cells of "+str(d['measurements'])+" / "+str(s['measurements'])+")",f"{d['overflow_cells']}",f"{s['overflow_cells']}","Keep it at zero with a shared layout check at the four widths"),
("Tables wider than their box at 360 px: total, of which without a scroll wrapper",f"{d['tables_exceeding_360']} of {d['tables_360']}, {d['tables_exceeding_no_wrapper_360']} unwrapped","not measured (no table on the pages reached)","One table rule: a named, keyboard-focusable scroll wrapper"),
("Code blocks clipped (not scrollable)",f"{d['pre_clipped_any']} of {d['pre_total_360']}","not measured (no code block on the pages reached)","One code block rule: scroll inside the block"),
("Characters per line, prose over 250 chars, at 360 / 768 / 1280 / 1920 px",cp(d),"n/a (no prose over 250 chars)","A line length cap (about 80) and a page container"),
("Font families in use",f"{d['font_family_count']}",f"{s['font_family_count']}","One type family pair as tokens"),
("Distinct font sizes in use",f"{d['font_size_count']}",f"{s['font_size_count']}","A type scale as tokens"),
("Distinct spacing values in use",f"{d['spacing_count']}",f"{s['spacing_count']}","A spacing scale as tokens"),
("Links and buttons with a visible keyboard focus",f"{d['focus_visible']} of {d['focus_tested']}",f"{s['focus_visible']} of {s['focus_tested']}","The focus ring token, written once"),
("Touch targets under 24 px at 360 px (inline links excluded)",f"{d['targets_lt24_noninline_360']} of {d['interactive_360']}",f"{s['targets_lt24_noninline_360']} of {s['interactive_360']}","A minimum target size rule"),
]
md="| Item | Docs site | Studio | Suggestion |\n|---|---|---|---|\n"+"\n".join("| "+" | ".join(r)+" |" for r in rows)+"\n"
open(D+'/table.md','w').write(md);print(md);print(json.dumps(F['errors']))
print(d['font_families'],s['font_families'],d['font_size_count'],s['font_size_count'])
