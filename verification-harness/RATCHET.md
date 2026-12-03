# Evolutionary Ratchet

Branch of [`verification-harness`](SKILL.md) for turning caught or escaped defects into permanent environment upgrades.

## Steps

1. **Isolate the root cause class:** Name the structural reason the defect occurred (missing type or boundary constraint, silent runtime error, untested edge case, stale `feature-map`, or ambiguous contract) rather than treating it as an isolated typo.

2. **Promote up the Inverted Trust Pyramid:** Encode prevention at the highest feasible layer:
   - **Layer 1 (Architecture):** Refactor the API or directory boundary so the mistake is unrepresentable.
   - **Layer 2 (Static):** Add a type constraint, dependency rule, or lint rule whose error message directs the agent to the root-cause fix.
   - **Layer 3 (Runtime/Behavioral):** Add a regression, E2E, or property-based test, or extend the runtime CLI and `feature-map`.
   - **Layer 4 (Prose):** Add one concise prose rule only when Layers 1-3 cannot capture the judgment call.

3. **Prove red:** Confirm the new guardrail turns **red** against the original bug and green with the fix applied.

4. **Prune sediment:** Delete prose rules now enforced by executable checks, remove stale workarounds, and strip explanatory comments that justify hacks so the codebase remains clean input for future agents.

## Completion Criterion

The escaped defect class is blocked by a guardrail proven **red** on the original failure mode, and every prose rule superseded by that guardrail is removed.
