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
| Parapet band of the upper storey, with a string course on top | 7.15 | 8.16 | 1.00 |
| Upper storey: ashlar wall with the loggia's side opening, two windows, a pole on three brackets, three gilded winged heads | 8.16 | 14.75 | 6.60 |
| Roof cornice (stands out 0.95) | 14.75 | 16.78 | 2.03 |

Heights are good to about 0.02 tile in the ground storey and the entablature, 0.05 in the upper storey, and 0.1 at the roof. Depths are good to 0.01 to 0.03 near the corner and about 0.1 at the far end, where one pixel of the painting is 0.065 tile.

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
7. **Check.** `side_view_overlay.jpg` projects the measured outlines back onto the painting. An independent check by four subagents was started and stopped half way; see "Independent check".

## The street side, part by part

All figures in tiles. "Out" means how far a part stands out from the wall plane.

**Ground storey.** A flat ashlar wall, 11.2 long and 5.70 high, on the plane X = 2.0. A plain plinth course 0.39 high runs along its foot, flush with the wall. Above it are 35 courses 0.07 to 0.23 high (0.15 on average) in running bond, and a plain pinkish top course 0.14 high. Each corner has a chain of 19 quoins, alternately long and short, each 0.295 high and two courses deep. The bed joints are measured one by one (`elevation.json`, `masonry`).

**Street window.** A plain stone frame 1.84 wide and 3.25 high, starting 0.99 from the near corner, flush with the wall. Its sill top is 2.31 above the pavement and its top is at 5.56, on the same bed joint as the top of the door frame. The opening is 0.84 wide and 2.93 high, with jambs of 0.50 and 0.51 and a lintel 0.32 high. The sill is a white slab 0.05 thick that stands 0.39 out and is 2.09 long, on a grey quarter-round and a red-brown course with a scrolled section (0.30 out). An iron grille stands 0.30 out, in a plane parallel to the wall: five uprights 3.12 high whose tops bend back into the lintel, and nine horizontal bars 0.31 apart that return to the jambs, with a forged eye at each of the 45 crossings. On the sill inside the grille stands a white jar with a yellow band (0.29 across, 0.67 high) holding a small clipped plant.

**Street door.** A plain stone frame 2.58 wide and 5.55 high, flush with the wall, 3.46 beyond the window frame and 2.33 before the far corner. The opening is 1.09 wide and 5.17 high above a threshold stone 0.13 high. The lintel is 0.26 high. Nothing is shown inside either opening.

**Entablature** (5.70 to 7.15; detail C and section E). From below: a grey bed moulding (0.14 out, on the street side only; it stops 0.2 short of the near corner); a small pink frieze 0.18 high with lyres and buds in relief; a leaf moulding and a lower cornice 0.33 out; the main frieze, 0.57 high and 0.06 out, with a relief of heads, leaf scrolls, rosettes and vases; an astragal and an egg-and-dart; and the cornice slab, 0.06 thick, standing 0.68 out. From the street the lowest 0.14 of the main frieze is hidden behind the lower cornice. **The hole of the golden ray** is in the main frieze: a round opening 0.38 across, its centre 1.69 from the near corner and 6.57 above the pavement, in a golden rim. The ornament is seen clearly only on the front of the house (panel H); on the street side it is seen 7 degrees from edge-on, and the drawing shows it as the straightened painting gives it.

**Parapet band** (7.15 to 8.16). The plain band on which the loggia stands, 0.05 out, closed by a string course 0.06 thick that stands 0.35 out. From the street the band is hidden behind the slab except for its first tile, where a white corner strip and a pink panel with a small relief figure are seen.

**Upper storey** (8.16 to 14.75). The same ashlar as below, in courses 0.22 high up to the window heads and 0.34 above. At the near end the loggia is open to the street: a corner pier 0.29 deep with an impost at H 9.84 to 9.95, an opening 0.98 wide, then the end of the wall dressed as a pier with a band 0.25 wide. The head of this opening is above the top edge of the picture. Two windows with plain stone frames are set 0.06 behind the wall face: the nearer recess is 2.40 wide with an opening of 0.92, the farther 2.92 with an opening of 1.14. Both have their tops at 12.70 and the heads of their openings at 11.81. Their feet are hidden behind the string course. A wooden pole 0.08 thick and 9.5 long lies level at H 9.93, 0.28 out, in the cradles of three iron brackets. Three gilded winged heads are fixed to the wall at H 13.5, at depths 4.70, 6.42 and 8.62, standing 0.15 out.

