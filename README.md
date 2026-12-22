# Skills

Personal storage repository for AI agent skills and automation tools.

---

## Installation

```bash
npx skills add HaoNgo232/skills
```

---

### [agent-dispatcher](./agent-dispatcher/SKILL.md)
Dispatches coding tasks to external AI coding agent CLIs (such as Cline CLI, OpenCode) with identity verification, anti-self-dispatch guards, and context window isolation.

```bash
npx skills add HaoNgo232/skills --skill agent-dispatcher
```

### [commit](./commit/SKILL.md)
Splits the working tree into logical conventional commits, one concern each, with preflight secret checks and explicit staging.

```bash
npx skills add HaoNgo232/skills --skill commit
```

### [content-rule](./content-rule/SKILL.md)
Vietnamese short-form video writing rules: viewer psychology for scrolling, hooks, and retention on TikTok, Reels, Shorts. Applied implicitly, never as a checklist.

```bash
npx skills add HaoNgo232/skills --skill content-rule
```

### [design-preview](./design-preview/SKILL.md)
Publishes HTML designs to a phone-friendly review link on GitHub Pages: checks gh auth, reuses the existing preview repo for the project, and gives each review round its own folder so old versions stay intact.

```bash
npx skills add HaoNgo232/skills --skill design-preview
```

### [fact-check](./fact-check/SKILL.md)
Verifies claims, news, and statements against primary sources with a structured evidence workflow.

```bash
npx skills add HaoNgo232/skills --skill fact-check
```

### [voiceover](./voiceover/SKILL.md)
Generate Vietnamese/multilingual voiceover via 9Router TTS and Whisper STT timestamps for scripts, TVCs, or HyperFrames. Clarifies model, voice, and STT mode by context.

```bash
npx skills add HaoNgo232/skills --skill voiceover
```

### [hao-voice](./hao-voice/SKILL.md)
Rewrites text into Hao's authentic, direct, and pragmatic human voice without AI buzzwords.

```bash
npx skills add HaoNgo232/skills --skill hao-voice
```

### [multitask-orchestrator](./multitask-orchestrator/SKILL.md)
Portable multitask coordination doctrine: pushes substantial work to background subagents, keeps the foreground for coordination, splits only for genuinely independent workstreams, and never redoes delegated work.

```bash
npx skills add HaoNgo232/skills --skill multitask-orchestrator
```

### [push-skills](./push-skills/SKILL.md)
Turns reusable experience from the current session into a skill, pushes it to this repo, updates the README, and syncs it to all local coding agents.

```bash
npx skills add HaoNgo232/skills --skill push-skills
```

### [read-documents](./read-documents/SKILL.md)
Reads bulky or non-plain-text files (PDF, Word, PowerPoint, Excel, EPUB, images, audio, ZIP) by converting them to Markdown with Microsoft MarkItDown before reading.

```bash
npx skills add HaoNgo232/skills --skill read-documents
```

### [search-assets](./search-assets/SKILL.md)
Search, visually vet via preview, and download stock photos/videos (Pexels, Pixabay, Unsplash), historical/public-domain media (Wikimedia), or real-world product/news images via 9Router Web Search, with 9:16 crop and blur thumbnail preprocessing.

```bash
npx skills add HaoNgo232/skills --skill search-assets
```

### [skill-eval](./skill-eval/SKILL.md)
Runs and grades evals for any skill that ships `evals/evals.json`: independent worker and grader, evidence-required grading, delta and regression against baseline, cost checks, and a KEEP / REWRITE / DROP verdict.

```bash
npx skills add HaoNgo232/skills --skill skill-eval
```

### [social-report-generator](./social-report-generator/SKILL.md)
Generates TikTok, Facebook Reels and YouTube Shorts performance reports as detailed or growth-overview A4 PDFs in Kami style with Times New Roman, data-backed recommendations, and optional config automation.

```bash
npx skills add HaoNgo232/skills --skill social-report-generator
```

### [ux-audit](./ux-audit/SKILL.md)
Cross-platform UX audit for web, desktop, and mobile apps through live browser/driver execution, objective UI measurements, and fresh-context cognitive walkthroughs.

```bash
npx skills add HaoNgo232/skills --skill ux-audit
```

### [verification-harness](./verification-harness/SKILL.md)
Designs, sets up, and evolves self-verifying software engineering environments and fresh-context multi-agent QA loops so AI agents ship stable software with minimal human review.

```bash
npx skills add HaoNgo232/skills --skill verification-harness
```

### [teammate](./teammate/SKILL.md)
Launch the full 8-route, 70-persona multi-agent Teammate orchestration system for Claude Code (or dispatch a single persona directly), with lazy-loaded personas, parent-managed succession, and adversarial verification gates.

```bash
npx skills add HaoNgo232/skills --skill teammate
```

### [vieneu-tts](./vieneu-tts/SKILL.md)
Offline Vietnamese text-to-speech (TTS) and instant voice cloning using VieNeu-TTS v3 Turbo via Docker, with standard OpenAI-compatible HTTP endpoint.

```bash
npx skills add HaoNgo232/skills --skill vieneu-tts
```

---

## License

MIT License © 2026 [Ngo Gia Hao (HaoNgo232)](https://github.com/HaoNgo232)
