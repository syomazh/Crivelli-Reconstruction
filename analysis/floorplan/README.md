# Task II: floor plan of the scene

A top view of the scene in Crivelli's *Annunciation, with Saint Emidius*, drawn from the geometry of the painting alone. The unit is one square tile of the street pavement. Nothing outside the image in this repository was used.

![Floor plan](floor_plan.jpg)

`floor_plan.jpg` has four panels: A the whole scene up to the gate, B the near part enlarged, C the upper storey of the house, D the ground beyond the gate. `survey_overlay.jpg` shows the same plan projected back onto the painting, as a check.

## Result in short

- **Axes.** X runs to the right of the eye's axis (the middle joint of the street is X = 0). Zr runs into depth from the first cross joint of the tiles (row 0). H is the height above the pavement. All in tiles.
- **Viewer.** The eye is at X = 0, 5.95 tiles in front of row 0 (5.67 in front of the picture plane) and 4.19 tiles above the pavement. This comes from Task I.
- **Street.** 4.84 tiles wide, between a brick stair block on the left (X = −2.84) and the house on the right (X = +2.0). The house wall is 11.2 tiles long. Beyond the two buildings the pavement opens to both sides.
- **Far end.** Three steps start 22.3 tiles behind row 0 and rise to a platform 1.5 tiles high. A gate stands on it, 31.8 tiles behind row 0. Its arch is 8.1 wide and its passage 14.8 long.
- **House.** The front wall stands on row 0 and is 0.45 thick. The doorway of the Virgin's room is 2.24 wide. The room is 6.95 deep to its back wall, with the bed against that wall.
- **People.** Sixteen are placed. The three main figures are within 5 tiles of each other: angel to bishop 1.4, bishop to Virgin 4.0, angel to Virgin 5.0.
- **Daylight.** It comes from the front left, behind the viewer's left shoulder. In plan it travels 27 to 48 degrees off the picture plane, and it falls at about 23 to 33 degrees.
- **Golden ray.** It is one straight line in the picture. If it is also straight in space, the ring of cloud it comes from hangs over the street axis, only about 3 tiles behind row 0 and 10.4 tiles up. Whatever its depth, in plan the ring lies on the eye's axis.
- **Reliability.** Near the front a position is good to about 0.05 tile. At the far steps it is good to about 0.3 tile, at the gate to 1 or 2 tiles. Behind the gate it is a guess within 20 to 40 %.

## How it was made

**The camera.** Task I found the vanishing point V = (791.1, 2291.0), the horizon at y = 2291, the eye height 4.19 tiles, the distance 5.953 tiles from the eye to row 0, and the focal length 2269 px if the tiles are square. With Ze = Zr + 5.953, a point (X, Zr, H) appears at

    x = 791.1 + 2269 · X / Ze        y = 2291 − 2269 · (H − 4.19) / Ze

**Three rules.** One picture point does not give a place in space. It gives one if the surface it lies on is known:

1. A point on a level floor of height H: Ze = 2269 · (4.19 − H) / (y − 2291), then X = (x − 791.1) · Ze / 2269.
2. A point on a wall that runs into depth at X = X0: Ze = 2269 · X0 / (x − 791.1), then H follows.
3. A point in a wall that faces the viewer at depth Zr: X and H follow directly.

**Chains.** Everything starts from the pavement (H = 0). The foot of a wall on the pavement gives the wall's plane. A point higher on that wall then gives a height. A floor at that height gives new depths, and so on. The far steps are a chain of this kind: foot of riser 1 on the pavement, its top in that frontal plane, the back of the tread on that level, the next riser.

**Survey.** I measured the main structures myself on enlargements. Six subagents then surveyed one zone each (street and foreground, room, house street wall, upper storey, left side, far end) and returned pixel points with the surface each lies on. Their reports are in `survey_reports/`. I recomputed every one of their points from its pixels and compared the reports with my own readings and with each other. Where they disagreed I decided, and the decisions are listed under "Choices" below.

**Data and script.** `survey.json` holds the readings: 102 features on 39 surfaces. `plan.py` places every point with the three rules, writes `plan_data.json` and draws both figures. Nothing is placed by hand on the drawing.

**Error.** One pixel of height is a depth of Ze · 1 / (y − 2291) tiles. That is 0.004 tile at row 0, 0.02 at the bishop, 0.1 at the far steps, 0.25 at the gate and 1 to 4 tiles behind the gate.

## Buildings and spaces

