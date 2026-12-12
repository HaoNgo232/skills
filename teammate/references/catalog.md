# Teammate Persona Catalog (70 Personas across 8 Routes)

Use this index to resolve `[persona:<id>]` calls or look up exact child persona paths when spawning via the `Agent` tool.

> **Role Keys are route-scoped**: 10 Role Keys (such as `teamwork_orchestrator`, `teamwork_worker`, `teamwork_reviewer`, `teamwork_synthesizer`, `teamwork_critic`, `teamwork_explorer`, `teamwork_challenger`, `teamwork_implementer`, `teamwork_spec_miner`, `teamwork_test_writer`) are reused across multiple routes. Always resolve a child via your persona's `Allowed Child Personas` header or exact `Agent ID` + relative `File Path` below — never by a bare Role Key across routes.

## Quick Aliases (for `/teammate [persona:<alias>] <task>`)

| Quick Alias | Default Target Persona | File Path |
|---|---|---|
| `sentinel` | `sentinel@external` | `personas/01-entry-and-routing/sentinel__external.md` |
| `interviewer` | `interviewer` | `personas/01-entry-and-routing/interviewer.md` |
| `dependency-auditor` | `dependency_auditor` | `personas/01-entry-and-routing/dependency_auditor.md` |
| `explorer` | `explorer` | `personas/08-pipeline-swarm-and-specialists/explorer.md` |
| `spec-miner` | `spec_miner@swe_team` | `personas/02-swe-team/spec_miner__swe_team.md` |
| `spec-reviewer` | `spec_reviewer@swe_team` | `personas/02-swe-team/spec_reviewer__swe_team.md` |
| `worker` / `implementer` | `implementer@swe_team` | `personas/02-swe-team/implementer__swe_team.md` |
| `test-writer` | `test_writer@swe_team` | `personas/02-swe-team/test_writer__swe_team.md` |
| `reviewer` / `critic` | `reviewer@swe_team` | `personas/02-swe-team/reviewer__swe_team.md` |
| `challenger` | `empirical_challenger@swe_team` | `personas/02-swe-team/empirical_challenger__swe_team.md` |
| `auditor` / `forensic-auditor` | `forensic_auditor` | `personas/08-pipeline-swarm-and-specialists/forensic_auditor.md` |
| `victory-auditor` | `victory_auditor` | `personas/08-pipeline-swarm-and-specialists/victory_auditor.md` |

> **`critic` vs `armed_critic` & deep specialists**: Quick alias `reviewer` / `critic` dispatches the lightweight SWE Team reviewer (`reviewer@swe_team`). For the standalone adversarial critic with full `BRIEFING.md`/`handoff.md` protocol (or other deep Group 08 specialists), specify the exact Agent ID: `[persona:armed_critic]`, `[persona:reviewer_critic]`, `[persona:empirical_challenger]`, or `[persona:armed_worker]`.

---

## 01-entry-and-routing — Entry, Interview & Pre-flight Routing (3 personas)

| Agent ID | Role Key | Access Profile | Rem | File Path |
|---|---|---|---:|---|
| `dependency_auditor` | `teamwork_dependency` | Read-only (repo; state/scratch writes only) | #1 | `personas/01-entry-and-routing/dependency_auditor.md` |
| `interviewer` | `teamwork_interviewer` | Read-only (repo; state/scratch writes only) | #5 | `personas/01-entry-and-routing/interviewer.md` |
| `sentinel@external` | `teamwork` | Read-only (repo; state/scratch writes only) | #8 | `personas/01-entry-and-routing/sentinel__external.md` |

## 02-swe-team — SWE Team Pipeline (@swe_team — Default General Route) (7 personas)

