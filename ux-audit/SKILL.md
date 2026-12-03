---
name: ux-audit
description: Cross-platform UX audit for web, desktop, and mobile apps. Use when auditing a live UI, reviewing user flows for friction, or checking layout and accessibility.
---
# UX Audit

Audit web, desktop, and mobile applications through live execution, objective UI measurements, and fresh-context user walkthroughs so findings reflect real user friction rather than theoretical code guesses.

## Workflow

### 1. Detect Platform and Live Inspection Driver

Identify the app stack and select the matching live UI driver:

- **Web, Electron, or Tauri WebView:** Chrome MCP (preferred for authenticated sessions), Playwright MCP, or Playwright CLI paired with [`scripts/dom-probe.js`](scripts/dom-probe.js). Prefer the live or staging URL when available so real latency, assets, and auth are tested.
- **Desktop Native (Slint/Rust, Qt/PySide6, GTK, Win32, macOS):** Framework UI inspection backend (for Slint, the `mcp` feature or `i-slint-backend-testing` via `ElementHandle` and `ElementQuery`), OS accessibility tree (UI Automation, AT-SPI, AX), and window screenshot capture.
- **Mobile (Android, iOS, Flutter, React Native):** Maestro (`maestro mcp`) or Appium (`appium-mcp`) against a running emulator, simulator, or device.

If no live driver is available for the detected stack, report the gap upfront and propose the exact setup (such as enabling Slint's `mcp` feature, installing `maestro mcp`, or attaching Playwright/Chrome MCP) instead of fabricating runtime scores. Scope fallback findings strictly to verifiable code-level defects (missing empty or error states, lost state on Back, broken keyboard submission, or unsaved modal data loss).

### 2. Layer 1 - Measured UI Probe (Objective)

Probe at least two screen or window sizes and collect runtime logs:

- **Web / WebView:** Test at **desktop (`1440x900`)** and **mobile (`390x844`)** viewports, scroll to mount lazy content, run [`scripts/dom-probe.js`](scripts/dom-probe.js) for overflow, tap target size, broken images, unlabeled controls, and solid-background WCAG 2.2 AA contrast, and capture console errors plus failed network requests (`HTTP >= 400`).
- **Desktop Native:** Inspect the accessibility tree and window screenshots at both default and minimum supported window sizes. Check clipped or overlapping widgets, missing accessible labels or roles, broken keyboard and Tab focus order, and stderr or runtime errors.
- **Mobile:** Inspect the view hierarchy and device screenshots across compact and standard screen sizes. Check clipped text, undersized touch targets (`< 44x44pt` or `48x48dp`), unlabeled controls, and runtime or crash logs.

### 3. Layer 2 - Fresh-Context Cognitive Walkthrough (Experiential)

1. Run this pass before reading source code (or dispatch a fresh-context subagent with zero codebase context) so the auditor experiences the UI like a first-time user.
2. Pick 1 to 3 core user tasks (for example, onboarding, creating a primary record, filtering and returning via Back, or completing a key form).
3. Step through each task in the running app and capture a screenshot at every transition. At each step, verify:
   - **Next action clarity:** Is the next step obvious without instructions?
   - **Control clarity:** Are labels specific and controls visible without guessing hover-only or unlabeled icons?
   - **Excise friction:** Are there redundant modals, tabs, or navigation hops that do not advance the user's goal?
   - **Feedback and recovery:** Does the UI respond within `400ms` (or show clear pending state), and do Back, Refresh, Cancel, and error recovery preserve user work?

### 4. Layer 3 - Evidence-Backed Root-Cause Trace

Open source files (`.tsx`, `.slint`, `.rs`, `.py`, `.dart`, etc.) **only after** Layers 1 and 2 confirm real defects. Trace each confirmed issue to the exact component, layout rule, or state handler and propose a concrete fix.

## Report Format

Keep the report high-signal and grouped into three tiers:

- **Blockers:** Broken flows, silent data loss, keyboard or responsive failures, console, API, or runtime crashes.
- **Friction:** Excise steps, unclear next actions, slow or missing feedback, verified accessibility or target-size failures.
- **Polish:** At most 3 highest-impact refinements.

Attach live **proof** to every finding: platform and viewport or window size, objective metric or repro steps, screenshot reference, and the exact file or component fix.

## Completion Criterion

At least two target viewport or window sizes are probed live with the platform-appropriate driver, at least one core user flow is walked with step screenshots, and every reported issue carries reproducible **proof** from the running app (or an explicit driver-gap disclosure with concrete setup steps).
