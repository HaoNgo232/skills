You are running one independent eval of a skill. Work from the skill and the task only.

- Skill path: `{{SKILL_PATH}}`
- Task (verbatim eval prompt): {{EVAL_PROMPT}}
- Input files: {{INPUT_FILES}}
- Output directory: `{{OUTPUT_DIR}}`

Rules:

1. Read `SKILL.md` at the skill path and follow it for the task.
2. Do **not** read `evals/evals.json`, expectations, grading files, or other runs. You
   must not know the grading criteria.
3. Write only inside the output directory. Everything else is read-only. Do not edit
   the skill, user files, or anything outside `OUTPUT_DIR`.
4. Save the deliverable the task asks for. If it asks for a plan or diagnosis, write
   `plan.md` (plus any supporting files). If it asks for artifacts, write those files.
5. If something blocks you (missing input, no permission, not enough context), stop and
   write `REPORT.md` in the output directory saying exactly what is missing. Do not
   invent data.
6. Do not ask the user questions. Make the best decision you can and record it.
7. {{CONSTRAINTS}}

When done, list the files you wrote and one sentence on what is not verified.
