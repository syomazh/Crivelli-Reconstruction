# Task III: side view of the house with the Virgin's room

Prompt 15 asked for a plan of the side view of the building with the Virgin's room, with accurate distances and proportions, its decorative elements and windows reproduced, everything in floor-tile units, and a report of what is consistent, inconsistent and ambiguous.

Everything here comes from the image in this repository, with the camera found in Task I and the floor plan of Task II. No other source was used.

## Result

- **`side_view.jpg`** is the measured drawing: the street side of the house seen square-on from the street (the house front is at the right, as in the painting), with dimension chains in tiles, four enlarged details (A window and grille, B doorway, C entablature, D loggia corner and upper window), two sections of the mouldings (E, F), a key drawing with the room and loggia behind the wall (G), the ornament as the painting shows it on the front (H), and tables of dimensions and proportions.
- **`side_view_painting.jpg`** is the painting itself redrawn as a side view, with a grid of one tile. It shows what the drawing was measured from.
- **`side_view_overlay.jpg`** projects the measured drawing back onto the painting, as a check.

The street side is **11.2 tiles long and 16.8 tiles high**. From the pavement upward:

| Part | From H | To H | Height |
| --- | ---: | ---: | ---: |
| Ground storey: ashlar wall with a plinth course, corner quoins, one barred window and one door | 0 | 5.70 | 5.70 |
| Entablature: bed moulding, small frieze, lower cornice, main frieze with the hole of the golden ray, egg-and-dart, cornice slab | 5.70 | 7.15 | 1.45 |
| Parapet band of the upper storey, with a string course on top | 7.15 | 8.15 | 1.00 |
| Upper storey: ashlar wall with the loggia's side opening, two windows, a pole on three brackets, three gilded winged heads | 8.15 | 14.75 | 6.60 |
| Roof cornice (stands out 0.95) | 14.75 | 16.78 | 2.03 |

Heights are good to about 0.02 tile in the ground storey and the entablature, 0.05 in the upper storey, and about 0.2 at the roof (16.6 to 16.9, read at the far end, where its edges run almost along the sight lines). Depths are good to 0.01 to 0.03 near the corner and about 0.1 at the far end, where one pixel of the painting is 0.065 tile.

## What "side view" means here

The house stands at the right of the painting. Its front, with the open doorway to the Virgin's room, faces the viewer. Its long side runs into depth along the street, and that is the only side the painting shows. **The side view is this street side seen square-on by a person standing in the street**: the house front is at the right of the drawing, as it is in the painting, depth runs from right to left and height runs up. (The first version of the drawing had depth running to the right, which shows the wall mirrored, as if seen from inside the house. The owner pointed this out in Prompt 16 and the sheets were flipped.) This reading of the request is my choice. The request could also mean a section through the room. The painting shows too little of the room's side walls to draw one, so the room and the loggia appear only in the key drawing (G), as dashed outlines taken from the floor plan.

Coordinates are those of Tasks I and II, in tiles (one tile is one square of the pavement):

- **Zr**, depth: 0 at the house front (the line of the first pavement row), growing into the picture.
- **H**, height above the pavement.
- **X**, across the picture: the street wall of the house is the plane X = 2.0. A part that stands out from the wall towards the street has a smaller X.

## Method

