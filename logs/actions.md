# Action log

What AI agents did in this repository, one entry per prompt, oldest first.
Prompt numbers refer to [prompts.md](prompts.md). The entry format and the rules are in [AGENTS.md](../AGENTS.md).
Commits carry a `Prompt: N` trailer, so `git log --grep "^Prompt: N$"` lists the commits made for a prompt.

## Prompt 1 — Set up the prompt log, the action log, agent instructions and the commit routine

- **When / who:** 2026-12-13 14:22 -06:00 · Claude Fable 5.2 (Claude Code desktop) · session `4b9a3f59`
- **Asked:** Keep a log in this repository of every prompt given to Claude, starting with this one, and a log of Claude's actions; commit and push to GitHub regularly; add instruction files for agents working on the project.
- **Did:**
  - Looked at the repository: a one-line `README.md` and the painting image, two commits on `main`, public on GitHub.
  - Looked up current Claude Code documentation with three research subagents (hook input and output, `AGENTS.md` and `CLAUDE.md` conventions, headless runs).
  - Wrote `.claude/hooks/log-prompt.js` and registered it as a `UserPromptSubmit` hook in `.claude/settings.json`. It appends each prompt verbatim to `logs/prompts.md`, numbers it, and tells the agent the number. It never blocks a prompt, masks common credential formats because the repository is public, files briefs that start with `[DELEGATED` separately from owner prompts, and skips automated harness events. It also tells the agent about earlier prompts with no action log entry and about uncommitted or unpushed work.
  - Wrote `AGENTS.md` as the single set of rules (prompt log, action log, commit and push, privacy, delegation) and `CLAUDE.md`, which imports it and adds Claude Code notes. Added a section to `README.md` that points to the logs.
  - Added `.gitattributes` (logs stay LF, parallel appends merge) and `.gitignore` (personal Claude Code settings and worktrees).
  - Logged Prompt 1 with the hook's manual mode, using the text and time from the session transcript, because the hook did not exist yet when the prompt was sent.
  - Tested the hook with 66 scripted checks in a scratch folder (numbering, tricky Markdown, Unicode, failures, secrets, manual mode, parallel prompts).
  - Tested end to end with real headless Claude Code processes, started with the owner's worker script and running the DeepSeek V4.1 Flash and Kimi K3.1 Pro models: several runs in scratch copies and one run in this repository. The run here is the "Delegated brief" entry in the prompt log. It confirmed that the hook fires, that its note reaches the agent, and that `CLAUDE.md` loads `AGENTS.md` through the import.
  - Started an independent review of the setup with subagents, then stopped it before it finished when the owner said the task was taking too long (Prompt 2). No review findings were applied.
  - Decided to commit directly to `main`, because the existing history is on `main` and the owner asked for regular pushes. `AGENTS.md` records this as the default, and the owner can change it.
- **Files:** `.claude/hooks/log-prompt.js` (new), `.claude/settings.json` (new), `AGENTS.md` (new), `CLAUDE.md` (new), `logs/prompts.md` (new), `logs/actions.md` (new), `.gitattributes` (new), `.gitignore` (new), `README.md` (changed).
- **Result:** The logging setup is in place and tested as described. Not verified: whether the desktop session that was already open when the hook was added picks the hook up, since it can only fire on the next prompt. If the next prompt arrives without a `[prompt-log]` note, the agent logs it by hand.

## Prompt 2 — Wrapped up the setup and pushed it

- **When / who:** 2026-12-13 · Claude Fable 5.2 (Claude Code desktop) · session `4b9a3f59`
- **Asked:** The owner said the task should not take this long.
- **Did:**
  - Stopped the background review that was still running and did not wait for its findings.
  - Wrote this entry, then committed and pushed everything from Prompts 1 and 2 to `main`.
- **Files:** `logs/actions.md` (changed).
- **Result:** The setup is on GitHub. This prompt was logged by the hook automatically, which confirms that the hook is live in the desktop session. The setup was not independently reviewed, because the review was cut short.
