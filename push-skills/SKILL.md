---
name: push-skills
description: Capture reusable lessons from the current session as a skill, push it to HaoNgo232/skills, update the README, and sync all local coding agents.
disable-model-invocation: true
metadata:
  author: HaoNgo232
---

# Push skills

Turn the reusable experience of **this session** into a skill (new, or merged into an existing one), push it to `https://github.com/HaoNgo232/skills` (`master`), keep the repo `README.md` in sync, and install the updated skill into every local coding agent.

Nothing outside the temporary clone may change until the user confirms the draft. Never bypass the `skills` CLI security audit.

## 1. Extract the lessons

- Read the current conversation and the files, diffs, and commands it already produced. Keep only what you can verify; do not re-run destructive commands.
- Collect: verified workflow steps, concrete pitfalls (symptom → cause → fix), validation steps, and generalizable user rules/preferences.
- Scrub secrets, tokens, credentials, and private data. Replace absolute local paths with `$HOME` / `%USERPROFILE%`.
- Find the target skill by checking `$HOME/.agents/skills/` and the repo folders. If the session has two or more distinct topics, list the candidate skills with their main lessons (recommended first) and ask which to package. If there is no clear reusable lesson, say so and stop.

## 2. Draft in a fresh temp clone

```bash
tmp=$(mktemp -d)
git clone --depth 1 https://github.com/HaoNgo232/skills.git "$tmp/repo"
```

Use only this clone; never reuse an existing local clone (e.g. `skills-work`). Clean up `$tmp` when finished, including on failure.

Resolve the base for `<name>`:

- Local source is `$HOME/.agents/skills/<name>`, repo source is `$tmp/repo/<name>`.
- If both exist and differ, show the diff and ask the user which base to use (repo or local). If only one exists, use it.
- If the skill is new, propose a slug (`[a-z0-9-]`, max 64 chars), confirm it with the user, and start empty.

Write or merge the skill in `$tmp/repo/<name>/`:

- Preserve existing content when merging; add the session's lessons in the relevant sections.
- Carry over files changed inside the target skill folder (scripts, references). Never pull in unrelated project files.
- New skills are model-invoked (no `disable-model-invocation`) and written in English, with `name` matching the folder and a description that states what it does and when to use it. Keep existing invocation/metadata when updating an old skill.
- Structure the body around steps, concrete pitfalls, and validation. Keep `SKILL.md` small; move long details to `references/`.
- Drop runtime/secret files: `.git`, `.env*` except `.env.example`, `__pycache__`, `*.pyc`, `node_modules`, `*.log`, `*.tmp`, `*.bak`, `.DS_Store`, `scratch`, `*-last-active.txt`.

## 3. Update the README

In `$tmp/repo/README.md`, match the existing format and alphabetical order:

- Add a `### [<name>](./<name>/SKILL.md)` section for a new skill, with a concise description and the install block `npx skills add HaoNgo232/skills --skill <name>`.
- Update the description when an existing skill's description changed. Leave other entries untouched.

## 4. Validate and confirm

- Check frontmatter parses, `name` matches the folder, no secrets/private paths leaked, and no excluded files remain.
- `git -C "$tmp/repo" status --porcelain` must list only `<name>/` and `README.md`. If there are no changes, report that and stop.
- Show the user: skill name, key lessons, diff summary (plus the new/updated `SKILL.md`), README change, and the sync command/agents. Ask for explicit confirmation before continuing.

If the user declines, delete `$tmp` and stop; local skills, the remote repo, and agents stay untouched.

## 5. Push and sync (only after confirmation)

1. Write the confirmed draft to local: replace `$HOME/.agents/skills/<name>` with `$tmp/repo/<name>`.
2. Commit in the temp clone with one commit per skill: `feat(<name>): add skill` for a new skill, `chore(<name>): update from session` for an update. If multiple skills were selected, make one commit per skill in the same clone, then push once.
3. Push: `git -C "$tmp/repo" push origin HEAD:master`. If rejected as non-fast-forward, `git -C "$tmp/repo" pull --rebase origin master` and push once more.
4. Sync global agents with symlinks, only this skill (omit `--agent` so the CLI targets only agents detected on this machine):

   ```bash
   npx skills add HaoNgo232/skills --skill <name> --global --yes
   ```

5. Verify: `npx skills ls -g --json` shows `<name>` with the expected agents, and `git ls-remote origin refs/heads/master` matches the pushed commit SHA. Delete `$tmp` and report the commit SHA, changed files, and sync result.

If the push fails, stop and report. If push succeeds but sync fails or the audit blocks, report the pushed commit, the error, and the retry command; do not roll back and do not pass `--bypass-audit`.

## Done

`origin/master` contains the confirmed `<name>/` and matching `README.md`, the local skill matches the draft, every detected local coding agent has the skill synced, and the report names the commit SHA and sync outcome.
