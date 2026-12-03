---
name: verification-harness
description: Verification harness for coding agents. Use when setting up automated QA for a repo, running fresh-context adversarial verification on a change, or ratcheting guardrails after a bug.
---
# Verification Harness

Build, run, and evolve self-verifying environments so coding agents ship stable software with minimal human QA or PR review.

## Core Principles

- **Inverted Trust Pyramid:** Invest from highest leverage to lowest: (1) codebase and architecture constraints that make invalid states unrepresentable, (2) automated static checks (types, linters, boundary rules, fast tests), (3) runtime and behavioral verification (live execution, UI/API drivers, property-based or formal checks), and (4) prose rules (`AGENTS.md`, prompts) reserved strictly for judgment calls.
- **Fresh-context evaluation:** Separate planning, building, and judging across real context boundaries. The evaluator inspects only the contract, the running app, and runtime tools so it grades behavior instead of author intent.
- **Proof over reading:** Anchor every verdict in live execution artifacts (exit codes, logs, DOM/API assertions, screenshots, state traces). When the environment cannot execute real verification, treat that gap as a blocking risk and propose concrete tooling or architectural upgrades.
- **Red before green:** Confirm every new guardrail fails (**red**) on a deliberate fault before trusting it as a check.
- **Evolutionary ratchet:** Promote every escaped defect up the trust pyramid into a permanent executable check, and prune stale prose rules so the codebase stays clean input for future agents.

## Branch 1: Audit and Setup

Run when onboarding a repo, changing stacks, or closing a verifiability gap.

1. **Inspect the repo environment:** Read build configs, package manifests, CI workflows, and existing test scripts directly from the repo as the source of truth.
2. **Research stack-appropriate verification tooling:** Identify current, high-leverage tools for the detected stack across four surfaces:
   - **Static and architectural:** strict typecheckers, linters with error messages guiding root-cause fixes, import-boundary analyzers, dead-code detectors.
   - **Logic and state:** unit, integration, contract, and property-based test runners (plus model checking such as TLA+ or proof assistants such as Lean for critical concurrency or core algorithms).
   - **Runtime and UI:** headless browser drivers (Playwright, Chrome DevTools Protocol), desktop or mobile UI drivers, API probes, console and network error traps.
   - **Shared vocabulary:** a concise `feature-map` documenting user-facing screens, routes, and flows so agents and humans target the same elements.
3. **Produce a Verifiability Gap Report:** Classify every critical user flow and stability risk into (a) verified automatically today or (b) currently requiring manual human QA.
4. **Propose the Harness Plan and Escape Hatches:** Order setup tasks down the Inverted Trust Pyramid. Wherever the current environment blocks automated verification (missing headless driver, tightly coupled untestable UI, absent local database/container runtime, or platform-locked GUI), state the exact human-QA risk and propose concrete upgrades regardless of current tooling assumptions:
   - Containerized test dependencies, headless drivers, or reusable verification CLIs.
   - Extracting pure state machines or domain logic from UI shells so core behavior runs headless.
   - Adopting a more testable framework or bridge tool when the current one blocks reliable QA.

   Confirm major stack or environment changes with the user before applying them.
5. **Implement and prove red:** Wire the agreed checks and runtime commands, inject a deliberate fault for each new guardrail, confirm the check turns **red**, then revert the fault and confirm green.

**Completion criterion:** Every critical surface in the Verifiability Gap Report is either covered by an executable check proven **red** on a deliberate fault or explicitly logged as an acknowledged gap with a user-approved upgrade path.

## Branch 2: Delivery Loop

Run for every feature or bug fix under an active harness.

1. **Draft the Verification Contract (Planner context):** Before editing production code, specify explicit, checkable acceptance criteria covering happy paths, error states, invariants, UI/layout assertions, and required **proof** artifacts (command outputs, screenshots, traces).
2. **Build to static green (Builder context):** Implement the change against the contract and run all Layer 1-2 deterministic checks (types, lint, boundary rules, unit and integration tests) until green. Stop here and hand off behavioral certification to the Evaluator.
3. **Dispatch Fresh-Context Evaluator:** Spawn a separate subagent across a real context boundary. Pass only the Verification Contract, the `feature-map` and runtime verification commands, and access to the running build and codebase. Withhold the Builder's reasoning, scratch notes, and explanations so the Evaluator grades actual behavior rather than author intent. Instruct the Evaluator to boot the app, exercise happy paths and edge cases with real runtime tools, inspect console and server logs for silent errors, and grade pass/fail with reproducible **proof** per contract item.
4. **Run the dialectical fix cycle:** When any criterion fails, send only the Evaluator's structured failure evidence (repro steps, logs, failing assertions, screenshots) to a fresh Builder pass, then re-run a fresh Evaluator. Cap autonomous fix cycles at 3; if still failing, halt and escalate to the user with the exact root-cause evidence.
5. **Deliver artifact-first handoff:** Report completion with concrete **proof** artifacts (passing check summary, runtime outputs, screenshots, or state traces) so the user can trust the result directly without reading raw diffs or clicking through the app.

**Completion criterion:** Every item in the Verification Contract carries a passing **proof** artifact produced by a fresh-context Evaluator executing the real build, with zero unresolved static, console, or runtime errors.

## Branch 3: Evolutionary Ratchet

Run after an Evaluator or human catches a bug.

1. **Isolate the root cause class:** Name the structural reason the defect occurred (missing type or boundary constraint, silent runtime error, untested edge case, stale `feature-map`, or ambiguous contract) rather than treating it as an isolated typo.
2. **Promote up the Inverted Trust Pyramid:** Encode prevention at the highest feasible layer:
   - **Layer 1 (Architecture):** Refactor the API or directory boundary so the mistake is unrepresentable.
   - **Layer 2 (Static):** Add a type constraint, dependency rule, or lint rule whose error message directs the agent to the root-cause fix.
   - **Layer 3 (Runtime/Behavioral):** Add a regression, E2E, or property-based test, or extend the runtime CLI and `feature-map`.
   - **Layer 4 (Prose):** Add one concise prose rule only when Layers 1-3 cannot capture the judgment call.
3. **Prove red:** Confirm the new guardrail turns **red** against the original bug and green with the fix applied.
4. **Prune sediment:** Delete prose rules now enforced by executable checks, remove stale workarounds, and strip explanatory comments that justify hacks so the codebase remains clean input for future agents.

**Completion criterion:** The escaped defect class is blocked by a guardrail proven **red** on the original failure mode, and every prose rule superseded by that guardrail is removed.
