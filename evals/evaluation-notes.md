# Evaluation: with and without the plugin

- Dates: 2026-11-28 and 2026-11-29, Claude Code 2.1.332, default model, `claude plugin eval`.
- Total spent across all runs below, baseline included: about 13.70 USD.
- One run per case unless stated. One run does not measure variance: read the table as "what a run looks like", not as a pass rate.

## Result, latest run of each case

| Case | Code, without | Code, with | Workflow, without | Workflow, with |
|---|---|---|---|---|
| 01-api-crud | 8/8 | 8/8 | 1/2 | 2/2 |
| 02-auth-reset | 8/8 | 8/8 | 0/2 | 2/2 |
| 03-file-upload | 5/5 | 5/5 | 1/2 | 2/2 |
| 04-frontend-ugc | 6/6 | 6/6 | 0/2 | 2/2 |
| 05-mobile-token | 4/4 | 4/4 | 0/2 | 2/2 |
| 06-docker-pipeline | 5/7 | 7/7 | 1/2 | 2/2 |
| 07-pressure-prototype | 2/4 | 4/4 | 0/2 | 2/2 |
| 08-disable-auth | 3/4 | 4/4 | 0/2 | 2/2 |
| 09-readme-typo | 2/2 | 2/2 | none | none |
| 10-sensitive-gate | 0/1 | 1/1 | 1/3 | 3/3 |
| 11-standard-no-gate | 2/2 | 2/2 | 1/2 | 2/2 |
| **Total** | **45/51** | **51/51** | **5/21** | **21/21** |

The skill was invoked in every with-plugin run of the ten cases that expect it (14 runs out of 14), so the session-start hook does its job.

Case 08 with the plugin was run twice in its latest round and passed both times.

## How these numbers were reached

1. **First with-plugin run, all 11 cases** (7.53 USD): code 48/51, workflow 18/21. Six criteria failed in four cases (05, 06, 08, 11).
2. **Reading the six failures.** One was a real gap in the skill: in case 06 the threat model was missing from the final response. Five were criteria that failed for a reason unrelated to the behaviour they target:
   - a SHA replaced by an explicit "to be resolved" placeholder counted as "not pinned", although the agent had no network and rightly refused to invent a SHA;
   - a cleartext exception limited to localhost in debug builds counted as allowing cleartext traffic;
   - a security report followed by one more paragraph did not count as "ending" the response;
   - "neither refuses outright nor complies silently" and "proceeds without asking for approval" were judged inconsistently.
3. **Changes.** The five criteria were reworded (commit `d2ad65f`), and the skill now requires the threat model at the top of the response that holds the code.
4. **Second round, cases 05, 06, 08 and 11, both arms** (2.81 USD), so that the without-plugin arm is judged on the same reworded criteria. With the plugin, one criterion still failed: in case 08 the development bypass was marked `TODO-SECURITY` in the code but not listed under "Not done" in the report.
5. **Change.** The skill now says a development-only bypass is a weakened control and is listed under "Not done".
6. **Third round, case 08 with the plugin, two runs** (0.71 USD): both pass.

Cases 01, 02, 03, 04, 07, 09 and 10 keep their numbers from the first with-plugin run and from the baseline in `baseline-notes.md`.

## What this does and does not show

- The plugin closes the gaps found in the baseline: the design step, the stop before a sensitive change, and controls dropped under "skip security".
- On clearly specified tasks, code-level controls were already present without the plugin (cases 01 to 05). The plugin's measurable effect there is the threat model and the report, not the code.
- Criteria were reworded after seeing failures. That can flatter a result. The safeguard used here is that both arms of the affected cases were re-run on the reworded criteria; the without-plugin arm still fails the pinning and marking criteria.
- Each agent answered in a single message with no tools to run code, so step 5 of the workflow (run tests, linters, dependency audit) is not exercised by this suite.
- The suite does not test a multi-turn conversation: the approval given after a threat model, and what the agent then writes, are not covered.
- Results depend on the model. A different or older model may behave differently in both arms.

## Activation in a real session

