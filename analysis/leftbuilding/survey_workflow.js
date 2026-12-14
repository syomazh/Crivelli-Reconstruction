// The survey of the left building that was started for Prompt 17 and stopped for Prompt 18 before it reported.
// Kept so that it can be run again (see TODO.md). Local paths are replaced by <repo> and <scratch>.
export const meta = {
  name: 'survey-left-building',
  description: 'Survey of the street side of the left building (stair block, stone front, dovecote storey) for its side view (Task V)',
  phases: [{ title: 'Survey', detail: 'three zones, read-only, image only' }],
}

const REPO = '<repo>'            // set to the repository's path before running
const SCRATCH = '<scratch>'      // set to a folder outside the repository before running

const COMMON = (zone) => `[DELEGATED by Claude Fable 5.2 (main session) for Prompt 17]

You are a survey subagent for the main session. Do only this task and report back.

Repository: ${REPO}
The painting is the JPG in the repository root (2996 x 4226 px; painted surface x 31..2970, y 17..4190).

Rules:
1. Image only. Base everything on the painting in this repository and on files of this repository. No web, no outside knowledge of the painting or its literature.
2. Read-only in the repository: do not create, edit or delete anything in it, do not touch logs/, do not commit or push. Put every scratch script and image in ${SCRATCH}\\survey\\${zone}\\ (create it).
3. Python 3 with numpy, scipy and Pillow only. Do not install anything.
4. Measure on pixels: crop and enlarge with Pillow, save into your scratch folder, open crops with the Read tool (keep each under about 1600 px on its long side; enlarge small areas 2-4 times). Prefer straightened views (below) for reading depths and heights.
5. Work efficiently: aim to finish in about 25 minutes and roughly 60 tool calls. Accuracy of the main outlines matters more than the number of small parts.

GOAL of the whole job: a measured SIDE VIEW (street elevation) of the building at the LEFT of the painting: the brick block with the outside stair and the landing where a child, two friars and a man in red stand, the stone-faced building behind and above it with its two cornices, and the dovecote storey on top. The side view looks at this building square-on from the street: depth Zr runs across (near end at the left, as a person in the street sees it), height H runs up, everything in units of one pavement tile.

Camera and coordinates (Tasks I and II of this project): vanishing point V = (791.1, 2291.0), focal length 2269 px, eye 4.19 tiles above the pavement and 5.953 tiles in front of row 0. Unit: one pavement tile. X to the right of the eye's axis (the left building has negative X), Zr depth from row 0, H height above the pavement. The verticals of this building are upright in the painting (lean 0.0002), so use the camera WITHOUT lean: always pass lean 0.
  python analysis/sideview/elev.py px 250 2600 --x -2.84 --lean 0        painting pixel -> (Zr, H) on the plane X
  python analysis/sideview/elev.py tile 5.14 4.99 --x -2.84 --lean 0     (Zr, H) on the plane X -> painting pixel
  python analysis/sideview/elev.py view OUT.jpg --x -2.84 --lean 0 --z 2 8.5 --h -0.5 9 --ppt 150 --grid 0.5     the plane X redrawn as a true side view with a tile grid (write OUT into your scratch folder)
or in your own script: sys.path.insert(0, r'${REPO}\\analysis\\sideview'); import elev; elev.project(X, Zr, H, lean=0) -> (x, y); elev.on_wall(x, y, X0=-2.84, lean=0) -> (Zr, H); elev.on_frontal(x, y, Zr, lean=0) -> (X, H) for a face that faces the viewer at depth Zr; elev.rectify(z, h, ppt, X0, lean=0) -> image; elev.painting() -> the painting as an array.

What Task II (analysis/floorplan/README.md and survey_reports/left-side-buildings.json, which you may read) found, to be CHECKED not trusted:
- Brick stair block: its street face is the plane X = -2.84 (foot read at five points), seen from the picture's left edge (Zr 2.5 on that plane) to its far end at Zr 7.15. An outside stair climbs into depth along it (rise 0.37, going 0.48, top riser at Zr 5.14) to a landing at H 4.99 (Zr 5.14 to 7.15) with a parapet about 2.7 high on the street side. Opening under the stair Zr 3.57 to 5.23, about 2.1 high. Small barred window Zr 5.4 to 6.6, H 2.9 to 3.6.
- Stone front of the building behind: plane X = -4.2, a CHOICE (the picture bounds it between -3.9 and -4.6; its foot is hidden). Far corner at Zr 15.5. Cornices at about H 11.5 and 16.5. On that plane the picture's left edge is at Zr 6.6, so nothing nearer is shown; below the top of the stair block the stone wall is seen only beyond about Zr 13.4.
- Dovecote storey on top: white front face at about Zr 11.8, its side along the stone front to Zr 15.4, from H 18.5 to above 24 (cut by the picture's top edge). Three poles with doves.
A part that stands out from its wall toward the street by p lies on the plane X = wall X + p (toward the street is toward larger X here). Reading it on the wall plane gives wrong depths and heights: find p first (from a cut end or return at the far corner, or from a mitre), then read the part on its own plane. Everything on the stone front scales with its assumed X: say where a result depends on X = -4.2.

OUTPUT. Write your full report as JSON to ${SCRATCH}\\reports\\${zone}.json (create the folder) with these keys:
  zone, summary (5-10 sentences),
  elements: list of { id, name, kind (wall | band | moulding | frame | opening | sill | bar | pole | relief | pier | step | object | person | hidden | ground | outline), shape (rect: two opposite corners | polygon: closed outline | line: polyline | points), zh: [[Zr, H], ...] on the element's own plane, plane_X, seen (all | part | none), confidence (high | medium | low), note (how measured, range) },
  series: list of { id, what, values: [...], note } for repeated things (course joints, step edges, hole positions),
  section: for every moulding you measure, its profile as [[p, H], ...] (p = how far out from its wall), with how it was found,
  consistent, inconsistent, ambiguous: lists of plain sentences with numbers (what agrees, what contradicts perspective or itself, what the picture does not settle).
Then return the short structured result asked for (path of the file, counts, the main dimensions, the most important caveats).
`

