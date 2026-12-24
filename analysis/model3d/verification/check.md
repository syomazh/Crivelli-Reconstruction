# Independent check of the 3D model

A subagent that had not built the model compared renders of the first corrected build with the painting and with the data of the earlier tasks. Its report is below, unchanged except for the level of its headings. What was done about each finding comes first. The numbers and the pictures in the report belong to that earlier build.

| No. | Finding | What was done |
| --- | --- | --- |
| 1 | Bed moulding over the doorway | Runs along the street only, up to 0.2 from the corner; the lintel's underside is at 5.81. |
| 2 | Painted surfaces where nothing is painted | Stone front, gate, wall behind it, ground, floor and ceiling of the room, bed, inner faces of the walls: split, and what the picture does not show made grey. |
| 3 | Slot in the roof cornice, starts too late | Closed; each member starts where the picture's edge cuts it. |
| 4 | Grey strips in the red bays | Dark red undersides added; main cornice starts at 6.2. |
| 5 | Right pier of the gate | Its passage side and the first strip of its front have the left pier's materials. |
| 6 | Side arch at the left | White band, fluted pilaster, dark underside; tan brick behind. |
| 7 | Side opening of the loggia, arch springings | The dark surface is the underside of the arch itself: its joints lie at even steps of about 18 degrees, the first at the springing. Built so. Springings of the front arches added. |
| 8 | Openings do not read as openings | Grey reveals, dark heads; green behind the barred window. |
| 9 | Line across the mantle | Carpet lowered, the Virgin's cut-out raised by 0.005. |
| 10 | Desk and book | Front of the desk taken from the painting; the book is a cut-out; boards of the bed laid level. |
| 11 | Missing things | Book on the terrace, gilt sprays on the bed, ten fine rays added. |
| 12 | Colours | Bases, sill, slab, sky changed; the left building and the gate throw no shadow, so the street is sunlit as painted. |
| 13 | Flat mouldings | Fillets light, undersides dark, curves between. |
| 14 | Tower | Eaves 0.43 out instead of 0.9, roof tan, corner stones and window read again. |
| 15 | Grey wall past the far corner | Moved behind the corner. |
| 16 | Gaps and slivers | Closed. |
| 17 | Outlines | Lilies, neck and tail of the peacock, plant traced again; edges drawn in by about a pixel. |
| 18 | Gourd, winged heads, inner ray, rod | Slimmer and closed; heads are cut-outs; ray and rod thinner. |
| 19 | Egg-and-dart, loggia ceiling | Whole egg fitted into the band. The band stays at the height measured on the street side (Task III); the front would put it about 0.04 lower. The two colours change over behind the middle pier. |
| 20 | README | Corrected. |

After the changes the author compared the new renders with the painting and ran both measuring checks again. The independent check itself was not repeated.

## The report

**What I checked**
- The renders never got newer than 21:20; I waited until 21:23. They date from 21:13:41 to 21:14:00. That is after the current .blend (21:13:15) and build_blender.py (21:12:33), so they show the present model.
- I changed nothing in the repository.
- "p" = painting px (JPG). "r" = px in f_obs.png (1410 wide): r = (p − (31,17)) × 0.4798.
- I found where assumed or missing surfaces show by reading your id.png, which hides the assumed parts, and then looking at f_obs.png.

### Findings, most important first

**1. A grey moulding runs over the doorway where the painting has none.**
- Where: p 1860–2550, y 1652–1712 (r 878–1209, y 784–813). It also shows left of the capital.
- The painting shows the brown underside of the lintel directly below the small frieze: painting RGB 79/50/33, render 156/151/136.
- This contradicts Task III: the bed moulding is "on the street side only; it stops 0.2 short of the near corner".
- Fix: sweep the part of `ENT` below H 5.824 only along the street, from Zr 11.2 to 0.2. On the front, start at 5.824 and put the lintel underside (`entablature_core`) at about 5.80–5.82, not 5.696. Task II also gives the lintel as H 5.8.

**2. The stone front of the left building is painted ashlar where the painting shows nothing.**
- `stone_front` runs from Zr −0.59, but on X −4.2 the picture's left edge cuts it at Zr 6.58 (my calculation; the Task V README says the same).
- So 7.2 of its 16 tiles are invented but not grey. It is the big near wall in f_street.png and f_whole.png.
- Fix: split it at 6.58, near part `m_assumed`. The cornices and upper storey are already split near there.
- The same rule is broken in smaller ways:
  - marble on the outer right side and top of the gate (`gate`, X 4.3)
  - coffers of the room over the hidden part of the ceiling, while the hidden back wall is grey
  - cream on the inner faces of the street wall

