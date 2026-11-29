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

### [commit](./commit/SKILL.md)
Splits the working tree into logical conventional commits, one concern each, with preflight secret checks and explicit staging.

### [design-preview](./design-preview/SKILL.md)
Publishes HTML designs to a phone-friendly review link on GitHub Pages: checks gh auth, reuses the existing preview repo for the project, and gives each review round its own folder so old versions stay intact.

### [fact-check](./fact-check/SKILL.md)
Verifies claims, news, and statements against primary sources with a structured evidence workflow.

### [gemini-voiceover](./gemini-voiceover/SKILL.md)
Generates Vietnamese or multilingual voiceover using Google Gemini TTS with Groq Whisper word-level timestamps, running standalone or in HyperFrames projects.

### [hao-voice](./hao-voice/SKILL.md)
Rewrites text into Hao's authentic, direct, and pragmatic human voice without AI buzzwords.

### [multitask-orchestrator](./multitask-orchestrator/SKILL.md)
Portable multitask coordination doctrine: pushes substantial work to background subagents, keeps the foreground for coordination, splits only for genuinely independent workstreams, and never redoes delegated work.

### [read-documents](./read-documents/SKILL.md)
Reads bulky or non-plain-text files (PDF, Word, PowerPoint, Excel, EPUB, images, audio, ZIP) by converting them to Markdown with Microsoft MarkItDown before reading.

### [search-assets](./search-assets/SKILL.md)
Searches and downloads copyright-free stock photos and 9:16 videos (Pexels, Pixabay, Unsplash, Wikimedia Commons) and authentic historical archive images with standalone multi-tier env loading and automated media preprocessing.

### [skill-eval](./skill-eval/SKILL.md)
Runs and grades evals for any skill that ships `evals/evals.json`: independent worker and grader, evidence-required grading, delta and regression against baseline, cost checks, and a KEEP / REWRITE / DROP verdict.

### [social-report-generator](./social-report-generator/SKILL.md)
Generates TikTok, Facebook Reels and YouTube Shorts performance reports as detailed or growth-overview A4 PDFs in Kami style with Times New Roman, data-backed recommendations, and optional config automation.

### [ux-workflow-and-interaction-auditor](./ux-workflow-and-interaction-auditor/SKILL.md)
UX workflow and interaction audit: detect clunky workflows, redundant clicks (excise tasks), attention fragmentation, missing UI states, cognitive overload, and form friction.

### [vieneu-tts](./vieneu-tts/SKILL.md)
Offline Vietnamese text-to-speech (TTS) and instant voice cloning using VieNeu-TTS v3 Turbo via Docker, with standard OpenAI-compatible HTTP endpoint.





---

## License

MIT License © 2026 [Ngo Gia Hao (HaoNgo232)](https://github.com/HaoNgo232)
