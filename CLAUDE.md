# Claude Code instructions

The rules for this repository are in `AGENTS.md`, imported here so that every agent follows the same text:

@AGENTS.md

## Claude Code notes

- Each prompt should arrive with a `[prompt-log]` note that gives its number. Use that number for your `logs/actions.md` entry and for the `Prompt: N` trailer in your commits. The time the prompt arrived, which the entry's **Took** line needs, is in its heading in `logs/prompts.md`. If the note is missing or is a warning, log the prompt by hand as `AGENTS.md` describes.
- The hook skips automated harness messages (background-task notifications and similar) and subagent turns. They are not prompts and need no action log entry of their own. Mention what they led to in the entry of the prompt you are working on.
- The hook never blocks a prompt. It runs `node`, so Node.js must be on `PATH`.
- Finish the action log entry, commit and push before you write your final message for the turn.
