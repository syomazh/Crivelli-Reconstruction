# Task II: floor plan of the scene

A top view of the scene in Crivelli's *Annunciation, with Saint Emidius*, drawn from the geometry of the painting alone. The unit is one square tile of the street pavement. Nothing outside the image in this repository was used.

![Floor plan](floor_plan.jpg)

`floor_plan.jpg` has four panels: A the whole scene up to the gate, B the near part enlarged, C the upper storey of the house, D the ground beyond the gate. `survey_overlay.jpg` shows the same plan projected back onto the painting, as a check.

**Updated in Prompt 24.** The side views of the house (Task III) and of the left building (Task V) measured the street sides of both buildings more closely than the survey for this plan. Their numbers are now in the plan: see "Update from the side views".

## Result in short

- **Axes.** X runs to the right of the eye's axis (the middle joint of the street is X = 0). Zr runs into depth from the first cross joint of the tiles (row 0). H is the height above the pavement. All in tiles.
- **Viewer.** The eye is at X = 0, 5.95 tiles in front of row 0 (5.67 in front of the picture plane) and 4.19 tiles above the pavement. This comes from Task I.
- **Street.** 4.84 tiles wide, between a brick stair block on the left (X = −2.84) and the house on the right (X = +2.0). The house wall is 11.2 tiles long. Beyond the two buildings the pavement opens to both sides.
- **Far end.** Three steps start 22.3 tiles behind row 0 and rise to a platform 1.5 tiles high. A gate stands on it, 31.8 tiles behind row 0. Its arch is 8.1 wide and its passage 14.8 long.
- **House.** The front wall stands on row 0 and is 0.45 thick. The doorway of the Virgin's room is 2.24 wide. The room is 6.95 deep to its back wall, with the bed against that wall.
- **People.** Sixteen are placed. The three main figures are within 5 tiles of each other: angel to bishop 1.4, bishop to Virgin 4.0, angel to Virgin 5.0.
- **Daylight.** It comes from the front left, behind the viewer's left shoulder. In plan it travels about 45 degrees off the picture plane (the readings run from 31 to 60), and it falls at about 30 degrees.
- **Light in the sky and golden ray.** The ray is one straight line in the picture, from a ring of cloud through a hole in the house wall to the Virgin. In plan the ring lies on the eye's axis at any depth. The far end of the house's roof cornice is painted in front of it, so it is behind the house: 11.2 tiles or more behind row 0, and 15.9 tiles or more above the pavement. The ray is then not straight in space. It turns by 37 to 51 degrees at the hole.
- **Reliability.** Near the front a position is good to about 0.05 tile. At the far steps it is good to about 0.3 tile, at the gate to 1 or 2 tiles. Behind the gate no depth is reliable: two ways of estimating it differ by 20 to 40 %, and figures of ordinary size would stand nearer still.

## How it was made

**The camera.** Task I found the vanishing point V = (791.1, 2291.0), the horizon at y = 2291, the eye height 4.19 tiles, the distance 5.953 tiles from the eye to row 0, and the focal length 2269 px if the tiles are square. With Ze = Zr + 5.953, a point (X, Zr, H) appears at

    x = 791.1 + 2269 · X / Ze        y = 2291 − 2269 · (H − 4.19) / Ze

**Three rules.** One picture point does not give a place in space. It gives one if the surface it lies on is known:

1. A point on a level floor of height H: Ze = 2269 · (4.19 − H) / (y − 2291), then X = (x − 791.1) · Ze / 2269.
2. A point on a wall that runs into depth at X = X0: Ze = 2269 · X0 / (x − 791.1), then H follows.
3. A point in a wall that faces the viewer at depth Zr: X and H follow directly.

**Chains.** Everything starts from the pavement (H = 0). The foot of a wall on the pavement gives the wall's plane. A point higher on that wall then gives a height. A floor at that height gives new depths, and so on. The far steps are a chain of this kind: foot of riser 1 on the pavement, its top in that frontal plane, the back of the tread on that level, the next riser.

**Survey.** I measured the main structures myself on enlargements. Six subagents then surveyed one zone each (street and foreground, room, house street wall, upper storey, left side, far end) and returned pixel points with the surface each lies on. Their reports are in `survey_reports/`. I recomputed every one of their points from its pixels and compared the reports with my own readings and with each other. Where they disagreed I decided, and the decisions are listed under "Choices" below. After the plan was drawn, four more subagents checked it independently (see "Independent check"). Their reports are in `verification/`.