1. **Camera.** From Task I: vanishing point (791.1, 2291.0) px, viewing distance 2269 px, eye 4.19 tiles above the pavement and 5.953 tiles in front of row 0. A point on a known plane X then has one depth and one height for each pixel.
2. **The house leans in the painting.** `check_lean.py` tracks twenty painted verticals to a fraction of a pixel (`lean_check.json`). The verticals of the house lean to the left going up, by 0.0058 px per px on the street wall (ten edges, 0.0036 to 0.0069) and 0.0055 on the front (four edges). The edges of the painted panel lean −0.0003 and the gate and the left building 0.0002 on average, so the photograph is not tilted. Nine level lines of the house front slope 0.0018 on average, far less and not as a rotation would require. The lean belongs to how the house is drawn.
3. **How the lean is handled (a choice).** The house is treated as leaning 0.006 tile towards the left for every tile of height: a point (X, Zr, H) of the house is painted where the point (X − 0.006·H, Zr, H) would be. A side view looks along that lean, so it shows walls, jambs and corners upright, with the depths of the wall's foot, which are the depths of the floor plan. Heights are computed with the depth of the foot. The other reading, the camera taken as it is, makes every upright of the house run backwards as it rises and gives greater heights high up. The table of dimensions gives both.
4. **Straightening the painting.** `elev.py` redraws any plane X of the painting as a true side view at a chosen number of pixels per tile. Parts in that plane come out in their true shape. Parts in front of it come out displaced and stretched, so each projecting part is measured in its own plane. How far a moulding stands out is found in two ways: from its mitre at the near corner, where it turns from the front onto the street side (taking the same projection on both faces), and from its cut end at the far corner. The two ways agree within 0.01 to 0.03 tile for the main cornice.
5. **Survey.** Five subagents, one per zone, measured the parts on straightened views and on enlargements of the painting: masonry, openings, entablature, upper storey, roof cornice and near end. Their reports are in `survey_reports/` (192 measured parts). I compared the reports with each other and with my own readings and decided the cases where they disagreed (listed under "Choices"). `build_elevation.py` holds those decisions and writes `elevation.json`.
6. **Drawing.** `draw.py` draws the sheets from `elevation.json`. Outlines, frames, bars, mouldings and dimensions are drawn from the measured numbers. The joints of the masonry and the carved ornament are traced from the straightened painting by a filter, so they sit where the painting has them. Where the straightened painting shows something that is not the wall there (the grille, the sill, the pole, the brackets, the golden ray, the model of the town, each seen in front of the wall), the place is blanked and the courses are continued by rule from the measured joints, in a lighter grey. What the picture does not show at all is hatched or dashed.
7. **Check.** `side_view_overlay.jpg` projects the measured outlines back onto the painting. Four independent checks were made (a blind re-measurement, completeness against the painting, the code and data, and the claims of this text), and their findings were re-checked on the painting and folded in; see "Independent check".

## The street side, part by part

All figures in tiles. "Out" means how far a part stands out from the wall plane.

**Ground storey.** A flat ashlar wall, 11.2 long and 5.70 high, on the plane X = 2.0. A plain plinth course 0.39 high runs along its foot, flush with the wall. Above it are 35 courses 0.07 to 0.23 high (0.15 on average) in running bond, and a plain pinkish top course 0.14 high. Each corner has a chain of 19 quoins, alternately long and short, each 0.295 high and two courses deep. The bed joints are measured one by one (`elevation.json`, `masonry`).

**Street window.** A plain stone frame 1.84 wide and 3.25 high, starting 0.99 from the near corner, flush with the wall. Its sill top is 2.31 above the pavement and its top is at 5.56, on the same bed joint as the top of the door frame. The opening is 0.84 wide and 2.93 high, with jambs of 0.50 and 0.50 and a lintel 0.32 high. The sill is a white slab 0.05 thick that stands 0.39 out and is 2.09 long, on a grey quarter-round and a red-brown course with a scrolled section (0.30 out). The brown course is painted on at the far end to Zr 3.12, past the end of the slab (2.95), but at the near end it stops at 1.01: the drawing shows it under the slab and dashed beyond. An iron grille stands 0.30 out, in a plane parallel to the wall: five uprights 3.12 high whose tops bend back into the lintel, and nine horizontal bars 0.31 apart that return to the jambs, with a forged eye at each of the 45 crossings. On the sill inside the grille stands a white jar with a yellow band (0.29 across, 0.67 high) holding a small clipped plant.

**Street door.** A plain stone frame 2.58 wide and 5.55 high, flush with the wall, 3.46 beyond the window frame and 2.33 before the far corner. The opening is 1.09 wide and 5.17 high above a threshold stone 0.13 high. The lintel is 0.25 high. The towers of the model of the town hide the foot of the door from Zr 6.29 to 8.0, so the threshold is seen only from 8.0 to 8.87. Nothing is shown inside either opening.

**Entablature** (5.70 to 7.15; detail C and section E). From below: a grey bed moulding (0.14 out, on the street side only; it stops 0.2 short of the near corner); a small pink frieze 0.18 high with lyres and buds in relief; a leaf moulding and a lower cornice 0.33 out; the main frieze, 0.57 high and 0.03 out (0.02 to 0.04), with a relief of heads, leaf scrolls, rosettes and vases; an astragal and an egg-and-dart; and the cornice slab, 0.06 thick, standing 0.68 out. From the street the lowest 0.18 of the main frieze (6.35 to 6.53) is hidden behind the lower cornice. **The hole of the golden ray** is in the main frieze: a round opening 0.39 across, its centre 1.82 from the near corner and 6.60 above the pavement, in a golden rim 0.78 across and 0.58 high. The ornament is seen clearly only on the front of the house (panel H); on the street side it is seen 7 degrees from edge-on, and the drawing shows it as the straightened painting gives it.

