# Check of the corrected side view (Prompt 22)

Report of a subagent, as it came. What was done about it is in `fixes.json` (source `final-check`).

Independent check of analysis/leftbuilding (Prompt 22). I changed nothing in the repository. Step 1 was done before I opened that folder, though your brief itself hinted at an apex, a bend in the band and the coping's plane.

**Verdict:** the geometry and the README figures hold. The new reading of the roof as a gable is right. There are three false patches in `side_view.jpg` worth fixing and a few small text errors.

## STEP 1: my own readings

**a) Roof: a gable, both slopes painted, apex inside the picture.**
- The brown band is the tiled near slope. Curved tile ends run along the eaves over the white front. The band's lower edge there is nearly level, at y about 39.
- That edge bends at the near corner (x about 254, my reading of Zr 11.79, H 21.8). It then rises in a straight line over the grey face. A level line above the eye would fall to the right, so this is a rake.
- The band's edge meets the grey face's far edge at px (316-317, 32). That is **Zr 14.1-14.15, H about 24.2 on X -4.2**.
- The far rake then comes down to about (15.4-15.46, 21.8), with an ochre underside and 8 blocks.
- The brick tower has the same roof. Its apex is at 62% of the wall's length (corner x 447, apex 514, far edge 543.6).

**b) Child.**
- In front of the box's near face (left edge x about 162, right edge about 211): the face and front hair, the hand and wrist. They overlap the face and cast a shadow on it.
- Behind it: apron, torso, skirt and legs, all cut off at x about 162.

**c) Openings: the split is right.**
- An eye below and nearer sees the underside of the head (dark, upper near side) and the far reveal (light, lower far side). The dividing line starts at the upper far corner and is horizontal in the painting, as painted.
- Bay 2's split slopes about 0.61 on the straightened wall; I expect 0.586.

**d) Far end of the coping.** The outermost tip is at px 328-328.7, 1707. On X -2.728 that is **Zr 7.41-7.43**. The lowest fillet ends at x about 300, which is 7.1-7.2 on the box face.

## STEP 2-3: findings

**1. MEDIUM. Stone-front joints are drawn across the parapet box.**
- Where: `side_view.jpg`, main view, details A and C. Grey rule joints of the wall 1.36 behind run over the box's far stile, Zr 6.68-7.10, H about 5-7.2 (clearest in C).
- The box's own tracing also stops dead at Zr 6.58.
- Likely cause (from the data; I did not trace it through `draw.py`): two person polygons in `false_regions`, fill "lower", overlap the block. They are `[[6.58,5.0],[6.58,10.05]...]` and `[[7.0,5.2]...]`.
- Fix: clip those polygons to Zr > 7.10 below H 7.693, or apply "lower" fills only outside the block's silhouette.

**2. MEDIUM. The near pier's ashlar is drawn inside red bay 1.**
- Where: main view and detail D, Zr 6.89-7.20. There are five bed joints and a false upright at 7.20, on pink.
- Evidence: the pier's edge is at x 49.1. That is 6.89 on X -4.2 but 7.196 on X -4.30, so the pier hides this strip of the sunk field.
- Fix: add a false region Zr 6.89-7.20, H 12.57-15.93. Say in the README that the first 0.31 of bay 1, and of its 0.92 strip, is hidden by the pier.
- The same strip shows ashlar in `side_view_painting.jpg` (main view and sunk-field panel). That is inherent there, but deserves a note.

**3. MEDIUM/LOW. Outlines of the people and the coping are left in the ashlar as if they were joints.**
- Where: main view, also top of detail D.
- A long arc and dark strokes at Zr about 8.3-11, H 10.1-11.4 (hat, hair, hood).
- Strokes under the red band at Zr about 11.5-12.4.
- A curved shoulder line at Zr about 12.8-13.5, H 10.3-11.1.
- A slanted line from the coping at Zr 13.35-13.9, H 9.1-9.3.
- Fix: enlarge those `false_regions` by 0.1-0.2.

**4. LOW/MEDIUM. The far slope's thickness is drawn as seen.**
- `dv_verge` is 0.249 high, solid outline, `seen: all`. Its own note says "Its height above the rake is not seen".
- At the apex it reaches H 24.449, which is y = 2 px, above the painted surface (17 px). It leaves a small spike over the near slope's 24.34.
- README choice 15 covers only the near slope's thickness.
- Fix: dash the top edge, set `seen: part`, give both slopes the same thickness, close the ridge and extend choice 15.

**5. LOW. Detail A's label "angel's wing in front: brick by rule" is in the wrong place.** It sits at Zr 5.3-6.7, H 0.15-0.5, below the wing band, where the brick is traced from the painting. Move it to H about 1.3-1.8.