**Data and script.** `survey.json` holds the readings: 108 features on 41 surfaces. `plan.py` places every point with the three rules, writes `plan_data.json` and draws both figures. Nothing is placed by hand on the drawing, and every number printed on it is computed from the readings.

**Error.** One pixel of height is a depth of Ze · 1 / (y − 2291) tiles. That is 0.004 tile at row 0, 0.02 at the bishop, 0.1 at the far steps, 0.25 at the gate and 1 to 4 tiles behind the gate.

## Buildings and spaces

| What | Position (tiles) | How it is fixed |
| --- | --- | --- |
| Pavement, near field | Joints at X = −3 … +2, rows 0 to 9 seen | Task I |
| Ledge in front of row 0 | 0.28 deep, across the whole picture, also in front of the house. Its front face is the picture plane (Zr −0.28). The painted surface (x 31 to 2970 of the file) shows X −1.90 to +5.45 there, so the painting is 7.35 tiles wide | Front edge at y 3966 to 3974 |
| Brick stair block, left | Face at X = −2.84 ± 0.02, from the picture's edge (Zr 2.5) to its far end at Zr 7.10 | Foot read at five points; far end from the side view |
| Outside stair on that block | Climbs into depth: rise 0.37, going 0.48. Top riser at Zr 5.13, first riser at −0.59 by rule | Step ends in the brick face |
| Landing at its head | H 4.98, Zr 5.13 to 7.10 (1.97 deep), parapet 2.71 high on the street side. Inside the parapet it is 1.1 wide if the stone front is at X −4.2 | Read in the brick face |
| Opening under the stair | Zr 3.54 to 5.19, at least 0.48 deep; an arch springing at H 1.90, its crown hidden | Jamb feet on the pavement |
| Small barred window under the landing | In the brick face, frame Zr 5.42 to 6.58, H 2.87 to 3.57 | On the wall plane |
| Left building, stone front | X = −4.2 (bounded −3.9 … −4.57); far corner at Zr 15.46 (13.9 … 17.3). Cornice tops at H 11.77 and 16.89 | Foot hidden: a choice |
| Dovecote storey on the left building | Set back from the building's street end: white front at Zr 11.82, side along the stone front to Zr 15.46, seen from H 19.0; eaves at 21.8, a gable with its ridge at Zr 14.13, H 24.2 | Moves with the same choice |
| House, street wall | X = +2.0 from Zr 0.0 to 11.2. Plinth 0.40, wall to H 5.70, entablature to 7.15 | Foot follows joint X = 2 |
| House, front wall | On row 0 (Zr 0.00 ± 0.04), 0.45 thick, seen to X 5.72 at the picture's edge | Three routes agree |
| Two pilasters on the front | Shafts X 2.08 to 2.65 and 5.07 to 5.65, 0.075 proud; plinths X 1.99 to 2.71 and 4.97 to 5.69, 0.14 proud | Feet on the ledge |
| Doorway of the room | X 2.75 to 4.99 (2.24 wide), sill 0.095 high, 5.70 high | Edges in the front plane |
| Street window | Opening Zr 1.49 to 2.33 (lean of the verticals removed), in a frame 0.99 to 2.83; sill Zr 0.86 to 2.95 at H 2.3, 0.39 out; iron grille 0.29 out | On the wall plane |
| Street door | Opening Zr 7.15 to 8.24, 5.17 high, in a frame Zr 6.29 to 8.87 | Seen very obliquely |
| Room of the Virgin | Floor H 0.095. Desk at Zr 0.50, carpet Zr 0.45 to 3.1, bed front Zr 3.63, back wall Zr 7.4. Depth 6.95 | Bed base on the floor |
| Upper storey: loggia | Three piers 0.40 × 0.28 on the front, 1.69 from centre to centre, capitals at H 9.85 to 10.0. Back wall Zr 3.6 as drawn | Tied to the wall below |
| House, top | Roof cornice at H 14.7 to 16.8. Its far end (Zr 11.2) is painted in front of the ring of cloud | On the wall plane |
| Cross space | Beyond the far corners the pavement is seen from X −5.5 to +3.3 | Far joints on X = −5, −4, −3, +1 |
| Three far steps | Riser feet at Zr 22.3, 25.6, 29.1; levels 0.59, 1.07, 1.50 | Chain from the pavement |
| Platform | Zr 29.1 to 49.8: white border to 33.1, red-brown field to 45.1, white strip to 49.8 | On H 1.50 |
| Gate | Front at Zr 31.8 (31.5 … 34.1). Left pier X −6.52 to −4.03. Passage X −4.03 to +4.07, back at Zr 46.6 (45.1 … 49.8). The piers' plinths stand about 0.5 inside these faces, so the clear floor between them is about 7.0 wide | Pier feet on the platform |
| Gate arch | Centre X 0.02, springing H 11.55, crown H 15.58 | Circle fitted to the intrados |
| Terrace over the gate | Parapet coping at H 20.6; carpet, cage and potted bush on it | In the gate's front plane |
| Beyond the gate | Wall with merlons at Zr about 149 on level ground, 85 to 110 by the size of the figures. Four tree trunks behind it | Assumed ground |

