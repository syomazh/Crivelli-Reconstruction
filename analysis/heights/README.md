# Task VI: heights of the figures and of the observer

Prompt 25 asked for a comparison of the heights of the figures in the painting, for the height of the observer, and for one line on which they all stand to scale. The unit is one square tile of the pavement. Everything is read from the image in this repository, with the camera of Task I and the positions of the floor plan (Task II).

![All figures on one line](height_comparison.jpg)

## Result

- **The observer's eye is 4.19 tiles above the pavement** (4.15 to 4.23). This is measured: it is the height of the horizon in tiles (Task I).
- **The observer is about 4.55 tiles tall** (4.5 to 4.6). The picture gives the eye, not the top of the head. The 0.36 above the eye comes from the way this painter draws standing people: eye to chin goes 14.3 times into the height of the eye, and the head rises 1.23 of these lengths above the eye.
- **One figure is the observer's size to within 1 per cent: the man in brown on the far pavement (8).** He stands on the same floor, his eye is at 4.17, and he is 4.58 tall with his cap.
- **The three main figures are equally high on their knees:** angel 3.28, bishop 3.27 to the tip of his mitre, Virgin 3.17 above the floor of her room. Standing they would be about 4.0 to 4.3 tall, a little smaller than the observer.
- **Figures grow with distance.** Up to the far pavement they are the observer's size or smaller (for the friars and the man in red this is an assumption, choice 5). The man on the platform is 1.20 times the observer, and the five people behind the gate are 1.46 to 1.65 times the observer if the ground there is level with the platform.

## Heights

Distance is from the observer's eye. "Times observer" compares with 4.55. The range says how far the height can go with the uncertainty of the depth and of the readings; for 12 to 16 its lower end is the least the figure can be (choice 7).

| No. | Figure | Distance | Height | Range | Eye height | Times observer | How sure |
| --- | --- | ---: | ---: | --- | ---: | ---: | --- |
|  | **Observer** | 0 | **4.55** | 4.48-4.63 | **4.19** | 1.00 | eye measured, top of the head derived |
| 1 | Angel, kneeling | 7 | 3.28 | 3.26-3.29 | 2.95 | 0.72 | good |
| 2 | Bishop saint, kneeling | 8 | 3.27 | 3.26-3.30 | 2.76 | 0.72 | good |
| 3 | The Virgin, kneeling | 7 | 3.17 | 3.11-3.22 | 2.76 | 0.70 | fair: depth ±0.4 |
| 4 | Child | 11 | 1.77 | 1.75-1.81 | 1.51 | 0.39 | good |
| 5 | First friar | 12 | 4.57 | 4.17-5.07 | 4.20 | 1.00 | assumed depth |
| 6 | Man in red | 12 | 4.57 | 3.98-4.84 | 4.22 | 1.01 | assumed depth |
| 7 | Second friar | 13 | 4.65 | 3.97-4.83 | 4.37 | 1.02 | assumed depth |
| 8 | Man in brown | 26 | 4.58 | 4.57-4.60 | 4.17 | 1.01 | good: feet and floor seen |
| 9 | Man in gold | 37 | 5.45 | 5.30-5.62 | 5.05 | 1.20 | good: feet seen |
| 10 | Man in black | 39 | 5.22 | 4.86-5.83 | 4.76 | 1.15 | assumed deck |
| 11 | Bare-headed man | 39 | 4.40 | 4.05-4.99 | 4.06 | 0.97 | assumed deck; he leans |
| 12 | Woman in blue | 72 | 6.65 | 5.16-6.98 | 6.14 | 1.46 | assumed ground |
| 13 | Figure in red hood | 88 | 7.17 | 4.52-7.42 | 6.74 | 1.58 | assumed ground, feet hidden |
| 14 | Man in green | 115 | 7.51 | 3.64-7.85 | 6.80 | 1.65 | assumed ground |
| 15 | Man in cloak | 107 | 7.46 | 3.88-7.87 | not seen | 1.64 | assumed ground |
| 16 | Woman with vessel | 88 | 6.94 | 4.37-7.24 | 6.43 | 1.53 | assumed ground |

Heights are measured from the floor each figure is on, to the top of the head with its cap, hood, veil or mitre. Halos, the angel's plume, the raised hand of 9 and the vessel of 16 are left out (with the vessel, 16 reaches about 8.1).

## How it is measured

With the eye 4.19 above the pavement and 2269 px as the distance of the picture (Task I), a point painted at height y, at the distance Ze, is

    H = 4.19 + (2291 − y) · Ze / 2269

tiles above the pavement. The height of a figure is the H of its top less the H of its floor. For a figure whose feet are seen the distance drops out:

    height = (4.19 − floor) · (y foot − y top) / (y foot − 2291)

In words: the horizon is the observer's eye level. It cuts every figure on the same floor at 4.19 tiles above that floor, so the part of the figure below the horizon is the ruler for the whole. The man in brown has 0.91 of his height below the horizon, so his eyes are on it. The man on the platform has only 0.49 below it, though his floor is only 1.5 up: that is what makes him large.