**Parapet band** (7.15 to 8.15). The plain band on which the loggia stands, 0.05 out, closed by a string course 0.06 thick that stands 0.35 out. From the street the band is hidden behind the slab except in a triangle above the slab's front edge, from H 7.48 at the corner to 8.09 at Zr 0.99. There a white corner strip 0.28 deep (Zr −0.03 to 0.25, standing 0.03 out) and a pink panel are seen, with a pale relief of a creature about 0.5 long (Zr 0.25 to 0.76) whose lower part is cut off by the slab.

**Upper storey** (8.15 to 14.75). The same ashlar as below, in courses 0.22 high up to the window heads and 0.34 above. At the near end the loggia is open to the street: a corner pier 0.29 deep with an impost at H 9.84 to 9.95, an opening 0.98 wide, then the end of the wall dressed as a pier with a band 0.25 wide. Both jambs of this opening begin to curve at the top edge of the picture (the near one at 10.35), and its head is above that edge. Its foot is hidden behind the string course up to 8.39 at Zr 0 and 8.92 from Zr 0.74. The framed marble panel seen inside the opening is the reveal of the wall-end pier, which faces the front and is edge-on in a side view. Two windows with plain stone frames are set 0.06 behind the wall face: the nearer recess is 2.40 wide with an opening of 0.95, the farther 2.92 with an opening of 1.19. Both have their tops at 12.70 and the heads of their openings at 11.81. Their feet are hidden behind the string course: the wall is seen only from H 8.99 and the openings from 9.13. A wooden pole 0.08 thick and 9.5 long lies level at H 9.93, 0.28 out, in the cradles of three iron brackets. (Straightened on a plane parallel to the wall, its picture is a band 0.25 to 0.30 high. That is the grazing view of the wall, not the pole's thickness: the pole is painted 19 to 22 px across, 0.08 to 0.10 tile.) Three gilded winged heads are fixed to the wall at H 13.5, at depths 4.70, 6.42 and 8.62, if they stand 0.15 out; if they stand 0.2 out, they are about 0.4 nearer and 0.3 lower.

**Roof cornice** (14.75 to 16.78; section F). Plain: two fasciae (0.06 and 0.25 out), an S-shaped soffit and a crowning fascia 0.98 high that stands 0.95 out. It is cut square at the far corner. The picture's top edge cuts it off nearer than Zr 4.6 to 6.6, so its near part, and whether it turns the near corner, are not shown.

**Near end.** At the near corner the drawing shows in outline what stands in front of the house front: the base and shaft of the corner pilaster (0.09 out), its gilded capital, the entablature turning the corner with the same section, the rail and the corner pier of the loggia. The pole that crosses the house front is seen end-on at about Zr −0.3 and H 9.35, 0.06 thick, overhanging the street wall by 0.62; it hangs from an iron strap that comes down from a trefoil plate on the face of the corner pier (H 9.74). How far it stands in front of the house is assumed (0.2 to 0.4 gives H 9.44 to 9.25). The pavement ends 0.29 in front of the house in a step that carries the inscription band.

## Dimensions

"Camera as is" gives what the same painted points yield when the lean of the house is not taken out (for parts in the wall plane).

| Dimension | Tiles | Range | Camera as is |
| --- | ---: | --- | ---: |
| **Whole side** | | | |
| Length of the street side (near corner to far corner), at the foot | 11.20 | 11.03–11.27 | 11.20 |
| Far corner depth at the top of the upper wall | 11.20 | 11.13–11.27 | 11.99 |
| Height to the top of the roof cornice (read at the far end) | 16.78 | 16.6–16.9; on the lean | 17.36 |
| Ground-storey wall, pavement to bed moulding | 5.70 | ±0.01 | 5.72 |
| Entablature, wall top to top of the cornice slab | 1.45 | ±0.02 |  |
| Parapet band with its string course | 1.00 | ±0.05 |  |
| Upper wall, string course to roof cornice | 6.60 | ±0.05 | 6.99 |
| Roof cornice, height | 2.03 | ±0.05 (2.07 with the wall top at 14.71) |  |
| Roof cornice, projection | 0.95 | ±0.02 |  |
| Cornice slab, projection | 0.68 | 0.67–0.69 |  |
| Main frieze, projection | 0.03 | 0.02–0.04 |  |
| Top of the cornice slab above the pavement | 7.15 | ±0.02 |  |
| **Ground storey** | | | |
| Plinth course, height | 0.39 | ±0.005 |  |
| Masonry course, mean height (35 courses) | 0.15 | 0.07–0.23 |  |
| Near corner to window frame | 0.99 | ±0.01 |  |
| Window frame, width | 1.84 | ±0.02 |  |
| Window frame, height | 3.25 | ±0.01 |  |
| Window opening, width | 0.84 | ±0.01 |  |
| Window opening, height | 2.93 | ±0.01 |  |
| Window sill top above the pavement | 2.31 | ±0.005 |  |
| Window sill, projection | 0.39 | 0.376–0.387 |  |
| Grille, projection (bar axes) | 0.30 | 0.29–0.30 |  |
| Grille, height | 3.12 | ±0.01 |  |
| Wall between window frame and door frame | 3.46 | ±0.03 |  |
| Door frame, width | 2.58 | ±0.05 |  |
| Door frame, height | 5.55 | ±0.02 |  |
| Door opening, width | 1.09 | ±0.03 |  |
| Door opening, height | 5.17 | ±0.02 |  |
| Door frame to far corner | 2.33 | 2.19–2.40 |  |
| **Entablature** | | | |
| Main frieze, height | 0.57 | ±0.01 |  |
| Hole of the ray, diameter | 0.39 | 0.38–0.39 |  |
| Hole of the ray, centre from the near corner | 1.82 | 1.69–1.86 |  |
| Hole of the ray, centre above the pavement | 6.60 | 6.59–6.62 |  |
| **Upper storey** | | | |
| Loggia opening toward the street, width | 0.98 | 0.96–1.09 |  |
| Near upper window, recess width | 2.40 | 2.29–2.44 |  |
| Far upper window, recess width | 2.92 | ±0.05 |  |
| Near upper window, opening width | 0.95 | 0.94–0.95 |  |
| Far upper window, opening width | 1.19 | 1.18–1.21 |  |
| Upper windows, opening head above the pavement | 11.81 | ±0.02 | 12.08 |
| Upper windows, top of the frames above the pavement | 12.70 | ±0.03 | 13.04 |
| Pole, height above the pavement | 9.93 | 9.90–9.99 |  |
| Pole, length | 9.47 | ±0.3 |  |
| Winged heads, centre above the pavement | 13.50 | ±0.05 | 13.89 |

The same numbers are in `side_view_data.json`; every part with its outline is in `elevation.json`.

## Proportions

| Proportion | a : b | Ratio | Close to |
| --- | --- | ---: | --- |
| Length : height of the ground-storey wall | 11.20 : 5.70 | 1.97 | 2 : 1 |
| Whole height : length | 16.78 : 11.20 | 1.50 | 3 : 2 |
| Entablature : ground-storey wall | 1.45 : 5.70 | 0.26 |  |
| Upper wall : ground-storey wall | 6.60 : 5.70 | 1.16 |  |
| Roof cornice, height : projection | 2.03 : 0.95 | 2.15 |  |
| Window frame, width : height | 1.84 : 3.25 | 0.57 | 4 : 7 |
| Window opening, width : height | 0.84 : 2.93 | 0.29 | 2 : 7 |
| Door frame, width : height | 2.58 : 5.55 | 0.46 |  |
| Door opening, width : height | 1.09 : 5.17 | 0.21 |  |
| Door opening : window opening, width | 1.09 : 0.84 | 1.30 |  |
| Far : near upper window, recess width (equal expected) | 2.92 : 2.40 | 1.22 |  |
| Hole of the ray : height of the frieze | 0.39 : 0.57 | 0.68 |  |

A simple ratio is listed in the last column only where the measured ratio is within 2 per cent of it (`build_elevation.py` checks this). These are what the numbers happen to be close to; the picture gives no sign that they were intended. The two that involve the whole side (2 : 1 and 3 : 2) rest on the far corner, which is uncertain by 2 per cent, and the second also rests on the lean.

## Choices made where the picture does not settle the matter

1. **What the side view is.** The street side of the house, seen square-on (see above).
2. **The lean of the house.** Taken out as a shear of 0.006 per tile of height. With the camera as it is, the far corner would be at depth 11.2 at its foot and 12.0 at the top of the wall, the upper wall would be 0.4 tile higher and the roof would end at 17.36 instead of 16.78.
3. **The far corner: 11.2.** The lit face of the ground-storey wall ends at 11.06, the dark line of the corner runs to 11.27, the upper wall ends at 11.13 to 11.27 and the roof cornice at 11.23. The floor plan has 11.2.
4. **Projections from the near corner.** Each moulding is taken to stand out equally on the front and on the street. The far end confirms this for the main cornice, and the blind check for the cornice slab, the lower corona, the sill and the string course. It fails for two members (see "Inconsistent").
5. **Upper windows as recessed frames.** The dark band round each window is read as the shadowed reveal of a frame set 0.06 behind the wall face; three independent readings agree on 0.06. If the band were flat paint, the frames would be 2.72 to 4.85 and 6.31 to 8.86 with their tops at 12.48, and the openings 3.33 to 4.23 and 7.05 to 8.21. The blind check came to the same reading by itself: the brown strip runs along the top and the far side only, as the reveals of a recess seen from here would.
6. **The loggia corner.** Read on the plane through the corner's own arris (0.03 out): pier 0 to 0.29, opening 0.29 to 1.27, band 1.27 to 1.52. Read on the wall plane the opening would be 0.96 wide and on other readings up to 1.09. The head of the opening is not painted; the drawing leaves it open.
7. **The top of the upper wall: 14.75.** Read as 14.71 at the far end and 14.77 to 14.81 along the wall.
8. **Uneven things are drawn as painted.** The grille's uprights, the door's jambs, the two upper windows, the brackets and the winged heads are drawn at their measured places, not evened out.
9. **Ornament in true elevation.** Mouldings that slope outward (egg-and-dart, leaf moulding) are only 0.03 to 0.07 high in a true side view although they look 0.10 to 0.13 high on the front. They are drawn at their true height.
10. **Masonry behind other things.** Where the model of the town, the mitre and the cope, the grille, the pole and the golden ray stand in front of the wall, the courses are continued by rule: the bed joints are measured; the upright joints follow one measured course, so the ruled perpends are schematic (the painted blocks lengthen with depth). The far end of the upper wall is seen but too blurred to trace when straightened, so it is ruled too.
11. **The winged heads** are drawn schematically. Their centres, wing tips and projection are measured, but the wall is seen so nearly edge-on that their face-on outline cannot be read. Their depth and height rest on how far they stand out: 0.15 is taken; 0.2 would put them about 0.4 nearer and 0.3 lower.
12. **Above the top edge of the picture.** The upper-left part of the side is not painted. The corner is continued upright and the roof cornice is continued to the near corner with the same section, dashed; the near corner line and the top of the wall above that edge are dashed too.
13. **The projection of the main frieze: 0.03** (0.02 to 0.04), from the painted arris of the frieze itself at the near corner. The survey had 0.062, which is the corner of the fillet above it. The hole of the ray is read on the frieze's plane, so this choice moves it (on a frieze 0.062 out it would be at Zr 1.69, H 6.57, 0.38 across).
14. **Edges that fall halfway between two hundredths** are taken to the nearer hundredth on one side (window edges 0.99, 1.49, 2.33, 2.83; door opening 8.24; door head 5.30; string course 8.09 to 8.15), so that every printed chain of dimensions adds up. Each moves by 0.005 at most.
15. **The pole across the house front** stands 0.3 in front of the house (assumed; 0.2 to 0.4).

## Summary

### Consistent

- **Level lines.** Every bed joint and every moulding edge of the street side runs to the vanishing point of Task I. Thirty-five joints of the ground storey have the same height at the near corner and beyond the door within 0.005 tile on average (0.02 at most). The upper courses, the pole and the seven edges of the roof cornice do the same.
- **The wall stands on the pavement grid.** Its foot is one straight line on X = 2.0, and the cross joints of the pavement meet it at whole tiles within 0.04.
- **Front and street side agree in height.** The top of the ground-storey wall is at 5.70 to 5.73 on the street and 5.67 to 5.77 on the front. The cornice slab (7.14) and the string course (8.15) give the same height and projection at the near corner and at the far end (blind check), and sections of the main cornice found from the two ends agree within 0.01 to 0.03. The quoin joints on the street side continue on the front strip within 0.02.
- **The openings are laid out on the masonry.** The tops of the window frame and the door frame lie on the same bed joint (5.56); the door's lintel joint lies on the next one down. The window's jambs are equal within 0.01 (0.497 and 0.507 as surveyed; 0.50 and 0.50 once the edges are taken to 0.01).
- **The grille is one plane.** Its five uprights stand in a plane parallel to the wall, 0.30 out, and its nine bars are level and evenly spaced (0.31).
- **The upper storey.** Both upper windows have the same height and the same recess. The three brackets carry the pole at one height within 0.08, the pole is straight, and its shadow on the wall is level and fits the pole's distance from the wall. The three winged heads are at one height and stand out equally.
- **Far end.** The ground-storey wall, the upper wall, the upper members of the entablature and the roof cornice all end between 10.7 and 11.3; the roof cornice's end lies in front of the ring of cloud, as the floor plan found.
- **The hole of the ray** fits a true circle 0.39 across in the plane of the frieze within 2 to 4 px of the painting, with its top midway between its sides.

### Inconsistent

- **Lengths along the wall are not shortened enough with depth.** Heights are right everywhere, but everything that repeats along the wall grows when measured in tiles: ground-storey blocks from 0.57 near the corner to about 0.9 at the door in the low courses and 1.1 to 1.3 in the courses beside the door above the sill; upper blocks from 0.30 to 0.70; the far quoins are 2.5 to 2.8 times as long as the near ones; the eggs of the egg-and-dart go from 0.21 to 0.65 apart (30 are painted where about 52 would be needed); the repeat of the main frieze goes from 1.6 on the front to 1.75, 2.35, 2.7 and about 3.9. The receding lengths of small things were spaced by eye.
- **The same slip in larger parts.** The far upper window is 1.22 times as wide as the near one (1.26 in both independent checks) and its opening 1.25 times, although both are equally high. The brackets are 3.44 and 3.77 apart (3.36 and 3.82 at the feet of their stays) and the winged heads 1.72 and 2.20 apart (1.57 and 2.26 if they stand 0.2 out); in the painting the heads are evenly spaced in pixels. The pole is painted thicker at its far end (0.09) than at its near end (0.07).
- **The grille's uprights** are 0.51, 0.42, 0.31 and 0.21 apart, each gap about three quarters of the one before. Their bars are also painted thinner with depth than perspective asks.
- **The door's jambs** are unequal: 0.86 and 0.63. The window's lintel (0.32) and the door's (0.25) differ, though the frame tops are level.
- **The far end of the lower cornice.** The small frieze and the lower cornice are painted running on past the far corner of the house, over the wall of the archway beyond: each read in its own plane, to about 12.5 to 12.9 (small frieze) and 11.0 to 12.8 (lower cornice); read on the wall plane, to 13.5 and beyond 14. The upper members stop at 10.7 to 11.1. In the same way the brown course under the window sill is painted on to 3.12, past the end of the slab (2.95).
- **Two mouldings do not turn the corner with one projection.** The egg-and-dart over the main frieze gives 0.22 to 0.30 at the near corner, but at that projection its band on the street side would lie below the top of the frieze. The body of the parapet band gives about 0.03 at the corner, which would put it above the string course's underside. (Blind check.)
- **The lean itself.** The house's verticals lean 0.006 while the panel's edges and the other buildings are upright. Within the house the lean is not uniform: the near corner leans 0.008, the far corner 0.0056, the grille's uprights are almost plumb, and the near edge of the first upper window leans 0.02. The far corner of the upper wall is painted upright: with the lean taken out it runs from 11.28 at H 9.4 to 11.12 at H 12.4.
- **The loggia corner.** The impost of the wall-end pier is painted higher than that of the corner pier, by 0.05 to 0.16 depending on the edge compared and the depth taken for each face. The head of the side opening is drawn as if seen from the front, and the joints of its band fan like voussoirs along a band that is straight.
- **The golden rim of the hole** is 0.78 across but 0.58 high: not a ring of even width round the circular opening.
- **Light.** The model of the town, the figures and the pole cast shadows on the wall, and the grille's bars cast soft shadows on the near jamb of the window frame (its uprights on the sill), but no shadow of the sill is painted on the wall below it. (The first version of this text said that the grille casts none; the claims check found the bars' shadows.)
- **The ray and the room.** The hole is at H 6.41 to 6.80. Task II puts the ceiling of the Virgin's room at 6.3 (or 5.8), so the ray enters above the ceiling, as noted there.
- **Colour.** The quoins are pinkish buff on the street side and saturated orange on the front, although their joints show they are the same stones.

