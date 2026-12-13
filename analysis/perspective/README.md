# I. Linear perspective, measured from the image

Everything here comes from one input: the image file in the repository root (2996 × 4226 px). No other source, earlier analysis or outside knowledge of the painting was used. All positions are in pixels of that image, x from the left and y from the top.

![Perspective diagram](perspective_diagram.jpg)

- Enlargement around the vanishing point, showing where each measured line really passes: [vp_detail.jpg](vp_detail.jpg).
- The pavement test (joints against V, tile diagonals against the distance points): [floor_check.jpg](floor_check.jpg), explained in [Pavement test](#pavement-test) below.
- Where the viewer's eye is, in floor tiles: [viewer_position.jpg](viewer_position.jpg), explained in [Where the viewer stands](#where-the-viewer-stands-in-floor-tiles).
- The ceiling of the Virgin's room and the diagonals of its cells: [ceiling_check.jpg](ceiling_check.jpg), explained in [Ceiling of the Virgin's room](#ceiling-of-the-virgins-room).

## Result

- **One vanishing point.** The picture is built in central (one-point) perspective. The receding edges of every building converge on a single point **V = (791, 2291) px**, 26.4 % of the width from the left and 54.2 % of the height from the top. It falls on the back of the small brown-cloaked figure in front of the barred window at the far end of the street.
- **Horizon.** The horizontal line through V, y = 2291. It passes through the eyes of the man in the red cap who stands at the foot of the steps on the left, and just under the shelf in the Virgin's room.
- **How well it holds.** 95 receding lines were measured, 72,000 px of edge in total, in ten building elements. 67 of them pass V within 0.35°, 19 more within 0.8°, and 9 miss by 0.8° to 1.9°. The median miss is 4 px.
- **How well V is known.** About ±5 px. The least-squares fit gives (791.1, 2291.0) with a formal error of (0.5, 1.0) px. The voting estimate is (787.5, 2296.5), the best single element alone gives (793.5, 2288.4), and an earlier run with a stricter edge threshold gave (795.6, 2288.0). The spread between these is the honest uncertainty.
- **Pavement.** The near pavement is a grid of equal tiles that agrees with V. Its diagonals meet the horizon about 2270 px either side of V. The strip of pavement beyond the figures does not continue that grid exactly.
- **Viewer.** The eye is 5.95 ± 0.08 tiles in front of the first joint of the tiles and about 5.7 tiles in front of the picture surface, if that surface is the front face of the stone ledge at the bottom. It is 4.2 tiles above the floor and straight in front of the middle joint of the street. In round numbers: six tiles back, at the eye height of the man standing at the far end of the street.
- **Ceiling of the Virgin's room.** Its slanting mouldings are orthogonals and meet at V, loosely (each passes 7 to 13 px above V). The diagonals of its cells meet the horizon about 1680 px from V: at x ≈ 2450 on the right, which is on the red bed curtain, and at x ≈ −900 to −1000 on the left. They do not go to the distance points of the floor (3034 and −1496).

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
- **Ceiling of the Virgin's room against the floor.** The diagonals of the ceiling cells meet the horizon about 1680 px from V, the diagonals of the floor tiles about 2270 px from V. The two grids cannot both be made of squares seen from one distance (see [Ceiling of the Virgin's room](#ceiling-of-the-virgins-room)).
- **Ceiling mouldings of the room.** All seven measured lines pass above V, six of them by 7 to 13 px.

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

## Where the viewer stands, in floor tiles

![Viewer position](viewer_position.jpg)

**Answer.** The eye is **5.95 ± 0.08 tiles in front of the first joint of the tiles**, and **about 5.7 tiles in front of the picture surface** if that surface is the front face of the stone ledge. In round numbers it is six tiles back. It is **4.2 tiles above the floor** and **straight in front of joint 2**, the middle joint of the four tiles of the street.

| | Tiles | Measured from |
| --- | --- | --- |
| Eye to the first joint of the tiles (row 0) | 5.95 ± 0.08 | the spacing of rows 0 to 8 and the horizon |
| Depth of the stone ledge in front of the tiles | 0.28 | its front edge, at y = 3967 |
| Eye to the picture plane, put at the front face of the ledge | 5.67 ± 0.08 | the two lines above |
| Eye height above the floor | 4.20 ± 0.04 | the height of the horizon over row 0, in tile widths |
| Eye sideways | on joint 2, within 0.03 tile | V is 6 px right of joint 2 at the front edge |

### How it was calculated, step by step

The calculation is section 5 of `check_floor.py`. Its numbers are in the `viewer` block of `floor_check.json`. The section drawing at the top of the figure above shows the geometry of steps 2 and 3.

**Step 1. What is taken from the painting.** Two things, both in pixels:

- the horizon, y = 2291, which is the level of the vanishing point V;
- the height at which each transversal joint of the pavement crosses the vertical line through V. Row 0 is the front edge of the tiles, and rows 1 to 8 follow into depth. These are the nine rows that can be seen and fitted.

**Step 2. The rule that ties depth to height in the picture.** Look at the scene from the side. The eye is at height h above the floor. The picture is a vertical plane at distance d in front of the eye. Take a point of the floor at depth z in front of the eye. The sight line from the eye to that point drops by h over the length z. When it passes through the picture, after the length d, it has dropped by h·d / z (similar triangles). The horizon is at eye level, so the point is drawn that far below the horizon:

```
y − horizon = h·d / z
```

The farther away the point, the closer to the horizon it is drawn. Turned upside down:

```
1 / (y − horizon) = z / (h·d)
```

The left side can be read from the picture. The right side is the depth z times a constant. So 1 / (y − horizon) works as a ruler for depth: equal steps in depth give equal steps in this number.

**Step 3. Apply the rule to the rows.** If every tile is equally deep (depth t), row k lies at depth z₀ + k·t, where z₀ is the depth of row 0. Put that into the rule:

```
1 / (y of row k − horizon) = z₀/(h·d) + k · t/(h·d) = a + b·k
```

Here a is the value for row 0 and b is the step from one row to the next. Divide one by the other:

```
a / b = z₀ / t
```

That is the depth of row 0 in front of the eye, counted in tiles. The unknown eye height h and the unknown distance d cancel. No scale is needed, and nothing is assumed about the shape of a tile.

**Step 4. The numbers.**

| Row k | y (px) | y − 2291 | 10⁶ / (y − 2291) | Step from the row before |
| --- | --- | --- | --- | --- |
| 0 | 3890.0 | 1599.0 | 625.4 | |
| 1 | 3655.0 | 1364.0 | 733.1 | 107.7 |
| 2 | 3486.0 | 1195.0 | 836.8 | 103.7 |
| 3 | 3352.6 | 1061.6 | 942.0 | 105.2 |
| 4 | 3246.7 | 955.7 | 1046.4 | 104.4 |
| 5 | 3162.1 | 871.1 | 1148.0 | 101.6 |
| 6 | 3087.2 | 796.2 | 1256.0 | 108.0 |
| 7 | 3024.1 | 733.1 | 1364.1 | 108.1 |
| 8 | 2971.0 | 680.0 | 1470.6 | 106.5 |

- The steps are equal within about 2 % (mean 105.6, spread 2.2). That is the evidence that the tiles are equally deep and that the rule of step 2 holds for this pavement.
- By hand: 625.4 / 105.6 = 5.92 tiles.
- The script does better than that. It fits a and b to all nine rows at once by least squares, with the misfit counted in pixels so that every row weighs the same. It finds a = 626.2 × 10⁻⁶ and b = 105.19 × 10⁻⁶, so **a / b = 5.95 tiles**. The fitted rows miss the measured ones by 1.8 px rms, and by 3.4 px at most.

**Step 5. How sure the number is.**

- Leaving out any one row gives 5.94 to 5.99.
- Each of rows 1 to 8 taken alone with row 0 gives 5.80, 5.92, 5.93, 5.94, 5.98, 5.95, 5.93 and 5.92.
- Moving the horizon by 8 px gives 6.01 (horizon higher) and 5.89 (lower). This is the largest term, and ± 8 px is more than the uncertainty of V.
- Rows that are left to find their own horizon put it at y = 2294 ± 11 and give 5.93 ± 0.09.

From these I quote 5.95 ± 0.08.

**Step 6. The same quantity by two other routes.**

- *Tile diagonals.* The diagonal of a tile runs one tile width w sideways for each tile depth t into depth. Lines in that direction meet the horizon at a distance D = d·w / t from V. A tile on row 0 is drawn W₀ = d·w / z₀ wide. So D / W₀ = z₀ / t, the same quantity as a / b. The right-going diagonals meet the horizon at x = 3033.7, which is 2242.6 px from V, and 2242.6 / 381.2 = 5.88. The left-going ones meet it at x = −1496.5, which is 2287.6 px from V, and 2287.6 / 381.2 = 6.00. The mean is 5.94. The diagonals over two or more tiles give 5.96.
- *Tile widths alone.* A tile on row k is drawn d·w / (z₀ + k·t) wide, so 1 / width also grows by equal steps, and the value for row 0 divided by the step is again z₀ / t. The tiles of rows 0 to 4 are 381.1, 326.0, 286.1, 253.6 and 228.4 px wide. 10⁶ / width is 2624, 3067, 3495, 3943 and 4378, with steps of 444, 428, 448 and 435. That gives 5.98 ± 0.03. This route uses neither the horizon nor V.

The three routes give 5.95, 5.94 and 5.98. They share some measurements (the diagonals use the corners, whose heights are the row heights), so they are not three independent proofs. The tile-width route is the one that is independent of the horizon.

**Step 7. Eye height.** On row 0 the horizon is h·d / z₀ above the joint, and a tile is w·d / z₀ wide. Their ratio is h / w, the eye height in tile widths. The horizon is 1599 px above the front edge and a tile is 381.2 px wide there: 1599 / 381.2 = **4.2 tiles** (4.19 to 4.20; the row fit and the corner fit put the front edge half a pixel apart). With the horizon moved by 8 px it is 4.17 to 4.22.

**Step 8. Sideways.** The eye is straight in front of V. V is at x = 791.1. Joint 0 meets the front edge at x = 27.1, and (791.1 − 27.1) / 381.2 = **2.00 tiles**. That is on joint 2 (x = 784.7), 6 px to its right.

**Step 9. In pixels.** This step needs square tiles (t = w). Then the distance of the eye from the picture is d = D = 5.95 × 381.2 = 2269 px, which is 0.757 of the picture's width. Someone who looks at the real painting from the constructed point stands three quarters of its width away, with the eye 54 % of the way down and 26 % of the way in from the left edge. If the tiles are deeper than they are wide, d is larger in the same proportion. The counts in tiles of steps 4 to 8 do not change.

### What lies in front of the tiles, and where the picture plane is

The perspective fixes the eye relative to the pavement, not relative to the picture surface. A picture plane placed nearer or farther gives the same picture, larger or smaller. So "distance from the painting, in tiles" needs a place for the picture plane in the scene. This is what the image shows at the bottom:

- The tiles end at a dark line at y = 3890 (row 0). The joints do not continue below it.
- Below it is a plain light band, 77 px deep, down to a sharp edge at y = 3967 to 3974. It is a level surface flush with the pavement. The bases of both pilasters stand on it, the lower side edges of their plinths run across it towards V, and the apple and the gourd lie across the seam with unbroken shadows.
- Below that edge is a vertical face seen square on, with the inscription panels and the shields. The end of the gourd hangs about 25 px past the edge and throws a shadow on this face.

I put the picture plane at that front face. It is the nearest thing in the scene, it is frontal, and the gourd is painted as if it came out past it.

**Step 10. From the first joint to the picture plane.** The depth of the ledge is read on the same ruler as the rows (step 2). Its front edge is drawn at y = 3967 on the line through V, so 10⁶ / (3967 − 2291) = 596.7. On the scale of step 4, where row 0 is at 626.2 and one tile is 105.19, that is row (596.7 − 626.2) / 105.19 = −0.28. The edge lies 0.28 tile in front of row 0, and the eye is 5.95 − 0.28 = **5.67 tiles** from it.

With that choice a tile lying in the picture plane is 399 px wide (the 381.2 px of row 0, enlarged by 1676 / 1599, the two heights below the horizon). The painting is then 7.5 tiles wide and 10.6 tiles high, and 2269 / 399 gives the same distance, 5.7 tiles. With the picture plane at row 0 the figure is 5.95.

### A check with the standing man

One figure stands upright on the pavement: the man in the brown robe and red cap at the far end of the street. His shoes are at y = 2653 and his eye at y = 2295. The horizon is at 2291. A person standing on the floor whose eyes are at the viewer's eye level has them on the horizon, wherever he stands. His eye is 4 px under the horizon in a height of 362 px, so the viewer's eye is 1.01 times as high as his. The viewer is a standing person on the level of the street, a tile is close to a quarter of a man's eye height, and the viewing distance is about 1.35 eye heights. Turning tiles into metres needs a size from outside the picture, and none is used here.

### Checked independently

Two more agents worked without seeing any of the above. One was given only the measured rows and corners and derived the eye position from first principles. It gives 5.95 ± 0.08 from the rows, 5.94 ± 0.06 from the diagonals, 5.98 ± 0.03 from the tile widths alone, an eye height of 4.19 ± 0.04 and the eye over joint 2 within 0.03 tile. The other read the bottom of the picture and the standing figures by eye. It puts the edge of the ledge at y = 3967 to 3974, reads the band as a level surface for the reasons listed above, finds that only the gourd overhangs the edge, and reads the man's shoes at 2653 and his eye at 2295.

The derivation corrected one statement of mine. I had taken the agreement between the row route (5.95) and the diagonal route (5.94) as a sign that the tiles are square. It is not: both routes measure the depth of row 0 in tile depths, whatever the shape of a tile. Their reports are in `blind_viewer_and_ceiling.json`.

### What this rests on

- The pavement is flat and level and its tiles are equal. Rows 0 to 8 fit that within 1.8 px.
- "5.95 tiles" counts tile depths. It is also 5.95 tile widths, and 2269 px, only if the tiles are square. The picture cannot show that.
- The picture plane at the front face of the ledge is my choice.
- The ledge is taken to be level with the pavement. A step of a few pixels would not be visible.
- The check with the man takes the far strip of pavement, where he stands, to be on the same level as the near pavement.

## Ceiling of the Virgin's room

![Ceiling check](ceiling_check.jpg)

A piece of the room's ceiling shows between the capital of the pilaster and the red bed curtain, at x 1830 to 2200 and y 1785 to 1935. It carries a grid of mouldings, each a red strip with a row of pearls. Three run level across the picture (T1, T2, T3 from the top; T1 is the nearest to the viewer) and three run into depth (a, b, c from the left). Thin gold lines run beside the receding mouldings. Each cell of the grid holds a blue and gold panel.

"The diagonals of the ceiling pattern" can mean two things, and both were measured:

1. The slanting lines that are painted: the receding mouldings and the gold lines. In space they are orthogonals, so they should meet at V.
2. The diagonals of the cells, from crossing to crossing. They are not painted. For square cells they should meet the horizon at the distance points, like the diagonals of the floor tiles.

`check_ceiling.py` fits a straight line to the row of pearls of each moulding and to each gold line, in the same way as the pavement joints were fitted, and writes `ceiling_check.json`.

### 1. The slanting lines meet at V, loosely

| Line | Length fitted | Crosses the horizon at x | Passes V |
| --- | --- | --- | --- |
| Moulding a | 116 px | 772 ± 13 | 8 px above (0.36°) |
| Moulding b | 320 px | 764 ± 2 | 9 px above (0.39°) |
| Moulding c | 151 px | 745 ± 5 | 13 px above (0.52°) |
| Gold line, top band | 27 px | 740 ± 47 | 20 px above (0.95°) |
| Gold line, middle band | 123 px | 770 ± 12 | 7 px above (0.31°) |
| Gold line, lower band, left | 68 px | 761 ± 17 | 10 px above (0.49°) |
| Gold line, lower band, right | 107 px | 743 ± 12 | 13 px above (0.57°) |

- Together the seven lines meet at (776, 2284) ± (40, 13). V = (791, 2291) is inside that range. The three mouldings alone meet at (823, 2270) ± (40, 12).
- The meeting point is poorly fixed from side to side, because the lines differ in direction by only 7° and are short.
- Every line passes V on the same side, above it, and crosses the horizon 20 to 50 px left of it. Six lines pass 7 to 13 px above V; the seventh is only 27 px long. That is a small systematic miss, of the same size as the other lines of the room (element G).

### 2. The diagonals of the cells do not go to the floor's distance points

Crossings of the mouldings (x, y):

| | Moulding a | Moulding b | Moulding c |
| --- | --- | --- | --- |
| T1 | 1893.9, 1814.9 | 2163.3, 1816.3 | hidden by the curtain |
| T2 | 1741.6, 1879.6 (hidden behind the capital) | 1977.8, 1879.2 | 2207.3, 1878.9 (17 px behind the edge of the curtain) |
| T3 | hidden | 1831.9, 1928.7 | 2028.5, 1929.3 |

Three of them, (a,1), (b,1) and (b,2), are marked on the painting by a small gold ring, and the fitted crossings fall on the rings within about 2 px.

| Diagonal | Meets the horizon at x | Distance from V |
| --- | --- | --- |
| Right-going, two cells: (a,1), (b,2), (c,3) | 2454 ± 12 | 1663 px |
| Right-going, one cell: (a,1) to (b,2) | 2515 ± 25 | 1724 px |
| Right-going, one cell: (b,2) to (c,3) | 2395 ± 23 | 1604 px |
| Left-going, one cell: (c,2) to (b,3) | −898 ± 130 | 1689 px |
| Left-going, one cell: (b,1) to the hidden (a,2) | −1000 | 1791 px |

- **Right-going diagonals** meet the horizon at x ≈ 2450. That point is inside the picture, on the red bed curtain at the height of the shelf. The middle crossing (b,2) lies 5 px off the straight line from (a,1) to (c,3), which is why the two halves give 2395 and 2515.
- **Left-going diagonals** meet it at x ≈ −900 to −1000, outside the picture. Neither is seen whole: each uses one crossing that is hidden, so this side is weak.
- **Half the distance between the two meeting points** is 1680 to 1730 px. It does not depend on where V is.
- **A second route** gives the same: the cells are 0.556 times as wide as the ceiling is high above the eye, and their depths step 1 / (2291 − y) by 3.30 × 10⁻⁴ per cell (the two steps are 3.25 and 3.36, equal within 3 %). For square cells that is a distance of 1682 px.
- **The floor** gives 2269 px, with D2 at x = 3034 and D1 at x = −1496.

The difference is far outside the measuring error. For the long diagonal to reach the floor's D2, crossing (c,3) would have to lie 139 px further right than it does.

What it means: the cells of the ceiling and the tiles of the floor cannot both be squares seen from one distance. Either the cells are oblongs, 1.35 times as deep as wide, or the ceiling was drawn for an eye at three quarters of the floor's distance (1680 against 2269 px). The image cannot tell these apart.

### Checked independently

A second agent measured the ceiling blind. It had the image and the level of the horizon, but not V, none of my numbers and none of my scripts. It tracked the rows of pearls with its own code and checked them on its own overlays. Its report is in `blind_viewer_and_ceiling.json`.

| | Mine | Blind |
| --- | --- | --- |
| Crossing (a,1) | 1893.9, 1814.9 | 1893.2, 1815.5 |
| Crossing (b,1) | 2163.3, 1816.3 | 2163.3, 1816.7 |
| Crossing (b,2) | 1977.8, 1879.2 | 1978.8, 1879.3 |
| Crossing (c,2), under the curtain | 2207.3, 1878.9 | 2205.6, 1879.8 |
| Crossing (b,3) | 1831.9, 1928.7 | 1830.9, 1929.4 |
| Crossing (c,3) | 2028.5, 1929.3 | 2028.4, 1929.9 |
| Mouldings a, b, c on the horizon | 772, 764, 745 | 753, 765, 751 |
| All slanting lines, meeting point | (776, 2284) ± (40, 13) | (794, 2280) ± (40, 13) |
| Right-going diagonal over two cells | 2454 ± 12 | 2455 |
| Right-going diagonals over one cell | 2515 and 2395 | 2531 and 2383 |
| Left-going diagonal (c,2) to (b,3) | −898 | −898 |
| Left-going diagonals with a hidden corner | −1000 | −1022, −1001, −988 |
| Depth steps of the level mouldings, ratio | 1.03 | 1.05 |

- The crossings agree within 1 to 3 px, and the two crisp gold rings within 1 px.
- The blind report gives the right-hand meeting point as 2460 ± 40 and the left-hand one as −960 ± 80. From x = 764, where the slanting lines cross the horizon, that is about 1700 px to the right and 1720 px to the left. My figures are 1660 to 1790 px.
- It adds two things I had not seen. The same mouldings continue above the curtain rod, outside the piece I measured, and stay straight there: moulding b can be followed over 570 px and then crosses the horizon at 772. And the two cells do not give the same right-hand point: the nearer cell points about 150 px further right than the farther one, which is more than the reading error. So the ceiling grid is itself not perfectly regular.
- Its own ± for the meeting point of the three mouldings alone is wider than mine, (75, 25) px, because the point slides along the lines.

The conclusion stands: the ceiling's diagonals meet the horizon 1700 ± 60 px from V, not 2270.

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
10. **Where the picture plane is.** The distance of the viewer "from the painting" in tiles depends on it. I put it at the front face of the stone ledge, which gives 5.67 tiles. At the first joint of the tiles it is 5.95. The distance of the eye from the tiles themselves does not depend on this choice.
11. **What "the diagonals of the ceiling pattern" are.** I measured both the painted slanting lines (orthogonals, which meet at V) and the unpainted diagonals of the cells (which meet the horizon at x ≈ 2450 and x ≈ −900 to −1000). I took a cell to be the space between neighbouring pearl mouldings.
12. **Square cells or a second distance.** The ceiling and the floor disagree about the distance points. Whether the ceiling cells are oblong or were drawn for a nearer eye is not settled by the image.

## Not done

- The viewing distance has one check outside the pavement, the ceiling of the Virgin's room, and that check disagrees with the pavement. The coffers of the loggia ceiling have not been tested.
- Figures and loose objects (bird cage, carpet, poles, books) were not analysed. They are not aligned with the buildings.
- Only pixel units are given. The image carries no scale.
- The pavement was measured three times independently. The wall measurements (`measure.py`) have not been reviewed by a second agent or person.

## Run it

```
python analysis/perspective/measure.py       # about 2.5 minutes; needs numpy, scipy, Pillow
python analysis/perspective/check_floor.py   # about 10 seconds; reads measurements.json
python analysis/perspective/check_ceiling.py # a few seconds; reads measurements.json and floor_check.json
python analysis/perspective/draw.py          # redraws the five diagrams
```
