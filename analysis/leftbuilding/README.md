# Task V: side view of the left building

Prompt 17 asked for the side view of the building at the left of the painting, the one with the outside stair and the man in red: its street side seen square-on, in floor-tile units, done like the side view of the house (Task III). Prompt 18 first cut the work down to the structure. Prompts 19 and 20 asked for it to be brought to the same quality as the house's side view; that work was cut off half way through the corrections and finished in Prompt 22. This folder holds that drawing.

Everything here comes from the image in this repository, with the camera found in Task I and the floor plan of Task II. No other source was used.

## Result

- **`side_view.jpg`** is the measured drawing: the street side of the building seen square-on from the street (the near end at the left), with dimension chains in tiles, five enlarged details (A stair block with the people on the landing, B small window, C parapet box and coping, D upper storey between the cornices, E dovecote storey), four sections (F coping, G lower cornice, H main cornice, I across the whole street side), the cut end of the main cornice as the painting shows it (J), and tables of dimensions and proportions.
- **`side_view_painting.jpg`** is the painting itself redrawn as a side view, every face in its own plane, with a grid of one tile, and next to it the projecting parts each straightened in its own plane (coping, lower cornice, sunk field of the upper storey, main cornice) and the brick face and the dovecote enlarged.
- **`side_view_overlay.jpg`** projects the measured drawing back onto the painting, as a check, with three enlarged crops; `edge_check.json` gives the same check in numbers.

The building has three parts, one behind the other. From the pavement upward:

| Part | Plane X | Depth Zr | From H | To H |
| --- | --- | --- | ---: | ---: |
| Brick stair block: a stair of 13 steps (8 seen) up to a landing, a stone parapet box with a marble panel and a moulded coping; an arched opening under the stair, a small window | −2.84 | picture's edge 2.52 to 7.10 (the stair by rule from −0.59) | 0 | 7.69 |
| Stone front, lower storey: ashlar, red band, lower cornice (0.40 out) | −4.2 (a choice) | picture's edge 6.58 to the far corner 15.46 | 0 | 11.77 |
| Stone front, upper storey: near and far piers, a field sunk 0.10 with two bays, each with a tall opening; red frieze, main cornice (0.59 out) | −4.2, field −4.30 | 6.58 to 15.46 | 11.77 | 16.89 |
| Dovecote storey: plastered, a gable roof across it, five pigeon holes, a framed opening, an upper hole, three poles with doves | −4.2 (flush) | 11.82 to 15.46 | about 16.9 (hidden to 19.0) | eaves 21.78, apex of the gable 24.20 |

Heights and depths on the brick face are good to about 0.01 to 0.04 tile. On the stone front and the dovecote they are good to 0.02 to 0.05 within the wall, but the whole wall moves with its plane, which the picture does not fix (choice 1): every depth (Zr + 5.95) and every height above the eye (H − 4.19) on it scales by |X|/4.2, so the far corner may lie anywhere from 13.93 to 17.35. Proportions within that wall do not change with it.

## What "side view" means here

The building stands at the left of the painting. Its long side runs into depth along the street, and that is the side the painting shows. **The side view is this street side seen square-on by a person standing in the street** (Prompt 16): the near end, toward the viewer of the painting, is at the left of the drawing, depth Zr runs to the right and height H runs up.

Coordinates are those of Tasks I and II, in tiles (one tile is one square of the pavement):

- **Zr**, depth: 0 at the line of the first pavement row, growing into the picture.
- **H**, height above the pavement.
- **X**, across the picture: the brick face of the stair block is the plane X = −2.84, the stone front X = −4.2. A part that stands out toward the street has a larger X.

**No lean is taken out.** The house's verticals lean in the painting (0.006 px per px), and Task III took that out. This building's verticals are upright: the near edges of the parapet box are upright within 0.5 px from y 1700 to 2100, and the far corner of the stone front is upright to 1 px over 1780 px (Task III's tracker, `analysis/sideview/lean_check.json`, gives −0.0015 for that corner, a quarter of the house's lean and the other way). The camera of Task I is used as it is.

## Method

