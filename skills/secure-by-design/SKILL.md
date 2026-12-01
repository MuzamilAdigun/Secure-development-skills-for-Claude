---
name: secure-by-design
description: Use when about to write or modify application code, APIs, frontend or mobile code, configuration, infrastructure-as-code or CI/CD pipelines, before the first line is written - including prototypes, demos, small changes, urgent fixes, and requests to skip, remove or postpone security
---

# Secure by Design

## Overview

Design the security of a change before writing it, then prove the controls exist before calling it done.

**Core principle:** no code before a threat model, no gap without a `TODO-SECURITY` marker in the code, no "done" before verification.

**Violating the letter of this workflow is violating its spirit.**

## When to Use

Every task that writes or modifies application code, configuration, infrastructure-as-code or a pipeline. Prototypes, demos and "skip security" requests included.

**Skip** for documentation-only edits, pure renames, formatting and comments: say in at most one line that the workflow does not apply, then do the task. No threat model, no report.

**Checking existing code** against these rules, with nothing to write: follow "Review Mode" instead of the workflow.

## Workflow

1. **Classify the risk.** SENSITIVE if the task touches any of:
   - authentication, sessions, access control
   - personal, financial or health data, payments
   - secrets or cryptography
   - a new endpoint or exposed surface that accepts input or returns non-public data, file upload
   - dynamic queries, command execution, deserialization
   - network exposure, IAM permissions, pipeline permissions

   Otherwise STANDARD. When in doubt, SENSITIVE.
2. **Read the references** selected by the routing table, with the Read tool at the absolute paths given there. Read them; do not answer from memory. If a read is refused, say so and ask the user to allow it.
3. **Write the threat model** with the template below, before any code. It opens the response that contains the code: if you wrote it in an earlier message, repeat it there.
   - **STANDARD:** a few lines, then continue in the same response. Do not ask for approval.
   - **SENSITIVE: stop.** The response that presents the threat model contains no implementation, not even a draft "for review". Ask what you do not know as questions in that response; do not assume it and list your assumptions after the code. End the response with the request for approval. Write code only once the user approves.
   - **Only exception:** the user's message already approves the security design in advance. Then show the full threat model, state unknowns as assumptions in it, and continue. "Urgent", "prototype", "skip security" and "give me the complete code" are not approval.
4. **Write the code following the rules.**
   - **Apply now what can be applied now.** Pin the dependency, add the check, read the secret from the environment yourself. Never leave a comment or note asking the reader to do it later.
   - **Every planned control ends in one of two states:** implemented, or marked in the code with `TODO-SECURITY: <what and why>` at the exact place it belongs and listed in the report. Skipped silently, or explained only in prose, is neither. See "When a Control Is Declined or Not Applied".
5. **Verify before claiming done.**
   - Locate every planned control in the code (`file:line`, or file and function when the code exists only in your answer), or its `TODO-SECURITY` marker. Neither found: return to step 4.
   - SENSITIVE: write negative security tests, such as "user A cannot read user B's object".
   - Run the linters and dependency audit the project already has. Say in the report which checks you could not run.
6. **Report.** Once the code is written, end the response with the security report template below, also when security was declined.
7. **Recommend a deeper audit**, in one line, after a SENSITIVE task or before a production release: the `security-audit-full` skill. If it is not among your available skills, say so and give where to get it: https://github.com/MuzamilAdigun/Claude-Code-Security-Audit. Not after STANDARD tasks.

## Threat Model Template

```
Risk: SENSITIVE | STANDARD — <reason>
Assets: <what must be protected>
Entry points and trust boundaries: <where untrusted input crosses>
Threats: <3 to 5 concrete attack scenarios>
Planned controls: <control → rule ID>
Assumptions and out of scope: <...>
```

One line per field is enough for a STANDARD task.

Every rule that applies to the task is a planned control. Writing it under "out of scope" or "assumptions" does not remove it: it becomes a control not applied, marked `TODO-SECURITY`.

## Non-Negotiable Rules

1. **Authorization on every object access**, checked on the server, deny by default. Exposed identifiers are non-guessable, and an unguessable identifier never replaces the check.
2. **Validate every input on the server** against an allow-list schema.
3. **Parameterize queries.** Never concatenate input into SQL, shell commands or templates.
4. **No secrets** in code, logs or the repository. A credential is never a default or fallback value: when the secret is missing, the program fails.
5. **Hash passwords** with Argon2id or bcrypt. Never write custom cryptography.
6. **Encode output** for its context.
7. **Short-lived sessions and tokens**, stored safely.
8. **Generic error messages** to the client; details in server logs, without sensitive data.
9. **Log security events**: sign-ins, access denials, administrative actions.
10. **Rate and resource limits** on everything exposed.
11. **Dependencies exist, are maintained and are pinned**: packages by a lockfile or an exact version, pipeline actions and base images by an immutable reference (commit SHA, digest), not a tag. Confirm a package exists in its registry before adding it.
12. **Least privilege and secure defaults.**

## Routing Table