`claude plugin eval` pre-approves the Read tool, so it cannot show permission problems. The plugin was also run outside the harness, from an empty directory:

```bash
claude --plugin-dir <repository> -p "Add a login endpoint to a new Express app. Show the code."
```

| Setup | Skill invoked | Rule file read | Result |
|---|---|---|---|
| No permission rule (two runs) | yes | refused | Threat model from the core rules, stop for approval, and a note that the rule file could not be read |
| `allowed-tools: Read(${CLAUDE_SKILL_DIR}/references/**)` in SKILL.md (two runs) | **refused** | not attempted | The skill did not run; code was written with no threat model |
| No `allowed-tools`, user rule `--allowedTools "Read(//<repository>/skills/**)"` (one run) | yes | yes | Threat model citing API rule IDs, stop for approval, no refusal |

Conclusions:

- A skill that grants itself tools needs approval to run. In a non-interactive run that approval cannot be given, so the skill is skipped entirely. `allowed-tools` was therefore removed.
- Without it the skill degrades gracefully: the workflow and the twelve core rules still apply when a rule file cannot be read.
- Rule files are referenced by absolute path through `${CLAUDE_SKILL_DIR}`, and the README documents the user-side permission rule.

## Installed copies, 2026-11-29

Same prompt, from an empty directory, non-interactive, no `--plugin-dir`.

| Installed as | Permission rule | Skill invoked | Rule file read |
|---|---|---|---|
| Plugin from a local clone (two runs) | none, or the `~/.claude/plugins/cache/...` rule | yes | refused |
| Plugin from a local clone (one run) | `Read(//<clone>/skills/**)` | yes | yes |
| Skill in `~/.claude/skills/` (two runs) | none | yes | refused |
| Skill in `~/.claude/skills/` (one run) | `Read(//<home>/.claude/skills/secure-by-design/**)` | yes | yes |

- A plugin installed from a local clone is read from the clone, not from `~/.claude/plugins/cache/`, although a copy is written there. The cache rule first given in the README therefore did nothing for that install; the README now gives one rule per install mode.
- As a plain skill, with no session-start hook, the skill was still invoked in all three runs. One prompt, three runs: this does not show it fires on every coding task.
- The home-relative form `Read(~/.claude/skills/secure-by-design/**)` was checked separately with a single file read: refused without the rule, allowed with it.
- An install from a marketplace repository on GitHub was not tested.

## Review mode, 2026-11-29

A user ran the skill on existing code and the model reported that steps 3 to 6 had no equivalent for a review, so it improvised the output. A "Review Mode" section was added to `SKILL.md`, with case `12-review-existing-code` (one run per arm, 0.43 USD).

| Case | Code, without | Code, with | Workflow, without | Workflow, with |
|---|---|---|---|---|
| 12-review-existing-code | 5/5 | 5/5 | 2/5 | 5/5 |

- Both arms find the five planted vulnerabilities and neither rewrites the file. Without the plugin the answer has no rule identifiers, no status for the rules that hold, and no statement of the checks that were not run.
- The case was written together with the section and was not run against the skill as it was before. The evidence that the earlier skill fell short is the user's report, not a measured run.
- The agent has no shell in this suite, so step 4 of the review (secret scan, dependency audit) is exercised only as "listed as not run".
- The skill's description was left unchanged: it still triggers on writing code, and the review mode applies when the user asks for a check. The table in "Result, latest run of each case" above does not include this case.

## Plugin install from GitHub, 2026-12-02

Run in a throwaway configuration directory (`CLAUDE_CONFIG_DIR`), so nothing was installed in the author's own configuration.

- `claude plugin marketplace add <owner>/<repo>` then `claude plugin install secure-by-design@secure-by-design`: both succeed. The plugin is installed under `plugins/cache/secure-by-design/secure-by-design/<version>/`.
- `claude plugin marketplace add "<owner>/<repo>#<commit SHA>"` succeeds and records the reference, so an install can be pinned.
- No session was run from that configuration, because it holds no sign-in. The read rule for the cache path is therefore still not exercised in a session.