**6. LOW. "His right shoulder" should be his left.** The man in red faces the picture's left, turned three-quarters toward us, so the street-side shoulder is his left. This is in README "The people on the landing" and in the `man_red` note in `elevation.json`.

**7. LOW. An inconsistency is not reported.** The near pier's bed joints do not run to the vanishing point. On X -4.2, over Zr 6.59-6.89, they rise: 15.12 to 15.19, 14.58 to 14.68, 13.92 to 13.96, 13.45 to 13.47. This shows in detail D as slanted joints. Add it under "Inconsistent". It also qualifies the `pier1` note that the courses lie "on the same lines to V as the outer piers'".

**8. LOW. Height of the child's bonnet.** The README and data give 6.79 (1.81 above the landing), the drawing 6.78, the overlay box 6.77. Its top is at y about 1764, which gives 6.76 at Zr 5.13 and less if the head is nearer, as the README says it is. Suggest about 6.75 (1.77), or widen the range.

**9. LOW. Small text points.**
- Marble panel: the README says H 5.30-7.20 "fills the space between the two courses", but those are at 5.27 and 7.21. Detail C draws the gap (1.94 against 1.90).
- Lower ashlar: "0.2 to 0.43" low down. `joints_H` has a course of 0.15 (5.84-5.99), if that counts as low down.
- Choice 3: "from 9.33 ... eaves at 19.4". I get 9.32, and eaves at 19.31 (far) and 19.36 (near).
- "Dark band (15.90 to 15.93)": seen on the sunk plane this underside covers about 15.93 to 16.21. The two figures are its back and front edges, not its visible height. Reword.
- Method 4 says "draws the sheets" and then "It draws the three sheets at the same time": redundant.

**10. LOW. Label placement in `side_view.jpg`.**
- D: "side face of the far pier..." covers the far-corner line and spills past it.
- Main: "24.20 to the apex of the gable" straddles the frame line, and "small window" covers the block's far edge.
- A: "man in red" crosses the frame, and the 0.70 and 2.87 figures cover the block's edge.
- I: "wall plane" spills out of the frame.
- Main and A: the "child" leader ends on the box face, not on the visible head.
- No label is cut off or unreadable.

**11. LOW. The drawn crack leaves the traced one by about 0.1 tile at its upper end.** `edge_check.json` flags it (4.62 px, the one line "off") and the README admits it. It could simply be re-read.

## Confirmed

**Agreement with step 1**
- Apex (14.13, 24.20), bend at x 255, near corner 11.82.
- Coping end 7.43, with the fillet ending at the block.
- Child in front of and behind the box as described; "peeping round the box" fits.
- The openings listed as consistent.

**Figures recomputed and correct (well over 15)**
- Picture's edge 2.525 and 6.585; far corner x 346.0 = 15.46.
- Ranges for |X| 3.9-4.57: 13.93-17.35, 10.55-13.39, 15.98-18.01, 22.77-25.96, 1.06-1.73, storey ratio 2.36-2.23.
- |X| at most 4.57 from y 2699.
- Slopes 46 and 61 degrees; apex at 63% (tower 62%), 13 px or 0.12 below the edge; picture ends 0.12-0.16 above the rake; a symmetrical apex about 146 px above the edge.
- Wall seen again at 12.57, 12.77 and 18.97.
- Mean going 0.476, mean rise 0.372, 13 risers, first at -0.59; slab overlaps 0.14-0.21 and 0.33; mean slab 0.64.
- Semicircle crown 2.73; middle pier 0.30 and about 0.25.
- Verge 0.27 out at the eaves, 0.365 at the top; block spacing 0.50 to 0.22; pole lengths.
- Man in red clear of the parapet at Zr 8.2; landing width at least 0.87.
- 47 brick and 28 stone courses; 116 survey parts.

**Files against each other**
- The dimension chains I added up in the main view and A-E agree with `elevation.json`.
- The README tables match `side_view_data.json` and the printed tables.
- The edge-check figures match `edge_check.json`: 173 lines, 164 on, 8 beside a stronger edge, 1 off; 0.75 px, 65 and 91%; control 2.25 px, 25 and 45%.

**Sheets**
- The overlay lands on the painted edges in all five crops.
- I found no drawing errors in `side_view_painting.jpg` or `side_view_overlay.jpg` beyond the note under finding 2.
- Orientation (near end left, depth to the right) and the square-on shapes are right.

**Not checked:** the friars' depths beyond the arithmetic, the count of "nine" pits, brick lengths, and whether the light statements fit Task II.