**3. The roof cornice of the house has a slot and starts too late.**
- Slot: p 1044–1166, y 217–891 (r 486–545, y 96–419), a dark line about 9 painting px wide. `ROOF` drops the point (0.0, 14.75), so the 0.058-wide bottom face is missing and one looks into the hollow cornice. Fix: keep that point.
- Near part: p 1165–1203, y 17–214 is grey where the cornice is painted. At H 14.75 it is visible from Zr 4.58, but the painted sweep starts at 5.6. Fix: start it at about 4.55.

**4. Grey strips in the left building's red bays.**
- Where: p 49–146, y 218–528 and p 207–303, y 697–927 (r 9–55, y 96–245 and r 84–130, y 326–437).
- This is the bottom of `left_body` at H 15.93, seen over the 0.10 recess. The painting has a dark red underside there.
- Fix: add `m_red_reveal` faces at H 15.93, X −4.30 to −4.20, Zr 6.89–9.325 and 10.90–13.58.
- A small grey corner of the main cornice also shows at p 31–49, y 17–50. Start that sweep at 6.2 instead of 6.5.

**5. The right pier of the gate is grey where it is painted.**
- Where: p about 960–1053, y 1880–2450 (r 446–490, y 894–1167).
- The painting shows the cornice, a strip of carved frieze, a white frame, a marble panel and a pink plinth.
- Fix: give the passage side of `gate_pier_right` the left pier's materials up to X 4.30, and leave the rest grey.

**6. The side arch at the left is wrong in material, and grey shows through it.**
- Where: p 346–380, y 2010–2500 (r 151–167, y 956–1191).
- Painted: a white arch band, a grey-white pilaster with capital, and tan brick behind the woman with the vessel.
- Model: a bare brown marble arch with the grey `far_wall_on` behind.
- Fix: add the white band and pilaster, and give the far wall's sliver at X about −30 to −28 the brick material.

**7. The loggia toward the street and the arch springings are wrong.**
- (a) p 1395–1480, y 20–400 (r 654–695, y 1–184): the painting shows dark blue-grey ashlar through the side opening. The render shows pale grey with light lines and a cream block. Fix: colour the seen part of `loggia_rest` (back wall, X 2.27–3.6) `m_wall_blue_grey` darkened. RGB is about 128/123/113.
- (b) Along the top edge, y 17–75, the springings of the front arches and bits of brick between them are painted, but the model has grey (`upper_front`). Fix: colour that strip up to the picture's edge.

**8. The openings do not read as openings.**
- The far sides of the reveals are white (`hole_side="m_stone_white"`). The painting has them mid grey-blue: window p 1350–1392, y 2150–2350 is 157/153/138, render 208/199/173.
- The street door, p 1115–1135, nearly vanishes into its frame. The upper windows also lack their dark openings.
- Fix: a darker reveal material for the window, the door, the upper windows and the tower.
- The barred window in the far wall (p 735–818, y 2148–2235; r 338–378, y 1022–1064) shows bright sky through the bars. Fix: put a dark plane behind it.

**9. A line crosses the Virgin's mantle.**
- Where: p 2109–2560, y about 3608 (r 997–1213, y 1724).
- The carpet lies at H 0.099, but her card folds at 0.095 before rising to 0.107, so a carpet stripe cuts through.
- Fix: `floor=0.10` for her card, or put the carpet at 0.096.

**10. The desk and book are far from the painting** (p 1835–2100, y 2870–3730; r 866–993, y 1369–1781).
- Missing: the moulded panels, the round-headed niche with the red book, and the yellow-lit left side.
- The book is a blank white wedge that also covers the slope below it, where only wood is painted. It should end at about p x 1965.
- The bench behind has vertical grain; horizontal boards are painted.
- Fix: take the desk front, and perhaps the book, from the painting, as was done for the pilasters.

**11. Things painted but missing, and not in the README's "Left out" list.**
- The open book on the terrace carpet, p 555–645, y 1270–1302 (Task II lists "Carpet with a book"). Without it the man in black hangs in the air with a hole at his hip.
- The gold pattern on top of the bed cover, p 1850–2060, y 2530–2590.
- The rays around the main golden ray.
- Fix: add the book as a cut-out, and add the others or list them.

**12. Some colours are clearly off (painting → render, RGB).**

| Part | Painting | Render |
| --- | --- | --- |
| Pilaster bases | 99/98/91 | 185/182/167 (should match the shaft) |
| Door sill, top | 200/179/139, cream with red veins | 181/136/100, plain terracotta (only the front edge is orange in the painting) |
| Far pavement | 200/175/134, sunlit | 143/121/82, in shadow |
| Ground behind the gate | 179/161/124 | 115/109/82 |
| Cornice slab, street side | 177/149/117 | 114/74/49 |
| Sky, top | 41/71/71 | 78/107/116 |
| Sky, horizon | 198/212/197 | 138/161/159 |

