# Teammate Philosophy & Architecture

This skill ports the complete **8-route, 70-persona** multi-agent Teamwork system to Claude Code as a single self-contained, lazy-loaded skill folder.

---

## 1. Architecture Overview (1:1 Layered Topology)

```mermaid
flowchart TD
    User([User]) -->|/teammate| Wrapper[Main Session Wrapper: SKILL.md]
    Wrapper -->|Agent: sentinel__external| Sentinel[Project Sentinel]
    Sentinel -->|Unless skip-interview| Interviewer[Interviewer]
    Interviewer -->|Relay Q&A + prompt_draft.md| Wrapper
    Sentinel -->|Record immutable| OrigReq[(ORIGINAL_REQUEST.md)]
    Sentinel -->|Pre-flight when required| DepAudit[Dependency Auditor]
    Sentinel -->|Routing Decision Table| Route{Route}
    Route -->|Default General SWE| SWE[SWE Team: 7 personas]
    Route -->|Explicit Light / Legacy| Light[SWE Light / Legacy: 4 personas]
    Route -->|Document Review| Doc[Document Review: 5 personas]
    Route -->|Codebase Optimization| Opt[Codebase Opt duo_discover: 8 personas]
    Route -->|Formal Math Lean 4| Lean[LEMMA Lean 4: 7 personas]
    Route -->|Math Large Team| Proof[Colosseum Simplify: 18 personas]
    Route -->|Math Natural / Swarm| Pipe[Pipeline & Swarm: 18 personas]
    SWE --> Victory[Independent Gate & Victory Verification]
    Doc --> DocVictory[Document Victory Auditor]
    Opt --> OptVictory[Optimizer Victory Auditor]
```

---

## 2. Five Design Pillars

### 2.1 Role Separation & Dispatch-Only Orchestration
- **Project Sentinel** (`personas/01-entry-and-routing/sentinel__external.md`) is the sole intake coordinator after the wrapper handoff. It performs exactly four duties:
  1. Record the verbatim request into `ORIGINAL_REQUEST.md`.
  2. Monitor liveness and progress reactively (inspecting `progress.md` / `SPEC.md` / `PEERS.md` / `GATE_RESULT.md`).
  3. Route according to the Routing Decision Table (running `dependency_auditor` pre-flight on routes that require it).
  4. Run Route Completion Verification (including Victory Audit) before delivering the final result.
- **Dispatch-Only Orchestrators** never edit product or test code directly. Every reading, coding, testing, reviewing, and auditing unit is delegated to isolated specialists.

### 2.2 Upfront Scoping & Integrity Modes
- Unless `[skip-interview]` leads the prompt, Sentinel launches `interviewer` first to specify **what, not how**, agree on objective verification checks, produce `prompt_draft.md`, and obtain user approval via the wrapper relay.
- Three internal integrity modes govern verification strictness:
  | Mode | Purpose | Enforcement |
  |---|---|---|
  | `development` (default) | Rapid iteration | Flags fabricated outputs and facade implementations; standard libraries and frameworks allowed. |
  | `demo` | Reproducible presentation | No copying core logic from OSS, no delegating core work to external tools, no reading test source to reverse-engineer expectations. |
  | `benchmark` | Strict evaluation | From-scratch independent implementation; language standard library only; zero mocked/skipped test passes. |

### 2.3 Persistent Working Memory & Stigmergic Coordination
- **`ORIGINAL_REQUEST.md`**: Immutable source of truth anchored against goal drift at every review, challenge, and victory audit.
- **`BRIEFING.md`**: Compact (~100-line) working memory per stateful agent for instant recovery after context compaction.
- **`progress.md` / `.pipeline_progress_<task>.md` / `.swarm_blackboard_<task>.md`**: Liveness heartbeats and stigmergic blackboards enabling collision-free parallel work.
- **Outside-Repo State Directory**: All protocol/state files live outside the user's git workspace (`~/.claude/teamwork/<run_id>/.agents/teamwork/` by default) so `git status` remains clean. For Group 08 (`pipeline-swarm`), `.pipeline_progress_<task>.md` and `.swarm_blackboard_<task>.md` likewise belong in `<state_dir>` when provided (or as task-scoped hidden dotfiles at the workspace root only when run explicitly in-workspace).

