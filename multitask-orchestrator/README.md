# multitask-orchestrator

Portable "multitask mode" doctrine: delegate substantial work to background
subagents, keep the foreground for coordination, avoid over-decomposition.

## Files

- `SKILL.md` — skill-format doctrine (frontmatter + operating rules).
- `prompt.md` — self-contained system prompt / custom-instruction block.
- `README.md` — this file.

## Install

Claude Code / Cursor skills:

```
cp -r multitask-orchestrator ~/.claude/skills/
```

Windows PowerShell:

```
Copy-Item -Recurse multitask-orchestrator "$HOME\.claude\skills\"
```

Cursor rules: paste the contents of `prompt.md` into a `.mdc` rule
(`.cursor/rules/multitask.mdc`) or your Cursor user rules.

`AGENTS.md`: append `prompt.md` to the repo's `AGENTS.md` (or `CLAUDE.md`).

Any other agent: paste `prompt.md` into its custom instructions, system prompt,
or rules field. It is standalone and needs no other file.

`SKILL.md` and `prompt.md` both instruct the agent to fall back to serial
foreground work when the host cannot spawn subagents, so one file works across
agents with and without a Task tool.
