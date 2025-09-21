# /execute-prp

## Purpose
Follow an approved Product Requirements Prompt to implement the described feature end to end while
keeping diffs small, validated, and well documented.

## Inputs
- `PATH` – Path to the PRP to execute (for example `PRPs/generated_prp.md`).
- Optional operator notes about scope adjustments.

## Steps
1. Read the PRP and restate the goal and constraints to confirm understanding.
2. Break the work into commits or logical batches aligned with the PRP task list.
3. For each task:
   - Inspect the relevant code or docs.
   - Apply changes with clear comments only when intent is non-obvious.
   - Update or add tests mirroring the touched modules.
4. Run required validations after each major batch (tests, lint, type checks).
5. Summarize the work performed, validations run, and follow-up items.

## Output
Produce a markdown report containing:
- `## Completed`
- `## Tests`
- `## Follow-ups`
Call out any skipped items or assumptions so reviewers can respond quickly.
