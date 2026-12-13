# I. Linear perspective, measured from the image

Everything here comes from one input: the image file in the repository root (2996 × 4226 px). No other source, earlier analysis or outside knowledge of the painting was used. All positions are in pixels of that image, x from the left and y from the top.

![Perspective diagram](perspective_diagram.jpg)

Enlargement around the vanishing point, showing where each measured line really passes: [vp_detail.jpg](vp_detail.jpg).

## Result

- **One vanishing point.** The picture is built in central (one-point) perspective. The receding edges of every building converge on a single point **V = (791, 2291) px**, 26.4 % of the width from the left and 54.2 % of the height from the top. It falls on the back of the small brown-cloaked figure in front of the barred window at the far end of the street.
- **Horizon.** The horizontal line through V, y = 2291. It passes through the eyes of the man in the red cap who stands at the foot of the steps on the left, and just under the shelf in the Virgin's room.
- **How well it holds.** 95 receding lines were measured, 72,000 px of edge in total, in ten building elements. 67 of them pass V within 0.35°, 19 more within 0.8°, and 9 miss by 0.8° to 1.9°. The median miss is 4 px.
- **How well V is known.** About ±5 px. The least-squares fit gives (791.1, 2291.0) with a formal error of (0.5, 1.0) px. The voting estimate is (787.5, 2296.5), the best single element alone gives (793.5, 2288.4), and an earlier run with a stricter edge threshold gave (795.6, 2288.0). The spread between these is the honest uncertainty.

## Main elements and grid of construction

1. **Frontal planes, parallel to the picture.** The front of the Virgin's house (pilasters, entablature, loggia front), the arch across the end of the street, the steps, and the inscription band at the bottom. Their horizontals stay horizontal and their verticals vertical, which is why there is only one vanishing point.
2. **Orthogonals, running into depth.** The street side of the right-hand building (upper wall edges, cornice, frieze, architrave, window sill, brick courses, wall foot), the left-hand building (eaves, cornices, string courses), the loggia (parapet side, ceiling beams), the Virgin's room (ceiling beams, door head, bed), the pavement joints, and the far buildings on the left of the street. These are the lines drawn on the diagram.
3. **Pavement grid.**
   - Front edge of the pavement at y = 3890.
   - The orthogonal joints meet the front edge at x = 403, 785, 1167, and the foot of the house wall meets it at 1551. The spacings are 382, 382 and 385 px, so the tiles are equally wide and the house wall stands on a grid line.
   - Measured transversal joints at y = 3890, 3657, 3486, 3353, 3248, then behind the figures at 2819, 2758, 2714 and 2676.
   - Equal tiles seen in perspective give equal steps of 1/(y − horizon). The first five rows do that, and the four far joints fall on rows 12, 14, 16 and 18 of the same series. With the horizon fixed at V, all nine rows fit within 7 px. The pavement is therefore one grid, at least 18 tiles deep.
4. **Distance points (conditional).** If the tiles are square, the tile diagonals meet the horizon 2241 px either side of V, at D1 = (−1450, 2291) and D2 = (3032, 2291). That viewing distance is 0.75 of the picture width. D2 lies 36 px outside the right edge of the image.

## How this was done

1. **Edge pixels.** A script takes the brightness gradient of the image, thins it to one pixel across each edge, and keeps only pixels where the local direction is steady (straight edges, not texture). A second filter picks up thin dark lines such as pavement and brick joints.
2. **First estimate by voting.** Each oblique edge pixel has a direction. Every candidate point on a grid covering the picture and well beyond it is scored by how many pixels point at it. One point wins clearly.
3. **Free line fits.** Pixels that point within 4° of that estimate seed lines. Each line is then grown along itself over all pixels and fitted by least squares. No line is forced through the vanishing point, so each fit is a test of it.
4. **Elements.** Each line is assigned to a building element by its position in the picture.
5. **Vanishing point.** The point closest to all lines, weighted by line length, after rejecting lines that miss by more than 2.5 robust standard deviations. The same is done for each element alone where its lines fan out enough.
6. **Frontal lines.** Long horizontal and vertical edges are fitted the same way, to check that frontal planes are undistorted.
7. **Pavement.** The joints are fitted, the rows numbered, and their spacing compared with the horizon.
8. **Diagram.** Drawn by a second script from the measured numbers. Thick strokes are the measured edges, thin strokes are their extensions.

`measure.py` does steps 1 to 7 and writes `measurements.json` and `lines.csv` (every line, its element and its miss). `draw.py` does step 8.

## Consistent elements

