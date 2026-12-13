# I. Linear perspective, measured from the image

Everything here comes from one input: the image file in the repository root (2996 × 4226 px). No other source, earlier analysis or outside knowledge of the painting was used. All positions are in pixels of that image, x from the left and y from the top.

![Perspective diagram](perspective_diagram.jpg)

- Enlargement around the vanishing point, showing where each measured line really passes: [vp_detail.jpg](vp_detail.jpg).
- The pavement test (joints against V, tile diagonals against the distance points): [floor_check.jpg](floor_check.jpg), explained in [Pavement test](#pavement-test) below.

## Result

- **One vanishing point.** The picture is built in central (one-point) perspective. The receding edges of every building converge on a single point **V = (791, 2291) px**, 26.4 % of the width from the left and 54.2 % of the height from the top. It falls on the back of the small brown-cloaked figure in front of the barred window at the far end of the street.
- **Horizon.** The horizontal line through V, y = 2291. It passes through the eyes of the man in the red cap who stands at the foot of the steps on the left, and just under the shelf in the Virgin's room.
- **How well it holds.** 95 receding lines were measured, 72,000 px of edge in total, in ten building elements. 67 of them pass V within 0.35°, 19 more within 0.8°, and 9 miss by 0.8° to 1.9°. The median miss is 4 px.
- **How well V is known.** About ±5 px. The least-squares fit gives (791.1, 2291.0) with a formal error of (0.5, 1.0) px. The voting estimate is (787.5, 2296.5), the best single element alone gives (793.5, 2288.4), and an earlier run with a stricter edge threshold gave (795.6, 2288.0). The spread between these is the honest uncertainty.
- **Pavement.** The near pavement is a grid of equal tiles that agrees with V. Its diagonals meet the horizon about 2270 px either side of V. The strip of pavement beyond the figures does not continue that grid exactly.

## Main elements and grid of construction

1. **Frontal planes, parallel to the picture.** The front of the Virgin's house (pilasters, entablature, loggia front), the arch across the end of the street, the steps, and the inscription band at the bottom. Their horizontals stay horizontal and their verticals vertical, which is why there is only one vanishing point.
2. **Orthogonals, running into depth.** The street side of the right-hand building (upper wall edges, cornice, frieze, architrave, window sill, brick courses, wall foot), the left-hand building (eaves, cornices, string courses), the loggia (parapet side, ceiling beams), the Virgin's room (ceiling beams, door head, bed), the pavement joints, and the far buildings on the left of the street. These are the lines drawn on the diagram.
3. **Pavement grid.**
   - Front edge of the pavement at y = 3890.
   - The orthogonal joints meet the front edge at x = 27, 403, 785 and 1166, and the foot of the house wall meets it at 1551. The spacings are 375, 382, 382 and 385 px, so the tiles are equally wide and the house wall stands on a grid line.
   - Nine transversal joints can be followed from the front edge: rows 0 to 8 at y = 3890, 3655, 3486, 3353, 3247, 3162, 3087, 3024 and 2971. Rows 9 to 12 are hidden by the two figures.
   - Beyond the figures the pavement shows again, with eight more transversal joints between y = 2783 and 2642, as far as a step at y = 2626.
4. **Distance points (conditional).** If the tiles are square, their diagonals must meet on the horizon at equal distances either side of V. Measured through real tile corners, the right-going diagonals meet the horizon at **D2: x = 3034 to 3043**, and the left-going ones at **D1: x = −1496 to −1512**. That is a viewing distance of about 2270 px, or 0.76 of the picture width. D2 lies about 40 px outside the right edge of the image.

## How this was done

1. **Edge pixels.** A script takes the brightness gradient of the image, thins it to one pixel across each edge, and keeps only pixels where the local direction is steady (straight edges, not texture). A second filter picks up thin dark lines such as pavement and brick joints.
2. **First estimate by voting.** Each oblique edge pixel has a direction. Every candidate point on a grid covering the picture and well beyond it is scored by how many pixels point at it. One point wins clearly.
3. **Free line fits.** Pixels that point within 4° of that estimate seed lines. Each line is then grown along itself over all pixels and fitted by least squares. No line is forced through the vanishing point, so each fit is a test of it.
4. **Elements.** Each line is assigned to a building element by its position in the picture.
5. **Vanishing point.** The point closest to all lines, weighted by line length, after rejecting lines that miss by more than 2.5 robust standard deviations. The same is done for each element alone where its lines fan out enough.
6. **Frontal lines.** Long horizontal and vertical edges are fitted the same way, to check that frontal planes are undistorted.
7. **Pavement.** A separate script fits every visible pavement joint, finds the tile corners as crossings of fitted joints, and tests rows, joints and diagonals. See [Pavement test](#pavement-test).
8. **Diagrams.** Drawn by a third script from the measured numbers. Thick strokes are the measured edges, thin strokes are their extensions.

`measure.py` does steps 1 to 6 and writes `measurements.json` and `lines.csv` (every line, its element and its miss). `check_floor.py` does step 7 and writes `floor_check.json`. `draw.py` does step 8.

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
- The near pavement (rows 0 to 8) recedes at the rate the horizon through V requires, and its tiles are equally wide. Left to find the horizon by themselves, these rows put it at y = 2294 ± 11.
- The tile diagonals of the near pavement meet the horizon at one place on each side, within the accuracy of the corners.
- Horizontals on the front of the right-hand building are level: median tilt +0.05° over 64 lines.
- Verticals do not converge. There is no third vanishing point.

## Inconsistent or loose elements

- **Loggia ceiling beams (F).** 17 lines, mean 0.61° off, largest 1.40°. Taken alone they converge near (857, 2181) ± 30 px, about 65 px right of V and 110 px above it. The beams are nearly parallel in the picture, so that point is poorly fixed, but the offset is real.
- **Loggia parapet and pier, street side (E).** 5 lines, mean 0.79°, largest 1.94°. They miss V on the opposite side from the ceiling beams. The upper storey is drawn less strictly than the street level.
- **Left building, lower cornice.** Its mouldings pass about 10 px below and left of V, while the eaves of the same building pass within 3 px. Taken alone the left building converges at (804, 2327), 35 px below V.
- **Grey wall strip at top centre (B).** All four edges pass 7 px to one side of V. Small, but systematic.
- **Far buildings (K).** One short edge near the arch is 1.35° off. The other three are within 0.3°.
- **Pavement rows are not level.** Every transversal joint is lower at its left end than at its right, by 4 to 10 px across the pavement. The slope is 0.37° in the left part and close to zero at the right end, so the joints are also slightly bowed. The left half of the inscription band slopes the same way (0.37°). The right half of the band and the house front are level.
- **Verticals lean.** Median −0.32° over 73 lines (tops to the left). The loggia posts lean more (−0.66°), and the lower buildings on the left lean the other way (+0.17°). Verticals and horizontals are therefore not exactly at right angles.
- **D1 and D2 are not symmetric on a level horizon.** The right diagonals meet it about 2250 px from V and the left ones about 2295 px. The slope of the rows accounts for this (see the pavement test).
- **Left-hand pavement joints.** Joints 0, −1 and −2 cross the horizon 7 to 9 px left of V. Joints 1, 2, 3 and the wall foot cross it 2 to 5 px right of V.
- **Far strip of the pavement.** Its tiles are about 9 % deeper than the near grid allows, and its own diagonals meet the horizon about 10 % nearer to V. It is not an exact continuation of the near pavement.

None of these is a second construction. They are deviations of about 1° or less inside a single one-point scheme.

## Pavement test

Added for Prompts 5 and 6. The questions were: do the three central floor lines truly converge on V, do the tile diagonals converge on D2, and why were the horizontal (cyan) lines of the floor not continued.

![Pavement test](floor_check.jpg)

### How the pavement was measured

- I read two rough points on every visible joint from enlarged, gridded crops of the image. `check_floor.py` then takes the dark-line pixels within a few pixels of that rough line and fits a straight line to them. The result does not depend on how well I read the rough points.
- Rows are numbered from 0 at the front edge. Columns are numbered from 0 at the left-most joint on the front edge; the foot of the house wall is column 4; joints further left, which appear deeper in the picture, are −1 and −2.
- A tile corner is the crossing of a fitted orthogonal joint with the transversal joint fitted within 220 px of it. 17 corners of the near pavement can be found this way.
- A diagonal is the straight line through corners (c, r), (c+1, r+1), … for the right-going family and (c, r), (c−1, r+1), … for the left-going one. No diagonal uses V, the horizon or the grid model, so each is a free test.
- Uncertainties: for a joint, the spread when it is refitted from resampled 20 px stretches of itself; for a diagonal, the spread when every corner is moved at random by 1 px.
- **A second and a third measurement.** Two other agents measured the same joints and corners without seeing my method, my numbers or the position of V and D2. One wrote its own script, the other read positions by eye from enlarged crops. Their results are in `blind_measurements.json`. Their corners differ from mine by 0.5 px and 1.1 px (rms).

### 1. Do the three central joints converge on V?

Yes, within what three short lines can show.

| Joint | Seen over | Crosses the horizon at x | Passes V at | Angle off V |
| --- | --- | --- | --- | --- |
| 1 (front edge x = 403) | y 3661 to 3886 | 793.7 ± 3.5 | 2.5 px | 0.10° |
| 2 (front edge x = 785) | y 3665 to 3885 | 793.0 ± 2.4 | 1.9 px | 0.07° |
| 3 (front edge x = 1166) | y 3469 to 3793 | 795.9 ± 0.6 | 4.7 px | 0.20° |

- V is at x = 791.1. All three pass on its right-hand side.
- Their own meeting point is (794.2, 2286.3) ± (1.4, 7.6): 3 px right of V and 5 px above it. Taken in pairs they meet at (793.0, 2294.0), (794.8, 2286.3) and (793.1, 2278.6).
- The height of the meeting point is weakly fixed, because the lines are only 220 to 330 px long and V is 1200 to 1600 px beyond their ends.
- **Joint 2 gives the strongest single test.** It shows again 900 px further up, between the two heads (y 2632 to 2743). That far piece lies 1.7 px from the near piece continued, and the two pieces together cross the horizon at x = 790.7, which is 0.4 px from V.
- The other floor lines: the foot of the house wall crosses the horizon at 794.4 ± 0.5. Joint 0 crosses at 783.1 ± 1.3, joint −1 at 782.1 ± 2.4 (and 782.8 ± 1.0 for its far piece), joint −2 at 784.5 ± 4.2. So the left-hand joints aim 7 to 9 px left of V, which is 0.3° to 0.4°.
- The blind measurements agree. Over all seven floor lines they find a common point at (791.3, 2282.7) ± (2, 5) and (793.3, 2283.3) ± (3, 6). For the three central joints alone they find (794.3, 2285.5) and (795.2, 2304.8); the second is pulled by its reading of joint 1.
- Taken together, the floor points 0 to 3 px right of V and 5 to 8 px above it. That is at the edge of the ±5 px I gave for V. I have left V unchanged, because the long wall edges fix it better than the short floor joints do.

### 2. Why the horizontal (cyan) rows were not continued, and what is drawn now

Three reasons. The third was a mistake of mine.

1. **Rows 5 to 11 lie behind the two figures.** The first script found no joint there. It drew those rows as thin, half-transparent lines, which all but vanished when the sheet was reduced.
2. **Each row stopped at the outermost measured joint** instead of running across to the foot of the wall.
3. **I misread the far strip.** The first script found four joints there, and I took them for every second row (12, 14, 16, 18). Enlarged, the strip shows every joint: eight of them, 17 to 26 px apart. And the one I had listed at y = 2819 is not a joint. It is the edge of the angel's wing.

What is drawn now:

- Rows 0 to 8 are measured. Rows 5 to 8 show in the gap between the brick pier and the angel (x 120 to 355), which the first script missed.
- Each row is solid where the joint is seen in the painting and dashed where a figure hides it, across to the foot of the house wall.
- Rows 9 to 12 are wholly hidden. They are dashed, at the heights the near grid predicts.
- The eight far joints are drawn where they are measured.

Rows 0 to 8 against a grid of equal tiles with the horizon at V:

| Row | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Measured y (at x = 791) | 3890.0 | 3655.0 | 3486.0 | 3352.6 | 3246.7 | 3162.1 | 3087.2 | 3024.1 | 2971.0 |
| Grid minus measured, px | −1.9 | +3.4 | +0.4 | +0.3 | −0.5 | −3.1 | −0.8 | +0.9 | +1.4 |

The fit is good to 1.8 px (rms). Rows 5 to 8 are seen only at the left, so their height at x = 791 depends on the slope of the rows and is good to about 2 px.

### 3. Do the tile diagonals converge on D2?

Yes for the near pavement, with two qualifications given below the tables.

Right-going diagonals, towards D2:

| Corners (column, row) | Tiles | Crosses the horizon at x | Corners between the ends lie off the line by |
| --- | --- | --- | --- |
| (0,0) (1,1) (4,4) | 4 | 3021 ± 6 | 4.5 px |
| (1,0) (2,1) (3,2) (4,3) | 3 | 3038 ± 6 | 2.5 and 0.3 px |
| (2,0) (3,1) (4,2) | 2 | 3042 ± 8 | 1.8 px |
| (3,0) (4,1) | 1 | 3059 ± 14 | |

Left-going diagonals, towards D1:

| Corners (column, row) | Tiles | Crosses the horizon at x | Corners between the ends lie off the line by |
| --- | --- | --- | --- |
| (4,0) (3,1) (0,4) (−1,5) | 5 | −1509 ± 5 | 4.1 and 2.8 px |
| (3,0) (2,1) (0,3) | 3 | −1488 ± 7 | 2.6 px |
| (4,1) (3,2) | 1 | −1487 ± 25 | |
| (2,0) (1,1) | 1 | −1459 ± 15 | |
| (1,0) (0,1) | 1 | −1439 ± 14 | |

| | Right family meets the horizon at | Left family meets the horizon at |
| --- | --- | --- |
| Mine, weighted mean of the diagonals above | 3034 ± 4 | −1496 ± 4 |
| Mine, median of diagonals over 2 or more tiles | 3040 | −1508 |
| Blind, own script, same | 3043 | −1512 |
| Blind, by eye, same | 3042 | −1509 |
| As drawn in the first diagram | 3032 | −1450 |

- **Each family converges.** The corners of a diagonal that runs over several tiles lie on one straight line within 0.3 to 4.5 px, and the long diagonals of a family cross the horizon within about 20 px of each other. A corner error of 1 px moves that crossing by 5 to 11 px for a diagonal of two or more tiles and by 14 to 33 px for a single tile.
- **The right family lands on D2.** It meets the horizon at x = 3034 to 3043. D2 was drawn at 3032.
- **First qualification: that agreement was partly luck.** In the first diagram D2 was not measured from diagonals. It was computed from the tile width and the row spacing, with the misread far joints in the fit. The diagonals drawn there passed through corners of the model, not of the painting. With rows 0 to 8 only, the same calculation gives a distance of 2266 px, which puts D2 at 3057 and D1 at −1475.
- **Second qualification: the two sides are not symmetric.** The right family is 2243 to 2252 px from V and the left family 2288 to 2303 px. D1 as first drawn (−1450) was 46 to 62 px off.
- **The slope of the rows explains the asymmetry.** Parallel rows that are not level put the vanishing line of the floor on a slope through V. On a line through V that slopes like the rows (0.37°), the two distances come out as 2267 px on the right and 2262 px on the left, and their mean agrees with the 2266 px from tile width and row spacing.
- Found without using the horizon at all, the right family meets at (3115, 2241) ± (37, 23) and the left at (−1370, 2355) ± (34, 21). These points are weakly fixed, because the diagonals of one family are nearly parallel. They sit above the level horizon on the right and below it on the left, which is the direction a sloping floor horizon predicts.
- Single-tile diagonals that start on the front edge cross nearer to V than the rest. Row 1 lies about 3 px higher than equal tiles would put it, so the first row of tiles is drawn slightly deep.

So the near pavement is a consistent grid of square tiles seen from a distance of about 2270 px, give or take 25 px. Its horizon passes through V but is not quite level.

### 4. The far strip

Beyond the figures the eight transversal joints lie at y = 2783.0, 2757.3, 2735.2, 2714.4, 2695.0, 2675.9, 2658.9 and 2641.9. The near grid, continued, would put rows 13 to 21 at 2792.6, 2767.5, 2744.7, 2724.1, 2705.2, 2687.9, 2672.0, 2657.3 and 2643.7.

- If four rows are hidden (first far joint = row 13), the far joints lie 10 to 15 px higher than the near grid predicts.
- If five rows are hidden (first far joint = row 14), they lie 16 px lower at the near end and 2 px higher at the far end.
- Either way the far joints are spaced about 9 % wider than the near grid allows with the horizon at V.
- The orthogonal joints do carry through. By my fits, joints −1 and 2 in the far strip lie 2 px from their near pieces continued. The blind script found 3 and 6 px.
- The diagonals of the far strip, taken alone, meet the horizon at about x = 2749 and −1335, each ± 50 px. That is about 2040 px from V, 10 % short of the near pavement. The blind script measurement found the same (2700 and −1300).
- One horizon would make every row part of one equal grid: y = 2261 ± 3, with four rows hidden. But the near rows alone (2294 ± 11) and the orthogonals (2283 to 2291) do not support a horizon that high.

### What changed from the first version

- The distance points are now measured from tile corners, not computed from a model.
- The viewing distance is about 2270 px (it was given as 2241).
- The statement that the rows put the horizon 22 px above V is withdrawn. It came from the misread far joints. The near rows agree with V; the far strip does not fit the near grid.
- The pavement is not "one grid, at least 18 tiles deep". The near grid is certain for rows 0 to 8.
- The diagram draws every row, and marks what is seen and what is inferred.

## Choices the picture does not settle

1. **Direction of the horizon.** I drew it parallel to the image rows, following the level horizontals of the house front. The pavement rows suggest a line rising 0.2° to 0.4° to the right. That alternative would put the horizon about 13 px higher at the right edge and 5 px lower at the left edge, and it makes D1 and D2 symmetric.
2. **Painter or photograph.** Small tilts and leans could come from the painter's ruling, from warping of the support, or from the photograph. The image alone cannot separate them. I treated the image as a true, undistorted view of the painting.
3. **Which lines are orthogonals.** The script accepts any long straight edge that points within 4° of the first estimate. I named the elements and drew their boundaries by eye. I excluded edges that are straight but not orthogonals: the sloping top of the lectern, the open door leaf, the stair parapet on the left, and frontal edges close to the horizon (the shelf front, step edges). A separate search for long edges pointing 3° to 14° away from V found nothing architectural.
4. **Square tiles.** The distance points and the viewing distance depend on the tiles being square. The picture shows equal widths and equal depths but cannot show that width equals depth. If the tiles are longer in depth than in width, the viewing distance is larger in the same proportion.
5. **Rows hidden behind the figures.** Rows 9 to 12 cannot be seen. I drew them by continuing the near grid. Whether four or five rows are hidden is not settled, because the far joints fit neither count exactly. I did not give the far joints row numbers.
6. **Which joints and corners to use.** I chose the visible stretches of each joint by eye. Three corners rest on a joint continued past what my fit used: (3,0) is under the gourd on the front edge, and (0,3) and (0,4) lie on joint 0 continued 210 and 320 px under the angel's robe. I kept them because the joints that define them are well measured, and the blind reader by eye found short stubs of joint 0 next to both corners, 1.5 px from that line. Without (3,0) the right family loses only its single-tile diagonal. I treated the foot of the house wall as grid line 4, because it stands one tile width from joint 3.
7. **Corner error.** The ± ranges of the diagonals assume a corner is good to 1 px. The three measurements agree to about that.
8. **Thresholds.** Lines shorter than 150 px are not used for V. Green, orange and red on the diagram mean under 0.35°, under 0.8° and over 0.8°. These limits are mine.
9. **Which estimate to quote for V.** I quote the fit over all elements and take the uncertainty from the spread between methods, not from the formal error of the fit.

## Not done

- The viewing distance has no check outside the pavement (for example from the ceiling coffers).
- Figures and loose objects (bird cage, carpet, poles, books) were not analysed. They are not aligned with the buildings.
- Only pixel units are given. The image carries no scale.
- The pavement was measured three times independently. The wall measurements (`measure.py`) have not been reviewed by a second agent or person.

## Run it

```
python analysis/perspective/measure.py       # about 2.5 minutes; needs numpy, scipy, Pillow
python analysis/perspective/check_floor.py   # about 10 seconds; reads measurements.json
python analysis/perspective/draw.py          # redraws the three diagrams
```