| What | Position (tiles) | How it is fixed |
| --- | --- | --- |
| Pavement, near field | Joints at X = −3 … +2, rows 0 to 9 seen | Task I |
| Ledge in front of row 0 | 0.28 deep; its front face is the picture plane (Zr −0.28). The picture shows X −1.98 to +5.50 there, so the painting is 7.5 tiles wide | Front edge at y 3967 to 3973 |
| Brick stair block, left | Face at X = −2.84 ± 0.02, from the picture's edge (Zr 2.5) to its far end at Zr 7.15 | Foot read at five points |
| Outside stair on that block | Climbs into depth: rise 0.37, going 0.46. Top riser at Zr 5.14 | Step ends in the brick face |
| Landing at its head | H 4.99, Zr 5.14 to 7.15, parapet 2.7 high on the street side | Read in the brick face |
| Opening under the stair | Zr 3.58 to 5.21, about 2.1 high, at least 0.5 deep | Jamb feet on the pavement |
| Left building, stone front | X = −4.2 (bounded −3.9 … −4.6); far corner at Zr 15.5 (13.9 … 17.5). Cornices at H 11.5 and 16.5; a dovecote on top | Foot hidden: a choice |
| House, street wall | X = +2.0 from Zr 0.0 to 11.2. Plinth 0.40, wall to H 5.70, entablature to 7.15 | Foot follows joint X = 2 |
| House, front wall | On row 0 (Zr 0.00 ± 0.04), 0.45 thick, seen to X 5.75 at the picture's edge | Three routes agree |
| Two pilasters on the front | Shafts X 2.08 to 2.65 and 5.07 to 5.65, 0.075 proud; plinths X 1.99 to 2.71 and 4.97 to 5.69, 0.14 proud | Feet on the ledge |
| Doorway of the room | X 2.75 to 4.99 (2.24 wide), sill 0.095 high, 5.70 high | Edges in the front plane |
| Street window | Opening Zr 1.46 to 2.44; sill Zr 0.87 to 2.95 at H 2.3, 0.39 out; iron grille 0.29 out | On the wall plane |
| Street door | Opening Zr 7.14 to 8.2 in a frame Zr 6.33 to 8.86 | Seen very obliquely |
| Room of the Virgin | Floor H 0.095. Desk at Zr 0.50, carpet Zr 0.45 to 3.1, bed front Zr 3.63, back wall Zr 7.4. Depth 6.95 | Bed base on the floor |
| Upper storey: loggia | Three piers 0.40 × 0.28 on the front, 1.69 from centre to centre, capitals at H 9.85 to 10.0. Back wall Zr 3.6 as drawn | Tied to the wall below |
| House, top | Roof cornice at H 14.7 to 16.9 | On the wall plane |
| Cross space | Beyond the far corners the pavement is seen from X −5.5 to +3.3 | Far joints on X = −5, −4, −3, +1 |
| Three far steps | Riser feet at Zr 22.3, 25.6, 29.1; levels 0.59, 1.07, 1.50 | Chain from the pavement |
| Platform | Zr 29.1 to 49.8: white border to 33.1, red-brown field to 45.1, white strip to 49.8 | On H 1.50 |
| Gate | Front at Zr 31.8 (31.5 … 34.1). Left pier X −6.52 to −4.03. Passage X −4.03 to +4.07, back at Zr 46.6 (45.1 … 49.8) | Pier feet on the platform |
| Gate arch | Centre X 0.02, springing H 11.55, crown H 15.58 | Circle fitted to the intrados |
| Terrace over the gate | Parapet coping at H 20.6; carpet, cage and potted bush on it | In the gate's front plane |
| Beyond the gate | Wall with merlons at Zr about 149 on level ground, 85 to 110 by the size of the figures | Assumed ground |

## People

Numbers as on the plan. "Floor" is the level the person stands on.