## People

Numbers as on the plan. "Floor" is the level the person stands on.

| No. | Who | X | Zr | Floor H | Remarks |
| --- | --- | --- | --- | --- | --- |
| 1 | Kneeling angel | −0.6 | 1.45 | 0 | Faces the house. Knee at X −0.86, forward shoe at +0.5 to +0.7. Head top H 3.28 |
| 2 | Kneeling bishop saint with the model of a town | 0.55 | 2.2 | 0 | Beside and behind the angel, turned to him. The middle of his body is a judgement between X 0.55 and 0.85. Mitre top H 3.26. The model reaches X 0.2 to 1.75 |
| 3 | The Virgin, kneeling at the desk | 4.35 | 1.1 ± 0.4 | 0.1 | Faces left. Knees hidden. Head top H 3.26 |
| 4 | Child looking round the parapet pier | −3.3 | 5.3 | 5.0 | Shoes and body just behind the front plane of the pier (Zr 5.13), head and hand in front of it. 1.8 tall |
| 5 | Monk in a light habit | −3.65 | 6.0 | 5.0 | Feet hidden. Placed by the assumption that his eyes are 4.2 above the landing |
| 6 | Man in a red gown, upright behind the parapet | −3.1 | 6.5 | 5.0 | Feet hidden. Placed by the same assumption, on the line of sight of the middle of his body. Does not fit the landing (see "Inconsistent") |
| 7 | Second monk | −3.7 | 6.7 | 5.0 | Only a face is seen, overlapped by both others, so he is placed behind them, before the end of the landing (7.10) |
| 8 | Man in a brown gown and red cap | −4.1 | 20.4 | 0 | On the far pavement. His eye is at H 4.14 |
| 9 | Man in a gold robe shading his eyes | 2.1 | 31.0 | 1.5 | On the platform, in front of the gate |
| 10 | Man in black, reading | −2.6 | 32.8 | 18.2 | On the terrace over the gate. Depth assumed |
| 11 | Bare-headed man beside him | −0.6 | 32.8 | 18.2 | The same |
| 12 | Woman in blue | −4.1 | 66 (53) | 1.5 | Behind the gate |
| 13 | Figure in a red hood | −5.5 | 71 (57) | 1.5 | Behind the gate |
| 14 | Man in a green tunic | −3.0 | 109 (78) | 1.5 | Behind the gate |
| 15 | Man in a brown cloak | −1.2 | 109 (79) | 1.5 | Behind the gate |
| 16 | Woman with a vessel on her head | −17.5 | 87 (58) | 1.5 | Far left, seen through the gate's side arch. A brick wall stands close behind her; its depth cannot be read |

For 12 to 16 the first depth is where the feet meet level ground. The depth in brackets is where the figure would stand, on the same line of sight, if it were as tall as the man on the platform (no. 9, eye 5.0 above his floor). He is himself about a fifth taller than the man on the pavement (no. 8, eye 4.14). With that ordinary height the five would stand at Zr 42 to 43, 45 to 49, 59 to 60, 59 to 60 and 51. For the woman in blue that is inside the passage, but her hem is painted beyond the back edge of the platform (Zr 49.8). She is at least 5.2 tiles tall wherever she is put. So all five are drawn too large for the floor, and no depth behind the gate can be trusted (see "Inconsistent").

The picture also holds a peacock, about a dozen doves and two caged birds. They are marked as things.