- `readings.py` holds the pixels read for each figure (top, eye, chin, foot) and its outline, traced by hand on enlargements.
- `heights.py` computes the heights (`heights.json`) and draws the line-up. Each figure is cut from the painting along its outline, which may move by 2 to 5 px to the nearest painted edge, and is enlarged by its own distance, so that all stand at 118 px to a tile.

## Choices made where the picture does not settle it

1. **The observer stands on the pavement.** The picture only gives the height of the eye over the pavement. If the floor in front of the ledge were lower or higher, the observer would be taller or shorter by that much.
2. **The observer's height above the eye** is taken from the painted people: four standing figures for the length from eye to chin (13.4 to 15.0 in the eye's height), and three with only hair or a thin veil for the top of the head (1.18 to 1.27).
3. **The observer is drawn as a plain shape.** Only the heights of the eye and of the head mean anything.
4. **Kneeling figures.** Their standing height is an estimate from two routes. The first is the length of the face, as for the observer: angel 4.00, bishop 3.85. The second is that a body upright on its knees is about 0.74 of its standing height: angel 4.43, bishop 4.14 (without the mitre), Virgin 4.28. The share 0.74 is a general proportion of the human body and is **not read in the picture**. The figure on the sheet is the mean of the two; the Virgin has only the second, because her face is bowed.
5. **The friars and the man in red (5 to 7).** Their feet are hidden. The plan placed 5 and 6 by assuming that their eyes are 4.2 above the landing, so **that they come out the observer's size is the assumption, not a finding**. Anywhere on the landing they would be between 4.0 and 5.1 tall.
6. **The two men on the terrace (10, 11).** Their feet are hidden, and the deck is taken at the top of the cornice below them (H 18.2), one tile behind the parapet. A deck half a tile higher would make them half a tile smaller.
7. **The five behind the gate (12 to 16).** The ground they stand on is assumed level with the platform (1.5). They are drawn at the height this gives. If the ground rises, they are nearer and smaller. The least they can be is their height right behind the platform's back edge, the lower red mark: 5.16, 4.52, 3.64, 3.88 and 4.37.

## Observations

**Consistent**

- The man in brown and the observer: same floor, same eye level (4.17 and 4.19).
- The three kneeling figures: 3.17 to 3.28, although they are at three depths and on two floors.
- The proportions: eye to chin goes 13.4 to 15.0 times into the eye's height for figures from 26 to 115 tiles away. The painter kept the build of his figures and changed their size as a whole.

**Inconsistent**

- **Size grows with distance** beyond the far pavement: 4.58 at 26 tiles, 5.45 at 37, 6.65 to 7.5 behind the gate. In the picture these people do get smaller, but not as fast as the floor under them.
- **No single ground behind the gate makes them all the observer's size.** It would have to lie at 2.35 under the woman in blue and at 2.4 to 2.6 under the others. The woman in blue would then stand at depth 43, inside the passage of the gate, where the floor is known to be at 1.5. She is taller than the observer wherever she is put (at least 5.16).
- **The child** is 0.39 of the observer, and its head is a fifth of its height (the man in brown's, with his cap, is a sixth).

**Ambiguous**

- The heights of 5, 6, 7, 10 and 11, whose feet are hidden, and of 12 to 16, whose ground is not known (choices 5 to 7).
- How tall the kneeling figures are when they stand (3.6 to 4.6 over both routes).

## Check

A subagent read the same points on the painting without seeing these readings (`verification/blind_readings.md`). All sixteen tops agree within 3 px. The heights it computed:

| Figure | Here | Blind | | Figure | Here | Blind |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| 1 Angel | 3.28 | 3.28 | | 12 Woman in blue | 6.65 | 6.60 |
| 2 Bishop | 3.27 | 3.28 | | 13 Red hood | 7.17 | 7.28 |
| 3 Virgin | 3.17 | 3.17 | | 14 Man in green | 7.51 | 7.47 |
| 8 Man in brown | 4.58 | 4.60 | | 15 Man in cloak | 7.46 | 7.34 |
| 9 Man in gold | 5.45 | 5.40 | | 16 Woman with vessel | 6.94 | 6.80 |

The check corrected two of my readings. The foot of 13 was 10 px too low (2370, now 2360): the ground shows under the green hem. The foot of 16 is now the middle of the one shoe that is seen (2360, was 2357). Behind the gate one pixel at the foot is 0.05 to 0.1 tile of height, so the second decimal means little there. The checker also noted that the hoods of 5 and 7 are cut off or hidden at the top, so both men may be a little taller.

The heights of 5, 6, 7, 10 and 11 and the estimates of standing height were not checked independently, because they rest on assumptions and not on readings.

The floor plan (Task II) still has the earlier feet of 13, 15 and 16. With the new ones their depths on level ground are 83, 101 and 83 instead of 71, 109 and 87. Those depths are marked as weak there, and the plan was not redrawn for this.

## Files

| File | What it is |
| --- | --- |
| `height_comparison.jpg` | The line-up: all sixteen figures and the observer on one line, one scale. |
| `heights.json` | Heights, ranges, eye heights, the observer, the proportions, the readings. |
| `verification/blind_readings.md` | The blind reading by a subagent, as it came. |
| `readings.py` | The pixels read for each figure, and the outlines. |
| `heights.py` | Computes and draws. `python analysis/heights/heights.py` (a few seconds; numpy, scipy, Pillow). |