**Roof cornice** (14.75 to 16.78; section F). Plain: two fasciae (0.06 and 0.25 out), an S-shaped soffit and a crowning fascia 0.98 high that stands 0.95 out. It is cut square at the far corner. The picture's top edge cuts it off nearer than Zr 4.6 to 6.6, so its near part, and whether it turns the near corner, are not shown.

**Near end.** At the near corner the drawing shows in outline what stands in front of the house front: the base and shaft of the corner pilaster (0.09 out), its gilded capital, the entablature turning the corner with the same section, the rail and the corner pier of the loggia. The pavement ends 0.29 in front of the house in a step that carries the inscription band.

## Dimensions

"Camera as is" gives what the same painted points yield when the lean of the house is not taken out (for parts in the wall plane).

| Dimension | Tiles | Range | Camera as is |
| --- | ---: | --- | ---: |
| **Whole side** | | | |
| Length of the street side (near corner to far corner) | 11.20 | 11.03–11.27 | 11.20 at the foot, 11.99 at the top of the wall |
| Height to the top of the roof cornice | 16.78 | ±0.1; rests on the lean | 17.4 |
| Ground-storey wall, pavement to bed moulding | 5.70 | ±0.01 | 5.72 |
| Entablature, wall top to top of the cornice slab | 1.45 | ±0.02 | |
| Parapet band with its string course | 1.00 | ±0.05 | |
| Upper wall, string course to roof cornice | 6.59 | ±0.05 | 6.99 |
| Roof cornice, height | 2.03 | ±0.05 | |
| Roof cornice, projection | 0.95 | ±0.02 | |
| Cornice slab, projection | 0.68 | 0.67–0.69 | |
| Top of the cornice slab above the pavement | 7.15 | ±0.02 | |
| **Ground storey** | | | |
| Plinth course, height | 0.39 | ±0.005 | |
| Masonry course, mean height (35 courses) | 0.15 | 0.07–0.23 | |
| Near corner to window frame | 0.99 | ±0.01 | |
| Window frame, width | 1.84 | ±0.02 | |
| Window frame, height | 3.25 | ±0.01 | |
| Window opening, width | 0.84 | ±0.01 | |
| Window opening, height | 2.93 | ±0.01 | |
| Window sill top above the pavement | 2.31 | ±0.005 | |
| Window sill, projection | 0.39 | 0.376–0.387 | |
| Grille, projection (bar axes) | 0.29 | 0.29–0.30 | |
| Grille, height | 3.12 | ±0.01 | |
| Wall between window frame and door frame | 3.46 | ±0.03 | |
| Door frame, width | 2.58 | ±0.05 | |
| Door frame, height | 5.55 | ±0.01 | |
| Door opening, width | 1.08 | ±0.03 | |
| Door opening, height | 5.17 | ±0.01 | |
| Door frame to far corner | 2.33 | 2.19–2.40 | |
| **Entablature** | | | |
| Main frieze, height | 0.57 | ±0.01 | |
| Hole of the ray, diameter | 0.38 | ±0.02 | |
| Hole of the ray, centre from the near corner | 1.69 | ±0.02 | |
| Hole of the ray, centre above the pavement | 6.57 | ±0.02 | |
| **Upper storey** | | | |
| Loggia opening toward the street, width | 0.98 | 0.96–1.09 | |
| Near upper window, recess width | 2.40 | 2.29–2.44 | |
| Far upper window, recess width | 2.92 | ±0.05 | |
| Near upper window, opening width | 0.92 | ±0.04 | |
| Far upper window, opening width | 1.14 | ±0.04 | |
| Upper windows, opening head above the pavement | 11.81 | ±0.02 | 12.08 |
| Upper windows, top of the frames above the pavement | 12.70 | ±0.03 | 13.04 |
| Pole, height above the pavement | 9.93 | 9.90–9.99 | |
| Pole, length | 9.47 | ±0.3 | |
| Winged heads, centre above the pavement | 13.50 | ±0.05 | 13.89 |

