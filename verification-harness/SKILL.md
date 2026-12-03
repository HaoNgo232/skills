---
name: verification-harness
description: Design, set up, and evolve self-verifying software engineering environments and fresh-context multi-agent QA loops so AI agents can build and ship stable software with minimal human review or manual testing. Use whenever the user wants to set up automated verification or testing for coding agents across any framework or stack, reduce manual PR review or manual app testing, audit whether a project's environment can reliably verify UI/logic/stability, design a Planner-Builder-Evaluator multi-agent workflow with fresh contexts, or evolve codebase guardrails over time ("set up kiểm thử cho agent", "tự động kiểm chứng", "ít phải review PR", "verification harness", "môi trường tự tiến hóa", "fresh context QA").
---
# Verification Harness

A framework-agnostic engineering philosophy and multi-agent workflow for building self-verifying software environments. Its goal is to shift quality assurance from human PR review and manual clicking to deterministic codebase constraints, real runtime verification, and fresh-context adversarial subagents.

## When to Use

- Starting a new software project or onboarding coding agents onto an existing repo where stability and low human QA are top priorities.
- Figuring out how to set up automated testing, UI verification, or architectural guardrails for an unfamiliar or multi-framework stack.
- Auditing why AI agents keep introducing regressions, UI bugs, or fragile workarounds despite detailed prompt rules.
- Designing a multi-agent workflow where separate fresh-context agents plan, build, and adversarially verify each change.
- Hardening and evolving a project's verification environment after bugs escape to review or production.

## Core Philosophy

1. **Inverted Trust Pyramid (Deterministic Before Prose)**
   Invest effort in this strict priority order because enforceable code beats forgettable instructions:
   - **Layer 1 - Codebase and Architecture:** Make invalid states and footgun APIs impossible by design (strict types, clear module boundaries, directory-encoded architecture, banning nuance-heavy APIs from product code).
   - **Layer 2 - Automated Static Checks:** Enforce conventions with compilers, typecheckers, dependency graph analyzers, custom lint rules (with error messages that guide root-cause fixes), and fast unit/integration tests.
   - **Layer 3 - Runtime and Behavioral Verification:** Give agents real eyes and hands to run the built app, drive UI/API flows, inspect logs/DOM/network/screenshots, and apply property-based or formal verification (e.g., TLA+, Lean) on high-risk state machines or algorithms.
   - **Layer 4 - Prose Rules (`AGENTS.md`, prompts, comments):** Use sparingly and only for judgment calls that cannot be encoded in Layers 1-3. Ban explanatory comments that justify quick-fix hacks.

2. **Fresh-Context Adversarial Verification**
   Never trust a single context window to both write and certify its own code. A generator rationalizes its own shortcuts and suffers from context rot. Separate **Contract Definition**, **Implementation**, and **Evaluation** into distinct agents with fresh contexts.

3. **No Silent Verification Compromises**
   Never substitute "code reading" for real execution. If the current environment lacks the tools to verify UI, runtime behavior, or edge cases reliably, treat that gap as a first-class engineering risk and propose concrete environment upgrades rather than silently pushing manual QA onto the user.

4. **Evolutionary Ratchet**
   Treat the verification harness as a living system. Every bug caught by an evaluator or human must result in a permanent deterministic upgrade so that entire class of failure cannot recur.

## Workflow

### Phase 1: Stack Discovery and Verifiability Audit

1. Inspect the repository's tech stack (frameworks, languages, build system, runtime targets, database/services, and existing CI/test setup).
2. Research current, stack-appropriate verification tools rather than assuming generic defaults. Cover four dimensions:
   - **Static and architectural:** Strict typechecking, linters, import-boundary rules, dead-code detectors.
   - **Logic and state:** Unit, integration, contract, and property-based tests (plus formal model checking if complex concurrency or distributed state exists).
   - **Runtime and UI:** Headless browser automation (e.g., Playwright, Chrome DevTools Protocol), desktop/mobile UI drivers, visual/DOM assertions, console/network error traps.
   - **Observability:** Structured logs, crash/exception capture, and a user-facing `feature-map` (a concise map of app screens, routes, and user flows so agents share vocabulary with the user).
