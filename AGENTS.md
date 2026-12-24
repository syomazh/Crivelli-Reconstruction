# Agent instructions for Crivelli-Reconstruction

These instructions are for every AI agent that works in this repository (Claude Code, Codex, Cursor and others). `CLAUDE.md` imports this file, so there is one set of rules.

## Project

Reconstruction work based on Carlo Crivelli's *The Annunciation, with Saint Emidius* (1486, National Gallery, London). The source image is in the repository root. The owner works on the project together with AI agents.

The goals and the approach are not written down yet. Take them from the owner's prompts and do not guess. When the owner states them, add them to this section.

What the owner has stated so far:

- **Image only (Prompt 3).** All analysis of the painting must be based solely on the image in this repository. Do not consult other sources, published analyses or earlier work on the painting, and do not bring in outside knowledge of it. Say so when a conclusion needs an assumption that the image cannot settle.
- **Task I, linear perspective (Prompt 3).** Find the main elements, the grid of construction, the vanishing points and the horizon; draw them on the painting; report consistent and inconsistent elements and every choice the picture does not settle. The work is in `analysis/perspective/`.
- **Task II, floor plan (Prompt 10).** From the geometry in the painting, draw a top-view floor plan in units of one floor tile, with true distances and the positions of buildings, elements, people and the light source in the sky; state every choice made from ambiguity; summarize ambiguity, consistency and inconsistency. The work is in `analysis/floorplan/`. The owner stopped it once (Prompt 10) and had it continued (Prompt 14): the summary is written and an independent check is folded in.
- **Task III, side view (Prompt 15).** Draw the side view of the building with the Virgin's room: accurate distances and proportions, decorative elements and windows reproduced, everything in floor-tile units; report inconsistency, ambiguity and consistency. The work is in `analysis/sideview/`. The side view is read as the street side of the house (the wall that runs into depth), seen square-on.
- **Side views are drawn as seen from the street (Prompt 16).** The owner pointed out that the first side view of the house was mirrored. A side view shows a wall as a person standing in the street sees it: for the house (at the right of the painting) the front is at the right and depth runs to the left; for the left building the near end is at the left and depth runs to the right.
- **Task V, side view of the left building (Prompt 17).** The same kind of drawing for the building at the left of the painting, the one with the outside stair and the man in red: its street side seen square-on, in floor-tile units, done like the house. The work is in `analysis/leftbuilding/`. (The owner numbered it V; no Task IV has been given.)
- **Task VI, heights of the figures (Prompt 25).** Compare the heights of the figures in the painting, give the observer's height in tiles, and show them all on one line at one scale with unit measures. The work is in `analysis/heights/`.
- **Task VII, 3D model of the painting (Prompt 27).** Based on the earlier findings, faithful to how the painting looks and true to what was measured. The owner chose: a browser page and a Blender file; clean materials in the painting's colours for the buildings; the people as flat cut-outs from the painting; parts the painting does not show filled in, but marked (plain grey, can be switched off). The work is in `analysis/model3d/`.
- **Structure first, cheaply; unfinished work is written down (Prompt 18).** The owner asked to leave ornament aside for now, get the structure of the left building done cheaply, and write down whatever was stopped so that it can be picked up later. That list is `TODO.md` in the repository root. Keep it current: add what you set aside, remove what is done. Do not start large surveys or checks with many subagents unless the owner asks for them.

## Standing rules

The owner wants this repository to hold a complete record of the AI collaboration. At the end of every turn (one owner prompt plus your whole response to it) three things must be true:

1. The prompt is in `logs/prompts.md`.
2. What you did is in `logs/actions.md`.
3. Everything is committed and pushed to GitHub.

This applies to every turn, including one where you only answered a question.

### 1. Prompt log: `logs/prompts.md`

