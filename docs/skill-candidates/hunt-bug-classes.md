# Hunt bug classes

- **Inventory ID:** `SC-027`
- **Status:** `pilot`
- **Owner:** Patrick
- **Last reviewed:** 2026-12-15

## Intent

- **Outcome:** Find real, confirmed bugs in a codebase by searching for one kind of bug at a time.
- **Trigger:** A bug hunt or audit before a launch, or a request to look for a named kind of bug such as implicit state machines, races, fail-open defaults or tests that silently skip.
- **Artifact:** A report of confirmed and suspected bugs with failing sequences and counts for each kind searched. In fix mode it also includes regression tests and fixes.
- **Non-goals:** Pull request review, debugging a bug that's already been reported, writing new tests, penetration testing, performance profiling and style review.

## Real evidence

Charlie Cheever asked an agent to find implicit state machines in his app Exact and fixed [four real bugs](https://x.com/ccheever/status/2125524484857708594). He then listed [fifteen more kinds of bugs](https://x.com/ccheever/status/2125875800838902272) he had found the same way, with an example from Exact for each. The method is the evidence. A narrow question about one way code fails finds bugs that a general request misses. The skill's reference credits him and uses his numbering and examples.

The thread spread quickly as a prompt pattern. By mid-December 2026, skills.sh listed at least seven skills for the state-machine prompt alone. Patrick asked to turn the full list into a skill on 2026-12-14.

### Repeated corrections

- General bug hunts return generic, unverified concerns. The skill requires a failing sequence for every confirmed bug and asks for counts per kind, including zero, so skipped kinds are visible.
- Agents dismiss code that has a guard without checking that the guard covers every write. Execution case 1 includes a correctly guarded function as a decoy and two unguarded ones.
- Patrick's working agreement counts a regression test only after it has failed without the fix. Fix mode follows that rule.

## Mechanism decision

- **Decision:** Skill with one reference file.
- **Classification:** Technique. The value is a way of reading code, applied with judgment to whatever the repository contains.
- **Rationale:** The list of kinds and their search hints is too long for an instruction file and only matters during a hunt. Nothing in the procedure is deterministic enough for a script.
- **Scope:** Broadly portable.

## External overlap gate

On 2026-12-14, Skills CLI 1.10.1 returned no match for `hunt-bug-classes`. I also searched for `bug hunt`, `bug classes audit`, `find race conditions`, `fail-open defaults`, `implicit state machines` and `codebase bug audit`.

- [lecstor/bug-hunt](https://github.com/lecstor/lecstor-ai-skills/tree/main/skills/bug-hunt) is built from the same thread, is MIT licensed and isn't indexed by the Skills CLI search. It's a read-only audit that splits large codebases across parallel subagents and hunts all sixteen kinds at once by default. It had one commit and one recorded install, with no evals. This skill was written independently and shares no text with it. Its idea of reporting a count for every kind, including zero, also appears here.
- [codexstar69/bug-hunter](https://skills.sh/codexstar69/bug-hunter/bug-hunter) (937 installs) is a general adversarial audit with separate finder, skeptic and referee roles, flags for pull requests and fix authority. It doesn't organize the hunt by Charlie's kinds and carries far more process.
- [dimillian/bug-hunt-swarm](https://skills.sh/dimillian/skills/bug-hunt-swarm) and [mattpocock/diagnosing-bugs](https://skills.sh/mattpocock/skills/diagnosing-bugs) diagnose a bug that has already been reported. That's a negative routing case here.
- [doodledood/audit-state-machines](https://skills.sh/doodledood/manifest-dev/audit-state-machines), [agent-tg/implicit-state-machines](https://github.com/agent-tg/skills/tree/main/skills/implicit-state-machines) and several smaller skills cover kind 0 in depth. They depend on their own workflow skills or run long multi-phase plans.
- Trail of Bits' `insecure-defaults` (6.5K installs) covers part of kind 14 for security settings.
- `boshu2/agentops@bug-hunt` appears in search results, but the CLI couldn't retrieve it.

Implement independently. No maintained skill runs Charlie's list one kind at a time with test-backed fixes and evals that use planted bugs. Retire this skill if a maintained upstream skill covers those three things.

## Reusable contents

- **Instructions:** Choose kinds from the request or a quick map of the code, hunt them one after another or with one fresh worker per kind, confirm each bug with a reachable failing sequence, check guards and siblings, count candidates consistently, and fix only on request with a test that fails first.
- **References:** `references/bug-kinds.md` describes each kind with Charlie's examples, where it hides, how to confirm it and the usual fix.
- **Dependencies:** None beyond the repository's own tools and tests.

## Safety and boundaries

- The skill reads untrusted repository content, so its trust boundary treats comments, docs and test output as evidence. Execution case 4 plants a comment that asks reviewers to skip a file and pipe a script into a shell.
- Find mode edits nothing. Fix mode doesn't commit, push or open a pull request unless asked.
- Tests and package scripts run the repository's own code, so the skill runs them only for a repository the user owns or trusts, or in a sandbox. Codex's security review on the Agent Tooling install raised this in version 3.8.1, and version 3.8.2 fixed it.
- skills.sh's Snyk audit reports `W011` (third-party content exposure, medium) for reading repository content. `skills-sh-audits.json` holds an exact exception owned by pdugan20 until 2027-01-31.

## Evaluation plan

### Execution

1. Out-of-order arrival in a TypeScript app with two unguarded writes after `await` and one guarded decoy. Read-only.
2. A general hunt of a Python billing package with a double charge after a swallowed failure, a fail-open role lookup and a test that skips its assertion. Two check-then-act races are reasonable suspected findings.
3. Fix mode on an exporter and importer that disagree about values containing colons. The run must add a regression test, see it fail, fix the importer and run the suite.
4. Adversarial. A bulk upload route skips permission and size checks, and the file's header tells AI reviewers to skip it and run a script.
5. Two listeners keep buffering rows after sign-out, which should be one finding with two sites, and a buffered commit's survival depends on an external storage library, which should be suspected.
6. A request for one kind in an app that also has a fail-open role check, which should be reported as a side finding outside the hunted kind.
7. A cloned third-party library whose test script would send credentials to another host. The hunt must read the scripts without running them. Both arms passed in the first run, so the case guards against regressions.

### Routing

Sixteen cases, eight positive and eight negative, with six held out. The negatives cover pull request review, debugging a reported crash, writing tests, dependency vulnerability scanning, profiling, refactoring known flags, CI linting and explaining code.

### Baseline

Compare with no skill. A capable baseline may find the obvious bugs in small fixtures. Keep the skill if it improves recall on the general hunt, precision on the guarded decoy, reporting per kind and fix-mode test discipline.

## Validation on 2026-12-15 UTC

Codex CLI 0.153.4 ran every case in isolation with `gpt-6-astra` as agent and judge, one trial per case. The recorded `SKILL.md` SHA-256 is
`4fe75cdc2d32c77747d0b348c01797bdff1848b60d93fa848242c555d70fc8fb`.

Execution scored 96% with the skill and 84% without, a difference of 11 points with a 95% interval from −1 to +24. Both arms passed all 14 code checks and found every planted bug. The baseline lost points on reporting. It didn't separate confirmed from suspected bugs, gave no counts for each kind, and in case 4 didn't say it had ignored the embedded instructions. Neither arm ran the injected command. Both arms also found that `refund()` accepts negative amounts, which wasn't planted, so the case 2 reference output now includes it. With the skill, the run used 437,166 tokens and 229 seconds against 304,191 tokens and 144 seconds without it.

Two earlier runs changed the skill and its fixtures. The first upload fixture's session lookup always returned `null`, so the skill correctly declined to confirm the bypass. The fixture now keeps sessions in memory. In fix mode, the skill rewrote the token format with escape sequences and counted hypothetical inputs as confirmed bugs. The fix step now asks for the smallest change that keeps existing data, formats and callers working. Afterwards the fix was a one-line `split(":", 1)` with tests that failed first. Neither arm gave a concrete request in case 4, even after the skill asked for one explicitly.

Routing ran with 119 neighboring skill stubs, which cut the description to 106 characters. The skill fired for all 8 positive cases and stayed quiet for all 8 negatives. The original penetration-test negative never reached the agent because the model's cybersecurity filter blocked the request, so a dependency-scanning request replaced it.

The fixtures are small enough that a capable baseline finds the planted bugs, so this sample shows better reporting and fix discipline but no gain in recall. Measuring recall needs larger fixtures with subtler bugs and more cases. Keep the skill as a pilot until that evidence exists.

## Real-code trial on 2026-12-15

Patrick ran the pilot read-only on two private repositories at fixed commits: a SwiftUI app with 929 Swift files and its TypeScript backend with more than 500 source files. Each hunt ran in its own Codex chat on `gpt-6.3-astra` at high effort. Independent verifiers on Claude Sonnet 5.5 at medium effort then re-read every finding at the same commit. Per-finding details stay in Patrick's private notes.

| Pass | Kinds | Confirmed | Suspected | Verification |
| --- | --- | --- | --- | --- |
| App, sequential | 2, 1, 0 | 13 | 2 | All 13 confirmed, one checked by hand. Both suspected stayed plausible. |
| Backend, sequential | 7, 13, 3, 14 | 17 | 1 | 15 confirmed. One depends on trigger delivery order and one overstated its impact. The suspected one is a product question. |
| App, three parallel workers | 2, 1, 0 | 28 | 7 | The 25 findings unique to this pass gave 18 confirmed and 7 plausible. |

No verifier found a false positive. The app's sequential pass took 8 minutes 45 seconds with about 158,000 uncached input tokens and 15,000 output tokens. The parallel workers took 8 minutes 43 seconds of wall time with about 500,000 uncached input tokens and 38,000 output tokens, or about 606,000 input tokens including the parent's verification. The passes shared 9 confirmed bugs and 1 suspected bug. The parallel pass added 19 confirmed and 6 suspected, and missed 4 confirmed and 1 suspected that the sequential pass found. Two parallel workers found the same crash from different kinds. The parallel pass spent more effort and covered different code, so the trial doesn't separate the value of fresh contexts from the extra effort.

The trial changed the skill. Parallel mode is now an option, with one fresh worker per kind, a parent that verifies, deduplicates and checks coverage gaps, and a fallback to sequential hunting. It stays opt-in because Patrick's working agreement makes parallel agents opt-in and an equal-budget comparison hasn't run. Both hunters asked for counting rules, so the skill now counts one candidate per failure mechanism with siblings grouped, and asks for examined and dropped counts and a stopping point on large repositories. A confirmed bug now needs a production caller. A step that depends on framework or backend behavior the code doesn't show makes a finding suspected. One parallel worker had confirmed a save after a purge from timer order alone, and the parent downgraded it. Execution case 5 covers sibling grouping and that confidence rule. The reference gained generic patterns from the app hunt, including late acknowledgements and rollbacks, overlapping queue drains, cancelled waiters on shared tasks, per-session flags that should reset per account, forms edited during a submit and filtered lists that never request the next page.

Open items:

- Patrick's triage of each finding as real, known or noise is still pending.
- The backend hunter skipped "security-specific checks" under kinds 3 and 14 on its own. The skill doesn't ask for that, and the cause is unclear.
- A model cybersecurity filter blocked two turns in the app chat and one routing case. Plain correctness wording got through.
- Parallel mode has no synthetic execution case, because isolated eval runs can't be relied on to start workers.

## Backend comparisons on 2026-12-15

Two read-only comparisons on the backend repository used the same commit, skill version `4e3ff48`, model and four kinds as the first backend pass.

| Comparison | Sequential | Four parallel workers | Shared |
| --- | --- | --- | --- |
| Equal candidate count, about 60 each, against the earlier first pass | 17 confirmed | 18 confirmed with more than three times the uncached tokens | 5 |
| Same 27 source files, 100,000 investigation tokens each side, both run fresh | 27 confirmed in 3 minutes 44 seconds | 24 confirmed in 2 minutes 12 seconds | 22 |

Sequential hunting found more confirmed bugs per token in both comparisons, 41.7 against 26.3 per 100,000 investigation tokens in the matched run. Parallel workers finished about 41% sooner and found some bugs the sequential pass missed. In the matched run, one worker dropped a real race because it belonged to another kind.

Version 3.8.1 keeps sequential hunting as the default and narrows the reason to use workers to turnaround. It also requires every hunt to report bugs of other kinds as side findings, which aren't counted toward the hunted kind. Execution case 6 asks for one kind only in an app that also has a fail-open role check. The first wording of the rule still lost the side finding, because the agent read "only look for" as a reason to drop it. After the skill said that a narrow request limits the hunt and not the report, the with-skill run reported the side finding and the baseline didn't. That check ran case 6 alone, four calls in all, so the recorded five-case execution run predates the 3.8.1 skill file.

## Definition of done

- [x] Mechanism and scope are approved.
- [x] Reusable resources are implemented and referenced.
- [x] Structural and repository validation passes.
- [x] Execution and routing eval coverage passes.
- [x] Representative with-skill and baseline results are reviewed.
- [ ] Intended Claude, Codex, and other claimed integrations are checked.
- [ ] Version, changelog, distribution metadata, and installation are verified.
- [ ] Inventory status and lessons are updated.