The same numbers are in `side_view_data.json`; every part with its outline is in `elevation.json`.

## Proportions

| Proportion | a : b | Ratio | Close to |
| --- | --- | ---: | --- |
| Length : height of the ground-storey wall | 11.20 : 5.70 | 1.97 | 2 : 1 |
| Whole height : length | 16.78 : 11.20 | 1.50 | 3 : 2 |
| Entablature : ground-storey wall | 1.45 : 5.70 | 0.26 | 1 : 4 |
| Upper wall : ground-storey wall | 6.59 : 5.70 | 1.16 | |
| Roof cornice, height : projection | 2.03 : 0.95 | 2.15 | |
| Window frame, width : height | 1.84 : 3.25 | 0.57 | 4 : 7 |
| Window opening, width : height | 0.84 : 2.93 | 0.29 | 2 : 7 |
| Door frame, width : height | 2.58 : 5.55 | 0.46 | |
| Door opening, width : height | 1.08 : 5.17 | 0.21 | 1 : 5 |
| Door opening : window opening, width | 1.08 : 0.84 | 1.29 | |
| Far : near upper window, recess width | 2.92 : 2.40 | 1.22 | equal windows expected |
| Hole of the ray : height of the frieze | 0.38 : 0.57 | 0.67 | 2 : 3 |

The simple ratios in the last column are what the numbers happen to be close to. The picture gives no sign that they were intended. The two that involve the whole side (2 : 1 and 3 : 2) rest on the far corner, which is uncertain by 2 per cent, and the second also rests on the lean.

## Choices made where the picture does not settle the matter

1. **What the side view is.** The street side of the house, seen square-on (see above).
2. **The lean of the house.** Taken out as a shear of 0.006 per tile of height. With the camera as it is, the far corner would be at depth 11.2 at its foot and 12.0 at the top of the wall, the upper wall would be 0.4 tile higher and the roof would end at about 17.4 instead of 16.8.
3. **The far corner: 11.2.** The lit face of the ground-storey wall ends at 11.06, the dark line of the corner runs to 11.27, the upper wall ends at 11.13 to 11.27 and the roof cornice at 11.23. The floor plan has 11.2.
4. **Projections from the near corner.** Each moulding is taken to stand out equally on the front and on the street. The far end confirms this for the main cornice only.
5. **Upper windows as recessed frames.** The dark band round each window is read as the shadowed reveal of a frame set 0.06 behind the wall face; three independent readings agree on 0.06. If the band were flat paint, the frames would be 2.72 to 4.85 and 6.31 to 8.86 with their tops at 12.48, and the openings 3.33 to 4.23 and 7.05 to 8.16.
6. **The loggia corner.** Read on the plane through the corner's own arris (0.03 out): pier 0 to 0.29, opening 0.29 to 1.27, band 1.27 to 1.52. Read on the wall plane the opening would be 0.96 wide and on other readings up to 1.09. The head of the opening is not painted; the drawing leaves it open.
7. **The top of the upper wall: 14.75.** Read as 14.71 at the far end and 14.77 to 14.81 along the wall.
8. **Uneven things are drawn as painted.** The grille's uprights, the door's jambs, the two upper windows, the brackets and the winged heads are drawn at their measured places, not evened out.
9. **Ornament in true elevation.** Mouldings that slope outward (egg-and-dart, leaf moulding) are only 0.03 to 0.07 high in a true side view although they look 0.10 to 0.13 high on the front. They are drawn at their true height.
10. **Masonry behind other things.** Where the model of the town, the mitre and the cope, the grille, the pole and the golden ray stand in front of the wall, the courses are continued by rule: the bed joints are measured; the upright joints follow one measured course.
11. **The winged heads** are drawn schematically. Their centres, wing tips and projection are measured, but the wall is seen so nearly edge-on that their face-on outline cannot be read.
12. **Above the top edge of the picture.** The upper-left part of the side is not painted. The corner is continued upright and the roof cornice is continued to the near corner with the same section, dashed.

## Summary

### Consistent

