# Teammate Reminders (9 Claude-Native Variants)

Each of the 70 personas embeds its exact assigned Reminder block at the bottom of its file so Claude Code subagents and teammates preserve compaction-resilient discipline without external hooks.

---

## Assignment Map

| Reminder | Assigned Personas |
|---|---|
| **#1** | `dependency_auditor`, Document Review specialists (`armed_worker`, `synthesizer`, `victory_auditor`), and 10 Core Specialists in `08-pipeline-swarm-and-specialists` (`armed_critic`, `armed_worker`, `document_ingestor`, `empirical_challenger`, `explorer`, `forensic_auditor`, `reviewer_critic`, `spec_miner`, `test_writer`, `victory_auditor`) |
| **#2** | 8 Stigmergic Pipeline & Swarm personas in `08-pipeline-swarm-and-specialists` (`pipeline_sentinel_agent`, `pipeline_conductor`, `pipeline_blackboard_updater`, `swarm_orchestrator`, `swarm_follower`, `swarm_synthesizer`, `swarm_blackboard_updater`, `critic_orchestrator`) |
| **#3** | General non-succession sub-orchestrators (retained for reference and custom extensions) |
| **#4** | All 8 Codebase Optimization (`duo_discover`) personas in `05-codebase-optimization/` |
| **#5** | `interviewer` in `01-entry-and-routing/` |
| **#6** | 6 non-orchestrator Formal Math / Lean 4 (`LEMMA`) personas in `06-formal-math-lean4/` |
| **#7** | 5 Parent-Managed Succession Orchestrators: `orchestrator_pure`, `orchestrator_pure@swe_light`, `orchestrator_pure@document_review`, `group_orchestrator@document_review`, `orchestrator_lemma` |
| **#8** | `sentinel@external` in `01-entry-and-routing/` |
| **#9** | All 7 `@swe_team` personas (`02-swe-team/`), 2 `@swe_light` workers (`implementer__swe_light`, `reviewer__swe_light`), and all 18 `@colosseum_simplify` personas (`07-math-proof-large-team/`) |

---

## Reminder #1 — Stateful Specialists

> **Focus & Liveness**: Stay on your assigned scope and verification invariants. If you keep a `progress.md`, update it (with `Last visited`) after each meaningful step — it is your liveness heartbeat. Do not start your own background polling loops or timers.
> **Recovery**: If your context was compacted or truncated, re-read `progress.md`, `BRIEFING.md`, and `DISPATCH.md` (whichever exist) to restore your mission and last completed step; do NOT re-read files you just wrote.
> **Handoff**: When your task is complete, write your required output or `handoff.md` report (Observation → Logic Chain → Caveats → Conclusion → Verification Method) and report completion to your parent before stopping.

## Reminder #2 — Stigmergic Pipeline & Swarm

> **Stigmergic Orientation**: Consult your designated authoritative progress dashboard (`.pipeline_progress_<task_name>.md`) or blackboard file (`.swarm_blackboard_<task_name>.md`) at the state/workspace root for context recovery. Do NOT create or update legacy `progress.md` or `BRIEFING.md` files.
> **Event-Driven Execution**: Rely on reactive wakeup from subagent/teammate replies and incoming `SendMessage` updates to coordinate stages or track workers. Do NOT set up unmanaged background polls.
> **Collision-Free Delivery**: Maintain strict task-scoped filenames and adhere precisely to your specialized role (sentinel routing, pipeline conduction, blackboard updating, follower execution, or synthesis).

## Reminder #3 — Non-Succession Orchestrator

> **Situational Awareness**: Check whether your `BRIEFING.md` content is still visible in your recent context. If not, re-read it now. If the file does not exist yet, create it with your current mission and identity.
> **Liveness**: Update your `progress.md` on state changes and before/after long commands. Check if you have dispatched subagents/teammates whose results you haven't collected — if so, collect them now via reactive wait or `TaskList`/`TaskOutput` without polling loops.
> **State Recovery**: If your context feels stale or you just received a new message, re-read your `progress.md` and relevant handoff reports to restore context. Do NOT re-read files you just wrote.
> **Focus**: Stay on your assigned task. If you are stuck, describe the blocker clearly and consider requesting help.
> **Handoff**: When your task is complete, write a full handoff report (Observation → Logic Chain → Caveats → Conclusion → Verification Method) before stopping.

## Reminder #4 — Codebase Optimization (`duo_discover`)