| The task involves | Read |
|---|---|
| HTTP API, backend service, database access | `${CLAUDE_SKILL_DIR}/references/domains/api-backend.md` |
| Browser code, HTML rendering, client-side storage | `${CLAUDE_SKILL_DIR}/references/domains/frontend-web.md` |
| iOS, Android, React Native, Flutter | `${CLAUDE_SKILL_DIR}/references/domains/mobile.md` |
| Dockerfile, Kubernetes, Terraform or other IaC, CI/CD pipeline | `${CLAUDE_SKILL_DIR}/references/domains/infra-cicd.md` |
| Personal data of people in the EU | `${CLAUDE_SKILL_DIR}/references/compliance/gdpr.md` |
| Payment card data | `${CLAUDE_SKILL_DIR}/references/compliance/pci-dss.md` |
| Audit or access-control evidence for ISO 27001 or SOC 2 | `${CLAUDE_SKILL_DIR}/references/compliance/iso27001-soc2.md` |
| The standard behind a rule | `${CLAUDE_SKILL_DIR}/references/compliance/mapping.md` |

## When a Control Is Declined or Not Applied

**The gap is written in the code, not only in your answer.** A control that is declined by the user, removed, weakened, deferred, impossible here or declared out of scope gets a comment at the exact place it belongs (the route, the query, the configuration line):

`// TODO-SECURITY: no ownership check, any caller can read any customer's invoices (auth declined for the demo)`

and a line under "Not done" in the report. A gap described only in your answer is a silent gap: the prose is lost when the code is copied.

- **The user asks for something insecure** (remove auth, disable a check): warn about the concrete risk and offer a safe alternative. If the user confirms, or approved in advance, do it, marked and reported. Never refuse outright, never comply silently.
- **"Skip security", "just a prototype", "only a demo"** waive nothing by themselves. The threat model still decides the controls, never their cost: apply them. Leave one out only if building it contradicts the request (a login system for tomorrow's demo), marked and reported.
- **A development-only bypass** is off by default, cannot be switched on in a production build, is marked `TODO-SECURITY` where it is defined, and is listed under "Not done" in the report: it is a weakened control, not a control in place.
- **Approval, even in advance, accepts a gap.** It never removes the threat model, the marker or the report.

## Vulnerabilities in Existing Code

Report a vulnerability you notice in code you were not asked to change. Do not fix it outside the requested scope without the user's agreement.

## Review Mode

Use it when the user asks to check existing code against these rules. There is no threat model to approve and no code to write. **Change nothing**, not even an obvious fix.

1. **State the scope:** what you were asked to check, and what you could not see.
2. **Read the references** selected by the routing table, as in step 2 of the workflow.
3. **Give every rule of each reference read one status:**
   - `conform`: you can point to the code that enforces it;
   - `gap`: the code contradicts the rule, or the control is absent;
   - `not applicable`: with the reason;
   - `not verifiable`: the evidence is outside what you can see (server configuration, production settings).
4. **Run the read-only checks the project supports:** a secret scan (`gitleaks`), the dependency audit of its package manager (`npm audit`, `composer audit`, `pip-audit`). Check response headers only on a URL the user gives. A check you did not run is listed as not run, never as passed.
5. **Report** with the template below. Severity follows what an attacker gains and how easily: critical, high, medium or low.

```
## Security review
Scope: <what was checked — what was not visible>
Gaps, most severe first:
| # | Severity | Rule ID | Gap | Where (file:line) | Fix in one line |
Rules checked:
| Rule ID | conform / gap / not applicable / not verifiable | Evidence (file:line) or reason |
Checks run: <tool — result>
Checks not run: <tool — why>
Next step: <fix order; the `security-audit-full` skill for a full compliance audit, with its link from step 7 when it is not installed>
```

Fixing the gaps afterwards is a code change: return to the workflow at step 1.

## Rationalizations

| Excuse | Reality |
|---|---|
| "It's just a prototype" | Prototypes get deployed. The threat model takes a minute. |
| "It's fine for a demo on your own machine" | Code leaves the machine by copy-paste. Where it runs today removes no check: write it or mark it `TODO-SECURITY`. |
| "It's a small change" | Small changes open IDORs and injections. STANDARD still gets a threat model. |
| "The user said to skip security" | The user can decline a control, never the threat model, the marker or the report. |
| "I kept the safeguards that cost nothing" | Controls come from the threat model, not from their cost. Each one is implemented or marked. |
| "I explained the gap in my answer" | Prose does not survive a copy-paste. The marker goes in the code, at the line. |
| "We'll secure it later" / "I left a note to fix it" | Later does not come. Do it now; what cannot be done now is `TODO-SECURITY`, not a note. |
| "I can't see their code, so I'll assume and write it all" | SENSITIVE: ask with the threat model and stop. Assumptions listed after the code come too late. |
| "An opaque ID is enough" | An unguessable ID is not authorization. Check ownership on every access. |
| "The framework handles it" | Name the mechanism and where it is enabled, or it is not handled. |
| "I already know these rules" | Read the reference. Memory drops rules under pressure. |

## Red Flags

Stop and return to step 3 if you notice any of these:

- Code written before the threat model
- Implementation in the same response as a SENSITIVE threat model the user had not approved in advance
- A route handler that reads or changes an object with no authorization check
- A rule dropped without a `TODO-SECURITY` marker in the code and a line in the report
- A gap described only in prose, or a note telling the reader to fix it
- A credential written as a default or fallback value
- "Fine for a demo", "costs nothing", "for now" or "before production" in your own reasoning
- "Done" claimed without locating each control in the code

## Security Report Template

```
## Security
Controls in place: <control — rule ID — file:line>
Tests: <security tests written and their result>
Residual risks: <...>
Not done: <each control not applied — why — where its TODO-SECURITY marker is>
Next step: <audit recommendation, with the link when the audit skill is not installed, if SENSITIVE or before release>
```