- **Level lines.** Every bed joint and every moulding edge of the street side runs to the vanishing point of Task I. Thirty-five joints of the ground storey have the same height at the near corner and beyond the door within 0.005 tile on average (0.02 at most). The upper courses, the pole and the seven edges of the roof cornice do the same.
- **The wall stands on the pavement grid.** Its foot is one straight line on X = 2.0, and the cross joints of the pavement meet it at whole tiles within 0.04.
- **Front and street side agree in height.** The mouldings of the entablature turn the near corner and continue on the front at the same heights. Sections found from the near corner and from the far end agree within 0.01 to 0.03. The quoin joints on the street side continue on the front strip within 0.02.
- **The openings are laid out on the masonry.** The tops of the window frame and the door frame lie on the same bed joint (5.56); the door's lintel joint lies on the next one down. The window's jambs are equal (0.50, 0.51).
- **The grille is one plane.** Its five uprights stand in a plane parallel to the wall, 0.30 out, and its nine bars are level and evenly spaced (0.31).
- **The upper storey.** Both upper windows have the same height and the same recess. The three brackets carry the pole at one height within 0.08, the pole is straight, and its shadow on the wall is level and fits the pole's distance from the wall. The three winged heads are at one height and stand out equally.
- **Far end.** The ground-storey wall, the upper wall, the upper members of the entablature and the roof cornice all end between 10.7 and 11.3; the roof cornice's end lies in front of the ring of cloud, as the floor plan found.
- **The hole of the ray** is the picture of a true circle 0.38 across in the plane of the frieze.

### Inconsistent

- **Lengths along the wall are not shortened enough with depth.** Heights are right everywhere, but everything that repeats along the wall grows when measured in tiles: ground-storey blocks from 0.57 near the corner to 0.86 at the door; upper blocks from 0.30 to 0.70; the far quoins are about 2.4 times as long as the near ones; the eggs of the egg-and-dart go from 0.21 to 0.65 apart (30 are painted where about 52 would be needed); the repeat of the main frieze goes from 1.6 on the front to 1.75, 2.35, 2.7 and about 3.9. The receding lengths of small things were spaced by eye.
- **The same slip in larger parts.** The far upper window is 1.22 times as wide as the near one although both are equally high. The brackets are 3.44 and 3.77 apart and the winged heads 1.72 and 2.20 apart; in the painting the heads are evenly spaced in pixels. The pole is painted thicker at its far end (0.09) than at its near end (0.07).
- **The grille's uprights** are 0.51, 0.42, 0.31 and 0.21 apart, each gap about three quarters of the one before. Their bars are also painted thinner with depth than perspective asks.
- **The door's jambs** are unequal: 0.86 and 0.64. The window's lintel (0.32) and the door's (0.26) differ, though the frame tops are level.
- **The far end of the lower cornice.** The small frieze and the lower cornice are painted running on past the far corner of the house, to depths of 12.0 to 12.7, over the wall of the archway beyond, while the upper members stop at 10.7 to 11.1.
- **The lean itself.** The house's verticals lean 0.006 while the panel's edges and the other buildings are upright. Within the house the lean is not uniform: the near corner leans 0.008, the far corner 0.0056, the grille's uprights are almost plumb, and the near edge of the first upper window leans 0.02.
- **The loggia corner.** The impost of the wall-end pier is painted 0.1 to 0.2 higher than that of the corner pier. The head of the side opening is drawn as if seen from the front, and the joints of its band fan like voussoirs along a band that is straight.
- **The golden rim of the hole** is 0.77 across but 0.57 high: not a ring of even width round the circular opening.
- **Light.** The model of the town and the figures cast shadows on the wall, and the pole casts one, but the sill, the grille and the cornice slab cast none.
- **The ray and the room.** The hole is at H 6.4 to 6.75. Task II puts the ceiling of the Virgin's room at 6.3 (or 5.8), so the ray enters above the ceiling, as noted there.
- **Colour.** The quoins are pinkish buff on the street side and saturated orange on the front, although their joints show they are the same stones.

### Ambiguous

