#!/usr/bin/env node
'use strict';
/*
 * Prompt logger for this repository.
 *
 * Runs as a Claude Code `UserPromptSubmit` hook (wired up in .claude/settings.json).
 * It appends every prompt, verbatim, to logs/prompts.md and tells the agent which
 * number the prompt got, so the agent can file its work under the same number in
 * logs/actions.md. The rules agents follow are in AGENTS.md.
 *
 * It never blocks a prompt. If anything goes wrong it still exits 0 and tells the
 * agent to log the prompt by hand.
 *
 * Manual use (tools without hook support, or back-filling a missed prompt):
 *   node .claude/hooks/log-prompt.js --manual --file <file with the prompt text>
 *        [--via <tool or model>] [--session <id>] [--time <ISO 8601 time>]
 *   Without --file the prompt text is read from stdin.
 *
 * What is not logged as a numbered prompt:
 *   - Briefs whose first line starts with "[DELEGATED": work one agent hands to another
 *     agent process. They are filed as "Delegated brief" entries, without a number.
 *   - Automated harness events (background-task notifications and the like) and
 *     subagent turns. They are not prompts and are skipped.
 *
 * Two sessions that submit prompts at the same instant can be given the same number.
 * That is rare and harmless: both entries are kept.
 */

const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..', '..');
const PROMPT_LOG = path.join(ROOT, 'logs', 'prompts.md');
const ACTION_LOG = path.join(ROOT, 'logs', 'actions.md');
const MANUAL = process.argv.includes('--manual');

const PROMPT_LOG_HEADER = [
  '# Prompt log',
  '',
  'Every prompt given to an AI agent in this repository, verbatim, oldest first.',
  'Entries are appended automatically by `.claude/hooks/log-prompt.js`.',
  'What the agent did in response is in [actions.md](actions.md) under the same prompt number;',
  'the rules are in [AGENTS.md](../AGENTS.md).',
  '',
].join('\n');

// Messages the harness sends on its own. They are not prompts.
const AUTOMATED_EVENT =
  /^\s*(?:\[SYSTEM NOTIFICATION\b|<(?:task-notification|side-sessions-event|ci-monitor-event)[\s>])/i;

// A brief written by an agent for another agent process (see AGENTS.md, "Delegation").
const DELEGATED_BRIEF = /^\s*\[DELEGATED\b/i;

// Best-effort only: common credential formats. The logs are pushed to a public
// repository, so these are masked in the logged copy. Agents must still check.
const SECRET_PATTERNS = [
  /-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----/g,
  /\bsk-ant-[A-Za-z0-9_-]{20,}/g,
  /\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}/g,
  /\bgh[pousr]_[A-Za-z0-9]{30,}/g,
  /\bgithub_pat_[A-Za-z0-9_]{40,}/g,
  /\bAKIA[0-9A-Z]{16}\b/g,
  /\bAIza[0-9A-Za-z_-]{35}/g,
  /\bxox[abprs]-[A-Za-z0-9-]{10,}/g,
  /\bhf_[A-Za-z0-9]{30,}/g,
];

function readStdin() {
  return new Promise((resolve) => {
    if (process.stdin.isTTY) return resolve('');
    const chunks = [];
    const done = () => resolve(Buffer.concat(chunks).toString('utf8'));
    process.stdin.on('data', (chunk) => chunks.push(chunk));
    process.stdin.on('end', done);
    process.stdin.on('error', done);
  });
}

function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i++) {
    const name = argv[i];
    if (name === '--manual') {
      args.manual = true;
    } else if (['--file', '--via', '--session', '--time'].includes(name)) {
      if (i + 1 >= argv.length) throw new Error(`${name} needs a value`);
      args[name.slice(2)] = argv[++i];
    } else {
      throw new Error(`unknown argument "${name}"`);
    }
  }
  return args;
}

function pad(n) {
  return String(n).padStart(2, '0');
}

// Local time with its UTC offset, e.g. "2026-12-13 14:22:22 -06:00".
function stamp(date) {
  const offset = -date.getTimezoneOffset();
  const abs = Math.abs(offset);
  return (
    `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ` +
    `${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())} ` +
    `${offset < 0 ? '-' : '+'}${pad(Math.floor(abs / 60))}:${pad(abs % 60)}`
  );
}

