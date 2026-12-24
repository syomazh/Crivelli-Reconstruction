# Task VII: the painting as a 3D model

Prompt 27 asked for a 3D model of the painting, based on the earlier findings: faithful to how the painting looks, and true to what was measured. The owner chose the form (Prompt 27): a page for the browser and a Blender file; clean materials in the painting's colours instead of the painted surface; the people as flat cut-outs from the painting; what the painting does not show filled in, but plain grey, so that it can be told apart and switched off.

![Left the painting, right the model from the observer's eye](view_observer.jpg)

*Left the painting, right the model seen from the observer's place.*

## How to open it

- **In the browser:** download `model.html` and open it with a double click. It needs an internet connection for the 3D library (three.js). It opens where the viewer of the painting stands. A slider lays the painting over the model. Click any part to read what it is, how big it is in tiles, how sure that is and where it was measured. There are ten viewpoints, a walking mode, and a tool that measures between two points.
- **In Blender (4.5 or later):** `crivelli_model.blend`. One Blender unit is one pavement tile; X runs to the right, Y into depth, Z up, with the origin on the first row of tiles in front of the observer. The camera "Observer's eye" is the camera of Task I. The parts lie in the collections Ground, House, Room, Left building, Gate, Beyond, Figures, Light, Observer and Assumed; switch off "Assumed" to see only what is painted. Each object carries its label, size, source and certainty as custom properties.
- **For other programs:** `model.glb`.

## What it is made of

| Part | Where its shape comes from | What it looks like |
| --- | --- | --- |
| House, street side | side view of Task III, part by part; above the bed moulding its section is carried round the corner for the front | ashlar with the 35 measured courses, drawn anew; quoins as measured |
| House front, room, loggia | floor plan (Task II); details read on the painting for this model | clean stone, marble, wood; coffers drawn after the painted ones |
| Left building | side view of Task V, part by part | brick with the 47 measured courses, ashlar with the 28 |
| Pavement, far steps, gate, wall behind it | floor plan (Task II); gate details read for this model | tiles 1 x 1; brown marble, brick |
| People (16) | places from the plan, sizes from Task VI | cut from the painting |
| Birds, peacock, plants, carpets, curtain, cushions, books, winged heads, things on the shelf | places from the plan or read for this model | cut from the painting |
| Friezes, capitals, pilasters, carved reveal, front of the desk, arch band, roundel, inscription | their places as above | taken from where the painting shows them square-on, evened out in brightness, repeated where they run on |
| Observer | Task I and Task VI | a blue shape, eye 4.19, about 4.55 tall |

193 parts, of which 43 are grey: assumed. The line between the two is drawn strictly: a surface has a material only as far as the painting shows it from the observer's place. That is why the floor and the ceiling of the room, or the ground behind the gate, are wedges that open toward the back.

![The model without the assumed parts](view_painted_parts.jpg)

*Everything the painting shows, and nothing else. The blue figure is the observer.*

## How true it is

- **To the findings.** `check_sizes.py` compares 42 sizes of the finished model with the data of the earlier tasks (walls, cornices, stair, gate, room, the observer and the heights of all sixteen figures). They agree to 0.001 tile.
- **To the painting.** `check_model.py` looks at the model from the observer's eye and measures how far its edges lie from the nearest painted edge. At 22,169 points the median distance is 1.2 pixels of the painting (which is 2,939 pixels wide); 64 per cent lie within 2 pixels and 85 per cent within 4. This check is not sharp by itself, because the painting is full of edges: the same lines moved 20 pixels aside still find some edge at 2.8 pixels (39 and 60 per cent). The left building fits best (0.8), the room worst (2.2). Least exact are the coffers of the room (4.8), the corner stones of the tower (4.2), the right pier of the gate (3.8), the ledge (3.7), the vault of the passage (3.6) and the edge of the front wall left of the doorway (3.5).
- **By eye.** With the slider at the middle, the large lines of painting and model fall together. Small differences remain where the numbers above say so, and at the upper egg-and-dart moulding of the front, which is painted about 0.04 lower than on the street side.
- **By someone else.** A subagent that had not built the model compared it with the painting and the data and found 20 faults. They were corrected; report and corrections are in `verification/check.md`. It was not asked to check the corrected model again.

![The painting, with the edges of the model in red](model_check.jpg)

*The painting, with the edges of the model in red.*

## Choices

1. **The house stands upright.** It leans by 0.34 degrees in the painting (Task III). In the page it leans as painted while you stand at the observer's place, so that it falls on the painting, and stands upright as soon as you step into the scene. In the Blender file it is upright.
2. **People and things are flat** and stand square to the observer's view, each at its own depth. Cloth that lies nearer than the figure (the angel's train, the hems of the bishop and the Virgin) is laid on the floor. The loggia's carpet is bent over the parapet and the slab.
3. **The bowl and the jug on the loggia are cut-outs too.** Made round, they come out stretched from the observer's place, as every round thing near the edge of a wide view does. The painter drew them without that stretching.
4. **The people behind the gate** stand on level ground, 72 to 115 tiles from the observer, and are therefore 6.65 to 7.5 tall (Task VI). Walk through the gate to see it.
5. **Where the plan gives two readings,** the model takes the first: back wall of the room at 7.4 (not 4.2), loggia 3.35 deep (not 5.0), stone front of the left building at X −4.2.
6. **Even where the painter was uneven.** The joints of the far pavement and the coffers of the loggia shrink irregularly in the painting; in the model they are even.
7. **The side arch, the tower and the wall behind the gate** are of low certainty. The tower's windows and the wall's bricks are simplified.
8. **Light.** The sun comes from the front left at 46 degrees in plan and 30 degrees down, the median of five painted shadows, which range from 31 to 60 degrees in plan (Task II). The left building and the gate throw no shadow in the model: see below. A weak light without shadows is added, because the painter shows rooms and shaded walls more evenly lit than one sun would leave them. The cut-outs bring their painted light and shade with them.
9. **Left out or simplified:** the goldfinch in the cage; the weeds and the white drips on the far wall; the tool marks and pits of the stone; the gold strokes in the sky and round the ring (ten fine rays stand for them); the string of the cage; the loops that hold the long pole; the plant in the window is made from the bush on the terrace.