- **The far corner** (11.03 to 11.27) and with it the length, the far quoins and the height of the roof (0.13 in depth is 0.1 in height there).
- **Everything above the top edge of the picture**: the near half of the roof cornice and whether it turns the corner, the wall above the first upper window, the head of the loggia's side opening (arched, but springing and crown are not fixed), the top of the near corner.
- **What is hidden from the street**: the foot of the upper wall and of its windows between 8.16 and 9.0 (so sills, and whether the openings are windows or doors, cannot be told), the parapet band beyond its first tile, the lowest part of the main frieze, the lower third of the hole.
- **What is behind the openings.** No leaf, shutter, glazing or interior is shown. Wall thickness is only bounded: at least 0.23 at the window and 0.16 at the door.
- **Stone or brick.** The blocks read as cut stone by colour and by the paired quoins, but their proportions would also suit large pale bricks.
- **Even or uneven on purpose.** Whether the uneven grille, jambs and windows are meant or are slips of foreshortening. Equal door jambs of 0.75 would differ from the painted ones by 3 px.
- **The plane of the upper window frames** (choice 5) and of the loggia corner (choice 6).
- **Mouldings.** The projection of the lower cornice is 0.15 to 0.33 from the near corner, or 0.24 to 0.47 if its painted far end is trusted. The grey bed moulding may be a cavetto or a cyma. The soffit of the slab is read as a slight S-curve from a boundary of light and shade.
- **The winged heads**: their outline, and whether a fourth one exists nearer the corner, above the picture's edge.
- **The step with the inscription** runs the full width of the picture, so it may belong to the stage and not to the house.

## Differences from Tasks I and II

- The length (11.2), the wall top (5.70) and the top of the entablature (7.15) are the same as in the floor plan.
- **The hole of the ray** is now at depth 1.69 and height 6.57. Task II had 2.1 and 6.7, read in the wall plane without the lean. The frieze stands 0.06 out and the lean moves the point as well. The ray's geometry in Task II changes little: the hole is 0.4 tile nearer the front.
- **The roof cornice** ends at 16.78; Task II had 16.9, on the wall plane.
- **The street door** is 1.09 wide and 5.17 high; Task II had 1.05 and 5.1.
- The pole (H 9.93, 0.28 out, depth 1.7 to 11.2) and the loggia's corner pier (0.29 deep) agree with Task II (H 10, 0.31 out, depth 1.8 to 11.1; 0.28).

## Independent check

**Not finished.** Four subagents were set to check the drawing independently (a blind re-measurement, completeness against the painting, the code and data, and the inconsistency claims). The owner then asked to keep the work cheap (Prompt 18) and the check was stopped. Two of the four had reported: `verification/code-data.json` and `verification/completeness.json`. Their reports are saved as they came. Nothing from them has been examined or folded into the drawing, the data or this text. By their own account no finding changes a headline dimension; the findings they rank highest, and the two checks that never reported, are listed in [`TODO.md`](../../TODO.md).

## Files

| File | What it is |
| --- | --- |
| `side_view.jpg` | The measured side view with details, sections and tables. |
| `side_view_painting.jpg` | The painting redrawn as a side view, and the planes of the grille, the pole, the cornice slab and the roof cornice. |
| `side_view_overlay.jpg` | The measured parts projected back onto the painting. |
| `side_view_data.json` | Dimensions and proportions in tiles. |
| `elevation.json` | Every measured part: outline in (Zr, H), plane, how much of it is seen, source in the survey; also the section of the street face, joint lists, and what the sheets show. |
| `build_elevation.py` | Assembles `elevation.json` from the survey reports and the decisions listed above. |
| `draw.py` | Draws the three sheets and `side_view_data.json` from `elevation.json`. |
| `elev.py` | The camera with the lean of the house; converts between painting pixels and tiles on a plane; redraws a plane of the painting as a side view. |
| `check_lean.py`, `lean_check.json` | How far painted verticals lean. |
| `survey_reports/` | The five zone reports of the survey subagents. |
| `verification/` | The two reports of the independent check that were finished (`code-data.json`, `completeness.json`); not yet folded in. |

To redraw: `python analysis/sideview/build_elevation.py`, then `python analysis/sideview/draw.py` (under a minute; Python 3 with numpy, scipy and Pillow).