## Things

| Thing | Where |
| --- | --- |
| Gourd | On the ledge, centre X 0.83, Zr −0.19; tips at (0.57, −0.50) and (1.10, 0.13); 0.82 long; overhangs the front edge by about 0.2 |
| Apple | On the ledge, X 1.54, Zr −0.06; 0.32 across |
| Ribbon with tassels | In the air, fluttering from the angel's mantle. It touches nothing and throws no shadow, so its depth is assumed: at the depth of the angel's back (Zr 1.6) it is at X −1.5 to −1.9, H 1.2 to 1.6 |
| Reading desk | In the room, X 3.2 to 3.8, front at Zr 0.50 |
| Carpet | In the room, Zr 0.45 to 3.1, from X 3.8 to beyond 7.0 |
| Bed | Front at Zr 3.63, top at H 2.8, about 3.7 deep, head to the right, with three cushions. Both ends are hidden. A red curtain hangs on a rod in front of it |
| Shelf with candlestick, jar, plates, flask, books | On the back wall of the room, H 4.4 |
| Dove on the ray | X 3.7, Zr 1.2, H 3.7 |
| Potted plant | On the sill of the street window, X 1.95, Zr 1.75 |
| Long pole on three brackets | Along the street wall at H 9.9, X 1.72, Zr 1.7 to 11.2 (9.5 long) |
| On the loggia | Pole across the front (H 9.5) with a dove and a hanging cage; carpet over the parapet; bowl with a plant; jug with a small tree |
| Peacock | On the house cornice, X 4.2, Zr −0.5, H 7.25 |
| Three poles with doves | On the dovecote storey of the left building (H 20.3 to 23.6): two reach to X −1.4 over the street, the upper one to −2.1 |
| Trees | Four trunks behind the far wall. They have no depth of their own |
| On the gate's terrace | Carpet with a book (X −5.6 to −1.8), cage (X 0.9 to 2.0), potted bush (X 2.3 to 3.7) |

## Light

**Daylight.** Five cast shadows with a clear edge and a clear caster are surveyed and drawn on the plan as grey arrows. Their directions in plan, in degrees from the picture plane toward depth:

| Shadow | Direction |
| --- | --- |
| Left jamb on the doorway sill | 31 |
| Pilaster plinth on the ledge | 34 |
| Stem of the apple | 46 |
| Kneeling figures on the pavement | 47 |
| Nearest bar of the window grille on its sill | 48 |

Four more readings are weaker and are not drawn: two more bars of the grille (57 and 60), the edge of the lit strip on the floor of the gate's passage (42 ± 12) and the body of the apple (38). The plan's arrow is the median of the five, 46 degrees. Over all readings the direction is about 45 degrees, from 31 to 60.

The light travels to the right and into depth, so the sun is behind the viewer's left shoulder. Its height comes from the apple's stem: the tip is 0.35 above the ledge and its shadow falls 0.59 away, which is about 30 degrees. The pole of the loggia gives 27 to 32 degrees if it stands 0.2 tile in front of the piers and 11 to 12 if it stands 0.3 in front, so it does not fix the height. Faces that look toward the viewer or to the left are lit and faces that look to the right are in shade, which fits. The sun is too far away to have a place on the plan. The plan marks its direction with an arrow and the spread of the five readings.

**The light in the sky and the golden ray.** The ray is one straight line in the picture, from the ring of cloud (centre at pixel 777, 739) through a hole in the entablature (1355, 1578) and past the dove (1958, 2449) to the Virgin's brow (2062, 2603). A line fitted outside the house misses the ray by 2.7 px rms, and the part inside the room lies on the same line within 1 to 5 px. The ring is the light source in the sky that the plan marks.