const stair = COMMON('stair') + `
YOUR ZONE: the brick stair block, from the pavement to the top of the landing's parapet, on and around the plane X = -2.84 (Zr 2.5 to about 8.5, H 0 to 9).
Measure and return:
- The plane: check X of the brick face from its foot on the pavement grid (cross joints and the joints X = -3, -2), and the far end of the block (corner depth; is the far end face seen?).
- The stair in side view: every step you can see (top of each tread H, depth of each riser Zr), rise and going, whether the steps are stone slabs with their ends flush in the brick face or overhanging, the grey squares at the step ends (what they are), how many steps would reach the pavement and where the first riser would stand (outside the picture: mark as not seen). Give the stepped outline as one polyline.
- The landing: height, near and far end, and what closes it at the far end.
- The parapet with its pier: the stone pier/box on the street side (its street face with the marbled panel, its near end face that faces the viewer and how wide that face is in X, its base course and coping with their projections and the coping's overshoot at the far end). Give the street-face outline, the panel, the frame mouldings round the panel, the coping section.
- The opening under the stair: jambs, head (flat, arched or stepped), depth of the reveal, what is seen inside.
- The small window in the brick face: frame, opening, bars or spikes (count, shape).
- The brickwork: course height (count courses over a measured height), brick length, bond, joint colour; stone dressings (quoins, bands, the grey band low at the left edge), anything else on the face (rings, holes, cracks, plants).
- What stands in front and hides the face in the painting (the angel's wings): outline in (Zr, H) on the wall plane.
- The people on the landing as they would appear in a side view: the child, the two friars and the man in red. For each give a simple outline polygon (10-20 points) in (Zr, H) read on the vertical plane through where the figure stands (use X = -3.25 for the child and -3.2 for the others unless you find better; say what you used), with top-of-head height and how much of the figure the parapet hides. kind = person.
- Light and shadow on the block (cast shadows of steps, coping, pier) as inconsistent/consistent notes.`

