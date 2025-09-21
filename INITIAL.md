## FEATURE:

Describe the Codex-native capability you want to implement. Be explicit about expected behaviour,
validation commands, and any follow-up tasks.

## EXAMPLES:

- Use `/examples/docs-codex` materials (for example `examples/docs-codex/Codex_CLI_and_Cursor_Guide.md`)
  to highlight patterns or workflows to mirror.
- Reference code snippets or scripts within this repository that demonstrate the desired approach.

## DOCUMENTATION:

- Link to official Codex CLI docs, quickstart guides, and any third-party APIs.
- Mention internal files (AGENTS.md, docs/, tests/) that the agent must consult.

## OTHER CONSIDERATIONS:

- Remind the agent that Codex slash prompts do not auto-populate `$ARGUMENTS`; include the target
  file paths directly in the conversation.
- Capture edge cases, approval policy requirements, or environment constraints (macOS, Linux, WSL).
- Note any manual validation steps or sign-off criteria beyond automated tests.