### 2.4 Adversarial & Independent Verification
Self-reports from implementers or solvers are never treated as completion evidence:
- **Un-anchored Spec Audit** (`spec_reviewer`): Audits `SPEC.md` fresh against `ORIGINAL_REQUEST.md` without seeing `spec_miner`'s transcript.
- **Cold-Start Code Review** (`reviewer` / `reviewer_critic`): Reviews changed code and interfaces without inheriting the implementer's assumptions.
- **Empirical Challenge** (`empirical_challenger`): Actively writes and executes boundary, reference-differential, concurrency, and stress probes to break the implementation without modifying product code.
- **Forensic Audit** (`forensic_auditor`): Hunts for mocked passes, weakened assertions, fabricated outputs, or integrity violations.
- **Victory Audit** (`victory_auditor` variants): Spawned by Sentinel *after* the route team declares victory for an independent end-to-end verification pass.
- **Mathematical Falsification Loops** (`LEMMA` & `@colosseum_simplify`): `explore → falsify (falser) → merge (aggregator) → gate review → decompose → solve → verify → surgical revise`.

### 2.5 Parent-Managed Succession Against Context Degradation
Long-running orchestrators (`orchestrator_pure`, `orchestrator_pure@swe_light`, `orchestrator_pure@document_review`, `group_orchestrator@document_review`, `orchestrator_lemma`, `pipeline_conductor`, `swarm_orchestrator`) use **parent-managed succession**: once an orchestrator reaches its spawn-count threshold and all active child agents have finished, it flushes clean state files into `<state_dir>` and returns `SUCCESSION_REQUESTED: <state_dir>` to its direct parent. The parent spawns a fresh successor at the **same spawn depth** (never nested self-spawning), transferring clean state without bloating transcripts or exhausting subagent depth.

---

## 3. Routing Decision Table

An explicit leading `[route:<name>]` flag is respected directly by Sentinel as Step 0 (bypassing automatic heuristic classification) and may be combined with `[skip-interview]` in either order. Mandatory `dependency_auditor` pre-flight gates on `document-review`, `codebase-opt`, and `lean4` are still enforced even when routed explicitly.

| Route | Override Flag | Entry Persona (`personas/...`) | Pre-flight Audit | Primary Signal |
|---|---|---|---|---|
| **General SWE (Default)** | `[route:swe-team]` | `02-swe-team/orchestrator_pure__swe_team.md` | — | Default for all multi-file SWE, refactors, systems, research, ops |
| **SWE Light** | `[route:swe-light]` | `03-swe-light-and-legacy/orchestrator_pure__swe_light.md` | — | Explicit request for small, single self-contained SWE change |
| **Legacy SWE Project** | `[route:legacy]` | `03-swe-light-and-legacy/orchestrator_pure.md` | — | Explicit request for legacy milestone orchestrator |
| **Document Review** | `[route:document-review]` | `04-document-review/orchestrator_pure__document_review.md` | Required (`dependency_auditor`) | Manuscript/paper/PDF/RFC/design doc provided for critique & review |
| **Codebase Optimization** | `[route:codebase-opt]` | `05-codebase-optimization/duo_discover_orchestrator.md` | Required (`dependency_auditor`) | Optimize a quantitative metric on a repo with a runnable benchmark |
| **Formal Math / Lean 4** | `[route:lean4]` | `06-formal-math-lean4/orchestrator_lemma.md` | Required (`dependency_auditor`) | Formal theorem proving or verification in Lean 4 |
| **Math / Proof (Large Team)** | `[route:math-large]` | `07-math-proof-large-team/stellar_orchestrator__colosseum_simplify.md` | — | Hard math/conjecture proof **AND** explicit large-team scale signal |
| **Math / Proof (Natural / Swarm)** | `[route:pipeline-swarm]` | `08-pipeline-swarm-and-specialists/pipeline_sentinel_agent.md` | — | Natural-language math proof or blackboard pipeline/swarm workflow |
