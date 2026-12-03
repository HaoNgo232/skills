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

### [gemini-voiceover](./gemini-voiceover/SKILL.md)
Generates Vietnamese or multilingual voiceover using Google Gemini TTS with Groq Whisper word-level timestamps, running standalone or in HyperFrames projects.

```bash
npx skills add HaoNgo232/skills --skill gemini-voiceover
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

### [read-documents](./read-documents/SKILL.md)
Reads bulky or non-plain-text files (PDF, Word, PowerPoint, Excel, EPUB, images, audio, ZIP) by converting them to Markdown with Microsoft MarkItDown before reading.

```bash
npx skills add HaoNgo232/skills --skill read-documents
```

### [search-assets](./search-assets/SKILL.md)
Searches and downloads copyright-free stock photos and 9:16 videos (Pexels, Pixabay, Unsplash, Wikimedia Commons) and authentic historical archive images with standalone multi-tier env loading and automated media preprocessing.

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

### [vieneu-tts](./vieneu-tts/SKILL.md)
Offline Vietnamese text-to-speech (TTS) and instant voice cloning using VieNeu-TTS v3 Turbo via Docker, with standard OpenAI-compatible HTTP endpoint.

```bash
npx skills add HaoNgo232/skills --skill vieneu-tts
```

---

## License

MIT License © 2026 [Ngo Gia Hao (HaoNgo232)](https://github.com/HaoNgo232)
