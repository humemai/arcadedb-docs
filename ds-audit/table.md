| Item | Docs site | Studio | Suggestion |
|---|---|---|---|
| Page scrolls sideways (cells: 32 docs, 120 Studio) | 0 | 0 | Keep it at zero with a shared layout check at the four widths |
| Tables at 360 px: wider than their box, of which without a scroll wrapper | 17 of 45, 0 unwrapped | 1 of 2, 0 unwrapped (result grid 4953 px wide, scrolls in a wrapper at all four widths) | One table rule: a named, keyboard-focusable scroll wrapper |
| Code blocks clipped (docs `pre`; Studio editor and JSON view) | 0 of 53 | 0 of 44 | One code block rule: scroll inside the block |
| Characters per line, prose over 250 chars, at 360 / 768 / 1280 / 1920 px | 33.4 / 62.9 / 63.8 / 76 | n/a (no paragraph over 250 chars in any of 15 views) | A line length cap (about 80) and a page container |
| Width of the query result pane at 360 / 768 / 1280 / 1920 px | n/a | 11 px / 419 px / 931 px / 1571 px | Breakpoints: below a set width the side rails collapse |
| Font families in use | 5 | 4 | One type family pair as tokens |
| Distinct font sizes in use | 47 | 32 | A type scale as tokens |
| Distinct spacing values in use | 65 | 49 | A spacing scale as tokens |
| Tab stops with a visible focus ring (every stop, cap 300 per page; 0 docs and 0 Studio cells hit the cap) | 3274 of 3274 | 1484 of 1640 | The focus ring token, written once |
| Touch targets under 24 px at 360 px (inline links excluded) | 0 of 289 | 67 of 432 | A minimum target size rule |