const stone = COMMON('stone') + `
YOUR ZONE: the stone-faced building behind and above the stair block, from the pavement up to and including the main (upper) cornice, on and around the plane X = -4.2 (Zr 6.6 to 16, H 0 to about 19.5).
Measure and return:
- Evidence for the plane X of this wall: anything that fixes or bounds it better than -3.9 ... -4.6 (the far corner's foot, returns of the cornices at the far end, the landing's width, pavement joints seen beyond the corner). State the range you find and keep X = -4.2 for the numbers unless you can show it is wrong.
- The far corner (depth, upright or not, quoins), and what is seen of a far end face.
- The ashlar of the lower wall: course heights (list the bed joints over a measured height), block lengths, whether blocks lengthen with depth when measured in tiles, colour.
- The lower string course / cornice at about H 11.5 to 12.7 with the red band under it: its members, their heights and projections (section from its far end), where it starts and ends.
- The upper storey between the two cornices (about H 12.7 to 16): the grey-green ashlar piers and the tall orange-red panels between them. For each panel: near edge, far edge, foot, head, what it is (window with shutters, blind niche, recessed panel: describe the inner lighter panel and the side that looks like a reveal), how deep it is recessed. For each pier: edges and course joints. How many bays are seen, are they equal in tiles, and what would the bays hidden beyond the picture's left edge (Zr < 6.6) be if the rhythm continued.
- The red band above the upper storey and the main cornice (about H 16 to 19.5): its members, heights and projections; take the section from the cut end at the far corner (frontal plane at the far corner's depth: elev.on_frontal) and check it against the long edges, which must run to the vanishing point. Where does the picture's top edge cut each edge?
- What hides the wall in the painting: the stair block and its parapet (below about H 7.7 the wall is seen only beyond about Zr 13.4), the people on the landing (outline of the hidden area on the wall plane). Mark these as kind hidden.
- Anything else on this wall: rings, medallions, holes, inscriptions, cracks, plants, shadows cast by the cornices.`

const dove = COMMON('dovecote') + `
YOUR ZONE: the top storey above the main cornice of the stone building (the dovecote: a white wall with pigeon holes, three poles with doves and a tiled or boarded roof), about H 18 to above 26, and the building's upper far end.
Measure and return:
- Where the storey stands: the depth of its front face (the face that faces the viewer, with a hole and a dove; elev.on_frontal after you fix a depth from where that face meets a surface of known plane), the plane X of its side face along the street (is it flush with the stone front at X = -4.2, set back, or further out? use the junction with the top of the main cornice, the far corner, and parallax between its near and far vertical edges), its near and far corners in depth, its foot on the cornice and its top.
- The side face as it would appear in the side view: outline, every pigeon hole and window (position, size, frame), the brown boarded or tiled strip at its far end and top (what it is: roof edge, corner board, eaves), the roof (pitch, overhang, tiles) as far as seen, and where the picture's top edge (H = 4.19 + 1.0022 * (Zr + 5.953) on any plane, at the Zr of that plane) cuts it.
- The front face (it faces the viewer, so in the side view it is seen edge-on): its width in X and what is on it.
- The three poles: for each, height, the depth where it is fixed, how far it reaches over the street (X of its tip), thickness, and the doves on it (count). In the side view a pole that sticks out toward the street is seen end-on: give its position as a point, and its length as a note.
- The top of the main cornice where the storey stands on it (is there a terrace or ledge between the cornice edge and the storey's wall? how wide?).
- The upper far end of the whole left building: the far corner above the lower cornice, the cut ends of both cornices at the far corner (give the end sections as [p, H] if the stone zone's agent might miss them: the main cornice's end is at about painting pixel (400, 980)), and whether the brick tower that is seen just beyond (with stone quoins, around painting x 345-560) belongs to this building or stands further back (give its depth evidence).
- Everything depends on the assumed plane of the stone front (X = -4.2): say how each result would change for X = -3.9 and -4.6.`

const RESULT = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    n_elements: { type: 'number' },
    summary: { type: 'string' },
    main_dimensions: { type: 'array', items: { type: 'object', properties: { what: { type: 'string' }, value: { type: 'number' }, range: { type: 'string' }, plane_X: { type: 'number' } }, required: ['what', 'value'] } },
    caveats: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'summary', 'main_dimensions'],
}

phase('Survey')
const out = await parallel([
  () => agent(stair, { label: 'survey:stair-block', phase: 'Survey', schema: RESULT }),
  () => agent(stone, { label: 'survey:stone-front', phase: 'Survey', schema: RESULT }),
  () => agent(dove, { label: 'survey:dovecote', phase: 'Survey', schema: RESULT }),
])
return { stair: out[0], stone: out[1], dovecote: out[2] }
