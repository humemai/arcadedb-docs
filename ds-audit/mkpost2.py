import json
F=json.load(open('figures.json')); d,s=F['docs'],F['studio']; t=open('table.md').read()
B='https://github.com/humemai/arcadedb-docs/tree/ds-audit-screenshots/ds-audit'
cp=d['chars_per_line_median_by_width']; rw=s['result_pane_widths']
post=f"""Thank you again for the first two pull requests. Before suggesting more, I measured both front ends at 360, 768, 1280 and 1920 px in light and dark: the docs site is steady on overflow and tables, but its prose line length runs from {cp['360']} to {cp['1920']} characters across those widths, Studio's query result pane is {rw['360']} px wide at 360 px, and the two front ends use {d['font_size_count']} and {s['font_size_count']} distinct font sizes and {d['spacing_count']} and {s['spacing_count']} distinct spacing values. I suggest the design-system repo grows beyond colours in small steps, starting with type and spacing tokens.

{t}
The suggested order, smallest and least visible first:

1. A type scale and a spacing scale as tokens, plus the focus ring and a minimum target size. Nothing changes on screen until a front end chooses to use them.
2. A table rule (a named scroll wrapper that can be reached by keyboard) and a code block rule (scroll inside the block).
3. Breakpoints and a line length cap with a page container. This is the most visible step, so it comes last.

The structure comes from the HumemAI side, where the design system has sections on layout across screen sizes, tables and base rules (focus, skip link); only the structure, not the look. ArcadeDB keeps its own brand.

Do you want these in the design-system repo? If yes, I will open one small pull request per step there, starting with step 1. I filed one issue to track the list: https://github.com/ArcadeData/design-system/issues/4

<details>
<summary>Method, limits and screenshots</summary>

Headless Chromium through Playwright. Docs pages ({d['measurements']} measurements): the landing page, a long prose page (concepts/vector-search), a wide table page (reference/settings) and a code-heavy page (reference/java-api/java-select-api). Studio ({s['measurements']} measurements): its static files from `main` (before the shared-tokens pull request) with an ArcadeDB 26.11.1 server behind them, logged in as root on a sample database with one vertex type of 24 properties, 300 rows and 400 edges. Fifteen views: Login, Query (empty), the editor with a 20-column multi-line query, the result table, the JSON view and the graph view of `select from Item`, and the Database, Server, Profiler, Security, Cluster, API, Info, Settings and Support tabs. Light and dark use the system setting on the docs site and the stored Studio theme.

How each figure is measured: page overflow is `scrollWidth` minus `clientWidth` of the page. A table counts as wider than its box when its `scrollWidth` exceeds its container, and as wrapped when an ancestor scrolls sideways. Characters per line is the median over paragraphs of more than 250 characters of text length divided by the number of rendered lines, never a `ch` value. Fonts, font sizes and spacing values are the distinct computed values over visible elements (margin, padding and gap; generic fallbacks count as families). Keyboard focus walks every Tab stop on each page and view until the focus returns to the start or leaves the page, with a cap of 300 stops per page; no page reached the cap. A stop counts as visible when it has an outline or a box shadow. Touch targets are links, buttons and form controls under 24 px in width or height at 360 px; inline links inside text are excluded. Code blocks are `pre` elements on the docs site and the CodeMirror editor and the JSON view in Studio.

Limits: Studio has no paragraph over 250 characters in any view, so there is no line length figure for it. The result pane width is the width of the result area of the query tab. The `{s['tab_missing_examples'][0].split('#')[0].lower()}`-type controls without a ring in Studio include, for example, {', '.join('`'+x+'`' for x in s['tab_missing_examples'][:3])}. The docs site was only measured with the system colour setting, since it has no manual toggle.

Screenshots (viewport size, one per view, width and theme), the figures as JSON, and the scripts are on a branch of my fork, not meant for merging: [{B}]({B})

</details>

Edit: added Studio's result, record, graph and editor views, and every Tab stop instead of the first 12."""
assert '—' not in post
open('post2.md','w').write(post)