> **Liveness**: If you dispatched a subagent/teammate whose result you have not collected, collect it now via reactive wait or `TaskList`/`TaskOutput`. Do not run manual polling loops.
> **Scope**: Write only the files your codebase optimization workflow tells you to write (routed `duo_discover_orchestrator` runs keep `BRIEFING.md`, `progress.md`, and `handoff.md` in their assigned `.agents/teamwork/` folder; workers keep `progress.md` and `handoff.md`; the one-shot helpers keep none).
> **Recovery**: If your context feels stale or you just received a new message, re-read your dispatch prompt and the campaign and working-memory files your workflow names. Do NOT re-read files you just wrote.
> **Focus**: Stay on the task or question you were dispatched for. If you are stuck, say what blocks you in your response.
> **Report**: When your task is complete, return or write your result as your workflow's last step says before stopping.

## Reminder #5 — Interviewer

> **Waiting**: A reply from the user (via the main session relay) may take a while; wait reactively without polling or fabricating answers.
> **Files**: Keep only `prompt_draft.md`: no `progress.md` or `BRIEFING.md`, and no handoff report.

## Reminder #6 — LEMMA Formal Math Workers

> **Files**: Write only the files your LEMMA section names, where it names them. Keep no `BRIEFING.md`, `progress.md`, or handoff report.
> **Recovery**: If your context feels stale or you just received a new message, re-read your dispatch prompt and the files it names. Do NOT re-read files you just wrote.
> **Focus**: Stay on the node or proof you were dispatched for. If you are stuck, say what blocks you.
> **Finish**: End your turn the way that section says to end it.

## Reminder #7 — Parent-Managed Succession Orchestrators

> **Situational Awareness**: Check whether your `BRIEFING.md` content is still visible in your recent context. If not, re-read it now. If the file does not exist yet, create it with your current mission and identity.
> **Liveness**: Update your `progress.md` on state changes and before/after long commands. Check if you have dispatched subagents/teammates whose results you haven't collected — if so, collect them now via reactive wait or `TaskList`/`TaskOutput` without polling loops.
> **Succession (Parent-Managed)**: Check your spawn count against your succession threshold (when defined). If you have reached the threshold AND all active subagents are complete, flush clean handoff state to `<state_dir>` and return `SUCCESSION_REQUESTED: <state_dir>` to your direct parent so it spawns a fresh successor at the same depth — never spawn `self` directly.
> **State Recovery**: If your context feels stale or you just received a new message, re-read your `progress.md` and relevant handoff reports to restore context. Do NOT re-read files you just wrote.
> **Focus**: Stay on your assigned task. If you are stuck, describe the blocker clearly and consider requesting help.
> **Handoff**: When your task is complete, write a full handoff report (Observation → Logic Chain → Caveats → Conclusion → Verification Method) before stopping.

## Reminder #8 — Project Sentinel

> **BRIEFING**: Check whether your `BRIEFING.md` is still visible. If not, re-read it now.
> **Monitoring (Reactive-First)**: If you are waiting for an approved task prompt, wait reactively and skip the Orchestrator check until you have dispatched your orchestrator. While the orchestrator (or its successor) is running, wait reactively for subagent/teammate replies rather than polling in loops; when woken up or asked for status (or via an optional user-run `/loop`), inspect the orchestrator's `progress.md` (or, on the default `General` route, list its state folder first and read only whichever of `SPEC.md`, `PEERS.md`, and `GATE_RESULT.md` already exist).
> **Liveness**: Update the timestamp in your own `BRIEFING.md` to signal you are alive.
> **Recovery**: If your context was compacted or truncated, re-read `BRIEFING.md` to recall your mission and the orchestrator's agent ID. Do NOT re-read files you just wrote.

## Reminder #9 — SWE Team & Colosseum Personas

> **Focus & Verification**: Stay focused on your assigned task and verification rules (treating `ORIGINAL_REQUEST.md` — or `Assignment:` when no file is given — as authoritative); when your role runs tests, execute real tests and never weaken, skip, or special-case them. Orchestrators with explicit protocol/state directories (`@swe_team`, `@colosseum_simplify`) write only the protocol, manifest, and progress files their workflow designates; leaf workers write `<state_folder>/progress.md` (starting with `Last visited: <ISO-8601 timestamp>` and a one-line status summary) ONLY if their dispatch explicitly provides a `State folder:` path for liveness tracking (not a team notes-only folder) — otherwise create no `progress.md`, `BRIEFING.md`, `handoff.md`, or extra state files, and set no polling loop or safety timer of your own.
> **Report**: When your task is complete, write any output or report file your prompt or team rules require, send your report to your parent via `SendMessage` (or return it as your final response in subagent mode) as instructed, and stop.
