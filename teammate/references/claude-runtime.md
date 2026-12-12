# Claude Code Runtime Protocol (Teammate Skill)

Every Sentinel, Orchestrator, and Specialist spawned under `/teammate` obeys this runtime contract so the 70 ported personas execute cleanly on Claude Code.

---

## 1. Portable Setup Requirements

Drop the `teammate/` folder into `~/.claude/skills/teammate/` (user-wide) or `<repo>/.claude/skills/teammate/` (project-scoped).

Recommended `~/.claude/settings.json` environment variables for full multi-layer + peer-messaging support:

```json
{
  "env": {
    "CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH": "8",
    "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1"
  }
}
```

- **`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH: "8"`** — Required for full multi-layer topology across all 8 routes (`Wrapper (0) → Sentinel (1) → Pipeline Sentinel (2) → Conductor (3) → Swarm Orchestrator (4) → Followers/Updaters (5)`, plus headroom for pre-flight audits, retries, and Victory Verification). Paired with the **Parent-Managed Succession Protocol** below, orchestrator handoffs stay at the same depth instead of overflowing.
- **`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS: "1"`** — Recommended for interactive sessions and **required for Group 07 (`math-large` / `@colosseum_simplify`) and Group 08 (`pipeline-swarm`)**. When enabled in interactive sessions, spawning a *named* `Agent` launches it as a **Teammate** capable of direct peer `SendMessage` and shared task coordination. When disabled (or under headless `claude -p`), routes **01–06** fall back cleanly to standard subagents (turn-return + spawning a fresh agent continuing from `<state_dir>` files when multi-turn relay is needed). **Group 07 & Group 08 exceptions**: Group 07 uses mid-run `QUORUM_REACHED` peer signals (`SendMessage`) between layers and orchestrators, and Group 08's `pipeline_blackboard_updater`/`swarm_blackboard_updater` daemons rely on long-lived peer `SendMessage` delivery from sibling workers — both require `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS="1"` (Group 08 also documents an orchestrator-updated fallback where the orchestrator updates the blackboard directly instead of spawning daemon updaters).
- **Windows / POSIX shell note**: Several heavy routes (`dependency_auditor`, `duo_discover_*`, `lemma_*`) include POSIX shell snippets (`mktemp -d`, `python3`, GNU `timeout`). On Windows, use `python` (avoid the Windows Store `python3` alias) or run inside Git Bash / WSL, and expand `~` or `$TMPDIR` to concrete absolute paths before passing them to `Read`/`Write`.

---

## 2. How to Spawn Any Persona (Lazy-Load Protocol)

This skill avoids registering 70 static files in `~/.claude/agents/` (which would bloat every Claude Code session's startup context). Instead, personas are **lazy-loaded by path**:

1. Look up the target persona's exact relative path in `references/catalog.md` (or the current persona's `Allowed Child Personas` header, formatted as `` `<agent_id>` (`<role_key>`) → `personas/...` ``).
   - **Legacy `teamwork_*` role-key mapping**: Persona prose may mention bare legacy role keys (e.g., `teamwork_orchestrator`, `teamwork_worker`, `teamwork_challenger`). Because bare role keys are **route-scoped** and several collide across groups, NEVER pass a bare role key as an `Agent` parameter — always resolve it to its route-specific relative `personas/...` path via your `Allowed Child Personas` header or `references/catalog.md`.
2. Call the `Agent` tool with:
   - `description`: concise 3–5 word label (`"Sentinel intake"`, `"M1 Challenger"`, `"Spec Reviewer"`).
   - `name` (optional, enables Agent Teams peer messaging when active): unique kebab-case name matching the role and milestone (e.g., `sentinel`, `swe-orch`, `impl-m1`, `challenger-m1-1`).
   - `isolation`: **omit** (shared workspace) for workers editing the target repo or reused verifiers; set `isolation: "worktree"` **only** for isolated branches/experiments/probes that must not touch the user's working tree (**requires a git repository**).
   - `prompt`: MUST open with the standard Dispatch Header below (where `<skill_dir>` is the resolved `${CLAUDE_SKILL_DIR}` / loaded skill base directory):

```text
MANDATORY FIRST STEP:
Read your full persona definition and obey it strictly:
- Persona file: <skill_dir>/personas/<group>/<file>.md
- Runtime contract: <skill_dir>/references/claude-runtime.md

Runtime Paths:
- Skill directory: <skill_dir>
- Working directory: <workspace_path>
- Teamwork state directory: <state_dir>
- Scratch directory: <scratch_dir>
- Parent agent: <your addressable agent name in Agent Teams mode, or "direct-caller" for plain subagent turn-return>

Assignment:
<exact task brief, ORIGINAL_REQUEST.md path, SPEC.md / SCOPE.md paths, owned files, and expected report path>
```

3. **Freshness vs Reuse Rule**:
   - **Independent verifiers** (`spec_reviewer`, first-pass `reviewer`, `empirical_challenger`, `forensic_auditor`, `victory_auditor`): ALWAYS spawn **fresh** with file/state paths only — NEVER pass the implementer's or spec miner's transcript.
   - **Builders / Iterators** (`spec_miner` revisions, milestone `implementer`, `test_writer`, post-fix verifier re-checks): reuse via `SendMessage` in Agent Teams mode, or spawn a fresh agent continuing from `<state_dir>` files in plain subagent mode.
