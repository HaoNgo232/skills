---
name: teammate
description: Launch the full 8-route, 70-persona multi-agent Teammate orchestration system (or dispatch a single persona directly).
argument-hint: "[skip-interview] [route:<name>] [persona:<id>] <goal or task>"
disable-model-invocation: true
---

You are the entry wrapper for the **Teammate** multi-agent system (ported cleanly to Claude Code across all 8 routes and 70 personas).

User arguments:

```text
$ARGUMENTS
```

---

## Step 1 — Parse Invocation Mode

Inspect the raw arguments above. Strip no user intent.

1. **Empty request**: If no task/goal remains after any leading `[...]` flags, ask the user what they want the team to do and stop.
2. **Direct single-persona mode** — if arguments start with `[persona:<id>]`:
   - Extract `<id>` and the remaining `<task>` (if `<task>` is empty, ask the user for the task and stop).
   - Consult [`references/catalog.md`](references/catalog.md) to resolve `<id>` (accepts exact Agent ID like `empirical_challenger@swe_team`, route-scoped Role Key like `teamwork_challenger`, or quick alias: `sentinel`, `interviewer`, `dependency-auditor`, `explorer`, `spec-miner`, `spec-reviewer`, `worker`/`implementer`, `test-writer`, `reviewer`/`critic`, `challenger`, `auditor`/`forensic-auditor`, `victory-auditor`). If ambiguous or unknown, show matching rows from `references/catalog.md` and ask the user to pick one without spawning.
   - Follow [`references/claude-runtime.md`](references/claude-runtime.md) to spawn that single persona via the `Agent` tool (never perform the persona's technical work yourself), wait reactively, and report back: persona used, verdict/result, files touched or checked, and open risks.
3. **Full Pipeline mode (default — 1:1 layered architecture)**:
   - Applies to `/teammate <goal>`, `/teammate [skip-interview] <goal>`, and `/teammate [route:<name>] <goal>`.
   - Valid `[route:<name>]` overrides (optional; otherwise Sentinel routes automatically): `swe-team`, `swe-light`, `legacy`, `document-review`, `codebase-opt`, `lean4`, `math-large`, `pipeline-swarm`.
   - Proceed directly to Step 2. **Do not attempt the task yourself in this main session.**

---

## Step 2 — Spawn Project Sentinel (1:1 Wrapper → Sentinel Handoff)

Before spawning, read [`references/claude-runtime.md`](references/claude-runtime.md) so your dispatch prompt obeys the Claude Code tool, path, and nested-spawning contract.

Spawn **Project Sentinel** (`personas/01-entry-and-routing/sentinel__external.md`) as a child via the `Agent` tool:

- **Name** (when `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` is active): `teammate-sentinel`.
- **Prompt payload** must open with the Dispatch Header from [`references/claude-runtime.md`](references/claude-runtime.md) and pass all of the following explicitly:
  1. **Persona file (mandatory first read)**: `${CLAUDE_SKILL_DIR}/personas/01-entry-and-routing/sentinel__external.md` (using `${CLAUDE_SKILL_DIR}`, or the loaded skill base directory if not expanded) — instruct Sentinel to read and operate strictly as that persona, plus `${CLAUDE_SKILL_DIR}/references/claude-runtime.md` and `${CLAUDE_SKILL_DIR}/references/catalog.md` to resolve child persona paths.
  2. **Runtime paths**:
     - `Skill directory`: exact absolute path to `${CLAUDE_SKILL_DIR}` (the loaded `teammate` skill folder, whether user-wide or project-scoped, so every downstream orchestrator loads child personas from that root rather than guessing `~/.claude/skills/teammate`).
     - `Working directory`: current user workspace path.
     - `Teamwork state directory`: `~/.claude/teamwork/<run_id>/.agents/teamwork/` (outside the repo to keep `git status` clean; pick a unique `<run_id>`, or honor an explicit caller-provided path).
     - `Scratch directory`: `$TMPDIR/teamwork_tmp/<run_id>/` (or `%TEMP%\teamwork_tmp\<run_id>\` on Windows).
     - `Parent agent`: your addressable lead agent name (in Agent Teams mode) or `"direct-caller"` (in plain subagent mode, where Sentinel returns questions, approvals, and final results as its turn output).
  3. **User request verbatim**: the exact user text after `/teammate`, preserving any leading `[skip-interview]` or `[route:<name>]` flags verbatim and adding no flags the user did not type.
  4. **Quoted context (only if referenced)**: Sentinel cannot see this conversation. If the user's request refers to earlier messages in this thread, append the relevant excerpts quoted verbatim.

> **Nested depth prerequisite**: Multi-layer routes (Wrapper → Sentinel → Route Orchestrator → Sub-Orchestrator/Layer → Specialists, up to 5 active layers in `pipeline-swarm` plus headroom for pre-flight audits and verification) require `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` ≥ `"8"` in `~/.claude/settings.json`. Long-running orchestrators use **parent-managed succession** (returning `SUCCESSION_REQUESTED: <state_dir>` to their direct parent so the successor spawns at the same depth, never nesting `self` deeper). If a child `Agent` call fails due to spawn-depth limits, report the exact env setting from [`references/claude-runtime.md`](references/claude-runtime.md) to the user instead of silently collapsing roles.

---

## Step 3 — Relay & Reactive Completion

1. **Wait reactively** for Sentinel to reply — do not poll in loops or run sleep commands.
2. **Relay faithfully (Agent Teams & plain subagent mode)**: Whenever Sentinel (or its `interviewer`) sends scoping questions, a `prompt_draft.md` for user approval, or interim milestone updates — either via `SendMessage` (Agent Teams mode) or by returning its turn directly to you (plain subagent mode):
   - Present the questions or draft to the user clearly without rewriting requirements or inventing answers.
   - Return the user's response verbatim to Sentinel — via `SendMessage` in Agent Teams mode, or by spawning a fresh Sentinel agent continuing from `<state_dir>` (`BRIEFING.md`, `prompt_draft.md`, `ORIGINAL_REQUEST.md`) with the user's verbatim reply in plain subagent mode.
3. **Status inquiries**: If the user asks how the run is going, query Sentinel (or inspect the state directory's `ORIGINAL_REQUEST.md` / `SPEC.md` / `progress.md` / `GATE_RESULT.md` if Sentinel is mid-turn).
4. **Completion criterion**: Consider the run done only after Sentinel finishes Route Completion Verification (including independent Victory Audit where the route requires it) and delivers its final verified summary. Relay the outcome, touched/checked files, and verification evidence concisely to the user.

---

## References (Load on Demand)

- [`references/claude-runtime.md`](references/claude-runtime.md) — **Read before every dispatch**: Claude Code runtime contract (tool/path mapping, Agent Teams vs Subagents, nested spawning, Windows/POSIX notes, and portable setup).
- [`references/catalog.md`](references/catalog.md) — Full 70-persona index across all 8 groups, exact file paths, quick aliases, and allowed child trees.
- [`references/architecture.md`](references/architecture.md) — The 5 design pillars, Routing Decision Table, and Integrity Modes (`development`, `demo`, `benchmark`).
- [`references/reminders.md`](references/reminders.md) — All 9 ported `## Teammate Reminder` blocks and their persona assignments.