| No. | Who | X | Zr | Floor H | Remarks |
| --- | --- | --- | --- | --- | --- |
| 1 | Kneeling angel | −0.6 | 1.45 | 0 | Faces the house. Knee at X −0.86, forward shoe at +0.5 to +0.7. Head top H 3.28 |
| 2 | Kneeling bishop saint with the model of a town | 0.55 | 2.2 | 0 | Beside and behind the angel, turned to him. Mitre top H 3.26. The model reaches X 0.2 to 1.75 |
| 3 | The Virgin, kneeling at the desk | 4.35 | 1.1 ± 0.4 | 0.1 | Faces left. Knees hidden. Head top H 3.26 |
| 4 | Child looking round the parapet pier | −3.2 | 5.0 | 5.0 | At the edge of the top step. 1.8 tall |
| 5 | Monk in a light habit | −3.6 | 5.6 | 5.0 | Feet hidden |
| 6 | Man in a red gown | −3.3 | 6.2 | 5.0 | Feet hidden |
| 7 | Second monk | −3.8 | 6.6 | 5.0 | Only a face is seen |
| 8 | Man in a brown gown and red cap | −4.1 | 20.4 | 0 | On the far pavement. His eye is at H 4.14 |
| 9 | Man in a gold robe shading his eyes | 2.1 | 31.0 | 1.5 | On the platform, in front of the gate |
| 10 | Man in black, reading | −2.6 | 32.8 | 18.2 | On the terrace over the gate. Depth assumed |
| 11 | Bare-headed man beside him | −0.6 | 32.8 | 18.2 | The same |
| 12 | Woman in blue | −4.1 | 66 (53) | 1.5 | Behind the gate |
| 13 | Figure in a red hood | −5.5 | 71 (57) | 1.5 | Behind the gate |
| 14 | Man in a green tunic | −3.0 | 109 (78) | 1.5 | Behind the gate |
| 15 | Man in a brown cloak | −1.2 | 109 (79) | 1.5 | Behind the gate |
| 16 | Woman with a vessel on her head | −17.5 | 87 (58) | 1.5 | Far left, behind the gate's side arch |

For 12 to 16 the first depth is where the feet meet level ground. The depth in brackets is where a figure of normal height would stand on the same line of sight. The two do not agree (see "Inconsistent").

The picture also holds a peacock, about a dozen doves and two caged birds. They are marked as things.

## Things

| Thing | Where |
| --- | --- |
| Gourd | On the ledge, centre X 0.83, Zr −0.19; 0.82 long; overhangs the front edge by about 0.2 |
| Apple | On the ledge, X 1.53, Zr −0.10; 0.32 across |
| Ribbon with tassels | On the pavement at X −2.5, Zr 4 to 4.7, before the opening under the stair |
| Reading desk | In the room, X 3.2 to 3.8, front at Zr 0.50 |
| Carpet | In the room, Zr 0.45 to 3.1, from X 3.8 to beyond 7.0 |
| Bed | Front at Zr 3.63, top at H 2.8, about 3.7 deep, head to the right |
| Shelf with candlestick, jar, plates, flask, books | On the back wall of the room, H 4.4 |
| Dove on the ray | X 3.7, Zr 1.2, H 3.7 |
| Potted plant | On the sill of the street window, X 1.95, Zr 1.75 |
| Long pole on three brackets | Along the street wall at H 10, X 1.69, Zr 1.6 to 11.1 |
| On the loggia | Pole across the front (H 9.5) with a dove and a hanging cage; carpet over the parapet; bowl with a plant; jug with a small tree |
| Peacock | On the house cornice, X 4.2, Zr −0.5, H 7.25 |
| Three poles with doves | High on the left building (H 20 to 24), reaching to X −1.4 over the street |
| On the gate's terrace | Carpet with a book (X −5.6 to −1.8), cage (X 0.9 to 2.0), potted bush (X 2.3 to 3.7) |

## Light

**Daylight.** Five cast shadows have a clear edge and a clear caster. Their directions in plan, in degrees from the picture plane toward depth:

| Shadow | Direction |
| --- | --- |
| Bracket of the pole on a loggia pier | 27 |
| Left jamb on the doorway sill | 31 |
| Pilaster plinth on the ledge | 35 |
| Kneeling figures on the pavement | 47 |
| Stem of the apple | 48 |

The light travels to the right and into depth, so the sun is behind the viewer's left shoulder. Its height comes out at 23 degrees (loggia pole) to 29 degrees (apple's stem, 0.35 high with a shadow 0.62 long). Faces that look toward the viewer or to the left are lit and faces that look to the right are in shade, which fits. The sun is too far away to have a place on the plan. The plan marks its direction with an arrow and the spread of the readings.

**Golden ray.** The ray is one straight line in the picture, from the ring of cloud (centre at pixel 777, 739) through a hole in the entablature (1355, 1578) and past the dove (1958, 2449) to the Virgin's brow (2062, 2603). A line fitted outside the house misses the ray by 2.7 px rms, and the part inside the room lies on the same line within 1 to 5 px.

