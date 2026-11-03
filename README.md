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

### [fact-check](./fact-check/SKILL.md)
Verifies claims, news, and statements against primary sources with a structured evidence workflow.

### [gemini-voiceover](./gemini-voiceover/SKILL.md)
Generates Vietnamese or multilingual voiceover using Google Gemini TTS with Groq Whisper word-level timestamps, running standalone or in HyperFrames projects.

### [hao-voice](./hao-voice/SKILL.md)
Rewrites text into Hao's authentic, direct, and pragmatic human voice without AI buzzwords.

### [orchestrator](./orchestrator/SKILL.md)
Coordinates complex multi-file tasks by planning, classifying dependencies into execution waves, and delegating subtasks to specialized subagents instead of direct ad-hoc code edits.

### [read-documents](./read-documents/SKILL.md)
Reads bulky or non-plain-text files (PDF, Word, PowerPoint, Excel, EPUB, images, audio, ZIP) by converting them to Markdown with Microsoft MarkItDown before reading.

### [search-assets](./search-assets/SKILL.md)
Searches and downloads copyright-free stock photos and 9:16 videos (Pexels, Pixabay, Unsplash, Wikimedia Commons) and authentic historical archive images with standalone multi-tier env loading and automated media preprocessing.

### [skill-eval-gate](./skill-eval-gate/SKILL.md)
Validates an AI skill under development by running delta evals (with vs without skill), regression vs baseline, cross-model/tool stability, fresh-context portability, and token cost; returns a KEEP / REWRITE / DROP verdict.

### [ux-workflow-and-interaction-auditor](./ux-workflow-and-interaction-auditor/SKILL.md)
UX workflow and interaction audit: detect clunky workflows, redundant clicks (excise tasks), attention fragmentation, missing UI states, cognitive overload, and form friction.





---

## License

MIT License © 2026 [Ngo Gia Hao (HaoNgo232)](https://github.com/HaoNgo232)
