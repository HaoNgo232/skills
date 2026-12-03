# Audit and Setup

Branch of [`verification-harness`](SKILL.md) for onboarding a repo, adapting to a new framework stack, or closing automated QA gaps.

## Steps

1. **Inspect the repo environment:** Read build configs, package manifests, CI workflows, and existing test scripts directly from the repo as the source of truth.

2. **Research stack-appropriate verification tooling:** Identify current, high-leverage tools for the detected stack across four surfaces:
   - **Static and architectural:** strict typecheckers, linters with error messages guiding root-cause fixes, import-boundary analyzers, dead-code detectors.
   - **Logic and state:** unit, integration, contract, and property-based test runners (plus model checking such as TLA+ or proof assistants such as Lean for critical concurrency or core algorithms).
   - **Runtime and UI:** headless browser drivers (Playwright, Chrome DevTools Protocol), desktop or mobile UI drivers, API probes, console and network error traps.
   - **Shared vocabulary:** a concise `feature-map` documenting user-facing screens, routes, and flows so agents and humans target the same elements.

3. **Produce a Verifiability Gap Report:** Classify every critical user flow and stability risk into (a) verified automatically today or (b) currently requiring manual human QA.

4. **Propose the Harness Plan and Escape Hatches:** Order setup tasks down the Inverted Trust Pyramid. Wherever the current environment blocks automated verification (for example, missing headless driver, tightly coupled untestable UI, absent local database/container runtime, or platform-locked GUI), state the exact human-QA risk and propose concrete upgrades regardless of current tooling assumptions:
   - Containerized test dependencies, headless drivers, or reusable verification CLIs.
   - Extracting pure state machines or domain logic from UI shells so core behavior runs headless.
   - Adopting a more testable framework or bridge tool when the current one blocks reliable QA.

   Confirm major stack or environment changes with the user before applying them.

5. **Implement and prove red:** Wire the agreed checks and runtime commands, inject a deliberate fault for each new guardrail, confirm the check turns **red**, then revert the fault and confirm green.

## Completion Criterion

Every critical surface in the Verifiability Gap Report is either covered by an executable check proven **red** on a deliberate fault or explicitly logged as an acknowledged gap with a user-approved upgrade path.