### Ambiguous

- **The far corner** (11.03 to 11.27) and with it the length, the far quoins and the height of the roof (0.13 in depth is 0.1 in height there).
- **Everything above the top edge of the picture**: the near half of the roof cornice and whether it turns the corner, the wall above the first upper window, the head of the loggia's side opening (arched, but springing and crown are not fixed), the top of the near corner.
- **What is hidden from the street**: the foot of the upper wall and of its windows between 8.15 and 8.99 (9.13 for the openings; so sills, and whether the openings are windows or doors, cannot be told), the foot of the loggia's side opening up to 8.39 to 8.92, the parapet band beyond its first tile, the lowest 0.18 of the main frieze, the lower third of the hole.
- **What is behind the openings.** No leaf, shutter, glazing or interior is shown. Wall thickness is only bounded: at least 0.23 at the window and 0.16 at the door.
- **Stone or brick.** The blocks read as cut stone by colour and by the paired quoins, but their proportions would also suit large pale bricks.
- **Even or uneven on purpose.** Whether the uneven grille, jambs and windows are meant or are slips of foreshortening. Equal door jambs of 0.75 would differ from the painted ones by 3 px.
- **The plane of the upper window frames** (choice 5) and of the loggia corner (choice 6).
- **Mouldings.** The projection of the lower cornice is 0.15 to 0.33 from the near corner, or 0.24 to 0.47 if its painted far end is trusted. The grey bed moulding may be a cavetto or a cyma. The soffit of the slab is read as a slight S-curve from a boundary of light and shade.
- **The winged heads**: their outline, how far they stand out (0.15 or 0.2, which moves them 0.4 in depth), and whether a fourth one exists nearer the corner, above the picture's edge.
- **The hole's shape.** Below H 6.53 it is hidden. What is seen fits a circle 0.39 across (taken) and also a round-headed opening with straight sides. A circle centred on the hiding line, as the blind check proposed, does not fit: the top of the opening lies midway between its sides.
- **The projection of the main frieze** (0.02 to 0.04), and with it the hole's centre (1.78 to 1.86 in depth, 6.59 to 6.62 in height).
- **The pole across the house front**: how far it stands in front of the house (0.2 to 0.4), and with it its height (9.44 to 9.25).
- **The step with the inscription** runs the full width of the picture, so it may belong to the stage and not to the house.