- In Claude Code this is automatic. A `UserPromptSubmit` hook (`.claude/settings.json` runs `.claude/hooks/log-prompt.js`) appends each prompt verbatim and adds a note to your context that starts with `[prompt-log]` and gives the prompt's number, for example "Prompt 12".
- If you received no `[prompt-log]` note, or the note is a warning, log the prompt yourself before doing anything else. This is the normal case for tools without Claude Code hooks, and for a Claude Code session started in a subfolder. Write the prompt, exactly as given, to a temporary file outside the repository, then run:

  ```
  node .claude/hooks/log-prompt.js --manual --file <that file> --via "<your tool and model>"
  ```

  It prints the number it assigned.
- Never edit, reorder or delete existing entries. The one exception is replacing a secret with `[REDACTED SECRET]` (see Privacy).

### 2. Action log: `logs/actions.md`

Append one entry per prompt at the end of the file, before the last commit of the turn. Use this format:

```markdown
## Prompt 12 — Short title of what was done

- **When / who:** 2026-12-14 10:00 -06:00 · Claude Fable 5.2 (Claude Code desktop) · session `1a2b3c4d`
- **Took:** 14 min (prompt arrived 10:00:05, entry written 10:14).
- **Asked:** One-sentence paraphrase of the request.
- **Did:**
  - Each meaningful step in order: what you did and why.
- **Files:** `path/one` (new), `path/two` (changed), `old/path` (deleted).
- **Result:** What now exists or works, how you checked it, and anything unfinished, failed or assumed.
```

- The heading must start with `## Prompt N`, with the number from the prompt log. The hook looks for it and tells the next agent about prompts that have no entry.
- **Took** is the wall-clock time of the turn, from the moment the prompt arrived to the moment you write the entry (the owner asked for this line in Prompt 12). Take the start from the prompt's heading in `logs/prompts.md` and the end from the system clock (run `date`). Do not estimate either. Give whole minutes, or "under 1 min". If you handle two prompts together, give each its own figure from its own arrival time and say that the two overlap. A note added later to a past entry gives the time that addition took.
- Under **Did**, record: file changes; commands with side effects (installs, downloads, pushes, anything sent to an outside service); research and its sources; work handed to subagents or other models, with what you asked and how you checked the result; decisions and assumptions you made for the owner; errors and dead ends that changed the approach. Leave out routine reads and searches.
- Write it so that a reader without the chat transcript can tell what happened and why. Report failures and skipped steps as plainly as successes.
- In a long task, start the entry early and extend it before each intermediate commit.
- If you handle two prompts together, give each its own heading. The second can say "Handled with Prompt N."
- The file is append-only. Correct a past entry by adding a note, not by rewriting it.

### 3. Commit and push

- Commit and push at the end of every turn. In a long task, also commit and push after each meaningful step, such as a working feature, a finished document, or the point before a risky change. Do not leave work uncommitted between turns.
- Work on `main` and push to `origin`, unless the owner asks for a branch or a pull request. If your session runs in its own worktree or branch, commit and push that branch and tell the owner.
- Stage the files you changed plus `logs/`. If the working tree holds changes you did not make, leave them alone and tell the owner.
- Commit message: a short imperative subject, an optional body, then the trailer line `Prompt: N` with the prompt number. Add the co-author trailer your tool normally adds.
- If the push is rejected because the remote has new commits, run `git pull --rebase` and push again. Never force-push, never rewrite commits that are already pushed, and never skip git hooks.
- If the push fails for another reason (offline, authentication), say so in your reply and in the action log, and push at the start of the next turn.

## Privacy

This repository is public on GitHub, and so are both logs.

- Never write passwords, API keys, tokens or other secrets into any file here.
- The hook masks common key formats in the prompt log, but it cannot catch everything. If a prompt contains a secret or private personal data, replace it with `[REDACTED SECRET]` in `logs/prompts.md` before you commit, and tell the owner.
- Summarize command output and file contents in the action log. Do not paste them in bulk.

## Delegation and subagents