- The hole is at X 2.0, Zr 2.1, H 6.7 if it lies in the wall plane.
- The brow is at X 3.95, Zr 1.1, H 3.2.
- If the ray is a straight line in space through these two points, it comes down at 58 degrees. Produced upward, it meets the line of sight of the ring at X −0.1, Zr 3.1, H 10.4. For a head depth of 0.7 to 1.5 the ring moves between Zr 3.8 and 2.7 and H 10.8 and 10.1.
- The ring would then be only 1.1 tiles wide, and it would hang over the kneeling figures, lower than the top of the house.
- The line of sight of the ring is X = −0.006 · Ze. So in plan the ring is on the eye's axis at any depth. That part does not depend on the choice.
- A ring far away in the sky cannot send a straight ray to the Virgin. Such a ray would run almost along the house wall and never reach her. The picture shows a large cloud in a distant sky, so the ray is not built as a line in space.

## Choices I made where the picture does not settle it

1. **Camera and square tiles.** All positions use the camera of Task I. Depths count tile depths and widths count tile widths. They are the same unit only if the tiles are square.
2. **Picture plane.** At the front face of the ledge, as in Task I.
3. **Leaning verticals.** Every long vertical leans about 0.4 degrees to the left going up. I used the camera as it is and read walls at their feet. Higher up, a receding wall reads up to 0.2 tile too deep and the upper storey 0.07 too far left.
4. **Stone front of the left building.** Its foot is hidden behind the angel's wing. The picture only bounds it: ashlar is still seen where X would be −4.65, and floor is seen at X −3.19. I took X = −4.2. One survey report read a line at X = −3.0 as its foot. I read that line as the pavement joint X = −3, because a wall there would leave no room for the landing and the people on it. The far corner and all heights of that front move with this choice.
5. **Far corner of the house.** Zr 11.2, read at its foot. Higher up it reads 11.8 to 12.3 because of the lean.
6. **Depth of the room.** The bed, the back wall, the shelf and the ceiling are fixed among themselves but need one anchor. I used the floor: the wooden base of the bed meets the floor at y 3261, which gives the bed front at Zr 3.63 and the back wall at 7.4. The other anchor, a ceiling level with the doorway's lintel, would put the back wall at 4.2.
7. **Room floor and walls.** The floor is taken level with the sill. Neither side wall is seen. The left wall is drawn 0.45 thick like the front wall. The right wall is beyond X 10.3.
8. **The Virgin's depth.** Her knees are hidden. Zr 1.1 ± 0.4, from the hem of her mantle on the floor, the desk and the bulge of her knees.
9. **People on the landing.** Their feet are hidden because the landing is above eye level. I placed them by a normal eye height and by who overlaps whom.
10. **Front of the gate.** From the feet of the pier plinths (Zr 31.8). Other lines of the base give 33.1 and 34.1. The right pier is drawn as the mirror image of the left, because only its edge is seen. The side arch on the left is of low confidence.
11. **Back of the gate.** Zr 46.6, the middle of three routes that give 45.1 to 49.8.
12. **Ground behind the gate.** Not seen as a floor with marks. I assumed it level with the platform (H 1.5) and gave the depth by figure size as an alternative.
13. **Terrace.** Its deck is taken at the top of the lower cornice (H 18.2) and the two men one tile behind the parapet.
14. **Upper storey.** Nothing in it touches a known floor. I tied it to the wall below: no overhang. The loggia's ceiling height (11.4) is chosen by putting every second beam over a pier, and its back wall is given as drawn.
15. **The ray.** The hole is taken in the wall plane, and the ring's place assumes a ray that is straight in space.
16. **The stair's start.** The lowest steps are outside the picture. At the measured pitch the first riser stands near Zr −0.3.
17. **Scale.** The image has no scale in metres. If the man on the far pavement (eye at 4.14 tiles) is of ordinary height, a tile is a little under 0.4 m. I did not use this.

## Summary of observations

### Consistent