- **Its direction.** The line of sight of the ring is X = −0.006 · Ze, H = 4.19 + 0.684 · Ze. In plan the ring is on the eye's axis at any depth: 0.11 tile left of it at the far end of the house, 0.24 at the gate.
- **Its depth.** The picture does not give it, but it bounds it. The right rim of the ring and its golden halo stop along the straight edge of the far end of the house's roof cornice (x 917 to 921, y 650 to 760), and cloud shows again below that cornice end. So the cornice is in front of the ring. Its far end is at Zr 11.2, so the ring is at Zr 11.2 or farther.
- **Its height and size.** At Zr 11.2 the ring is 15.9 tiles up and 2.1 tiles wide. Farther off it is higher and larger in proportion: at the depth of the gate it would be 30 tiles up and 4.6 wide. The plan draws it at the nearest place and marks the line it may lie on.
- **The ray in space.** The hole is at X 1.97, Zr 1.82, H 6.6 (in the frieze, 0.03 out from the wall), and the brow at X 3.95, Zr 1.1, H 3.2. Inside the house the ray comes down at 58 degrees, to the right and toward the viewer. From a ring behind the house it reaches the hole from a different direction, so it turns at the hole: by 37 degrees if the ring is at Zr 11.2 and by 51 degrees if it is very far. A ray that went straight on from such a ring would stay in the masonry of the house's corner and never reach the Virgin.
- **The other reading, ruled out.** If the ray were straight in space, the ring would have to hang at X −0.05, Zr 2.5, H 10.1, only 1.0 tile wide (Zr 3.1 to 2.1 for a head depth of 0.7 to 1.5). That is in front of the cornice end, which the ring would then cover. The painting shows the opposite. An earlier version of this plan drew the ring there. A checker found the overlap, and I confirmed it on an enlargement.
- **How sure.** The overlap is about 100 px of rim. I read it as clear. The checker who found it rated it moderate, because a rim that only touches the cornice by chance cannot be excluded. If it were chance, the straight-ray place would be possible again.

## Choices I made where the picture does not settle it