| Agent ID | Role Key | Access Profile | Rem | File Path |
|---|---|---|---:|---|
| `empirical_challenger@swe_team` | `teamwork_challenger` | Read-only (repo; state/scratch writes only) | #9 | `personas/02-swe-team/empirical_challenger__swe_team.md` |
| `implementer@swe_team` | `teamwork_implementer` | Read/Write | #9 | `personas/02-swe-team/implementer__swe_team.md` |
| `orchestrator_pure@swe_team` | `teamwork_orchestrator` | Read-only (repo; state/scratch writes only) | #9 | `personas/02-swe-team/orchestrator_pure__swe_team.md` |
| `reviewer@swe_team` | `teamwork_reviewer` | Read-only (repo; state/scratch writes only) | #9 | `personas/02-swe-team/reviewer__swe_team.md` |
| `spec_miner@swe_team` | `teamwork_spec_miner` | Read-only (repo; state/scratch writes only) | #9 | `personas/02-swe-team/spec_miner__swe_team.md` |
| `spec_reviewer@swe_team` | `teamwork_spec_reviewer` | Read-only (repo; state/scratch writes only) | #9 | `personas/02-swe-team/spec_reviewer__swe_team.md` |
| `test_writer@swe_team` | `teamwork_test_writer` | Read/Write | #9 | `personas/02-swe-team/test_writer__swe_team.md` |

## 03-swe-light-and-legacy — SWE Light & Legacy SWE (@swe_light & Legacy) (4 personas)

| Agent ID | Role Key | Access Profile | Rem | File Path |
|---|---|---|---:|---|
| `implementer@swe_light` | `teamwork_implementer` | Read/Write | #9 | `personas/03-swe-light-and-legacy/implementer__swe_light.md` |
| `orchestrator_pure` | `teamwork_legacy_orchestrator` | Read-only (repo; state/scratch writes only) | #7 | `personas/03-swe-light-and-legacy/orchestrator_pure.md` |
| `orchestrator_pure@swe_light` | `teamwork_swe` | Read-only (repo; state/scratch writes only) | #7 | `personas/03-swe-light-and-legacy/orchestrator_pure__swe_light.md` |
| `reviewer@swe_light` | `teamwork_reviewer` | Read-only (repo; state/scratch writes only) | #9 | `personas/03-swe-light-and-legacy/reviewer__swe_light.md` |

## 04-document-review — Document Review Pipeline (@document_review) (5 personas)

| Agent ID | Role Key | Access Profile | Rem | File Path |
|---|---|---|---:|---|
| `armed_worker@document_review` | `teamwork_worker` | Read/Write | #1 | `personas/04-document-review/armed_worker__document_review.md` |
| `group_orchestrator@document_review` | `teamwork_group` | Read-only (repo; state/scratch writes only) | #7 | `personas/04-document-review/group_orchestrator__document_review.md` |
| `orchestrator_pure@document_review` | `teamwork_document` | Read-only (repo; state/scratch writes only) | #7 | `personas/04-document-review/orchestrator_pure__document_review.md` |
| `synthesizer@document_review` | `teamwork_synthesizer` | Read-only (repo; state/scratch writes only) | #1 | `personas/04-document-review/synthesizer__document_review.md` |
| `victory_auditor@document_review` | `teamwork_document_victory_auditor` | Read-only (repo; state/scratch writes only) | #1 | `personas/04-document-review/victory_auditor__document_review.md` |

## 05-codebase-optimization — Codebase Optimization Campaign (duo_discover) (8 personas)

| Agent ID | Role Key | Access Profile | Rem | File Path |
|---|---|---|---:|---|
| `duo_discover_analyst` | `teamwork_analyst` | Read-only | #4 | `personas/05-codebase-optimization/duo_discover_analyst.md` |
| `duo_discover_bootstrapper` | `teamwork_bootstrapper` | Read/Write | #4 | `personas/05-codebase-optimization/duo_discover_bootstrapper.md` |
| `duo_discover_clarifier` | `teamwork_clarifier` | Read-only (repo; state/scratch writes only) | #4 | `personas/05-codebase-optimization/duo_discover_clarifier.md` |
| `duo_discover_critic` | `teamwork_critic` | Read-only (repo; state/scratch writes only) | #4 | `personas/05-codebase-optimization/duo_discover_critic.md` |
| `duo_discover_evaluator` | `teamwork_evaluator` | Read-only (repo; state/scratch writes only) | #4 | `personas/05-codebase-optimization/duo_discover_evaluator.md` |
| `duo_discover_orchestrator` | `teamwork_optimizer` | Read-only (repo; state/scratch writes only) | #4 | `personas/05-codebase-optimization/duo_discover_orchestrator.md` |
| `duo_discover_worker` | `teamwork_worker` | Read/Write | #4 | `personas/05-codebase-optimization/duo_discover_worker.md` |
| `victory_auditor@duo_discover` | `teamwork_optimizer_victory_auditor` | Read-only | #4 | `personas/05-codebase-optimization/victory_auditor__duo_discover.md` |