- When you hand work to another agent process that runs in this repository (a headless `claude -p` run, a worker script that runs another model, and similar), start the brief with the line `[DELEGATED by <you> for Prompt N]`. The hook then files the brief in the prompt log as a "Delegated brief" and does not count it as an owner prompt. Record the delegation in your action log entry, review the result yourself, and do the logging and committing yourself.
- If you are the delegated worker or a subagent (your task came from another agent, not from the owner), do only that task. Do not edit `logs/`, commit or push. Report back to the agent that started you.

## Repository layout

| Path | What it is |
| --- | --- |
| `README.md` | Project readme for people. |
| `TODO.md` | Work that was started and set aside, to be picked up later (Prompt 18). |
| `The_Annunciation,_with_Saint_Emidius_-_Carlo_Crivelli_-_National_Gallery.jpg` | Source image of the painting (5.9 MB). |
| `AGENTS.md`, `CLAUDE.md` | These instructions. `CLAUDE.md` imports `AGENTS.md` and adds Claude Code notes. |
| `logs/prompts.md` | Prompt log, written by the hook. |
| `logs/actions.md` | Action log, written by agents. |
| `.claude/settings.json`, `.claude/hooks/log-prompt.js` | The prompt-logging hook. It needs Node.js. |
| `analysis/heights/` | Task VI, heights of the figures and of the observer: `README.md` (findings), `readings.py` (pixels read for each figure, traced outlines), `heights.py` (computes and draws), `heights.json` (heights, ranges, the observer), `height_comparison.jpg` (the line-up), `verification/blind_readings.md` (independent reading). |
| `analysis/model3d/` | Task VII, the 3D model: `README.md` (what it is, choices, checks), `model.html` (browser page, everything inside except three.js), `crivelli_model.blend`, `model.glb`, `prepare.py` and `cutouts.py` (materials, ornament, cut-outs; they write `scene.json` and `textures/`, which git ignores), `build_blender.py` (builds the model), `viewer_template.html` and `make_viewer.py` (the page), `render.py` (pictures), `check_sizes.py` and `check_model.py` with their results, `view_*.jpg`, `verification/check.md` (the independent check and what was done about it). Rule for its surfaces: a material only where the painting shows the surface from the observer's place; everything else is `m_assumed` (grey) in the group Assumed. |
| `.claude/launch.json` | Serves `analysis/model3d/` at localhost:8765, to test the page in the app's browser pane (opened as a file there, the page cannot load three.js). |
| `.gitattributes` | Keeps the logs LF and merges parallel appends to them. |
| `analysis/perspective/` | Task I, linear perspective: `README.md` (findings), `measure.py`, `check_floor.py`, `check_ceiling.py` and `draw.py` (scripts), `measurements.json`, `lines.csv`, `floor_check.json` and `ceiling_check.json` (measured numbers), `blind_measurements.json` and `blind_viewer_and_ceiling.json` (independent blind checks by subagents), `perspective_diagram.jpg`, `vp_detail.jpg`, `floor_check.jpg`, `viewer_position.jpg` and `ceiling_check.jpg` (diagrams). |
| `analysis/floorplan/` | Task II, floor plan: `README.md` (findings), `plan.py` (script), `survey.json` (readings: points on the painting and the surface each lies on, and the parts taken over from the side views), `update_from_side_views.py` (takes them over), `plan_data.json` (computed positions, people, distances, light), `floor_plan.jpg` (the plan), `survey_overlay.jpg` (the plan projected back onto the painting), `survey_reports/` (the six zone reports of the survey subagents), `verification/` (the four reports of the independent check). |
| `analysis/sideview/` | Task III, side view of the house: `README.md` (findings), `check_lean.py` (how far painted verticals lean) and `lean_check.json`, `elev.py` (the camera with the lean of the house; redraws any plane of the painting as a true side view), `elevation.json` (the measured parts, in tiles), `build_elevation.py` (assembles it from the survey reports and the decisions taken), `draw.py` (draws the sheets), `side_view.jpg` (the measured drawing), `side_view_painting.jpg` (the painting redrawn as a side view), `side_view_overlay.jpg` (the drawing projected back onto the painting), `side_view_data.json` (dimensions and proportions), `survey_reports/` (the zone reports of the survey subagents), `verification/` (the reports of the independent check and `fixes.json`, what was done about each finding). |
| `analysis/leftbuilding/` | Task V, side view of the left building (stair block, stone front, dovecote storey): `README.md` (findings), `build_elevation.py` (assembles `elevation.json` from the survey reports and the decisions taken), `elevation.json` (the parts, in tiles), `side_view.jpg`, `side_view_painting.jpg`, `side_view_overlay.jpg` and `side_view_data.json` (drawn by `analysis/sideview/draw.py`), `check_edges.py` and `edge_check.json` (distance of every drawn line from the painted edges), `survey_reports/` (the zone reports of the survey subagents), `verification/` (the reports of the independent checks and `fixes.json`), `survey_workflow.js` (the first survey script, kept for reference). |

