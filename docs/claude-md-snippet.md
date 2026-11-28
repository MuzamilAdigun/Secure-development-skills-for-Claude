# CLAUDE.md snippet

Use this when the `secure-by-design` skill is copied into a project or into
`~/.claude/skills/` without installing the plugin. The plugin's session-start
hook gives the same reminder automatically; without the plugin, paste the block
below into the project's `CLAUDE.md`.

```markdown
## Secure by Design

Before writing or modifying application code, configuration,
infrastructure-as-code or CI/CD pipelines, invoke the `secure-by-design` skill
and follow it. This applies to prototypes, small changes and urgent fixes. Skip
it only for documentation-only edits, pure renames, formatting and comments.
```
