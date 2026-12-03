# Delivery Loop

Branch of [`verification-harness`](SKILL.md) for implementing features and bug fixes with fresh-context adversarial verification.

## Steps

1. **Draft the Verification Contract (Planner context):** Before editing production code, specify explicit, checkable acceptance criteria covering happy paths, error states, invariants, UI/layout assertions, and required **proof** artifacts (command outputs, screenshots, traces).

2. **Build to static green (Builder context):** Implement the change against the contract and run all Layer 1-2 deterministic checks (types, lint, boundary rules, unit and integration tests) until green. Stop here and hand off behavioral certification to the Evaluator.

3. **Dispatch Fresh-Context Evaluator:** Spawn a separate subagent across a real context boundary. Pass only:
   - The Verification Contract.
   - The `feature-map` and runtime verification commands.
   - Access to the running build and codebase.

   Withhold the Builder's reasoning, scratch notes, and explanations so the Evaluator grades actual behavior rather than author intent. Instruct the Evaluator to boot the app, exercise happy paths and edge cases with real runtime tools, inspect console and server logs for silent errors, and grade pass/fail with reproducible **proof** per contract item.

4. **Run the dialectical fix cycle:** When any criterion fails, send only the Evaluator's structured failure evidence (repro steps, logs, failing assertions, screenshots) to a fresh Builder pass, then re-run a fresh Evaluator. Cap autonomous fix cycles at 3; if still failing, halt and escalate to the user with the exact root-cause evidence.

5. **Deliver artifact-first handoff:** Report completion with concrete **proof** artifacts (passing check summary, runtime outputs, screenshots, or state traces) so the user can trust the result directly without reading raw diffs or clicking through the app.

## Completion Criterion

Every item in the Verification Contract carries a passing **proof** artifact produced by a fresh-context Evaluator executing the real build, with zero unresolved static, console, or runtime errors.
