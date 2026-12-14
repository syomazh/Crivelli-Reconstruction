# Task V: side view of the left building (structure only)

The building at the left of the painting, the one with the outside stair and the man in red, drawn as its street side seen square-on, in units of one pavement tile. Everything comes from the image in this repository alone.

**Status.** The owner cut this task down to the structure in Prompt 18. The drawing gives the main outlines, levels, openings and projections. Ornament, masonry, the people and the poles are not measured, and there has been no survey by subagents and no independent check. What is left to do is listed in [`TODO.md`](../../TODO.md).

![Side view of the left building](side_view.jpg)

## What the drawing shows

The street side is seen as a person standing in the street sees it: the near end (toward the viewer of the painting) is at the left, depth Zr runs to the right, height H runs up. Zr and H are those of the floor plan (Task II). The verticals of this building are upright in the painting, so the camera of Task I is used without the lean that the house needed.

The side consists of three parts, one behind the other:

| Part | Plane | Depth Zr | Height H |
| --- | --- | --- | --- |
| Brick block with the stair, the landing and its parapet | X = -2.84 | picture's edge 2.52 to 7.12 | landing 5.00, parapet top 7.72 |
| Stone front: lower storey, lower cornice, upper storey with two sunk bays, main cornice | X = -4.2 (a choice) | picture's edge 6.58 to far corner 15.48 | lower cornice 11.67, main cornice 16.55 to 16.90 |
| Dovecote storey on top | taken as X = -4.2 | 11.82 to 15.42 | seen from 19.0 up, cut by the picture's top edge |

## Main dimensions (tiles)

| | |
| --- | --- |
| Brick face in front of the stone front | 1.36 |
| Stair: rise and going of one step | 0.375 and 0.49 |
| Stair: risers seen; risers down to the pavement | 6; 13 (or 14) |
| Stair: first riser, outside the picture | about -0.7 (-0.4 to -1.1) |
| Landing: height; length | 5.00; 1.92 |
| Parapet: height with coping; length; thickness | 2.72; 1.97; about 0.24 |
| Small window in the brick face: frame | 1.18 wide, 0.71 high, foot at 2.87 |
| Opening under the stair | 1.63 wide, about 2.1 high (head hidden) |
| Lower storey, pavement to lower cornice | 11.67 |
| Lower cornice: seen height; stands out | 0.18; 0.40 |
| Upper storey, lower cornice to main cornice | 4.88 |
| Upper storey: bay 1, pier, bay 2, far pier | 2.11, 1.56, 2.63 (+0.46 side of the pier), 1.85 |
| Main cornice: seen height; stands out | 0.35; 0.60 |
| Dovecote storey: length | 3.60 |

The full list with ranges is on the sheet and in `side_view_data.json`.

## How it was measured

The painting was straightened onto the two planes with `analysis/sideview/elev.py --lean 0` (X = -2.84 for the brick face, X = -4.2 for the stone front) and the edges were read off the tile grid, some by eye and the levels of the bands by scanning the colour up the wall. The projection of each cornice was read from its cut end at the far corner, taken in the frontal plane of that corner. The check is `side_view_overlay.jpg`: the measured outlines projected back onto the painting land on the painted edges (far corner, both cornice edges, bays, stair, parapet, window, dovecote openings).

## What the picture does not give

- **The picture's left edge cuts the building.** The brick face is seen only from depth 2.52 and the stone front only from 6.58. The foot of the stair is outside the picture; the drawing continues it by rule, dashed.
- **The stair block hides the stone front** behind it up to depth 13.38, below the top of the parapet.
- **Each cornice hides the wall above it.** The eye is far below, so above the lower cornice the wall is seen again only from H 12.66 and above the main cornice only from H 19.02. The foot of the upper storey's bays and the foot of the dovecote storey are in these hidden bands, and the tops of the cornices are never seen.
- **The top edge of the picture** cuts the dovecote storey (at H 22.0 at its near end, 25.6 at its far end).

## Choices and doubts

1. The plane of the stone front, X = -4.2, is the choice of Task II; the picture bounds it between -3.9 and -4.6. All depths and heights on that wall scale with it (far corner 13.9 to 17.5).
2. The dovecote storey is drawn in the same plane. This was not checked.
3. The two bays of the upper storey come out unequal (2.11 and 2.63). The strip from 13.17 to 13.63 is read as the side of the far pier, with the bay sunk about 0.1 behind the face of the pier; it is one reading on one view.
4. The opening under the stair: only the jambs were read. Its height is taken from Task II because the angel's wing hides its head.
5. All of it is one person's reading, unchecked. The ranges on the sheet are estimates of the reading error, not the spread of independent readings.

## Files

| File | What it is |
| --- | --- |
| `build_elevation.py` | The numbers read from the painting and the drawing's dimensions and labels; writes `elevation.json`. |
| `elevation.json` | The parts in tiles, each with its plane. |
| `side_view.jpg` | The drawing: side view, detail of the stair block, detail of the upper part, section across the street side, tables. |
| `side_view_painting.jpg` | The painting redrawn as this side view, with the measured outlines. |
| `side_view_overlay.jpg` | The measured outlines projected back onto the painting. |
| `side_view_data.json` | Dimensions and proportions. |

Redraw with `python analysis/leftbuilding/build_elevation.py` and then `python analysis/sideview/draw.py analysis/leftbuilding`.
