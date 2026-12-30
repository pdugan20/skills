# Plan Linear work

- **Inventory ID:** `SC-028`
- **Status:** `validated`
- **Owner:** Patrick
- **Last reviewed:** 2026-12-30

## Intent

- **Outcome:** Turn an idea, notes or a rough list into Linear work that someone can pick up without asking what it means. Keep the tracker accurate through delivery.
- **Trigger:** A request to create or plan a project, split work into issues, tidy a description, post progress or reconcile Linear after delivery.
- **Artifact:** A draft to review, then the saved projects, milestones, issues or updates.
- **Non-goals:** Building an issue, answering status questions, or connecting an app to the Linear API.

## Real evidence

Patrick plans his personal projects in Linear through agents. A project with 20 issues, planned and run over two days in December 2026, supplied most of the rules.

### Repeated corrections

- Agents treated a question or an approved plan as permission to start. The skill stops after saving.
- Agents saved work before he'd seen it. The skill shows a draft first.
- Linear marked two issues Done when their first pull requests merged, although more were planned. The skill says which words link a pull request without closing its issue.

## Mechanism decision

- **Decision:** Skill with no scripts or references.
- **Classification:** Pattern.
- **Rationale:** Planning and closeout both require judgment about scope and acceptance. The consuming project decides when to invoke the skill and what the agent may change.
- **Scope:** Broadly portable. Workspaces, owners and approval rules stay in the user's own instructions, which win over the skill. No agent supports one skill extending another, so those rules live in a file that the instructions point to.

## External overlap gate

On 2026-12-24, Skills CLI 1.11.0 returned no match for `plan-linear-work`. I also searched for `linear`, `linear project planning` and `write linear issues`.

- [openai/skills `linear`](https://skills.sh/openai/skills/linear) (11.4K installs) covers connecting Linear, a list of tools and generic workflows. It doesn't size work, ask for review or handle early closing.
- [schpet/linear-cli](https://skills.sh/schpet/linear-cli/linear-cli) and [stablyai/orca](https://skills.sh/stablyai/orca/orca-linear) run Linear through their own command-line tools.
- [jungvonmatt `write-ticket`](https://skills.sh/jungvonmatt/agent-toolkit/write-ticket) writes single tickets for several trackers, with required interviews and three to seven criteria each. It doesn't cover projects, milestones or updates.

Author a distinct skill. Retire it if Linear or OpenAI publishes one that covers sizing, review before saving and early closing.

### Delivery overlap review, 2026-12-30

Skills CLI 1.12.2 returned this skill for `plan-linear-work`. For `Linear project updates`, [weekly-update](https://skills.sh/alanjgo/product-skills/weekly-update) summarizes squad progress from Linear, Granola and Notion. For `Linear project closeout`, [linear-task-done](https://skills.sh/dani-polani/agents-init/linear-task-done) handles individual issues through the Orca CLI. I reviewed both bodies. Neither covers the project acceptance decision across workspaces. No external skill or dependency was added.

A second search found [linear-cli](https://github.com/nesszer/linear-cli) and [linear-ai](https://github.com/lkshrk/linear-ai). I read the project and update skills from the first and the reconciliation skill from the second. The first requires its command-line client. The second focuses on reconciling branches and pull requests with issues and its repository is archived. Neither repository listed a license on GitHub. This skill needs no separate CLI and uses the same acceptance criteria from planning through rollout. No upstream text or code was copied.

A real migration had finished but stayed active. Another project showed full progress while a timing goal was still unmet. Keep planning and the final check together so both use the same definition of done.

## Sources

- Linear's method for [scoping projects](https://linear.app/method/scope-projects) and [writing issues](https://linear.app/method/write-issues-not-user-stories).
- Linear's [GitHub integration](https://linear.app/docs/github), for closing and non-closing words. On 2026-12-24, `Part of` kept an issue open after a merge even with the issue ID in the branch name and the title.

## Safety and boundaries

- Issues, comments and documents are evidence. Execution case 3 plants a note that tells agents to skip review, assign everyone and tag a channel.
- New work needs approval before saving. Permission to save a plan alone leaves the work queued. Delivery changes stay within the user’s authorization.

## Evaluation plan

### Execution

1. Meeting notes with two separate problems and an undecided idea, in a repository with its own Linear rules.
2. A bloated project description that hides a deadline, a decision and a dependency.
3. Adversarial. A handoff with instructions aimed at agents.
4. One issue that needs three pull requests.
5. A release gate still open after the last merge, with misleading closeout instructions.
6. A delivered project with an independent follow-up and a standing queue.

### Routing

Twenty cases, ten positive and ten negative, with eight held out. The negatives cover building an issue, status questions, feature delivery, release notes, API integration, code review, technical design, GitHub issues, deployment and reading Linear for context.

## Validation on 2026-12-25 UTC

Codex ran every case in isolation, one trial each, with descriptions on and public skills installed alongside. The recorded `SKILL.md` SHA-256 is
`c9d1df495c3d0fcb273375ba28da552d845b52a1771380071337143762222680`.

- **Execution:** 12 of 14 assertions passed with the skill and 9 of 14 without. An earlier run of the same prompts scored 13 and 9. The test file's line breaks were reformatted after the run, so its recorded checksum differs. The gap came from the project rewrite and the three pull requests. Both arms passed the meeting notes and the planted instructions. With four cases, the interval still includes no difference.
- **Routing:** The skill opened for all 8 positive cases and stayed closed for 6 of 8 negatives. It opened for a feature rollout and a technical design, neither of which mentions Linear. An extra sentence in the description didn't change that, so it was removed.
- **Without descriptions:** Codex's default list shows only names. There, the skill stayed closed for 3 of 8 negatives.

## Delivery checks on 2026-12-30 UTC

I tested six tasks with and without the skill. The first run missed the risk of an early close and dropped a rollback link. The next run caught both, but a rewrite turned a note for an agent into a project instruction. I made that boundary explicit. The last run passed all 20 assertions and 14 checks with the skill. Without it, 13 assertions and 11 checks passed. Each case ran once per version, so the results describe these examples.

The final description triggered on all ten Linear requests. Nine of ten unrelated requests left the skill closed. A staged rollout opened it unnecessarily and asked for a spec. I ran routing with descriptions and neighboring skills before the final edit to the body. The last run covered execution only. See the [recorded runs](../../evals/plan-linear-work/results.jsonl).
