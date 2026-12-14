# Unfinished work

Work that was started and then stopped or cut short, so that it can be picked up later. The owner asked for this list in Prompt 18. Add to it when something is set aside, and delete an item when it is done.

## Task V: side view of the left building (`analysis/leftbuilding/`)

Prompt 18 cut this task down to the structure. What exists is a structure-only drawing: outlines, levels, openings and projections, read by the main session alone on straightened views. Still to do:

1. **Survey by subagents.** A survey with three subagents (stair block; stone front; dovecote storey and far end) was started and stopped after about nine minutes, before any report was written. Nothing of it is in the repository. The workflow script with the three zone briefs is kept in `analysis/leftbuilding/survey_workflow.js` (local paths replaced by `<repo>` and `<scratch>`), so the survey can be started again as it was.
2. **Independent check.** None was made. The only check is the overlay (`side_view_overlay.jpg`), looked at once by the main session.
3. **Ornament and surface**, none of it measured or drawn:
   - brickwork of the stair block (course height, bond) and the stone step ends that show in the brick face;
   - ashlar of the stone front (course heights, block lengths), quoins at the far corner;
   - the mouldings of the two cornices (only the springing line and the front top edge are measured), the two red bands;
   - the two sunk bays of the upper storey: the lighter panel inside each, its frame, how deep it is sunk, whether it is a window, a niche or a panel;
   - the parapet: base course, frame of the marbled panel, section of the coping;
   - the window in the brick face: its bars or spikes;
   - the dovecote storey: frames of the holes, corner board, roof (pitch, tiles, overhang), the three poles with the doves.
4. **People.** The child, the two friars and the man in red on the landing are only named on the drawing, not drawn. Task II found that the man in red does not fit on the landing (he would need to stand at depth 8.2, past its end at 7.1); this was not looked at again.
5. **Things read roughly or taken over without a check:**
   - the plane of the stone front, X = -4.2, is the choice of Task II (the picture bounds it between -3.9 and -4.6); every depth and height on that wall scales with it. Nothing new was looked for that could fix it;
   - the dovecote storey is drawn in the plane of the stone front. Whether it is flush, set back or further out was not checked, and its front face (depth 11.82) and width in X were not measured;
   - the opening under the stair: only its jambs were read; its head is hidden by the angel's wing (height 2.1 taken from Task II) and its form (flat or arched) was not read;
   - the two bays of the upper storey come out unequal (2.11 and 2.63 wide, or 3.09 if bay 2 runs to the face of the far pier); the strip between 13.17 and 13.63 is read as the side of the far pier but this is one reading on one view;
   - the far end of the parapet's coping (7.5 to 7.9) and how far it stands out (0.1 assumed);
   - the foot of the stone front was not read (it is drawn at the pavement level);
   - what the angel's wings hide of the brick face is not marked on the drawing;
   - the tops of both cornices are never seen (they are above the eye), so the section draws them square.
6. **Write-up.** `analysis/leftbuilding/README.md` is short. A full report in the manner of `analysis/sideview/README.md` (part by part, choices, consistent / inconsistent / ambiguous) waits for the survey and the check.

## Task III: side view of the house (`analysis/sideview/`)

The drawing and the write-up are finished and pushed. The independent check was stopped half way:

1. **Two of the four checks finished** and are saved as they came, in `analysis/sideview/verification/`: `code-data.json` (27 findings) and `completeness.json` (24 findings). **Nothing from them has been looked at critically or folded into the drawing, the data or the README.** No finding changes a headline dimension according to the reports themselves. The findings they rank highest:
   - `wall_end_impost` is drawn upside down (data, `build_elevation.py`);
   - the rule masonry is drawn through the far quoins and 0.2 tile past the far corner;
   - the frieze is taken 0.062 out from the wall; the checker reads 0.02 to 0.035, which would move the hole of the golden ray by about 0.1 tile;
   - the relief on the parapet panel is drawn as a box 0.08 by 0.18 but is painted about 0.5 long and cut off by the slab;
   - the pole across the house front, whose end overhangs the street, is missing from the near-end outline;
   - the foot of the street door is hidden by the town model in the painting but drawn solid;
   - the red-brown course under the window sill is drawn to depth 2.82, painted to about 3.12;
   - the painting sheet leaves out five edge lines and the upper window openings (`draw.py`, the filter in `painting_view`);
   - several "close to" proportions do not hold within 2 per cent (1 : 5 is 5 per cent off).
2. **Two checks were stopped before they reported** and left nothing usable: the blind re-measurement of the main dimensions, and the check of the inconsistency claims of the README. They would have to be run again.
3. **A known error that is still in the drawing:** the "camera as is" column on the sheet and in `side_view_data.json` gives the roof top as 18.11; the consistent figure is about 17.4 (the README already says 17.4). The same column should drop its values for the slab top (7.25) and the pole (10.14), and gain "far corner depth at the top of the upper wall 11.99". The change belongs in `build_elevation.py` (`as_is`).
4. The README's section "Independent check" says where this stands and points here.

## Other

- No Task IV has been given; the owner went from III to V.