| | Element | Lines | Mean / largest angle off V |
| --- | --- | --- | --- |
| C | Right building, street side: upper wall edges | 6 | 0.08° / 0.14° |
| J | Pavement joints | 3 | 0.13° / 0.19° |
| H | Right building, street side below the cornice: sill, bricks, wall foot | 4 | 0.16° / 0.37° |
| A | Left building: eaves, cornices, string courses | 21 | 0.18° / 0.91° |
| D | Right building, street side: cornice, frieze, architrave | 28 | 0.21° / 1.26° |
| B | Grey wall strip at top centre | 4 | 0.21° / 0.28° |
| G | Virgin's room: ceiling beams, door head, bed | 3 | 0.29° / 0.55° |

- Both sides of the street, the pavement and the interior of the room share one vanishing point. Where an element fans out enough to be intersected alone, it agrees: element D gives (793.5, 2288.4) and the far buildings give (796.1, 2291.0).
- The pavement rows recede at the rate the horizon through V requires, and the tiles are equally wide.
- Horizontals on the front of the right-hand building are level: median tilt +0.05° over 64 lines.
- Verticals do not converge. There is no third vanishing point.

## Inconsistent or loose elements

- **Loggia ceiling beams (F).** 17 lines, mean 0.61° off, largest 1.40°. Taken alone they converge near (857, 2181) ± 30 px, about 65 px right of V and 110 px above it. The beams are nearly parallel in the picture, so that point is poorly fixed, but the offset is real.
- **Loggia parapet and pier, street side (E).** 5 lines, mean 0.79°, largest 1.94°. They miss V on the opposite side from the ceiling beams. The upper storey is drawn less strictly than the street level.
- **Left building, lower cornice.** Its mouldings pass about 10 px below and left of V, while the eaves of the same building pass within 3 px. Taken alone the left building converges at (804, 2327), 35 px below V.
- **Grey wall strip at top centre (B).** All four edges pass 7 px to one side of V. Small, but systematic.
- **Far buildings (K).** One short edge near the arch is 1.35° off. The other three are within 0.3°.
- **Pavement joints are not level.** The long transversal joints rise to the right by 0.33°, and so does the left half of the inscription band (0.37°). The right half of the band and the house front are level.
- **Verticals lean.** Median −0.32° over 73 lines (tops to the left). The loggia posts lean more (−0.66°), and the lower buildings on the left lean the other way (+0.17°). Verticals and horizontals are therefore not exactly at right angles.
- **Pavement rows against the horizon.** Fitted without reference to V, the rows put the horizon at y = 2269 ± 6, which is 22 px above V. The residuals with the horizon at V are small (7 px at most) but they run in one direction, so there is a slight mismatch between the depth spacing of the floor and the vanishing point of the walls.

None of these is a second construction. They are deviations of about 1° or less inside a single one-point scheme.

## Choices the picture does not settle

1. **Direction of the horizon.** I drew it parallel to the image rows, following the level horizontals of the house front. The pavement joints suggest a line rising 0.33° to the right. That alternative would put the horizon 13 px higher at the right edge and 5 px lower at the left edge.
2. **Painter or photograph.** Small tilts and leans could come from the painter's ruling, from warping of the panel, or from the photograph. The image alone cannot separate them. I treated the image as a true, undistorted view of the painting.
3. **Which lines are orthogonals.** The script accepts any long straight edge that points within 4° of the first estimate. I named the elements and drew their boundaries by eye. I excluded edges that are straight but not orthogonals: the sloping top of the lectern, the open door leaf, the stair parapet on the left, and frontal edges close to the horizon (the shelf front, step edges). A separate search for long edges pointing 3° to 14° away from V found nothing architectural.
4. **Square tiles.** The distance points and the viewing distance depend on the tiles being square. The picture shows equal widths and equal depths but cannot show that width equals depth. If the tiles are longer in depth than in width, the viewing distance is larger in the same proportion.
5. **Row numbers of the far joints.** I numbered them 12, 14, 16 and 18 because those numbers fit the series set by the first five rows. This assumes that only every second joint is drawn dark there. Faint lines are visible between them.
6. **Thresholds.** Lines shorter than 150 px are not used. Green, orange and red on the diagram mean under 0.35°, under 0.8° and over 0.8°. These limits are mine.
7. **Which estimate to quote for V.** I quote the fit over all elements and take the uncertainty from the spread between methods, not from the formal error of the fit.

## Not done

- The viewing distance has no second, independent check (for example from the ceiling coffers).
- Figures and loose objects (bird cage, carpet, poles, books) were not analysed. They are not aligned with the buildings.
- Only pixel units are given. The image carries no scale.
- The scripts and results have not been reviewed by a second agent or person.

## Run it

```
python analysis/perspective/measure.py   # about 2.5 minutes; needs numpy, scipy, Pillow
python analysis/perspective/draw.py
```
