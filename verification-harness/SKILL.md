---
name: verification-harness
description: Verification harness for coding agents. Use when setting up automated QA for a repo, running fresh-context adversarial verification on a change, or ratcheting guardrails after a bug.
---
# Verification Harness

Build, run, and evolve self-verifying environments so coding agents ship stable software with minimal human QA or PR review.

## Branch Routing

Load only the branch file matching the current task:

- **Auditing or setting up a repo's QA environment, changing stacks, or closing a verifiability gap:** read [`AUDIT-AND-SETUP.md`](AUDIT-AND-SETUP.md).
- **Implementing a feature or bug fix under an active harness:** read [`DELIVERY-LOOP.md`](DELIVERY-LOOP.md).
- **Hardening guardrails after an evaluator or human catches a bug:** read [`RATCHET.md`](RATCHET.md).

## Core Principles

- **Inverted Trust Pyramid:** Invest from highest leverage to lowest: (1) codebase and architecture constraints that make invalid states unrepresentable, (2) automated static checks (types, linters, boundary rules, fast tests), (3) runtime and behavioral verification (live execution, UI/API drivers, property-based or formal checks), and (4) prose rules (`AGENTS.md`, prompts) reserved strictly for judgment calls.
- **Fresh-context evaluation:** Separate planning, building, and judging across real context boundaries. The evaluator inspects only the contract, the running app, and runtime tools so it grades behavior instead of author intent.
- **Proof over reading:** Anchor every verdict in live execution artifacts (exit codes, logs, DOM/API assertions, screenshots, state traces). When the environment cannot execute real verification, treat that gap as a blocking risk and propose concrete tooling or architectural upgrades.
- **Red before green:** Confirm every new guardrail fails (**red**) on a deliberate fault before trusting it as a check.
- **Evolutionary ratchet:** Promote every escaped defect up the trust pyramid into a permanent executable check, and prune stale prose rules so the codebase stays clean input for future agents.