function redact(text) {
  let count = 0;
  for (const pattern of SECRET_PATTERNS) {
    text = text.replace(pattern, () => {
      count += 1;
      return '[REDACTED SECRET]';
    });
  }
  return { text, count };
}

// A code fence longer than any run of backticks in the text, so the text cannot close it.
function fenceFor(text) {
  let longest = 0;
  for (const run of text.match(/`+/g) || []) longest = Math.max(longest, run.length);
  return '`'.repeat(Math.max(3, longest + 1));
}

function readIfExists(file) {
  try {
    return fs.readFileSync(file, 'utf8');
  } catch (err) {
    if (err.code === 'ENOENT') return null;
    throw err;
  }
}

// Numbers of the prompts already in the log. Each entry's fenced body is skipped, so
// prompt text that happens to look like a heading is never counted.
function promptNumbers(logText) {
  const lines = logText.split(/\r?\n/);
  const numbers = [];
  for (let i = 0; i < lines.length; i++) {
    const heading = /^## Prompt (\d+)\b/.exec(lines[i]);
    if (!heading && !/^### Delegated brief\b/.test(lines[i])) continue;
    if (heading) numbers.push(Number(heading[1]));
    let j = i + 1;
    while (j < lines.length && !/^`{3,}/.test(lines[j]) && !/^#{2,3} /.test(lines[j])) j++;
    const open = j < lines.length ? /^(`{3,})/.exec(lines[j]) : null;
    if (!open) {
      i = j - 1;
      continue;
    }
    j++;
    while (j < lines.length && lines[j].trimEnd() !== open[1]) j++;
    i = j;
  }
  return numbers;
}

// Prompt numbers that have a "## Prompt N" entry in the action log (headings inside
// code fences do not count). Returns null when the action log does not exist.
function actionLogNumbers() {
  const text = readIfExists(ACTION_LOG);
  if (text === null) return null;
  const seen = new Set();
  let open = null;
  for (const line of text.split(/\r?\n/)) {
    const fence = /^\s{0,3}(`{3,}|~{3,})/.exec(line);
    if (fence) {
      if (!open) open = fence[1];
      else if (fence[1][0] === open[0] && fence[1].length >= open.length && line.trim() === fence[1]) open = null;
      continue;
    }
    if (open) continue;
    const heading = /^## Prompt (\d+)\b/.exec(line);
    if (heading) seen.add(Number(heading[1]));
  }
  return seen;
}

function git(args) {
  const result = spawnSync('git', ['-C', ROOT, ...args], {
    encoding: 'utf8',
    timeout: 4000,
    windowsHide: true,
  });
  return result.status === 0 ? result.stdout : null;
}

// State of the repository before this prompt touches it. Zeros when git is unavailable.
function repoState() {
  const status = git(['status', '--porcelain']);
  const ahead = git(['rev-list', '--count', '@{u}..HEAD']);
  return {
    uncommitted: status ? status.split('\n').filter(Boolean).length : 0,
    unpushed: ahead ? Number(ahead.trim()) || 0 : 0,
  };
}

function emitContext(message) {
  process.stdout.write(
    JSON.stringify({
      hookSpecificOutput: { hookEventName: 'UserPromptSubmit', additionalContext: message },
    }) + '\n'
  );
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  let prompt;
  let sessionId;
  let via;
  let when = new Date();

  if (args.manual) {
    prompt = args.file ? fs.readFileSync(args.file, 'utf8') : await readStdin();
    prompt = prompt.replace(/\s+$/, '');
    if (!prompt) throw new Error('the prompt text is empty');
    sessionId = args.session;
    via = args.via;
    if (args.time) {
      when = new Date(args.time);
      if (Number.isNaN(when.getTime())) throw new Error(`--time "${args.time}" is not a valid time`);
    }
  } else {
    const input = JSON.parse((await readStdin()).replace(/^﻿/, ''));
    if (typeof input.prompt !== 'string') throw new Error('the hook input has no "prompt" text');
    if (input.agent_id) return; // a subagent's turn, not a prompt
    prompt = input.prompt;
    sessionId = input.session_id;
    via = process.env.CLAUDE_CODE_ENTRYPOINT;
  }

  // The only changes made to the text: a byte-order mark and line breaks at the very end
  // are dropped (piping adds them), and line endings become LF.
  prompt = prompt.replace(/^﻿/, '').replace(/\r\n?/g, '\n').replace(/\n+$/, '');
  if (!args.manual && AUTOMATED_EVENT.test(prompt)) return;

  const delegated = DELEGATED_BRIEF.test(prompt);
  const state = args.manual || delegated ? null : repoState();
  const existing = readIfExists(PROMPT_LOG);
  const earlier = promptNumbers(existing || '');
  const number = Math.max(0, ...earlier) + 1;
  const { text, count: redacted } = redact(prompt);

  const session = sessionId ? String(sessionId).replace(/[^A-Za-z0-9_-]/g, '').slice(0, 8) : '';
  const meta = [];
  if (session) meta.push(`session \`${session}\``);
  if (via) meta.push(`via ${String(via).replace(/[`\r\n]/g, ' ').trim().slice(0, 60)}`);
  if (args.manual) meta.push('logged by hand');
  if (redacted) meta.push(`${redacted} likely secret(s) redacted`);

  const heading = delegated
    ? `### Delegated brief (written by an agent, not the owner) — ${stamp(when)}`
    : `## Prompt ${number} — ${stamp(when)}`;
  const fence = fenceFor(text);
  const body = text.trim() ? `${fence}text\n${text}\n${fence}` : '_(this prompt had no text)_';

  let entry = '';
  if (existing === null) entry += PROMPT_LOG_HEADER;
  else if (existing && !existing.endsWith('\n')) entry += '\n';
  entry += `\n${heading}\n\n${meta.length ? meta.join(' · ') + '\n\n' : ''}${body}\n`;

  fs.mkdirSync(path.dirname(PROMPT_LOG), { recursive: true });
  fs.appendFileSync(PROMPT_LOG, entry, 'utf8');

  if (args.manual) {
    console.log(
      delegated
        ? 'Logged in logs/prompts.md as a delegated brief (no number).'
        : `Logged in logs/prompts.md as Prompt ${number}.`
    );
    return;
  }

  if (delegated) {
    emitContext(
      '[prompt-log] This brief was recorded in logs/prompts.md as a delegated brief. ' +
        'You are a delegated worker: do only the task you were given. Do not edit logs/, ' +
        'commit or push; the agent that started you reviews, logs and commits your work (see AGENTS.md).'
    );
    return;
  }

  const notes = [
    `[prompt-log] This prompt was saved to logs/prompts.md as Prompt ${number}` +
      `${session ? ` (session ${session})` : ''}. Before you end this turn: append a ` +
      `"## Prompt ${number}" entry to logs/actions.md, then commit and push (rules: AGENTS.md).`,
  ];
  const logged = actionLogNumbers();
  const missing = earlier.filter((n) => !logged || !logged.has(n));
  if (missing.length) {
    const shown = missing.slice(-5).join(', ');
    notes.push(
      `Earlier prompts with no entry in logs/actions.md: ${shown}` +
        `${missing.length > 5 ? ` (and ${missing.length - 5} older)` : ''}. Add the missing entries.`
    );
  }
  if (state && (state.uncommitted || state.unpushed)) {
    const parts = [];
    if (state.uncommitted) parts.push(`${state.uncommitted} uncommitted change(s) in the working tree`);
    if (state.unpushed) parts.push(`${state.unpushed} commit(s) not pushed`);
    notes.push(
      `Before this prompt there were already ${parts.join(' and ')}. ` +
        'Commit and push what agents left behind; leave changes you did not make alone and mention them.'
    );
  }
  if (redacted) {
    notes.push(
      `${redacted} likely secret(s) in this prompt were masked in the logged copy. ` +
        'Never write them into any file in this repository.'
    );
  }
  emitContext(notes.join('\n'));
}

main().catch((err) => {
  if (MANUAL) {
    console.error(`log-prompt: ${err.message}`);
    process.exitCode = 1;
    return;
  }
  emitContext(
    `[prompt-log] WARNING: this prompt was NOT saved to logs/prompts.md (${err.message}). ` +
      'Log it by hand before doing anything else: write the prompt, exactly as given, to a ' +
      'temporary file outside the repository and run ' +
      '"node .claude/hooks/log-prompt.js --manual --file <that file>".'
  );
});
