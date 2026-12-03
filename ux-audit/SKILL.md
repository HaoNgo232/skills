---
name: ux-audit
description: Browser-driven UX audit for web apps. Use when auditing a live UI, reviewing user flows for friction, or checking responsive layout and accessibility issues.
---
# UX Audit

Audit web applications through live browser execution, objective DOM measurements, and fresh-context user walkthroughs so findings reflect real user friction rather than theoretical code guesses.

## Workflow

### 1. Detect Browser Tool and Target URL

1. Detect an available browser runner in priority order: Chrome MCP (best for authenticated apps using an active session), Playwright MCP, or Playwright CLI.
2. Resolve the target URL from the user prompt, project config, or a running local dev server. Prefer the live or staging build when available so real latency, assets, and auth are tested.
3. If no browser tool is available, state the limitation upfront instead of fabricating runtime scores, and restrict the audit to verifiable code-level defects (missing empty or error states, lost URL filter state on Back, broken keyboard submission, or unsaved modal data loss).

### 2. Layer 1 - Measured DOM Probe (Objective)

1. Open the target URL at **desktop (`1440x900`)** and **mobile (`390x844`)** viewports. Scroll top-to-bottom so lazy-loaded content mounts.
2. Execute [`scripts/dom-probe.js`](scripts/dom-probe.js) inside the page context at each viewport to collect objective W3C DOM measurements:
   - Horizontal overflow (`scrollWidth > clientWidth` and offending elements).
   - Undersized interactive tap targets (`< 44px` on mobile, `< 24px` on desktop, excluding inline text links).
   - Broken images (`complete && naturalWidth === 0`).
   - Unlabeled interactive controls (buttons, icon links, inputs lacking accessible names).
   - WCAG 2.2 AA contrast failures on verifiable solid backgrounds (gradient, image, and translucent overlays are skipped to avoid false positives).
3. Record all console errors and failed network requests (`HTTP >= 400`) observed during page load and interaction.

### 3. Layer 2 - Fresh-Context Cognitive Walkthrough (Experiential)

1. Run this pass before reading source code (or dispatch a fresh-context subagent with zero codebase context) so the auditor experiences the UI like a first-time user.
2. Pick 1 to 3 core user tasks (for example, onboarding, creating a primary record, filtering and returning via Back, or submitting a key form).
3. Step through each task in the live browser and capture a screenshot at every transition. At each step, verify:
   - **Next action clarity:** Is the next step obvious without instructions?
   - **Control clarity:** Are labels specific and controls visible without guessing hover-only icons?
   - **Excise friction:** Are there redundant modals, tabs, or navigation hops that do not advance the user's goal?
   - **Feedback and recovery:** Does the UI respond within `400ms` (or show clear pending state), and do Back, Refresh, Cancel, and error recovery preserve user work?

### 4. Layer 3 - Evidence-Backed Root-Cause Trace

Open source files **only after** Layers 1 and 2 confirm real defects. Trace each confirmed issue to the exact component, style rule, or state handler and propose a concrete fix.

## Report Format

Keep the report high-signal and grouped into three tiers:

- **Blockers:** Broken flows, silent data loss, keyboard or mobile failures, console or API crashes.
- **Friction:** Excise steps, unclear next actions, slow or missing feedback, verified DOM/WCAG failures.
- **Polish:** At most 3 highest-impact refinements.

Attach live **proof** to every finding: viewport, DOM metric or repro steps, screenshot reference, and the exact file or component fix.

## Completion Criterion

Both desktop (`1440x900`) and mobile (`390x844`) viewports are measured with `scripts/dom-probe.js`, at least one core user flow is walked live with step screenshots, and every reported issue carries reproducible **proof** from the running app (or an explicit disclosure when no browser runner is available).