## What the model shows that the drawings did not

![The street from above the angel](view_street.jpg)

![The room of the Virgin](view_room.jpg)

- **The golden ray cannot reach its hole.** The hole is in the frieze, under a cornice slab that stands 0.68 out. The ray comes down so steeply that it has to pass through the slab, wherever on its line of sight the ring of cloud hangs, and also if the ray were straight all the way to the Virgin. In the model it goes into the slab and comes out below. In the painting it is simply drawn over the slab. The independent check computed this again and came to the same result.
- **Round things are drawn without edge stretching** (choice 3): the painter used one vanishing point for the buildings, but drew objects as they look when one turns to them.
- **The street lies in full light although the left building stands before the sun.** With the light as the painted shadows give it, that building would shade almost the whole street and the foot of the house. The painter shows both sunlit. So does the model: the left building and the gate are made to throw no shadow.
- **How little is shown.** Without the grey parts, the house is two walls and a room, the left building one wall and a stair.

## Files

| File | What it is |
| --- | --- |
| `model.html` | The model as a page for the browser. |
| `crivelli_model.blend`, `model.glb` | The model for Blender and for other programs. |
| `view_observer.jpg`, `view_street.jpg`, `view_room.jpg`, `view_painted_parts.jpg` | Pictures of the model; the last one without the assumed parts. |
| `prepare.py`, `cutouts.py` | Draw the materials, take ornament and cut-outs from the painting (20 seconds). They write `scene.json` and the folder `textures`, which is not kept in git. |
| `build_blender.py` | Builds the model (20 seconds). |
| `viewer_template.html`, `make_viewer.py` | The page before the model is put into it, and the script that does that. |
| `render.py` | Pictures from Blender. |
| `check_sizes.py`, `size_check.json`; `check_model.py`, `model_check.json`, `model_check.jpg` | The two checks. |
| `verification/check.md` | The independent check and what was done about it. |

To build it again, from the repository root:

    python analysis/model3d/prepare.py
    blender -b --factory-startup -P analysis/model3d/build_blender.py
    python analysis/model3d/make_viewer.py

It needs Blender 4.5, and Python with numpy, scipy and Pillow.