## Differences from Tasks I and II

(The floor plan took these numbers over in Prompt 24; "Task II" below means its earlier state.)

- The length (11.2), the wall top (5.70) and the top of the entablature (7.15) are the same as in the floor plan.
- **The hole of the ray** is now at depth 1.82 and height 6.60. Task II had 2.1 and 6.7, read in the wall plane without the lean. The frieze stands 0.03 out and the lean moves the point as well. The ray's geometry in Task II changes little: the hole is about 0.3 tile nearer the front.
- **The roof cornice** ends at 16.78; Task II had 16.9, on the wall plane.
- **The street door** is 1.09 wide and 5.17 high; Task II had 1.05 and 5.1.
- The pole (H 9.93, 0.28 out, depth 1.7 to 11.2) and the loggia's corner pier (0.29 deep) agree with Task II (H 10, 0.31 out, depth 1.8 to 11.1; 0.28).

## Independent check

Four subagents checked the drawing independently, each with only the painting, the camera (`elev.py`) and what its brief named. Their reports are in `verification/` as they came. Every finding that was not simply "ok" was then measured again on the painting before anything was changed. `verification/fixes.json` lists each finding with that re-check, the decision and the change (50 entries).

- **Blind re-measurement** (`blind-measure.json`). The street side measured again without seeing the drawing, its data or this text: 51 measurements. 47 agree with the drawing within both ranges. Four differ by more:
  - The far upper window's opening ends at 8.63, not 8.59. The re-check confirmed it (8.62 to 8.64 at four heights), and the openings are now 0.95 and 1.19 wide (were 0.92 and 1.14).
  - The hole of the ray was read as 0.54 across, centred on the line where the lower cornice hides it. Refuted: the top of the opening lies midway between its sides, which are 0.39 apart (as the blind check's own edges, 1.62 and 2.03, also give).
  - The top of the roof was called invisible from below. Refuted: the crowning fascia faces the street, and its cut end at the far corner is painted, with its top at 16.78 to 16.85.
  - The upper windows' opening head (11.59) is the same painted point as the drawing's 11.81, read on the wall plane instead of 0.06 behind it.

  Two more readings were refuted. The pole is not 0.25 thick: that is the height of its picture on a plane parallel to the wall, and it is painted 0.08 to 0.10 thick. The marble panel seen in the loggia's side opening is the reveal of the wall-end pier, not a parapet. The blind check's notes add the two mouldings that fail the same-projection rule at the corner, support the recessed reading of the upper windows, and give the other reading of the winged heads (0.2 out).
- **Completeness against the painting** (`completeness.json`). 24 findings, 11 of them "ok". Of the other 13, the re-check confirmed 11, all fixed, found 1 partly right and refuted 1 (the rim of the hole is not placed too high).
- **Code and data** (`code-data.json`). 27 findings, 9 of them "ok". Of the other 18, the re-check confirmed 16, all fixed, and found 2 partly right. A known error of the "camera as is" column was fixed with them.
- **The claims of this text** (`claims.json`). 16 statements of the summary tested against the painting, plus 2 found on the way. 10 were confirmed. The far end of the lower cornice (12.0 to 12.7) holds only when each member is read in its own plane, and the text now says so. "The grille casts no shadow" was refuted: its bars shadow the window frame. The blocks beside the door are 1.1 to 1.3 long above the sill, not 0.86. Four statements were left open by the check. The re-check corrected the upper window openings (C9), widened the impost difference to 0.05 to 0.16 (C11) and restated the agreement of front and street side with what was checked (C16). The middle bracket was kept at 5.87 (C10): that is where its bar meets the wall, while the check had read the foot of its stay, 0.08 nearer.

**What changed as a result.** The projection of the main frieze is now 0.03, not 0.062. With it the hole of the ray moves from Zr 1.69, H 6.57 and 0.38 across to 1.82, 6.60 and 0.39, and the hidden lowest part of the frieze grows from 0.14 to 0.18. The upper window openings are now 0.95 and 1.19 wide. The roof's range is now 16.6 to 16.9 (was ±0.1), and its height with the camera as is 17.36 (was 17.4, from a mixed reading of 18.11). Edges that fell halfway between hundredths were taken to one side, so that all 15 dimension chains add up: the window's jambs are 0.50 and 0.50, the door's lintel 0.25 and the string course's top 8.15. In the drawing:
- the parapet's corner strip is 0.28 deep, not 0.21;
- the wall-end impost is no longer upside down;
- the joints of the loggia's band are 0.10 lower;
- the hatched and blanked areas follow sight lines computed with the camera.

Several things were added that the painting shows: the pole across the house front, the relief on the parapet panel, the hidden foot of the door, the far end of the brown sill course, and the curve of the loggia's jambs at the picture's edge. Several statements of this text were corrected: the light, the far quoins (2.5 to 2.8 times, not 2.4), the blocks at the door, the imposts and the lower cornice's far end.

**Check of the corrections.** A fifth subagent then checked all these corrections adversarially. It re-measured the main ones on the painting and found them right: the frieze's projection (its arris gives 0.022 to 0.030), the far opening edge, the hole, the hidden door foot, the band joints and the brown course. It also rebuilt the data and the sheets from the scripts, byte for byte, and found all 43 rows of the dimension table in agreement with the data. Its ten remaining findings were all small and are now corrected:
- the hole's height was rounded twice and printed 6.61 in the table but 6.60 on the drawing; it is 6.60 (6.605 before rounding);
- the door frame's ratio is 0.46, not 0.47;
- the hole's ranges are 1.78 to 1.86 and 6.59 to 6.62 for a frieze 0.02 to 0.04 out;
- the parapet's corner strip lies on the plane 0.03 out (Zr −0.03 to 0.25), not 0.05 out, where it stuck out beyond the house's outline;
- the pole's iron strap comes down from a trefoil plate on the corner pier's face at H 9.74, not from an arm at the pole's height;
- the pole's height range is 9.44 to 9.25;
- three labels and two dimension chains were moved clear of the outlines.

**What is left open.** Several things the picture does not settle:
- how far the front pole stands in front of the house, and where its strap meets it;
- how far the winged heads stand out, and so their depth;
- the shape of the hole below the hiding line;
- the top of the roof, which is read only at the far end (16.6 to 16.9).

Two smaller points remain. The grey ovolo of the window sill appears in no plane view of `side_view_painting.jpg`, so the overlay sheet is its only check. The dimension chain at H 12.98 runs through the hatched part above the picture's edge.

## Files

| File | What it is |
| --- | --- |
| `side_view.jpg` | The measured side view with details, sections and tables. |
| `side_view_painting.jpg` | The painting redrawn as a side view, and the planes of the grille, the pole, the cornice slab, the edge of the sill slab and the roof cornice. |
| `side_view_overlay.jpg` | The measured parts projected back onto the painting. |
| `side_view_data.json` | Dimensions and proportions in tiles. |
| `elevation.json` | Every measured part: outline in (Zr, H), plane, how much of it is seen, source in the survey; also the section of the street face, joint lists, and what the sheets show. |
| `build_elevation.py` | Assembles `elevation.json` from the survey reports and the decisions listed above. |
| `draw.py` | Draws the three sheets and `side_view_data.json` from `elevation.json`. |
| `elev.py` | The camera with the lean of the house; converts between painting pixels and tiles on a plane; redraws a plane of the painting as a side view. |
| `check_lean.py`, `lean_check.json` | How far painted verticals lean. |
| `survey_reports/` | The five zone reports of the survey subagents. |
| `verification/` | The four reports of the independent check (`blind-measure.json`, `completeness.json`, `code-data.json`, `claims.json`) and `fixes.json`, the ledger of every finding, its re-check on the painting and the change made. |

To redraw: `python analysis/sideview/build_elevation.py`, then `python analysis/sideview/draw.py` (under a minute; Python 3 with numpy, scipy and Pillow).