## Commands

- `python analysis/perspective/measure.py` measures the perspective from the image (about 2.5 minutes). `python analysis/perspective/check_floor.py` measures the pavement joints, tile corners and diagonals and the viewer's position in tiles (about 10 seconds; it reads the vanishing point from `measurements.json`). `python analysis/perspective/check_ceiling.py` measures the ceiling of the Virgin's room (a few seconds; it reads the output of the first two). `python analysis/perspective/draw.py` redraws the five diagrams from the output of all three. Run them in that order. All need Python 3 with numpy, scipy and Pillow.
- `python analysis/floorplan/update_from_side_views.py` puts the numbers of the two side views into `survey.json` (run it after a side view has changed). `python analysis/floorplan/plan.py` places the points of `survey.json` with the camera of Task I and redraws `floor_plan.jpg` and `survey_overlay.jpg` (a few seconds). It needs numpy and Pillow.
- `python analysis/sideview/check_lean.py` measures the lean of painted verticals (about 10 seconds). `python analysis/sideview/build_elevation.py` rewrites `elevation.json` from `survey_reports/` and the decisions written in the script (a second). `python analysis/sideview/draw.py` redraws the three side-view sheets and `side_view_data.json` from `elevation.json` (under a minute). Run them in that order. `python analysis/sideview/elev.py view OUT.jpg --z A B --h A B [--x X]` redraws a plane X of the painting as a side view with a tile grid; `elev.py px X Y` and `elev.py tile ZR H` convert between painting pixels and tiles on a plane. All need numpy, scipy and Pillow.
- `python analysis/leftbuilding/build_elevation.py` rewrites the left building's `elevation.json`; `python analysis/sideview/draw.py analysis/leftbuilding` redraws its three sheets (about a minute), and `python analysis/leftbuilding/check_edges.py` then checks the drawn lines against the painted edges (seconds) (`draw.py` takes the folder of the building as its argument and reads the camera settings, lean 0 for this building, from the data file). For this building pass `--lean 0` and the plane (`--x -2.84` for the brick face, `--x -4.2` for the stone front) to `elev.py`.
- `python analysis/heights/heights.py` computes the heights of the figures and redraws the line-up (a few seconds; numpy, scipy, Pillow).
- The 3D model, in this order: `python analysis/model3d/prepare.py` (20 seconds), `blender -b --factory-startup -P analysis/model3d/build_blender.py` (20 seconds), `python analysis/model3d/make_viewer.py`. Checks: `blender -b analysis/model3d/crivelli_model.blend -P analysis/model3d/check_sizes.py`; and `... -P analysis/model3d/render.py -- ID.png observer 100 lean id` followed by `python analysis/model3d/check_model.py ID.png`. Blender 4.5 is at `C:\Program Files\Blender Foundation\Blender 4.5\blender.exe`. It reads the data of Tasks II, III, V and VI, so build it again when those change.

## Housekeeping

- Ask the owner before committing a generated file larger than about 25 MB. GitHub rejects files over 100 MB, and this repository does not use Git LFS.
- Keep this file current. When the owner gives a standing instruction ("always", "never", "from now on"), or the project gains build, run or test commands, add it here in the same commit.