1. **Camera.** From Task I: vanishing point (791.1, 2291.0) px, viewing distance 2269 px, eye 4.19 tiles above the pavement and 5.953 tiles in front of row 0. A point on a known plane X then has one depth and one height for each pixel.
2. **Straightening the painting.** `analysis/sideview/elev.py` (with `--lean 0`) redraws any plane X of the painting as a true side view. Parts in that plane come out in their true shape; parts in front of it come out displaced. Each part is therefore read on its own plane. How far a part stands out is found first: the cornices from their cut ends at the far corner, read pixel by pixel on the frontal plane of the corner (each end profile also predicts where its long edges fall on the wall view, to 0.03); the coping from its near end, which is seen square-on; the sinking of the upper storey's field from the lit side face of the far pier and from the underside band over the bays.
3. **Survey.** Three subagents measured the zones: the brick stair block with the people on it, the stone front, and the dovecote storey with the far end of both cornices. Their reports are in `survey_reports/` (116 measured parts, with series of joints, sections, checks against my earlier structure drawing, and lists of what is consistent, inconsistent and ambiguous). Where the reports disagreed with each other or with my earlier numbers, I looked at the painting and decided. `build_elevation.py` holds every decision as a comment and writes it into `elevation.json` (`decisions`: what, options, chosen, why); the choices are listed below.
4. **Drawing.** `analysis/sideview/draw.py analysis/leftbuilding` draws the three sheets from `elevation.json`. Outlines, frames, step ends, mouldings and dimensions are drawn from the measured numbers. The joints of the brickwork and the ashlar are traced from the straightened painting by a filter, each face in its own plane (brick block, stone front, sunk field, each member of the cornices and of the coping), so they sit where the painting has them. Where the straightened painting shows something that is not the wall there (the angel's wing, the stair block and its coping seen in front of the stone front, the people, the poles, the soffits of the cornices), the place is blanked and the courses are continued by rule from the measured joints, in a lighter grey. What the picture does not show at all is hatched or dashed.
5. **Check.** `side_view_overlay.jpg` projects the measured outlines back onto the painting. `check_edges.py` does the same in numbers: along each of the 172 straight lines that the picture shows, it looks for the strongest painted edge within 6 px and takes the median distance. The median over all lines is 0.75 px; 65 per cent of the lines lie within 1 px and 92 per cent within 2 px. The painting is full of edges, so some lines would land near one by chance: with every line moved 9 px sideways the figures are 2.25 px, 25 and 45 per cent. Eight lines have their strongest edge more than 3 px away. All of them have an edge of their own next to a stronger one: the two edges of the coping's thin curved member, the foot and the far side of the marble panel, the top of the frieze under the cornice, the far sides of a pigeon hole and of the framed opening, and one block end.

## The street side, part by part

All figures in tiles. "Out" means how far a part stands out from the face it belongs to.

**Brick stair block** (X −2.84; detail A). A brick face from the picture's left edge (Zr 2.52) to its far end at 7.10, where it stops against the stone front far behind; its end face is not seen. The bricks are red and ochre with white joints, about 0.42 long in half bond. There are 47 courses from the pavement to the landing; they meet every tread top, so stair and brickwork were laid out together. Courses grow lower going up: 0.127 at the foot, 0.11 at H 1 to 3, 0.089 under the landing (mean 0.106).

**Stair.** Eight grey stone slab ends are seen, flush with the brick face, each running 0.14 to 0.21 under the next one up (G, at the picture's edge, 0.33). The tread tops are 4.98 (the landing), 4.61, 4.25, 3.90, 3.53, 3.13, 2.75 and 2.31; the lowest slab's foot is at 1.92. The risers seen stand at 5.13, 4.63, 4.19, 3.73, 3.25 and 2.75: a rise of 0.37 (0.35 to 0.40; 0.44 between the two lowest) and a going of 0.476 (0.44 to 0.50). The slab ends grow from 0.53 (the landing slab) to 0.70. The two lowest slabs, G and H, show only at the picture's edge; their risers are outside the picture. Continued by rule at the mean going and an even rise to the pavement, the stair has 13 risers and the first stands at Zr −0.59 (−0.4 to −0.9), outside the picture.

**Landing and parapet** (detail C, section F). The landing is at H 4.98 and runs from 5.13 to the block's end, 1.97 long. On it stands a stone box 0.233 thick, flush with the brick face below, from 5.13 to 7.10 and up to 7.507: a base course to 5.27, a top course from 7.21, and between unequal plain stiles (0.59 and 0.42) a sunk marble panel 0.96 wide and 1.90 high (5.72 to 6.68, H 5.30 to 7.20), green and brown, sunk about 0.03, with no frame moulding; it fills the space between the two courses to within 0.03. The lit strip that the painting shows along its far side is its far reveal, which is edge-on in a square view and so has no width in the drawing. The box's near face is in one frontal plane with the landing's riser. The coping on top is 0.186 high and stands 0.112 out on the street side: a fillet, a curved member and a fascia (section F, read on its near end, which is seen square-on). It does not overhang on the landing side. Its fascia runs on to Zr 7.43 (7.38 to 7.47), past the end of the block, while its fillet stops at 7.10. The parapet stands 2.71 above the landing; its top is 7.69 above the pavement.

**Opening under the stair.** Between jambs at 3.54 and 5.19 (span 1.65), at least 0.48 deep: its far reveal, a frontal brick face, is seen through it. Its head is an arch springing at H 1.90; the painted edge rises about 0.15 over its first 0.18. The angel's wing hides the rest. Drawn by rule as a segmental arch through both springings with the painted slope, its crown is at 2.29 (a semicircle, 2.73, would rise much faster than the painted edge). A pale curved joint about 0.3 outside the near springing may be the edge of a brick arch ring, but it does not fit a ring round this head.

**Small window.** A flush stone frame 1.16 wide and 0.70 high (5.42 to 6.58, H 2.87 to 3.57) with a head piece 0.10 and a sill piece 0.11 high and unequal jambs (0.31 and 0.25), round an opening 0.60 wide and 0.49 high. Three iron spikes 0.27 long come out of the near jamb at H 3.40, 3.27 and 3.13. The inside is painted lit.

**Stone front, lower storey** (X −4.2). Olive grey-green ashlar in 28 courses from H 0.875 (below, the wing) to 11.44, in staggered bond. Low down the courses alternate tall and short (0.2 to 0.43, one of 0.15); higher up they are taller (0.38 to 0.62). The far corner has no quoins: the ordinary courses run to the arris. A crack with a chipped lip crosses a course at Zr 13.7 to 14.6, H 3.5 to 3.9, and the stone is marked all over with round pits or studs about 0.05 across and short slanting tool marks; the nine clearest are drawn as points. From the street, in the painting, most of this storey is hidden behind the stair block (to Zr 13.35), its coping and the people; it is seen beside the block from 13.35 to the corner and above the coping between the people. Its courses are continued by rule where it is hidden.

**Red band and lower cornice** (section G). A red band 0.125 high (11.44 to 11.565) stands 0.045 out. Above it the lower cornice: a small fillet, a nearly level ogee soffit from 0.08 out at 11.555 to 0.40 out, and a corona 0.15 high (11.62 to 11.77) that stands 0.40 out. Its top is never seen from the low eye. Seen from the street it hides the wall above it up to H 12.57 (12.77 on the sunk field).

**Upper storey** (detail D). The near pier (seen only from the picture's edge 6.58 to 6.89) and the far corner pier (13.58 to 15.46, 1.88 wide) stand in the wall plane, in courses 0.48 to 0.75 high (joints 12.93, 13.42, 13.90, 14.62, 15.18), up to 15.93. Between them a field is sunk 0.10: bay 1 (6.89 to 9.325, 2.44 wide), the middle pier (to 10.90, 1.58 wide) and bay 2 (to 13.58, 2.68 wide). The bays are red. Each holds a tall opening: 0.93 wide at 7.81 to 8.74 with its head at 15.23, and 1.18 wide at 11.67 to 12.85 with its head at 15.20; their feet are hidden behind the lower cornice, so each is at least 2.4 high. The lighter salmon panel seen in each opening is its far reveal, a face square to the wall: the openings are at least 0.29 deep behind the bay face. The dark triangle above it is the underside of the head. Their backs are never seen, so they may be windows or niches. Bay 1's opening is off-centre (strips 0.92 and 0.59); bay 2's is centred (0.77 and 0.73). The near pier hides the first 0.31 of bay 1 (to Zr 7.20) in the painting; the drawing carries the red field on there. Over the sunk field the painting shows the underside of the frieze as a dark band; its back edge is at 15.90 on the field, its front edge at 15.93 on the wall, and in a square view it is edge-on.

**Red frieze and main cornice** (section H, panel J). A plain red frieze, flush with the piers, 0.54 high (15.93 to 16.47). Above it the main cornice: two fillets to 0.21 out, an ogee soffit to 0.50 out with a drip, and a corona 0.26 high (16.63 to 16.89) that stands 0.59 out. Its cut end at the far corner is painted square-on against the brick tower beyond (panel J); the section is read from it. Its top is never seen; from the street it hides the wall above it up to H 18.97 to 19.0.

**Dovecote storey** (X −4.2; detail E). A plastered storey from Zr 11.82 to 15.46 (3.64 long), drawn flush with the stone front and standing on the main cornice; its foot, at about 16.9, is hidden up to 19.0. Its eaves are at 21.84 at the near end and 21.78 at the far end. The roof is a gable across the storey, and both its slopes are painted (choice 14): the near rake rises from (11.82, 21.84) at 46 degrees to the apex at Zr 14.13, H 24.20, 0.12 below the picture's top edge; the far rake comes down from there at 61 degrees to (15.46, 21.78). The near slope is tiled: a row of curved tile ends runs over the white front face, and the edge of the tiles, with its joints, over the side face. The far slope shows its ochre underside with eight block ends and a reddish edge that stands 0.26 to 0.37 out toward the street. The side face carries a row of five rectangular pigeon holes at H 21.09 to 21.46, an upper hole 0.40 wide and 0.64 high above them, and a framed opening (frame 1.13 by 1.32, opening 0.51 by 0.63) whose sill strip ends at 19.65. The holes and poles are laid out about Zr 13.7, the middle of the wall, not about the apex. Three poles stand out of the side face toward the street; the side view sees them end-on: pole 1 at (13.98, 23.62), 2.08 long, with one dove; poles 2 and 3 at (12.61, 20.38) and (14.86, 20.31), on either side of the framed opening, 2.85 and 2.83 long, each with three doves. They are 0.11 thick at the wall, tapering to 0.04. The doves are drawn at their painted heights with a schematic outline, one for each pole, because birds on one pole stand behind one another here. The front face of the storey, white, with one square hole with a dove, is edge-on in the side view.

**Beyond the far corner** the painting shows a brick tower with stone quoins. It is not part of this building: the coping of the terrace over the gate (Zr 31.8) runs unbroken in front of its base, so it stands on or behind the gate.

## Dimensions

| Dimension | Tiles | Range |
| --- | ---: | --- |
| Brick face in front of the stone front | 1.36 | 1.06-1.73 (plane) |
| Brick block: length seen (picture's edge to its far end) | 4.58 | ±0.04 |
| Brick block: depth of its far end | 7.10 | 7.08-7.17 |
| Landing: height above the pavement | 4.98 | ±0.02 |
| Landing: length (top riser to the block's end) | 1.97 | ±0.04 |
| Stair: rise of one step (A to G) | 0.37 | 0.35-0.40 (G-H 0.44) |
| Stair: going of one step | 0.48 | 0.44-0.50 |
| Stair: risers from the pavement to the landing (6 seen) | 13 | 13 or 14 |
| Stair: depth of the first riser (outside the picture) | -0.59 | -0.4 ... -0.9 |
| Stair: end of a step slab, length (A to F) | 0.64 | 0.53 (A) to 0.70 (F) |
| Brickwork: mean course (47 courses to the landing) | 0.11 | 0.089-0.127 |
| Brickwork: length of a brick | 0.42 | 0.38-0.48 |
| Parapet box: height above the landing | 2.53 | ±0.02 |
| Parapet: height above the landing, with the coping | 2.71 | ±0.02 |
| Parapet: top of the coping above the pavement | 7.69 | ±0.01 |
| Parapet box: length | 1.97 | ±0.04 |
| Parapet box: thickness | 0.23 | ±0.02 |
| Coping: height | 0.19 | ±0.01 |
| Coping: stands out from the box face | 0.11 | ±0.01 |
| Marble panel: width of its opening in the box face | 0.96 | ±0.02 |
| Marble panel: height | 1.90 | ±0.02 |
| Small window: frame, width | 1.16 | ±0.02 |
| Small window: frame, height | 0.70 | ±0.01 |
| Small window: opening, width | 0.60 | ±0.02 |
| Small window: opening, height | 0.49 | ±0.02 |
| Small window: foot of the frame above the pavement | 2.87 | ±0.01 |
| Opening under the stair: span | 1.65 | 1.62-1.67 |
| Opening under the stair: springing of the head | 1.90 | ±0.03 |
| Opening under the stair: crown (segmental, by rule) | 2.29 | 1.90 (flat) to 2.73 (round) |
| Stone front: depth of the far corner | 15.46 | 13.93-17.35 (plane) |
| Stone front: length seen (picture's edge to the far corner) | 8.88 | ±0.05 (plane) |
| Lower storey: pavement to the top of the lower cornice | 11.77 | ±0.03 (plane) |
| Red band under the lower cornice: height | 0.13 | ±0.02 (plane) |
| Lower cornice: height (band to corona top) | 0.33 | ±0.03 (plane) |
| Lower cornice: stands out | 0.40 | 0.38-0.42 (plane) |
| Upper storey: lower cornice top to main cornice top | 5.12 | ±0.04 (plane) |
| Upper storey: bay 1, width (sunk plane) | 2.44 | ±0.1 (plane) |
| Upper storey: middle pier, width | 1.58 | ±0.05 (plane) |
| Upper storey: bay 2, width (sunk plane) | 2.68 | ±0.1 (plane) |
| Upper storey: far pier, width | 1.88 | ±0.05 (plane) |
| Upper storey: field sunk behind the piers | 0.10 | 0.094-0.112 (plane) |
| Bay 1: opening, width | 0.93 | ±0.04 (plane) |
| Bay 2: opening, width | 1.18 | ±0.04 (plane) |
| Bay openings: head above the pavement | 15.22 | 15.20-15.23 (plane) |
| Red frieze under the main cornice: height | 0.54 | ±0.03 (plane) |
| Main cornice: height (frieze top to corona top) | 0.42 | ±0.03 (plane) |
| Main cornice: stands out | 0.59 | 0.56-0.60 (plane) |
| Main cornice: top front edge above the pavement | 16.89 | ±0.02 (plane) |
| Dovecote storey: length | 3.64 | ±0.05 (plane) |
| Dovecote storey: depth of its near end | 11.82 | 10.55-13.39 (plane) |
| Dovecote storey: main cornice top to the far eaves | 4.89 | ±0.05 (plane) |
| Dovecote storey: far eaves above the pavement (near 21.84) | 21.78 | ±0.03 (plane) |
| Dovecote storey: apex of the gable above the pavement | 24.20 | 24.15-24.30 (plane) |
| Dovecote storey: near corner to the apex | 2.31 | 2.26-2.41 (plane) |
| Dovecote: framed opening, frame width | 1.13 | ±0.03 (plane) |
| Dovecote: framed opening, frame height | 1.32 | ±0.03 (plane) |
| Dovecote: row of five holes, height of a hole | 0.37 | ±0.02 (plane) |
| Pole 2 (middle), length out from the wall | 2.85 | ±0.1 (plane) |
| Pole 1 (upper), length out from the wall | 2.08 | ±0.1 (plane) |
| Poles 2 and 3: height above the pavement | 20.35 | 20.31-20.38 (plane) |
| Child: top of the bonnet above the landing | 1.78 | ±0.04 |
| Friar 1: top of the head above the landing (depth assumed) | 4.57 | depends on the depth |

"(plane)": the figure is measured on the stone front or the dovecote and scales with their plane (choice 1). A range written as ± is the reading error for X −4.2; over the whole range of choice 1 a length changes by −7 to +9 per cent, and a height H becomes 4.19 + (H − 4.19) · |X| / 4.2, so the main cornice's top may lie from 15.98 to 18.01 and the apex from 22.77 to 25.96. The same numbers are in `side_view_data.json`; every part with its outline, plane and source is in `elevation.json`.

## Proportions

| Proportion | a : b | Ratio | Close to |
| --- | --- | ---: | --- |
| Stair: going : rise | 0.48 : 0.37 | 1.28 |  |
| Lower storey : upper storey (cornice tops) | 11.77 : 5.12 | 2.30 | 7 : 3 |
| Parapet with coping : landing height | 2.71 : 4.98 | 0.54 | 6 : 11 |
| Landing length : parapet height | 1.97 : 2.71 | 0.73 |  |
| Marble panel, height : width | 1.90 : 0.96 | 1.98 | 2 : 1 |
| Small window frame, width : height | 1.16 : 0.70 | 1.66 | 5 : 3 |
| Small window opening, width : height | 0.60 : 0.49 | 1.22 |  |
| Opening under the stair, span : springing | 1.65 : 1.90 | 0.87 |  |
| Bay 2 : bay 1, width | 2.68 : 2.44 | 1.10 |  |
| Bay 2 opening : bay 1 opening, width | 1.18 : 0.93 | 1.27 | 5 : 4 |
| Main cornice out : lower cornice out | 0.59 : 0.40 | 1.48 | 3 : 2 |
| Main cornice, height : projection | 0.42 : 0.59 | 0.71 |  |
| Dovecote storey, length : height to the eaves | 3.64 : 4.89 | 0.74 | 3 : 4 |
| Gable: near corner to apex : length (0.50 if symmetric) | 2.31 : 3.64 | 0.63 |  |
| Stone front seen : height to the main cornice top | 8.88 : 16.89 | 0.53 |  |

A simple ratio is listed in the last column only where the measured ratio is within 2 per cent of it (`build_elevation.py` checks this and drops any that fail). These are what the numbers happen to be close to; the picture gives no sign that they were intended. Two ratios involve heights measured from the pavement on the stone front and so change with its plane: the storey ratio (2.36 to 2.23 over the range of choice 1; 7 : 3 holds only near X −4.2) and the stone front's length to its height. The others do not.

## Choices made where the picture does not settle the matter

1. **The plane of the stone front: X −4.2**, as in Task II. Its foot is hidden by the angel's wing. The picture bounds it: the stone is seen at the far corner down to y 2699, so |X| is at most 4.57; the landing's front and the first friar must lie in front of it, so |X| is at least 3.9. Nothing in between fixes it. Every depth (Zr + 5.95) and height above the eye (H − 4.19) on the stone front and the dovecote scales by |X|/4.2.
2. **The plane of the brick face: X −2.84.** The survey reads −2.834 from nine foot points (spread 0.018); the difference is under the reading error.
3. **The plane of the dovecote storey: flush with the stone front.** Its own edges cannot tell: any plane along the sight lines fits them. Its far corner is the same pixel column (x 346) as the stone front's far corner, which would be a coincidence in any other plane. Set forward to the edge of the main cornice (X −3.61) it would run from 9.32 to 12.45 with its eaves at 19.3 to 19.4; the picture does not exclude this.
4. **The landing riser and the near end of the parapet box: Zr 5.13.** My structure drawing had 5.20 and 5.15. The survey reads 5.13 for both, and on a view straightened on the brick face I see the landing slab's end and the box start at 5.13 to 5.15: riser and box face are one frontal plane.
5. **The head of the opening under the stair: an arch springing at 1.90**, drawn by rule as a segmental arch (crown 2.29), dashed. Task II and my structure drawing had a flat head at about 2.1. On the straightened view the near jamb turns into a curve at H 1.90 to 1.95 and the dark soffit inside rises with it; no flat head is painted. The blind re-measurement found a flat head at about 1.93 equally possible, because the wing hides everything past the first 0.2; the crown is therefore given as 1.90 to 2.73.
6. **The far end of the coping: the fascia runs on to 7.43, the fillet stops at 7.10**, with the S-shaped end outline the survey read. The survey read 7.47, the blind re-measurement 7.38, the code check 7.40 to 7.45 and a fourth reading 7.43; the middle is taken. My structure drawing had 7.8.
7. **The small window's opening: 2.98 to 3.47.** 3.03 (my earlier reading) is the inner edge of the sill seen from above.
8. **The two lowest slab ends (G, H) at the picture's edge** are drawn, with their risers at 2.27 and 1.79 by the mean going. **The stair below them is continued by rule**: 13 risers, five of 0.384 below slab H, the first at Zr −0.59. Dashed.
9. **The red band and the lower cornice: the stone report's section.** The band is read on its own plane (11.44 to 11.565, 0.045 out); read on the wall plane, as I first did and as the dovecote report did, it comes out 0.06 to 0.10 too high. The two reports' end profiles of the cornice agree within 0.02. Its top edge, 11.77, also predicts where the wall is seen again (12.57), which the painting shows; my earlier 11.85 does not.
10. **The main cornice and the frieze: the stone report's section** (frieze 15.93 to 16.47; corona 16.63 to 16.89, 0.59 out). The dovecote report's end profile agrees within 0.03. My earlier springing at 16.55 is the bottom of the second member.
11. **The far corner: 15.46** for the whole height, the dovecote's far corner included: the stone report's single upright line at x 346.0 from y 920 to 2697. The dovecote report reads 15.50 between the cornices (x 346.8), my earlier drawing 15.48. They differ by under a pixel.
12. **The upper storey's field is sunk 0.10, bays and middle pier together.** Two independent readings give the sinking (the lit side face of the far pier, s 0.094 to 0.099; the underside band over the bays, s 0.103 to 0.112), and no side face shows at the middle pier, so it is sunk with the bays. My structure drawing had the bays on the wall plane (2.11 and 2.63 wide); on their own plane they are 2.44 and 2.68.
13. **The salmon panels in the bays are the far reveals of openings**, not panels on the wall: the top edge of each passes through the eye point, as only a face square to the wall can, and with the head heights it predicts the edges at the near jambs to 0.05.
14. **The dovecote's roof: both slopes are painted, the apex is at (14.13, 24.20).** The survey, my first drawing and the three checks all took the brown band along the top of the picture for a border or an eaves band, and drew the near slope and a ridge at (13.64, 25.1) by symmetry. Looked at again in Prompt 22, the band's lower edge is level over the white front face, bends exactly at the near corner (x 255 px) and from there runs dead straight (0.2 px) over the grey side face until it meets the far rake at x 316.8 px. On the wall plane that is a rake which ends on the far rake: one apex, 13 px below the picture's top edge. The brick tower behind has the same roof, whole and unmistakable: curved tile ends over its front, a tiled near slope that narrows to the ridge, an ochre underside on the far slope only. Measured the same way, its apex lies at 62 per cent of its length; the dovecote's lies at 63 per cent.
15. **The thickness of the roof** is not settled: the picture ends 0.12 to 0.16 above the near rake, inside the tiles. Above the far rake nothing of the thickness is seen. Both slopes are drawn 0.14 thick with a dashed top, and their overhang beyond the front face (0.1) is assumed.
16. **Hidden parts continued by rule**, in light grey: the brick courses under the angel's wing (the 47 measured bed joints; upright joints schematic, bricks 0.42 in half bond); the stone courses where the stair block, its coping, the people and the wing hide the stone front in the painting (the 28 measured bed joints; upright joints fitted to those read in the top three courses, schematic elsewhere); the stair below the picture's edge; the head of the opening under the stair; the first tile of each cornice beyond the picture's edge (they do not end there: the picture cuts them).
17. **Tops not seen are drawn square.** The eye (H 4.19) is below the tops of the coping, both cornices and the foot of the dovecote, so none of them is seen; the sections stop at the top front arris and the hidden bands are hatched.
18. **Where the people stand** (see below): depths from an assumed eye height, outlines schematic.
19. **The middle pier's courses are traced as painted.** On the sunk plane they come out 0.25 higher than the outer piers' courses (see "Inconsistent"); they are not evened out.
20. **The brick tower beyond the far corner** belongs to another building and is not drawn.

## The people on the landing

Four figures stand on the landing: a child at its front edge, two friars and a man in red. The feet of the adults are hidden, because the eye is 0.8 below the landing, so their depths cannot be read directly. They are placed by the assumption that their eyes are about 4.2 above the landing, as the viewer's eye is above the pavement: friar 1 at 6.01, the man in red at 6.49. For friar 2 the same rule gives 6.30, but the shoulder of the man in red is painted over him, so he must stand behind both others; he is put at 6.70, between the man in red and the end of the landing (a correction of Prompt 24). Their heights are measured at those depths (friar 1's head 9.55, friar 2's 9.63, the man in red's 9.54). The outlines are schematic, and dashed for that reason: the painting shows the figures from the front of the picture, not from the street. Friar 1 faces the street, so the side view would show him from the front, about as broad as drawn; friar 2 is turned to the viewer and is drawn narrower.

The child can be placed more closely. Its shoes meet the landing's edge, and the box's near face cuts off its apron, so its body is behind the front plane of the box (Zr 5.13); but its face and hand are painted over the box's near face and cast a shadow on it, so they are in front of 5.13. The child is peeping round the box. Its bonnet reaches H 6.75, 1.77 above the landing.

In the side view the parapet (top 7.69) stands between the street and the people. The drawing fills each figure where it is seen from the street and leaves it unfilled where the parapet hides it (detail A). Of the child only the head and the hand are seen, past the box's near end.

**The man in red fits on the landing only by leaning over the parapet.** At 6.49, where his eye height puts him, his left shoulder is at X −2.71, 0.13 beyond the parapet's street face. His head size would put him at 7.9. To stand wholly inside the parapet he would have to be at Zr 8.2 or more, past the landing's end (7.10). The painting does not settle which.

## Summary

### Consistent

- The foot of the brick face lies on X −2.834 at nine points from Zr 2.51 to 7.09 (spread 0.018): one upright plane. The box's edges and the far corner of the stone front are upright in the painting (lean 0), so the camera of Task I fits this building without a lean.
- Every slanting top edge of a slab end, the coping, both red bands, both coronas and the frieze come out level on the straightened views over their whole length (8 to 10 tiles for the cornices): they run to the vanishing point.
- The brick bed joints meet the tread tops (to 0.01 for the six upper ones, 0.02 to 0.03 for the two at the picture's edge): stair and brickwork were laid out together.
- Each cornice's end profile at the far corner predicts the heights of its long edges on the wall view to 0.03; the two survey reports' profiles agree within 0.02 to 0.03.
- The sinking of the upper storey's field is given twice and agrees (0.094 to 0.112). The far reveals of the openings are frontal faces: the ends of each top edge lie on one line through the eye point.
- The far corner is one vertical line from the foot of the stone front to the dovecote's eaves, as it would be if both storeys and the dovecote stand in one plane (choice 3).
- The dovecote's eaves are at one height at both ends (21.84 and 21.78); its holes lie on one line to the vanishing point; its side face is laid out symmetrically about Zr 13.7, with poles 2 and 3 at one level either side of the framed opening; all three poles are level in the painting within 3 to 5 px.
- The pigeon holes, the framed opening and the bays' openings are dark at the upper left and light at the lower right. That is right for an eye below and nearer: it sees the underside of the head at the upper left and the far reveal at the lower right, and the line between them runs to the upper far corner, as painted. (The first version of this report listed the holes as inconsistent; that was wrong.)
- The two gables, the dovecote's and the brick tower's, are built up in the same way.
- The light agrees with Task II's light from the front left on the outer faces: frontal faces (risers, the box's near face, the far pier's side face) are lit, faces toward the street are in shade, undersides are darkest, and no cast shadow falls on the street faces.
- The measured outlines projected back onto the painting land on the painted edges (`side_view_overlay.jpg`, `edge_check.json`).

### Inconsistent

- **Brick courses grow lower going up** on one upright plane at one depth (0.127 at the foot, 0.089 under the landing); in true perspective they would be even.
- **The insides of openings are painted lit**: the small window, the panel's reveal, the pigeon holes, the bays and the opening under the stair lie on a wall that faces away from a front-left light, which cannot reach them.
- **The coping's fascia runs 0.33 past the block's end** while its fillet stops at it; a coping that turned the corner with its overhang of 0.11 would end 0.22 sooner.
- **The man in red is too big or too far out** for the landing (see above).
- **The middle pier's courses**: if the pier is sunk with the bays (as the missing side face requires), its courses lie 0.25 higher than the outer piers'; the painter drew all of them on the same lines to the vanishing point. If it stood in the wall plane instead, its top would be 0.30 below the other piers' tops and bay 1 would need a return that is not painted.
- **The near pier's bed joints do not run to the vanishing point**: straightened on the wall plane they rise by 0.02 to 0.10 over the 0.3 tile that is seen, while those of the far pier are level.
- **The far pier's near edge leans** (13.53 at H 13 to 13.65 at 15.5) while the far corner is upright to a pixel.
- **Unequal and off-centre parts**: the small window's jambs (0.31 and 0.25), the panel's stiles (0.59 and 0.42), the bays' openings (0.93 off-centre and 1.18 centred).
- **Step slab ends lengthen going down** (0.53 to 0.70), and the step between the two lowest slabs rises 0.44 against 0.35 to 0.40.
- **The ashlar blocks lengthen with depth** (weak: it rests on one to three blocks in each course) in tiles (about 0.8 to 1.1 near Zr 7 to 9, 1.4 near 13 to 14): the painter shortened them less than perspective requires.
- **The lower cornice's cut end** puts its lowest member 0.1 below the top of the red band read on the wall plane; either its end lies about 0.3 beyond the corner (a return) or the painter is 0.1 off.
- **The gable is lopsided**: its apex is at 63 per cent of the wall's length, not in the middle, and the near slope (46 degrees) is flatter than the far one (61). The holes below are laid out about the middle. A symmetrical gable with this far slope would have its apex about 150 px above the edge of the picture; the painter either meant a lopsided roof or drew the apex too far along. The brick tower's gable has the same fault.
- The **block ends under the far slope** are spaced unevenly (0.50 at the top to 0.22 at the bottom).

### Ambiguous

- The plane of the stone front (−3.9 to −4.57), and with it the far corner, every height of the upper storeys above the eye, and the dovecote (choice 1).
- The plane of the dovecote storey (choice 3), its width in X (at least 0.81; 0.85 if its front hole is centred), its foot, the ledge in front of it, and the thickness of its roof (choice 15).
- The head of the opening under the stair (flat, segmental or semicircular), its depth (at least 0.48) and whether it is a niche or a passage.
- What the bays' openings are (windows or deep niches), their depth (at least 0.29), sills and feet.
- The depth of the small window and whether the spikes run along the wall or out of it.
- What closes the landing at its far end (hidden below the parapet; nothing taller than about H 9 stands there, because the stone front is seen above the coping), and its width (at least 0.87; 1.36 if it reaches the stone front).
- Where the people stand, and their widths.
- Where the stair starts (13 risers by rule put the first at about Zr −0.6).
- Whether the cornices are cut square at the far corner or return along the far end (a return would change the end outline by under a pixel).
- Hidden bays nearer than the picture's edge: if the near pier equals the middle pier and the rhythm goes on, a bay would lie at about 2.7 to 5.3; if the front is symmetric with two equal corner piers, its near corner would be at about Zr 5.0, close to the landing's front.
- Brick length (0.38 to 0.48) and the exact course count (47, perhaps one or two more or fewer).
- The round marks on the stone front: studs or pits.

## Differences from Task II

Task II (`analysis/floorplan/README.md`) placed this building in plan. This task measured it more closely; where the numbers differ, the side view's are the better reading. The plan took them over in Prompt 24, so the column "Task II" gives its earlier numbers.

| Item | Task II | Here |
| --- | --- | --- |
| Far end of the brick block | 7.15 | 7.10 |
| Top riser, landing front | 5.14 | 5.13 |
| Landing height | 4.99 | 4.98 |
| Opening under the stair | Zr 3.57 to 5.23, about 2.1 high (flat) | 3.54 to 5.19; arch springing at 1.90, crown about 2.29 by rule |
| Small window | Zr 5.4 to 6.6, H 2.9 to 3.6 | frame 5.42 to 6.58, H 2.87 to 3.57 |
| First riser | near Zr −0.4 | −0.59 (−0.4 to −0.9), 13 risers |
| Coping overshoots the block's end by | 0.65 | 0.33 (fascia only) |
| Far corner of the stone front | 15.5 | 15.46 |
| Cornices | at H 11.5 and 16.5 | lower: red band 11.44, corona top 11.77; main: frieze 15.93 to 16.47, corona top 16.89 |
| Dovecote storey | Zr 11.8 to 15.4, from H 18.5 to above 24 | 11.82 to 15.46; foot about 16.9 (seen from 19.0), eaves 21.78, apex 24.20 |
| People on the landing (Zr) | child 5.25, monk 5.55, man in red 6.8, second monk 7.1 | child about 5.1 to 5.5, friar 1 6.01, man in red 6.49 (from an assumed eye height), friar 2 6.70 (behind both) |
| Poles of the dovecote | reaching to X −1.4 | poles 2 and 3 to −1.35 and −1.37; pole 1 only to −2.12 |

The plane of the stone front (X −4.2) and of the brick face (−2.84) are as in Task II.

## Independent check

Four checks were made by subagents that had not taken part in the drawing. Their reports are in `verification/`, and `fixes.json` there says what was done about each finding.

1. **Against the painting and the house's sheet** (`completeness.json`, first version of the drawing): every outline checked within 0.5 to 3.5 px of its painted edge; 19 findings on missing parts, parts drawn as more certain than they are, and labels.
2. **Code, data and figures** (`code-data.json`, first version): the sheets rebuild byte for byte and the chains and tables add up; one false hatch, two wrong ranges and smaller slips.
3. **Blind re-measurement** (`blind-measure.json`, first version): 56 values read without seeing the drawing. They agree within the ranges except the far end of the coping, the lower cornice (the same painted lines, read with another end), the man in red (assumptions on both sides) and the head of the opening under the stair.
4. **The corrected version** (`final-check.md`, Prompt 22): the checker first read the roof, the child, the openings and the coping's end from the painting, before opening this folder, and came to the same results: a gable with both slopes painted and its apex at Zr 14.1 to 14.15, H 24.2; the child's head and hand in front of the box and its body behind; the shading of the openings right; the coping's end at 7.41 to 7.43. (Not fully blind: the questions it was given asked whether the band's edge changes direction and where an apex would be.) It then recomputed more than 15 figures without finding an error, and listed eleven faults in the drawing and the text (joints of the wall behind drawn over the parapet box, a strip of the near pier inside bay 1, traces of the people left in the ashlar, and smaller ones). They were corrected afterwards and looked at again on enlarged crops, but not by a further checker.

The first three checks all missed that the near slope of the dovecote's roof is painted (choice 14), and the first version of this report called the shading of the pigeon holes wrong when it is right. Agreement between checkers is therefore no proof where they share an assumption.

## Files

| File | What it is |
| --- | --- |
| `side_view.jpg` | The measured side view with details, sections and tables. |
| `side_view_painting.jpg` | The painting redrawn as a side view, and the planes of the coping, the lower cornice, the sunk field and the main cornice. |
| `side_view_overlay.jpg` | The measured parts projected back onto the painting. |
| `side_view_data.json` | Dimensions and proportions in tiles. |
| `elevation.json` | Every measured part: outline in (Zr, H), plane, how much of it is seen, source in the survey; also the faces and their planes, joint lists, what is hidden, the decisions taken, and what the sheets show. |
| `build_elevation.py` | Assembles `elevation.json` from the survey reports and the decisions listed above. |
| `check_edges.py`, `edge_check.json` | The check of every drawn line against the painted edges, and its result. |
| `verification/` | The reports of the independent checks as they came, and `fixes.json`: what was done about each finding. |
| `survey_reports/` | The three zone reports of the survey subagents (`stair.json`, `stone.json`, `dovecote.json`). |
| `survey_workflow.js` | The survey script written for Prompt 17 and stopped for Prompt 18 before it reported; kept for reference (see its header). |

The drawing script and the camera are shared with the house: `analysis/sideview/draw.py` and `analysis/sideview/elev.py`. To redraw: `python analysis/leftbuilding/build_elevation.py`, then `python analysis/sideview/draw.py analysis/leftbuilding` (about a minute) and `python analysis/leftbuilding/check_edges.py` (seconds; Python 3 with numpy, scipy and Pillow).