- **One pavement grid.** The joints of the far strip fall on X = −5, −4, −3 and +1 of the near grid. The house wall's foot stays on X = 1.98 to 2.01 over its whole length. The brick face's foot gives X = −2.84 at five points within 0.014.
- **The house front on row 0.** Three routes give Zr −0.03, −0.02 and +0.04. The inner edge of the sill, the far edge of the doorway's reveal and the back edge of the lintel are one line, 0.45 behind the front.
- **Level lines stay level in depth.** The lower edge of the house's entablature reads H 5.69 to 5.70 from Zr 0.5 to 8.9. Window frame and door frame have the same top, 5.55.
- **The gate is centred on the eye's axis** (arch centre X 0.02), with passage walls at −4.03 and +4.07.
- **The street is symmetrical in height.** With the stone front at X = −4.2, the left building's main cornice (H 16.5 to 16.9) is as high as the house's roof cornice (16.9).
- **The standing man gives the horizon.** The man on the far pavement has his eye at H 4.14, the viewer's 4.19.
- **The three kneeling figures are the same height**: 3.26 to 3.28 to the top of the head or mitre.
- **Orthogonals of the upper storey run to V**: the long pole along the wall, the loggia's ceiling beams, the edges of cornice and coping.
- **Lit and shaded faces** agree with light from the front left.
- **The ray is straight in the picture** through the hole, the dove and the brow.

### Inconsistent

- **Depth beyond the kneeling figures is stretched.** The eight far joints come out 1.0 to 1.25 tiles apart instead of 1.0. The man there stands at Zr 20.4 by the camera but at about 19.6 by counting joints.
- **The far steps are not a possible stair.** Risers of 0.59, 0.48 and 0.43 with treads 3.3 and 3.4 deep.
- **The gate's depth** comes out 45.1 to 49.8 by three routes, and its vault converges 38 px above the horizon.
- **Figures grow with distance.** Eye height above their own floor: 4.14 for the man on the far pavement, 5.04 for the man on the platform, 6.1 to 6.9 for the five figures behind the gate. They are drawn larger than the floor allows.
- **The room.** Its ceiling begins exactly at the lintel, which suggests a ceiling level with the lintel (H 5.8), but the floor puts it at 6.3. The ceiling coffers are 1.20 wide and 1.54 to 1.63 deep. The ray enters at H 6.7, above the ceiling, and is still drawn unbroken inside.
- **The loggia's ceiling** is foreshortened more than the pavement: coffers 0.83 wide but 0.63 down to 0.37 deep.
- **People on the landing are too large for it.** The man in red, at a normal eye height, would stand through the parapet. The child is 0.4 of an adult.
- **Shadows do not agree on one sun**: 27 to 48 degrees in plan. The shadow of the kneeling figures climbs only 0.3 to 0.5 tile up the house wall, where this light would throw it about 2.5 tiles up. The peacock's head throws a shadow sideways with almost no drop.
- **Details drawn by eye.** The bars of the grille close up faster than perspective allows. The ray's hole is drawn upright, not foreshortened with the wall. The street door is 1.05 wide and 5.1 high. Corner mouldings and capitals are drawn as flat sections. The two upper windows are not level. The coping of the landing's parapet overshoots its end by 0.65.
- **Verticals lean** 0.4 degrees while level lines slope 0.2 degrees.

### Ambiguous

- How far either building extends away from the street. Only street faces are seen.
- X of the left building's stone front (−3.9 to −4.6), and so its far corner and heights.
- The room's side walls and width, the bed's two ends, the desk's far end, the Virgin's exact depth.
- Whether the opening under the stair is a passage or a recess, and where the stair begins.
- The gate's right pier, its side arch, and the tower above it.
- Everything behind the gate: the ground level, and so every depth.
- Depth and height of the loggia's interior.
- The depth of the ring of cloud, and so its height and size.
- The size of a tile in metres.

## Checks

- **Every point recomputed.** A script recomputed all 542 survey points that lie on a named surface from their pixels. 531 matched the reported positions. The other 11 were points a report had put at a different, assumed depth.
- **My readings against the reports.** Steps, gate, wall planes and the house corner agree within 0.1 tile near the front and 0.3 tile at the steps.
- **Overlay.** `survey_overlay.jpg` projects the plan's walls, steps and piers back onto the painting. The outlines lie on the painted feet of the walls.

![Overlay](survey_overlay.jpg)

## Files

| File | What it is |
| --- | --- |
| `floor_plan.jpg` | The plan |
| `survey_overlay.jpg` | The plan projected back onto the painting |
| `survey.json` | The readings: each point with its pixel position and the surface it lies on |
| `plan_data.json` | Computed positions of every point, the people, the distances, the light |
| `plan.py` | Places the points and draws both figures |
| `survey_reports/` | The six zone reports of the survey subagents (local paths removed) |

To redraw: `python analysis/floorplan/plan.py` (Python 3 with numpy and Pillow; a few seconds).
