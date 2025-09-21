# /generate-prp

## Purpose
Transform a well-scoped feature brief into a Product Requirements Prompt (PRP) that Codex agents can
execute. The PRP should clarify intent, list validation steps, and capture all relevant context.

## Inputs
- `PATH` – Path to a markdown brief (often `PRPs/INITIAL.md`).
- Optional supporting notes pasted by the operator.

## Steps
1. Read `PRPs/templates/prp_base.md` to confirm the required sections and terminology.
2. Review the feature brief and summarize the core objective in one paragraph.
3. Enumerate explicit requirements, edge cases, and constraints.
4. Identify dependencies (code, services, docs) the agent must inspect.
5. Outline validation tasks (tests, lint, type checks, manual QA) with commands.
6. Add sequencing that groups related work into numbered tasks that mirror the base template.
7. Flag unknowns or risks that require human confirmation.

## Output
Return a markdown PRP that instantiates `PRPs/templates/prp_base.md`:
- Preserve every heading from the base template (Purpose, Why, What, Success Criteria, All Needed
  Context, Implementation Blueprint, Validation Loop, etc.) and replace placeholders with concrete
  project details.
- Keep YAML, bash, and python code fences where the template expects them, filling in the missing
  specifics.
- Ensure list items are action oriented and validations are copy-pastable.
