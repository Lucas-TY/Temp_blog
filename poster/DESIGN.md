# Design notes

## Philosophy: Quiet Instrument (Refined)

The poster is designed as a precision measuring instrument: crisp white paper, deep Harvard navy
(`#0f223d`), restrained Harvard crimson (`#a51c30`), and a colorblind-safe categorical triad from the blue-red
research palette reserved exclusively for the three verifiers (steel blue `#2f67b5` = target-only, salmon
`#de7350` = rejection sampling, brick `#9c3d3a` = block verification; sequential fills use the blue ramp
`#e7edf4` → `#4973a8`). Every colored mark means the same thing
everywhere on the sheet—legend pill, tables, and all six charts.

Space does the organizing. Sections remain unboxed on white paper with 1.5 in outer margins on all
four edges, 0.58 in column gutters, and dual-tone architectural top rules (a crimson lead segment
extending into a crisp navy hairline). Only two gradient-navy anchors are filled—Main Quantitative
Findings at the top and Conclusions for Serving at the bottom right—framing the entire sheet.

Type and icons set the reading distance. Title (88 pt) and headline KPIs (46 pt with custom vector
icons) read from across the room; section headings (33 pt) with light crimson numerals (`1`–`6`) and
minimalist vector icons (`Objective`, `Experimental Setup`, `Conclusions`) read from 3 to 5 ft; body
text (18.6 pt, `Inter` / `Inter Display`) reads cleanly at arm's length. An inline SVG pipeline
schematic in Objective explains `k`, `p`, `q`, `α_i`, and `τ` in one glance.

## Check against the Harvard Catalyst poster rubric

| Criterion | How the poster meets it |
|---|---|
| Organization and flow | Sections numbered 1 to 6 in reading order; Q1–Q4 point directly to section numbers with pill badges |
| Graphics & iconography | Unified verifier color system across pill key, tables, and charts; custom vector icons + inline decoding schematic |
| Data visualization | One claim-driven figure per section, category banding, navy τ-heatmap, highlighted flat-bucket divergence (`6.9×`), `±0.024` error band |
| Text & depth | Title 88 pt, headings 34.5 pt, body 19.5 pt; ~40% text coverage; focused on high-level quantitative results without low-level implementation clutter |
| White space | Exact 1.5 in margins on all edges, 0.58 in gutters, unboxed sections, balanced 3-column rhythm |
| Objectives | Stated under "Objective" with a visual pipeline diagram and four linked research questions |
| Main points | "Main quantitative findings" banner with KPI icons at top + "Conclusions for Serving" anchor at bottom right |

## Logo

The header carries the official Harvard SEAS logo, `src/assets/seas-logo.svg`, unmodified: no
redrawing, recoloring, or re-spacing. No other logo is placed on the poster.