1. **Camera and square tiles.** All positions use the camera of Task I. Depths count tile depths and widths count tile widths. They are the same unit only if the tiles are square.
2. **Picture plane.** At the front face of the ledge, as in Task I.
3. **Leaning verticals and bowed level lines.** Every long vertical leans about 0.4 degrees to the left going up, and long level lines bow by about 7 px across the picture (the ledge's front edge is at y 3973.5 at both ends and 3966.5 near x 900). I used the camera as it is and read walls at their feet. Higher up, a receding wall reads up to 0.2 tile too deep and the upper storey 0.07 too far left.
4. **Stone front of the left building.** Its foot is hidden behind the angel's wing. The picture only bounds it: ashlar is still seen where X would be −4.57, and floor is seen at X −3.19. I took X = −4.2. One survey report read a line at X = −3.0 as its foot. I read that line as the pavement joint X = −3, because a wall there would leave no room for the landing and the people on it. The far corner and all heights of that front move with this choice.
5. **Far corner of the house.** Zr 11.2, read at its foot. Higher up it reads 11.8 to 12.3 because of the lean.
6. **Depth of the room.** The bed, the back wall, the shelf and the ceiling are fixed among themselves but need one anchor. I used the floor: the wooden base of the bed meets the floor at y 3261, which gives the bed front at Zr 3.63 and the back wall at 7.4. The other anchor, a ceiling level with the doorway's lintel, would put the back wall at 4.2.
7. **Room floor and walls.** The floor is taken level with the sill. Neither side wall is seen. The left wall is drawn 0.45 thick like the front wall. The right wall is beyond X 10.3.
8. **The Virgin's depth.** Her knees are hidden. Zr 1.1 ± 0.4, from the hem of her mantle on the floor, the desk and the bulge of her knees.
9. **People on the landing.** Their feet are hidden because the landing is above eye level. The child is put just behind the edge of the top step. The first monk and the man in red are put where their eyes are 4.2 above the landing. The second monk is put behind both, because both overlap him; the same rule would put him at 6.30, in front of the man in red.
10. **Front of the gate.** From the feet of the pier plinths (Zr 31.8). Other lines of the base give 33.1 and 34.1. The pier faces may stand about 0.5 behind the plinth feet, which would make every width and height of the gate front about 1 % larger. The right pier is drawn as the mirror image of the left, because only its edge is seen. The side arch on the left is of low confidence.
11. **Back of the gate.** Zr 46.6, the middle of three routes that give 45.1 to 49.8.
12. **Ground behind the gate.** Not seen as a floor with marks. I assumed it level with the platform (H 1.5). As an alternative I gave the depth each figure would have if it were as tall as the man on the platform.
13. **Terrace.** Its deck is taken at the top of the lower cornice (H 18.2) and the two men one tile behind the parapet.
14. **Upper storey.** Nothing in it touches a known floor. I tied it to the wall below: no overhang. The loggia's ceiling height (11.4) is chosen by putting every second beam over a pier, and its back wall is given as drawn.
15. **The ring of cloud and the ray.** The hole is taken in the plane of the frieze. The ring is drawn at the nearest place the picture allows (Zr 11.2), on its line of sight. Its true depth is open beyond that.
16. **The stair's start.** The lowest steps are outside the picture. At the measured pitch, with 13 risers, the first stands at Zr −0.59 (−0.4 to −0.9).
17. **Scale.** The image has no scale in metres. If the man on the far pavement (eye at 4.14 tiles, 4.6 to the top of his cap) is of ordinary height, a tile is a little under 0.4 m. The plan states this as an assumption and uses it for nothing.
18. **Edges of the picture.** The image file has a border. The painted surface runs from x 31 to x 2970, and the plan's two edge lines and the picture's width use these.
19. **Daylight on the plan.** The arrow is the median of the five surveyed shadows. The weaker readings are listed but not drawn.
20. **The ribbon.** It is in the air, so no rule gives its depth. It is drawn at the depth of the angel's back.

## Summary of observations

### Consistent

- **One pavement grid.** The joints of the far strip fall on X = −5, −4, −3 and +1 of the near grid. The house wall's foot stays on X = 1.98 to 2.01 over its whole length. The brick face's foot gives X = −2.84 at five points within 0.014.
- **The house front on row 0.** Three routes give Zr −0.03, −0.02 and +0.04. The inner edge of the sill, the far edge of the doorway's reveal and the back edge of the lintel are one line, 0.45 behind the front.
- **Level lines stay level in depth.** The lower edge of the house's entablature reads H 5.69 to 5.70 from Zr 0.5 to 8.9. Window frame and door frame have the same top, 5.55.
- **The gate is centred on the eye's axis** (arch centre X 0.02), with passage walls at −4.03 and +4.07.
- **The street is symmetrical in height.** With the stone front at X = −4.2, the top of the left building's main cornice (H 16.89) is nearly as high as that of the house's roof cornice (16.78).
- **The standing man gives the horizon.** The man on the far pavement has his eye at H 4.14, the viewer's 4.19.
- **The three kneeling figures are the same height**: 3.26 to 3.28 to the top of the head or mitre.
- **Orthogonals of the upper storey run to V**: the long pole along the wall, the loggia's ceiling beams, the edges of cornice and coping.
- **Lit and shaded faces** agree with light from the front left.
- **The ray is straight in the picture** through the hole, the dove and the brow.
- **The ring of cloud is on the street's axis** in plan at any depth, like the gate's arch.

### Inconsistent

- **Depth beyond the kneeling figures is stretched.** The eight far joints come out 1.0 to 1.25 tiles apart instead of 1.0. The man there stands at Zr 20.4 by the camera but at about 19.6 by counting joints.
- **The far steps are not a possible stair.** Risers of 0.59, 0.48 and 0.43 with treads 3.3 and 3.4 deep.
- **The gate's depth** comes out 45.1 to 49.8 by three routes, and its vault converges 38 px above the horizon.
- **Figures grow with distance.** Eye height above their own floor: 4.14 for the man on the far pavement, 5.04 for the man on the platform, 6.1 to 6.9 for the five figures behind the gate if the ground there is level. They are drawn larger than the floor allows. The woman in blue is at least 5.2 tiles tall at any depth.
- **The room.** Its ceiling begins exactly at the lintel, which suggests a ceiling level with the lintel (H 5.8), but the floor puts it at 6.3. The ceiling coffers are 1.20 wide and 1.54 to 1.63 deep. The ray enters at H 6.6, above the ceiling, and is still drawn unbroken inside.
- **The loggia's ceiling** is foreshortened more than the pavement: coffers 0.83 wide but 0.63 down to 0.37 deep.
- **People on the landing do not fit it.** The landing is 2.0 deep and about 1.1 wide inside the parapet, and four figures stand on it. The man in red's shoulder is painted over the parapet. To stand clear behind it he would have to be at Zr 8.2, beyond the landing's end (7.10). The child is 0.4 of an adult.
- **Shadows do not agree on one sun**: 31 to 60 degrees in plan. The shadow of the kneeling figures climbs only 0.3 to 0.5 tile up the house wall, where this light would throw it about 2.5 tiles up. The peacock's head throws a shadow sideways with almost no drop. The shadow of the loggia's pole on the side faces of the piers runs parallel to the lines into depth, which no sun at this height would give.
- **The golden ray is straight in the picture but not in space.** The ring of cloud is behind the house and the Virgin is in its front room, so the ray turns by 37 to 51 degrees at the hole.
- **Details drawn by eye.** The bars of the grille close up faster than perspective allows. The ray's hole is drawn upright, not foreshortened with the wall. The street door is 1.09 wide and 5.17 high. Corner mouldings and capitals are drawn as flat sections. The two upper windows are not level. The top member of the coping on the landing's parapet overshoots its end by 0.33.
- **Verticals lean** 0.4 degrees, and long level lines bow by about 7 px.

### Ambiguous

- How far either building extends away from the street. Only street faces are seen.
- X of the left building's stone front (−3.9 to −4.57), and so its far corner and heights.
- The room's side walls and width, the bed's two ends, the desk's far end, the Virgin's exact depth.
- Whether the opening under the stair is a passage or a recess, and where the stair begins.
- The gate's right pier, its side arch, the tower above it, and whether the pier faces stand on the plinth feet or half a tile behind.
- Everything behind the gate: the ground level, and so every depth.
- Depth and height of the loggia's interior.
- The depth of the ring of cloud beyond Zr 11.2, and so its height and size.
- The depth of the angel's ribbon, which is in the air.
- The size of a tile in metres.

## Update from the side views

Prompt 24. `update_from_side_views.py` reads the data files of the two side views and puts their numbers into `survey.json`; nothing is copied by hand, and running it again changes nothing. A feature that was replaced keeps the survey's own readings under `earlier`. On the overlay these points are cyan. The house's side view takes the lean of its verticals out, so its points are more exact high up on the wall than this plan's were (choice 3).

| What | Before | Now |
| --- | --- | --- |
| Stair block, far end | 7.15 | 7.10 |
| First riser (by rule) | −0.42 | −0.59 |
| Landing | H 4.99, Zr 5.14 to 7.15 | H 4.98, Zr 5.13 to 7.10 |
| Opening under the stair | Zr 3.57 to 5.23 | 3.54 to 5.19 |
| Stone front, far corner | 15.48 | 15.46 |
| Dovecote storey | to above H 24, roof not read | gable, ridge at Zr 14.13, H 24.2 |
| Child (4) | X −3.25, Zr 5.25 | −3.29, 5.31 |
| First monk (5) | −3.63, 5.55 | −3.65, 6.01 |
| Man in red (6) | −3.20, 6.80 | −3.13, 6.49 |
| Second monk (7) | −3.87, 7.10 | −3.71, 6.70 |
| Street window, opening | Zr 1.57 to 2.44 | 1.49 to 2.33 |
| Street door, opening | Zr 7.17 to 8.28 | 7.15 to 8.24 |
| Second pier of the loggia | Zr 1.15 | 1.27 |
| Long pole | X 1.69, Zr 1.8 to 11.1 | 1.72, 1.71 to 11.18 |
| Hole of the golden ray | X 2.0, Zr 2.1, H 6.7 | 1.97, 1.82, 6.6 |
| Turn of the ray at the hole | 33 to 47 degrees | 37 to 51 |

The window sill, the small window, the poles and the corners of the pavement moved by a few hundredths. Everything else is as it was, and none of the distances listed on the plan changed. The first monk had been placed by his hands resting on the pier; on an enlargement his sleeve passes behind it. The conclusion about the ring of cloud is the same with the new hole: it hangs behind the house, and a straight ray stays ruled out. The checks below were made before this update.

## Checks

- **Every point recomputed.** A script recomputed all 542 survey points that lie on a named surface from their pixels. 531 matched the reported positions. The other 11 were points a report had put at a different, assumed depth.
- **My readings against the reports.** Steps, gate, wall planes and the house corner agree within 0.1 tile near the front and 0.3 tile at the steps.
- **Overlay.** `survey_overlay.jpg` projects the plan's walls, steps and piers back onto the painting, with the tile grid, the surveyed points, the ring of cloud and the ray. The outlines lie on the painted feet of the walls. Three kinds of line do not lie on a painted edge and are marked: the dashed foot of the stone front (hidden, a choice), the lines of the gate's pier faces (the plinths stand inside them) and the level line under the dovecote's front.

![Overlay](survey_overlay.jpg)

### Independent check

After the plan and this summary were written, four subagents checked them. Each worked from the image only and could not change any file. The first two measured their part again without seeing my numbers and compared afterwards.

| Checker | What it did | Result |
| --- | --- | --- |
| Near part | Re-measured 34 items: wall planes, the stair block, the house, the room, the people and things in front | 30 agree, most within 0.00 to 0.06 tile. 2 disagree. 2 cannot be told from the picture (the Virgin's depth, and whether the loggia's piers are flush with the wall below) |
| Far end and light | Re-measured 26 items: steps, platform, gate, terrace, far wall, far people, shadows, ring and ray | 23 agree. 1 disagrees. 2 could not be reproduced (two shadow readings) |
| Completeness | Listed everything in the picture without seeing the plan, then compared | All 16 people found and matched one to one. Five things wrong and five missing |
| Script and figure | Recomputed the numbers and read every label | All 292 points and all 16 distances recomputed without a mismatch. Running the script again gave the same files. 21 findings in the figure and the text: 2 high, 9 medium, 10 low |

What they found, and what I changed:

- **The ring of cloud was in the wrong place.** The plan had it where a straight ray would need it (Zr 3.1, H 10.4). Two checkers saw that the house's roof cornice covers part of the ring. I confirmed it on an enlargement and moved the ring behind the house. This is the largest correction.
- **The daylight figures had no data behind two of them.** The plan said "five shadows" but only three were surveyed. The other two were typed in. I added the two missing shadows as surveyed points (the ledge, and a bar of the window grille found by a checker). The pole bracket on the loggia, which a checker could not reproduce, is dropped. The range is now computed from the points.
- **The child stood in front of the landing.** His depth (5.05) was 0.09 in front of the top step's edge. He is now at 5.25.
- **The far jamb of the street window was read on a bar of the grille.** The opening is re-read at mid-height.
- **The second depth of the figures behind the gate was mislabelled.** It was called "normal height" but was scaled to the oversized man on the platform. The label is corrected and the depths for an ordinary height are given.
- **The ribbon was on the pavement.** It is in the air, fixed to the angel's mantle.
- **Smaller things.** Four trees, not three. The man in red stands upright, he does not lean. The edges of the picture are the edges of the painted surface, not of the file (7.35 tiles wide, not 7.5). The near end of the long pole, the tips of the gourd, the contact point of the apple, the line of the main cornice's edge and three points marked "seen" that are in fact hidden are corrected. The ledge in front of the house, the dovecote storey, the small barred window, the bed's curtain and cushions and the wall behind the woman with the vessel are added. The stone front's position is printed as a choice with its range. A stray line across the room and one across the left building are removed from the overlay. The tile grid on the overlay now stops at row 12, and the eight far joints are drawn where they were measured. Colliding labels are moved.

One finding I did not accept, one of the two rated high. A checker reported that the man in red and the second monk did not project onto their painted figures. It had read their faces at x 262 and x 150 to 205. A colour profile of the image puts the man's red cap at x 176 to 255 and his face at x 174 to 210, and the second monk's face at x 83 to 133. The plan's points fell at x 175 and x 113, on those faces. I still moved both a little, for the reasons given under "Choices" (no. 9).

Limits of this check. The corrections themselves were not sent to a second round of checkers. I checked them by redrawing both figures and looking at enlargements of every corrected place, and by comparing the numbers in this file with `plan_data.json`. The checkers also confirmed two effects that the plan does not correct: the lean and bow of the painted lines (choice 3), and the half-tile plinths of the gate (choice 10).

## Files

| File | What it is |
| --- | --- |
| `floor_plan.jpg` | The plan |
| `survey_overlay.jpg` | The plan projected back onto the painting |
| `survey.json` | The readings: each point with its pixel position and the surface it lies on |
| `plan_data.json` | Computed positions of every point, the people, the distances, the light |
| `update_from_side_views.py` | Takes the parts measured again in the side views into `survey.json` |
| `plan.py` | Places the points and draws both figures |
| `survey_reports/` | The six zone reports of the survey subagents (local paths removed) |
| `verification/` | The four reports of the independent check (local paths removed) |

To redraw: `python analysis/floorplan/update_from_side_views.py` if a side view has changed, then `python analysis/floorplan/plan.py` (Python 3 with numpy and Pillow; a few seconds).