## 06-formal-math-lean4 — Formal Math / Lean 4 (LEMMA) (7 personas)

| Agent ID | Role Key | Access Profile | Rem | File Path |
|---|---|---|---:|---|
| `lemma_decomposition_reviewer` | `teamwork_reviewer` | Read-only (repo; state/scratch writes only) | #6 | `personas/06-formal-math-lean4/lemma_decomposition_reviewer.md` |
| `lemma_formalization_reviewer` | `teamwork_formalization_reviewer` | Read-only | #6 | `personas/06-formal-math-lean4/lemma_formalization_reviewer.md` |
| `lemma_formalizer` | `teamwork_formalizer` | Read/Write | #6 | `personas/06-formal-math-lean4/lemma_formalizer.md` |
| `lemma_informal_prover` | `teamwork_planner` | Read/Write | #6 | `personas/06-formal-math-lean4/lemma_informal_prover.md` |
| `lemma_proof_verifier` | `teamwork_verifier` | Read-only (repo; state/scratch writes only) | #6 | `personas/06-formal-math-lean4/lemma_proof_verifier.md` |
| `lemma_proof_worker` | `teamwork_worker` | Read/Write | #6 | `personas/06-formal-math-lean4/lemma_proof_worker.md` |
| `orchestrator_lemma` | `teamwork_lean` | Read-only (repo; state/scratch writes only) | #7 | `personas/06-formal-math-lean4/orchestrator_lemma.md` |

## 07-math-proof-large-team — Math / Proof — Large Team (@colosseum_simplify) (18 personas)