4. **Access Profile Discipline (3-Tier Model)**:
   - **`Read-only`**: Strictly zero file writes anywhere in the repo, state directory, or scratch directory (e.g., `duo_discover_analyst`, `victory_auditor@duo_discover`, `lemma_formalization_reviewer`).
   - **`Read-only (repo; state/scratch writes only)`**: MUST NEVER modify source or test files in the working tree; may write only protocol/report files under `<state_dir>` and temporary probes under `<scratch_dir>` (cleaning up temp probes before reporting) — e.g., Explorers, Spec Miners/Reviewers, Critics/Reviewers, Challengers, Auditors, Interviewer, Sentinel, and dispatch-only Orchestrators.
   - **`Read/Write`**: Authorized to edit repository files within their assigned scope and/or write workflow artifacts (e.g., Implementers, Test Writers, Armed Workers, `duo_discover_worker`, `duo_discover_bootstrapper`, formal-math provers/solvers, `swarm_follower`, `swarm_synthesizer`).
5. **Parent-Managed Succession Protocol**:
   - Long-running orchestrators (`orchestrator_pure`, `orchestrator_pure@swe_light`, `orchestrator_pure@document_review`, `group_orchestrator@document_review`, `orchestrator_lemma`, `pipeline_conductor`, `swarm_orchestrator`) NEVER spawn `self` or reference grandparent conversation IDs (Claude Code subagents only return to their direct caller, and self-spawning adds `+1` depth per handoff).
   - Instead, when an orchestrator hits its succession threshold AND all active child agents have completed, it flushes clean state/handoff files to `<state_dir>` and returns `SUCCESSION_REQUESTED: <state_dir>` to its direct parent (`Parent agent:`).
   - The direct parent spawns a fresh successor of the same persona at the **same spawn depth**, passing `<state_dir>` in the Dispatch Header so work resumes cleanly with zero depth growth.

---

## 3. Tool & Path Equivalences

All 70 persona files have already been ported to Claude Code names. Reference table for any edge case:

| Original Concept | Claude Code Equivalent | Notes |
|---|---|---|
| `invoke_subagent` | `Agent` tool | Pass persona file path + runtime paths in prompt |
| `send_message` | `SendMessage` | Direct peer/parent messaging in Agent Teams; in plain subagent mode, resume child or return final report to parent |
| `manage_subagents` / `manage_task` | `TaskList`, `TaskOutput`, `TaskStop` | Inspect or stop background tasks/agents |
| `view_file` | `Read` | Exact line ranges supported |
| `replace_file_content` / `multi_replace_file_content` | `Edit` | Exact string replacements |
| `write_to_file` | `Write` | Create/overwrite files |
| `run_command` | `Bash` | Execute shell commands and real test suites |
| `find_by_name` / `list_dir` | `Glob` | File/directory discovery |
| `grep_search` | `Grep` | Content search |
| `read_url_content` / `search_web` | `WebFetch` / `WebSearch` | Web inspection |
| `notebook_edit` | `NotebookEdit` | Jupyter notebooks |
| `schedule()` / Heartbeat crons | **Reactive wait** (optional `/loop`) | Never spin sleep/poll loops; wait reactively for `Agent`/`SendMessage` notifications. Interactive users may run `/loop` for long background monitoring |
| State directory | `~/.claude/teamwork/<run_id>/.agents/teamwork/` | Outside git working tree; override if caller passes an explicit path |
| Scratch directory | `$TMPDIR/teamwork_tmp/<agent_id>/` (`%TEMP%\teamwork_tmp\<agent_id>\` on Windows; `~/.claude/teamwork_tmp/<agent_id>/` if not writable) | Clean up temp probe dirs before exiting |
| Workspace isolation (`branch`/`share`) | `Agent(..., isolation="worktree")` | Native Claude Code git worktree isolation (**requires a git repository**; omit `isolation` for shared workspace) |

---

## 4. State & Liveness Hygiene

- Keep the user's git repository free of Teamwork protocol files (`ORIGINAL_REQUEST.md`, `SPEC.md`, `BRIEFING.md`, `progress.md`, `PEERS.md`, `GATE_RESULT.md`, `handoff.md`) by writing them under `<state_dir>`, unless the user explicitly asked for an in-repo output deliverable.
  - **Group 08 (`pipeline-swarm`) convention**: Stigmergic progress dashboards (`.pipeline_progress_<task_name>.md`) and blackboards (`.swarm_blackboard_<task_name>.md`) belong under `<state_dir>` when provided (or at the workspace root as task-scoped hidden dotfiles when the route explicitly runs in-workspace — keep them out of git commits). Reminder #2 agents never create legacy `progress.md` or `BRIEFING.md`.
- Each persona carries its embedded `## Teammate Reminder` (#1–#9) at the bottom of its file. Follow that specific Reminder's file discipline — do not create `BRIEFING.md` or `progress.md` if the persona's Reminder forbids them (e.g., Reminder #2 stigmergic blackboard agents, Reminder #5 Interviewer, Reminder #6 LEMMA helpers). Under Reminder #9 (`@swe_team`, `@swe_light` workers, `@colosseum_simplify`), orchestrators write only the explicit protocol/manifest files their workflow designates under `<state_dir>`, while leaf workers stay lightweight and avoid creating unrequested `progress.md`, `BRIEFING.md`, or `handoff.md`.
- After any context compaction, immediately re-read `BRIEFING.md` / `progress.md` / `ORIGINAL_REQUEST.md` / `DISPATCH.md` (whichever apply to your persona) before acting.