3. Produce a **Verifiability Gap Report** separating what the environment can verify automatically right now from what still forces manual human testing.

### Phase 2: Environment Setup and Escape-Hatch Proposals

1. Propose a concrete **Harness Setup Plan** tailored to the detected stack, ordered by the Inverted Trust Pyramid (highest leverage first).
2. **Environment Limitation Escalation:** If the current setup cannot verify critical aspects (for example, no headless runner, untestable tightly coupled UI, missing local DB/container runtime, or platform-locked GUI), explicitly call out the risk and propose actionable alternatives regardless of current tooling assumptions:
   - Adding containerized test dependencies, headless drivers, or custom verification CLIs.
   - Refactoring untestable boundaries (e.g., extracting pure state machines from UI shells) so logic is verifiable headless.
   - Recommending a more testable framework or bridge tool when the current one blocks automated QA.
3. Confirm major environment or stack changes with the user, then implement the agreed harness and verify that the verification commands themselves fail on a deliberate test break (never trust a check you have not seen fail).

### Phase 3: Fresh-Context Multi-Agent Delivery Loop

For every new feature or bug fix once the harness is active, run this separated loop:

1. **Contract (Planner Context):**
   - Translate the user's goal into a concrete **Verification Contract** before writing production code.
   - Specify exact acceptance criteria: user flows, invariants, error states, UI/layout expectations, and required proof artifacts (test outputs, screenshots, traces).
2. **Build (Builder Context):**
   - Implement the change against the contract.
   - Run all Layer 1-2 deterministic checks locally until green.
   - Do not declare the feature verified from this context.
3. **Adversarial QA (Fresh-Context Evaluator):**
   - Spawn a new subagent with a completely fresh context. Pass only the **Verification Contract**, the `feature-map`, and access to the running app/codebase. Do **not** pass the Builder's reasoning, excuses, or scratch notes.
   - Instruct the Evaluator to act skeptically: boot the app, exercise happy paths and edge cases with real runtime tools, check console/server logs for silent errors, verify UI states visually or structurally, and grade pass/fail against every contract item.
4. **Dialectical Fix Cycle:**
   - If any check fails, return structured, reproducible failure evidence (exact steps, logs, failing assertions, screenshots) to a fresh Builder pass.
   - Cap autonomous fix loops (default: 3 cycles). If the issue persists, stop and escalate to the user with the exact root-cause evidence rather than burning tokens on guesswork.
5. **Artifact-First Handoff:**
   - Report completion with concrete verification artifacts (passing check summary, runtime evidence, visual/state proofs) so the user can trust the result without reading every line of diff or manually clicking through the app.

### Phase 4: Evolutionary Ratchet (Post-Task Hardening)

After completing a feature or fixing any bug found by the Evaluator or user:

1. Identify the root cause of any defect or friction encountered during the run.
2. Promote the lesson as high up the Inverted Trust Pyramid as possible:
   - Can an API or folder boundary make this mistake impossible? Refactor it.
   - Can a lint rule, type constraint, or dependency check catch it at build time? Add it with a clear remediation message.
   - Can an automated regression, E2E, or property-based test catch it? Add it.
   - Does the `feature-map` or runtime CLI need updating? Update it.
   - Only if none of the above apply, add a concise rule to prose instructions.
3. Periodically prune obsolete prose rules, dead code, and stale workarounds so the codebase remains a clean input for future agents.

## Gotchas

- **Correlated blind spots:** Even with a fresh context, an Evaluator from the same model family can share the Builder's blind spots. Anchor every Evaluator verdict in deterministic execution and real runtime output, never pure LLM code inspection.
- **Automating a sloppy inner loop:** Do not chain autonomous loops or auto-merge before Layers 1-3 reliably catch regressions; automating a weak loop only generates bugs faster at higher token cost.
- **Over-engineering early:** Match verification weight to risk. Start with strict types, boundary lints, and runtime E2E probes before introducing formal methods (TLA+/Lean), reserving formal verification for critical state machines or core algorithms.
- **Prose rule creep:** When `AGENTS.md` or rule files keep growing while lint/test coverage stays flat, stop adding prose and convert repeated rules into executable checks.
- **Unverified checks:** Always confirm a newly added lint rule or test actually fails on broken code before trusting it as a guardrail.