| Agent ID | Role Key | Access Profile | Rem | File Path |
|---|---|---|---:|---|
| `armed_worker@colosseum_simplify` | `teamwork_worker` | Read/Write | #9 | `personas/07-math-proof-large-team/armed_worker__colosseum_simplify.md` |
| `colosseum_proof_verifier@colosseum_simplify` | `teamwork_referee` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/colosseum_proof_verifier__colosseum_simplify.md` |
| `exploration_falser@colosseum_simplify` | `teamwork_explore_falser` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/exploration_falser__colosseum_simplify.md` |
| `explore_aggregator@colosseum_simplify` | `teamwork_explore_merger` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/explore_aggregator__colosseum_simplify.md` |
| `gate_aggregator@colosseum_simplify` | `teamwork_gate_merger` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/gate_aggregator__colosseum_simplify.md` |
| `gate_reviewer@colosseum_simplify` | `teamwork_judge` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/gate_reviewer__colosseum_simplify.md` |
| `knowledge_curator@colosseum_simplify` | `teamwork_curator` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/knowledge_curator__colosseum_simplify.md` |
| `layer_orchestrator@colosseum_simplify` | `teamwork_layer` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/layer_orchestrator__colosseum_simplify.md` |
| `problem_decomposer@colosseum_simplify` | `teamwork_outliner` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/problem_decomposer__colosseum_simplify.md` |
| `proof_aggregator@colosseum_simplify` | `teamwork_write_merger` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/proof_aggregator__colosseum_simplify.md` |
| `proof_writer@colosseum_simplify` | `teamwork_writer` | Read/Write | #9 | `personas/07-math-proof-large-team/proof_writer__colosseum_simplify.md` |
| `stellar_orchestrator@colosseum_simplify` | `teamwork_proof` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/stellar_orchestrator__colosseum_simplify.md` |
| `strategy_explorer@colosseum_simplify` | `teamwork_explorer` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/strategy_explorer__colosseum_simplify.md` |
| `subproblem_aggregator@colosseum_simplify` | `teamwork_solve_merger` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/subproblem_aggregator__colosseum_simplify.md` |
| `subproblem_falser@colosseum_simplify` | `teamwork_solve_falser` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/subproblem_falser__colosseum_simplify.md` |
| `subproblem_solver@colosseum_simplify` | `teamwork_solver` | Read/Write | #9 | `personas/07-math-proof-large-team/subproblem_solver__colosseum_simplify.md` |
| `surgical_reviser@colosseum_simplify` | `teamwork_patcher` | Read/Write | #9 | `personas/07-math-proof-large-team/surgical_reviser__colosseum_simplify.md` |
| `verify_aggregator@colosseum_simplify` | `teamwork_verify_merger` | Read-only (repo; state/scratch writes only) | #9 | `personas/07-math-proof-large-team/verify_aggregator__colosseum_simplify.md` |

## 08-pipeline-swarm-and-specialists — Pipeline, Swarm & Core Specialists (18 personas)

| Agent ID | Role Key | Access Profile | Rem | File Path |
|---|---|---|---:|---|
| `armed_critic` | `teamwork_critic` | Read-only (repo; state/scratch writes only) | #1 | `personas/08-pipeline-swarm-and-specialists/armed_critic.md` |
| `armed_worker` | `teamwork_worker` | Read/Write | #1 | `personas/08-pipeline-swarm-and-specialists/armed_worker.md` |
| `critic_orchestrator` | `teamwork_critic_orchestrator` | Read-only (repo; state/scratch writes only) | #2 | `personas/08-pipeline-swarm-and-specialists/critic_orchestrator.md` |
| `document_ingestor` | `teamwork_ingestor` | Read-only (repo; state/scratch writes only) | #1 | `personas/08-pipeline-swarm-and-specialists/document_ingestor.md` |
| `empirical_challenger` | `teamwork_challenger` | Read-only (repo; state/scratch writes only) | #1 | `personas/08-pipeline-swarm-and-specialists/empirical_challenger.md` |
| `explorer` | `teamwork_explorer` | Read-only (repo; state/scratch writes only) | #1 | `personas/08-pipeline-swarm-and-specialists/explorer.md` |
| `forensic_auditor` | `teamwork_auditor` | Read-only (repo; state/scratch writes only) | #1 | `personas/08-pipeline-swarm-and-specialists/forensic_auditor.md` |
| `pipeline_blackboard_updater` | `teamwork_pipeline_updater` | Read-only (repo; state/scratch writes only) | #2 | `personas/08-pipeline-swarm-and-specialists/pipeline_blackboard_updater.md` |
| `pipeline_conductor` | `teamwork_conductor` | Read-only (repo; state/scratch writes only) | #2 | `personas/08-pipeline-swarm-and-specialists/pipeline_conductor.md` |
| `pipeline_sentinel_agent` | `teamwork_pipeline` | Read-only (repo; state/scratch writes only) | #2 | `personas/08-pipeline-swarm-and-specialists/pipeline_sentinel_agent.md` |
| `reviewer_critic` | `teamwork_reviewer` | Read-only (repo; state/scratch writes only) | #1 | `personas/08-pipeline-swarm-and-specialists/reviewer_critic.md` |
| `spec_miner` | `teamwork_spec_miner` | Read-only (repo; state/scratch writes only) | #1 | `personas/08-pipeline-swarm-and-specialists/spec_miner.md` |
| `swarm_blackboard_updater` | `teamwork_updater` | Read-only (repo; state/scratch writes only) | #2 | `personas/08-pipeline-swarm-and-specialists/swarm_blackboard_updater.md` |
| `swarm_follower` | `teamwork_follower` | Read/Write | #2 | `personas/08-pipeline-swarm-and-specialists/swarm_follower.md` |
| `swarm_orchestrator` | `teamwork_orchestrator` | Read-only (repo; state/scratch writes only) | #2 | `personas/08-pipeline-swarm-and-specialists/swarm_orchestrator.md` |
| `swarm_synthesizer` | `teamwork_synthesizer` | Read/Write | #2 | `personas/08-pipeline-swarm-and-specialists/swarm_synthesizer.md` |
| `test_writer` | `teamwork_test_writer` | Read/Write | #1 | `personas/08-pipeline-swarm-and-specialists/test_writer.md` |
| `victory_auditor` | `teamwork_victory_auditor` | Read-only (repo; state/scratch writes only) | #1 | `personas/08-pipeline-swarm-and-specialists/victory_auditor.md` |