- The sky's dark-to-light change is almost gone, and so are the streaked clouds.
- For the pavement: more fill light, or stop the left building casting its shadow on the street.

**13. The mouldings read as flat planks.** This affects the main and lower cornice of the left building, the roof cornice and the parapet coping. The painting separates them with light fillets, dark lines and a shaded hollow. Fix: a light material for the fillets and a darker one for the hollows.

**14. The tower.**
- The roof overhang is about twice too wide: its outer edge projects to p x 557–582, painted at about 536–556. Use about 0.3–0.45 instead of 0.9.
- A red slope shows where only a thin tan eave is painted.
- Grey shows at about p 344–427, y 561–594.
- The street side is olive-grey; brown hatching is painted (155/134/109 against 115/104/79).

**15. Grey end wall pokes out beyond the house's far corner.** Where: p about 1044–1051, y about 890–1300, a strip of about 7 px. `house_body` adds a wall at Zr 11.2–11.65 from X 2.0. Fix: put it at Zr 10.75–11.2, starting at X 2.45.

**16. Small gaps and slivers.**
- A dotted white crack in the pavement at p 106–240, y 3133–3342 (r 36–100, y 1495–1595), the seam at X −2.84. Fix: let `pavement_under_stair` overlap to −2.80.
- Grey triangles at both ends of the ledge, p 31–67, y 3888–3964 and p 2916–2970, y 3925–3966. At Zr 0 the ledge must reach from X −1.995 to 5.72.
- Grey between the friar and the parapet, p about 141, y 1657, where black is painted.
- The panelling ends at p 2541; up to 2552 is grey. Extend it to X 10.5.

**17. Cut-out outlines.**
- The angel's three upper lily buds are cut off, leaving scraps: p 740–790, y 2745–2830.
- Light fringe on the bishop's right side and mitre, the town model and the man in black. Shrink the outline by 1–2 px.
- Dark red leftover at the peacock's tail tip, p 2340–2352, y 1650–1700.
- Bites in the peacock's neck, p about 2586–2600, y 735–767.
- Holes in the spiky plant, p 2080–2190, y 480–610.

**18. Gourd, winged heads, inner ray and curtain rod.**
- The gourd has an open black end at p 1027, y 3985, visible facets, and is about 1.3 times too thick. Close the end and slim it.
- The winged heads are plain balls on slats. Cut-outs would serve better.
- The inner ray is about 3 times too thick and runs over the dove; in the painting the dove is over the ray.
- The curtain rod is about 17 px thick; about 6 is painted.

**19. Ornament on the house front.**
- The upper egg-and-dart is too narrow and sits too high: about p y 1172–1203, painted about 1182–1228. The frieze top is about 8 px too low.
- In the left bay of the loggia ceiling, pink and blue-green are swapped; the right bay is correct. The painter breaks the alternation behind the middle pier.

**20. README statements to correct.**
- "Its section carried round the corner": see finding 1.
- "Plain grey and separable": see finding 2.
- "Run into each other without double lines": not true at the tower roof, the upper egg-and-dart, or the front pole (your own median is 4.2 px).
- Light: "the mean of the painted shadows" should be "the median of five"; Task II's range is 31 to 60 degrees.
- "Left out" is incomplete: see finding 11.

### The golden ray claim: confirmed
- From a ring at Zr 11.2, the line to the hole crosses the slab's height (H 7.09–7.15) at X 1.861–1.847, Zr 2.31–2.37. That is inside the slab (X 1.318–2.0).
- For ever farther rings the crossing moves to X 1.965. It never leaves the slab.
- To clear the slab, the ray would have to move at least 1.33 tiles sideways per tile of height. From Zr 11.2 it moves 0.22.
- The slab is in the way for every ring at Zr −0.2 or more, so "wherever on its line of sight" holds for every place the picture allows.
- The straight line back from the Virgin's brow also hits it, at X 1.68, Zr 1.92.
- You could add that from Zr about 12.6 on, the ray would also hit the parapet coping (0.345 out at H 8.15).

### Also confirmed
- 181 parts, 38 marked assumed (counted in model.glb); 42 sizes compared, differences 0.001 or less.
- The lean of 0.34 degrees, the ray lengths 13.4 and 3.98, and the figures behind the gate (72 to 115 tiles away, 6.65 to 7.5 tall) agree with their sources.
- Positions and sizes of the main masses, stair, grille, gate arch, people, ledge inscription, pilaster shafts, capitals, shelf things, curtain and cushions match the painting closely by eye.
- In f_street.png the ray visibly enters the slab and comes out below it, as the README says.

**Less sure:** the exact offsets in finding 19, the plant's holes, and how much of finding 12 comes from the light rather than the materials. I did not open model.html.
