# Design notes

## Philosophy: Quiet Instrument

The poster is treated as a measuring instrument: white paper, one navy, one crimson, and three
colors that belong to the data (blue = target-only, orange = rejection sampling, green = block
verification). Every colored mark means the same thing everywhere on the sheet.

Space does the organizing. There are no boxes around sections; 1.5 in of empty paper frames the
sheet, 0.6 in gutters separate three columns, and a thin navy rule opens each section. Only two
blocks are filled with navy, and they hold what a passer-by should leave with: the main findings
at the top and the conclusions at the bottom right.

Type sets the reading distance. The title (90 pt) and the four findings (54 pt) read from across
the room, the section headings (36 pt) from 3 to 5 ft, and the body (20 pt) at arm's length. Large
light crimson numerals give the reading order, and the Objective section points each question to
the numbered section that answers it.

Each figure carries one statement, written as its section heading. Text next to a figure says what
to see in it, not how it was made.

## Check against the Harvard Catalyst poster rubric

| Criterion | How the poster meets it |
|---|---|
| Organization and flow | Sections numbered 1 to 6 in reading order; Q1 to Q4 point to section numbers |
| Graphics | Verifier colors fixed across all figures and tables; numerals and navy blocks as anchors |
| Data visualization | One figure per result, labeled axes with units, direct value labels on key points |
| Text | Title 90 pt, headings 36 pt, body 20 pt, 8 to 10 words per line; text covers about 42% of the sheet |
| White space | 1.5 in margins on all edges, 0.6 in gutters, no boxed sections |
| Objectives | Stated under the heading "Objective" as four questions |
| Main points | "Main findings" band under the title and a "Conclusions for serving" block |

## Logo

`src/poster.html` has a slot at the top right of the header for the Harvard SEAS logo. Download the
official PNG from the SEAS brand-assets site (Harvard login) and save it as
`src/assets/seas-logo.png`, then rebuild. The slot stays empty while the file is absent. Use the
official file unchanged and do not place non-Harvard logos next to it.
