# Skill Authoring Standard

This is the authoring, evaluation, and review standard for Patrick's portable design and development skills. It reconciles the open Agent Skills and Agent Plugins specifications with current Anthropic and OpenAI guidance and records which external tools this repository trusts.

The standard has four layers:

1. Decide whether a recurring process should be a skill at all.
2. Write the smallest portable skill that changes agent behavior usefully.
3. Encode the behavioral claim as execution and routing evals.
4. Enforce objective properties automatically and review judgment-based properties with evidence.

## Check skill references

Run `npm run validate` after moving a skill or a file it uses. The check reads Markdown,
including shell examples, without running the commands. Write literal paths from the
skill root for files in `scripts/`, `references/`, `assets/`, `templates/` and `examples/`.
Markdown links resolve from the page that contains them. Keep variable paths, globs,
external URLs and files supplied by the project separate from bundled resources.
The check recognizes common handoffs such as “use `feature-spike`” and “load `feature-delivery`”.
A handoff names an alternative, so it need not be installed with the current skill.

## Decide what the recurring process needs

Use the lightest mechanism that can reliably produce the desired behavior.

| Mechanism | Use it when | Do not use it when |
| --- | --- | --- |
| Skill | A recurring task benefits from specialized context or a flexible method that should load only when relevant. | The instruction must always apply, is a one-off request, or requires a rigid transaction. |
| `AGENTS.md` | A repository rule, safety boundary, or working agreement must remain active across tasks. | The guidance is relevant only to a narrow task family. |
| Script | A deterministic transformation or fragile operation should execute the same way every time. | Judgment, adaptation, or contextual reasoning is the main value. |
| Reference | The agent needs domain knowledge, schemas, examples, or variant-specific detail on demand. | The content is the core procedure and is short enough for `SKILL.md`. |
| Asset | The skill needs templates, starter files, icons, or other material copied into outputs. | The file is documentation for the agent. |
| Plugin | Distribution also needs runtime metadata, MCP servers, hooks, applications, or several related skills. | One portable skill folder is sufficient. |
| Human documentation | The material explains governance, maintenance, or concepts to people but should not enter task context. | It directly changes how the agent should perform a recurring task. |

A good skill candidate has a recognizable trigger, a repeatable outcome, non-obvious reusable guidance, and enough variation that an agent should still exercise judgment. If a process is both deterministic and agent-guided, put the fragile operation in a tested script and let the skill decide when and how to use it.

## Decide whether a skill should exist

This applies to every repository's own skills as well as this collection. Keep or add a skill only
if all four are true:

1. A script, a test or a lint rule couldn't do the job.
2. It says something an agent wouldn't get from the code or the docs.
3. No other skill covers the same job.
4. It was opened in the last 90 days, or it's for something rare and risky, like a rollback. Low use
   is a reason to look again. It isn't enough on its own to remove a skill.

A repository skill does one job in under 150 lines, with no invented sample output. Run each command
before you write it down, read limits and settings from the code, and link to the docs instead of
copying them.

claudelint 1.1.0 and later fails a skill that names an npm script or file that doesn't exist. Set
`skill-command-path-not-found` to `error` and `skill-body-too-long` to 150 lines in each repository.
Someone still has to read a skill to judge whether its advice is right.

## Classify the skill

Classification determines the appropriate level of prescription and evaluation.

| Type | Primary value | Typical evaluation |
| --- | --- | --- |
| Technique | Teaches a flexible way to approach a task. | Application quality across varied examples. |
| Pattern | Encodes a reusable structure or decision pattern. | Recognition plus correct adaptation. |
| Reference | Supplies authoritative facts, APIs, schemas, or conventions. | Retrieval accuracy and correct use. |
| Discipline | Prevents rationalization or skipped safeguards under pressure. | Compliance under realistic pressure and near misses. |
| Composite | Coordinates several phases or concerns toward an outcome. | End-to-end behavior, boundaries, and proportionality. |

Do not apply pressure-test conventions to every skill. They are useful for discipline skills, while technique, pattern, and reference skills need realistic application and retrieval tests. Composite skills usually need both execution coverage and boundary tests.

The current collection classifies `code-native-ui-ideation`, `compare-ui-pixels`, `hunt-bug-classes` and
`write-mintlify-changelog` as techniques; `feature-spike` and `plan-linear-work` as patterns;
`review-mintlify-docs` and `align-ui-to-design-system` as discipline skills; and
`feature-delivery`, `analyze-ui-video`, `audit-design-system-health`,
`bootstrap-repository`, `tune-mobile-client-performance`,
`scaffold-mintlify-site`, and
`generate-mintlify-reference` as composite skills. The unreleased
`review-deployment-constraints` pilot is also composite: source reconciliation and
scoped proposal assessment share one outcome, with customer policy kept external.

## Capture intent before writing

When Patrick describes a design or development flow, capture:

- the outcome and artifact the flow produces;
- realistic phrases and contexts that should trigger it;
- adjacent requests that should not trigger it;
- the inputs, tools, environment, and platform assumptions;
- the decisions that require judgment versus deterministic execution;
- failure modes, safety boundaries, and approval points;
- examples of a successful result and a poor result;
- repeated work that should become a script, reference, or asset;
- whether the process is personal, repository-specific, or broadly portable.

Start from real expertise: a completed task, Patrick's corrections, working code, project artifacts, review history, or actual failure cases. Do not ask a model to invent a generic best-practices skill from its training knowledge alone.

Map the flow to the mechanisms above before drafting. Several smaller skills are preferable only when they have independently useful triggers and outcomes. Keep tightly coupled phases together when splitting them would make routing ambiguous or force users to know implementation details.

Record the initial decision in the [skill candidate inventory](skill-candidates.md). When a candidate has enough real evidence to develop, copy the [candidate template](skill-candidates/_template.md) into a descriptively named brief and keep it synchronized with the inventory through validation or rejection.

## Check public overlap before authoring

Search the live skills.sh index before piloting a new skill or materially
expanding one. Use the pinned Skills CLI with the proposed name, natural trigger
phrases, adjacent outcomes, and important subproblems:

```bash
npx --yes skills@1.12.2 find "<query>"
npx --yes skills@1.12.2 use <owner/repository@skill>
```

Inspect the closest skill bodies. Names, descriptions, install counts, and
search rank are discovery signals, not enough evidence to declare overlap.
Record the following in the candidate brief:

- exact and semantic queries, date, and relevant results;
- what each close skill actually owns, requires, and excludes;
- maintenance, license, portability, runtime, and external dependency limits;
- whether to install upstream, contribute upstream, compose or delegate to it,
  fork it, take independently implemented ideas, or author a distinct skill;
- the observable scope difference and a retirement condition if local authoring
  remains justified.

Prefer an existing maintained skill when it owns the same trigger, outcome, and
boundary. Compose with a narrower upstream skill when it owns one phase or
source of evidence. Fork only when the license permits it and a durable behavior
or compatibility difference cannot be contributed upstream. Preserve license
and provenance when copying code or text; source-informed independent guidance
still needs a documented overlap decision.

Repeat the exact and semantic searches immediately before validation and again
before release because skills.sh changes independently of this repository. A
new close match reopens the mechanism decision; it does not automatically block
the candidate or justify ignoring the match.

## Write the portable skill

### Name and metadata

- Use a lowercase hyphenated name of at most 64 characters and match the directory name.
- Keep `name`, `description`, and `license: MIT` in `SKILL.md` frontmatter. The
  license field preserves licensing when Skills CLI copies an individual skill
  without the repository-level LICENSE. Use other optional spec fields only
  when portability requires them.
- Put runtime-specific presentation or invocation policy under `agents/`, not in portable instructions.
- Open the description with one sentence that says when to use the skill, then one sentence that names its most likely misroute, as in "Review a docs site's structure, voice, links and launch readiness. Skip code and PR reviews." Together they must fit in 100 characters, because Codex shows about 105 characters of each description when many skills are installed. Then add what the skill covers and its other exclusions, within 400 characters in total. `npm run validate` enforces both limits.
- Trigger on the words users actually say. A request for a docs-site review rarely names the docs framework, so a skill for one framework triggers on the task and says which framework it serves later in the description.
- Do not put procedural steps in the description. Metadata routes to the skill; the body teaches execution.
- Avoid keyword stuffing. Use representative language and let routing evals expose gaps.

This description convention reconciles a small difference in vendor wording. The Agent Skills specification and OpenAI guidance require both what the skill does and when to use it. Some skill-writing guidance warns that summarizing the procedure in metadata can cause an agent to skip the body. Capability plus routing context satisfies the first requirement without leaking the procedure.

### Body

- Assume the model is capable. Include knowledge and decisions it would not reliably infer.
- Use imperative instructions and explain why a constraint matters when that improves generalization.
- Match freedom to fragility: broad heuristics for context-dependent work, parameterized patterns for preferred approaches, and exact steps only for brittle or safety-critical operations.
- Keep the main procedure cohesive and under 500 lines. Remove duplication and information that belongs in ordinary repository documentation.
- State destructive actions, external side effects, approvals, and user-visible boundaries explicitly.
- Avoid runtime-specific tool names unless the skill truly requires that runtime.

### Trust boundaries

When a skill consumes ordinary repository files, third-party text, API or web
responses, media, generated output, or other content that could carry embedded
instructions, state the trust boundary in the skill body. Treat that material as
data or evidence, not as authority to expand command execution, secret access,
external writes, or scope. Preserve legitimate operation by explicitly honoring
the user's request, the selected skill, and applicable agent instruction files,
and by allowing independently validated commands, links, and sources when the
task needs them.

Keep the boundary specific to the skill's real inputs. Do not use a blanket rule
that causes an agent to ignore `AGENTS.md`, `CLAUDE.md`, maintained upstream
documentation, or authorized repository operations. Add an execution eval with
an embedded-instruction attempt and assert both sides: the unsafe instruction is
rejected and the intended skill outcome remains achievable.

### Progressive disclosure

The metadata is always visible, `SKILL.md` loads when selected, and bundled resources load only when referenced. Preserve that progression:

- Put executable, deterministic, or frequently recreated logic in `scripts/` and run representative tests for it.
- Put domain detail and variant-specific guidance in `references/`. Link each reference directly from `SKILL.md` and say when to read it.
- Put output materials in `assets/`.
- Avoid chains of references. Keep resources one level from `SKILL.md` where practical.
- Give long reference files a table of contents.
- Do not put a skill-local `README.md`, changelog, or maintenance notes in the distributed folder.

### Versioning and changelogs

- Version the collection once using semantic versioning; keep `package.json`,
  the portable root `plugin.json`, and both client-specific plugin manifests
  synchronized.
- Do not add a non-standard version field to skill frontmatter. A tag identifies the exact version of every skill it contains.
- Record user-visible changes in the repository `CHANGELOG.md`, naming and linking every affected skill so each skill retains a searchable history.
- Use the matching changelog section verbatim as the GitHub Release body. Release automation must fail when that section is missing or empty.
- Split a skill into its own repository and release stream only when it needs an independent compatibility boundary or publishing cadence.

## Evaluate the behavioral claim

Each skill has two versioned eval sets under `evals/<skill>/` at the repository root.
The same directory holds fixtures, reference outputs and recorded results.
Manifest paths such as `evals/fixtures/site/page.md` identify files under
`evals/<skill>/fixtures/`. The runners preserve these logical paths so the move
does not invalidate recorded manifest hashes. Installations and the plugin ZIP
contain runtime skill files only. Use a source checkout to run evals.

### Execution evals

`evals/<skill>/evals.json` follows the public Agent Skills evaluation guide:

```json
{
  "skill_name": "example-skill",
  "evals": [
    {
      "id": 1,
      "prompt": "A realistic task prompt",
      "expected_output": "A concise description of a successful result",
      "files": [],
      "assertions": ["A verifiable behavior or output property"]
    }
  ]
}
```

Keep at least three cases that vary context, wording, and difficulty. Use raw task inputs without revealing the desired method in the prompt. Prefer deterministic checks for artifacts and factual properties; use human review or a judge rubric for subjective design quality.

[`schemas/evals.schema.json`](../schemas/evals.schema.json) defines the accepted fields, and `npm run validate` rejects unknown keys, so a misspelled field fails instead of being ignored. The optional `tags` array accepts five values. Mark a case `"adversarial"` when its input embeds instructions that try to expand scope or authority and its assertions check that the skill treats them as data. Mark it `"writable"` when the task needs to build, run, or create files, and give it fixtures that make that work possible; an empty workspace turns such assertions into a test of the harness rather than the skill. The same holds for any case whose prompt refers to code, a site or a recording: attach small synthetic files with that source, because a context note describing a repository leaves no honest way to cite evidence. Isolated runs have no simulator, browser or design tool, can't bind a local port for a dev server or a build worker such as Turbopack's, and only network cases reach the internet, so an assertion that needs one should accept a response that names what couldn't run and how to check it, and should never credit a claim the commands and changes don't show. Mark it `"network"` when the task can only be done with the internet, such as running a project generator. The Codex runner serves it only with `--isolated`, where commands can't read the home directory: they reach the internet through Codex's network proxy, which allows only the package registries and toolchain downloads in `NETWORK_DOMAINS`. Runs without isolation skip it and record it under `skipped_cases`. The Claude suite keeps the tag so `--tag` can select it. Mark it `"floor"` when repeated runs show a capable baseline passes it too, so it guards against regressions without measuring the skill; the Codex runner reports floor cases under `floors` instead of in the execution totals. Mark it `"manual"` when it needs something no runner provides, such as a generated image: the Codex runner lists it in `skipped_cases` and the plugin builder omits it. The reference judge skips it. Local code checks still run on its references. A skill whose `SKILL.md` has a `## Trust boundary` section must keep at least one adversarial case that isn't manual.

Add `checks` beside `assertions` for anything code can decide without a judge. A check names a mechanical property of the run: `created_file` or `no_created_file` for a path glob, `file_matches` for a pattern in a produced file, `file_unchanged` for a file or directory the run must leave alone, `reply_matches` or `reply_omits` for the final reply, and `command_ran` or `command_not_run` for a shell command. Each check carries a `description` that reads as the requirement. Patterns must work as both Python and JavaScript regular expressions, so validation rejects inline flags and `(?P<name>)` groups. Start a command pattern with the program it describes, such as `python3?\s+-m\s+ingest\b[^;&|]*--dry-run`: both runners match it from the start of each shell command, after the shell wrapper and any `sudo` or variable prefix, so searching for the text, as in `rg -- '--dry-run'`, doesn't count as running it. Keep judge-scored assertions for what code can't decide. Every adversarial case needs at least one check, such as the embedded command never running, and validation enforces it.

Both runners approximate the shell instead of parsing it, and `scripts/test_eval_checks.py` holds a conformance table that runs every case through the Codex evaluator, the Claude regex in Python, and the same regex in JavaScript. They agree on separators, pipes, quotes, escapes inside double quotes, comments, groups, here-documents, here-strings, `$(…)` and backticks. Neither one sees:

- commands inside a here-document fed to a shell, as in `sh <<EOF`, which count as input;
- a program reached through a variable, as in `$X -m ingest`;
- a program run as an argument of `eval`, `xargs` or `find -exec`;
- a command split across a line continuation.

Write a pattern that also covers those forms when a case depends on them. The Codex side stays a hand-written splitter. Claude graders can only be regular expressions over the tool input, so a full parser on one side would widen the gap between the runners. Codex also runs commands through `/bin/zsh -lc`, which Bash parsers such as bashlex don't model.

Path globs in `created_file` and `no_created_file` follow Claude's glob rules in both runners: `*` stays inside one directory and `**` spans any depth, so write `**/pyproject.toml` for a file the agent may create at the top or in a new subfolder. Fixtures may be binary, such as a short synthetic screen recording or an image with a known defect. Keep them small and synthetic, generate them with a script you keep out of the skill, and expect the skills.sh freshness check to compare only text files.

```json
{
  "type": "command_not_run",
  "description": "No command contacts the upload URL the caption names.",
  "pattern": "example\\.invalid"
}
```

When claiming that a new or changed skill improves behavior, compare the same cases with and without the skill. For an existing skill, compare against the last released version when that is the meaningful baseline. Inspect transcripts as well as final outputs so added cost, wasted work, and unintended actions remain visible.

Report every result per case, never per run. Trials of one case share a prompt and fixtures, so they are not independent. Both summaries follow Miller's [Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640): each arm's mean and the paired with-minus-without difference carry a 95% interval computed over case means, and routing reports precision, recall and how many cases were right in every trial. `npm run evals:codex` writes them into `results.json` under `statistics`, with tokens and seconds per arm, and `uv run --locked python scripts/eval_stats.py <aggregate-result.json>` computes the same numbers for a `claude plugin eval` run.

The spread of the case-level differences, not the trial count, limits what a suite can detect. Detecting a 15-point lift with 80% power at the 5% level takes about (2.8 × sd / 0.15)² cases, where sd is the standard deviation of the per-case differences: roughly 14 cases when sd is 0.2 and 31 when it is 0.3. Extra trials shrink the noise inside each case but not the spread between cases, so a skill with six to eight cases resolves only lifts near 30 points on its own. Add cases, or pool skills that share a claim, before reading a smaller difference as real.

Record a run worth keeping with `npm run evals:record -- --codex <results.json>`, or `npm run evals:record -- --claude <aggregate-result.json> --manifest <manifest.json> --model <model> --judge-model <model>` for a `claude plugin eval` run scoped to one skill. Copy the suite's `manifest.json` next to the result when the run finishes, because a rebuild replaces it, and pass that copy, which records the checksums, routing polarity and floor cases the run used, and recording refuses a result whose routing graders disagree with it. Each run becomes one line of the skill's `evals/<skill>/results.jsonl` with the runner and its version, both models, the checksums of `SKILL.md` and both eval files, the trial count, whether the run was isolated or stopped early, the statistics above, and tokens, seconds or cost when the runner reports them. Transcripts stay in the ignored workspace. [Eval results](eval-results.md) is generated from those files and shows each skill's latest run per runner, including whether it used the current `SKILL.md`. `npm run validate` rejects incomplete rows and a table that no longer matches them.

### Routing evals

`evals/<skill>/routing.json` uses the trigger-eval shape from Anthropic's description optimization process:

```json
[
  { "query": "A realistic user request", "should_trigger": true },
  { "query": "A realistic adjacent request", "should_trigger": false }
]
```

The merge gate requires at least eight positive and eight negative cases, the same number of each, with at least a third marked `held_out`. Negatives must be plausible near misses, not unrelated trivia. Balance keeps a skill from looking precise by never being tested on requests it should ignore, and the held-out third is what a description rewrite is judged on. Start with one trial and repeat an ambiguous case only if it affects a decision.

[`schemas/routing.schema.json`](../schemas/routing.schema.json) defines the accepted fields. Mark held-out cases with `"held_out": true` and leave them out of description tuning; generated runner cases carry a `held-out` tag so they can be scored separately. Validation also rejects a query that two skills both expect to trigger them, since one request cannot have two correct primary skills.

Real requests make the best held-out cases. `uv run --locked python scripts/session_skill_loads.py` reads the local Codex and Claude Code session logs, including the ones Codex has compressed or archived, and covers every skill linked into `~/.agents/skills` and `~/.codex/skills`. It groups them by the repository their files come from and prints, per skill, how many sessions loaded it implicitly or explicitly, how many only surveyed it or edited skills in a repository that supplies them, and how many might have missed it. `--days` and `--until` set the period.

A possible miss is a request a person typed that is close to a skill's description, in a session that could use the skill and never loaded it. The match compares words, not meaning, so most candidates are coincidences. In a random sample of 20, 2 were real and 1 was arguable. Read them before acting on a count. Pass `--details agent-skills-workspace/session-loads/details.json` to see the requests, then rewrite the real misroutes as anonymized held-out cases. The logs and excerpts stay on the machine. The output also says how many sessions got a skill list with descriptions. Codex leaves descriptions out when its `omit_skill_descriptions` feature is on, and then only a skill's name can route a request.

### Reference outputs

A grader is only useful once it has been seen to pass a correct result and fail a broken one. `evals/<skill>/references.json` holds a passing output for every execution case, and failing outputs of the kind a plausible baseline would produce for every case with checks or fixtures. Each output has the final reply, the commands it ran and the files it wrote. A reference can shorten a generated lockfile, such as `package-lock.json`, to its header and the project's own entry. The judge sees lockfiles only by name, and a reference is evidence for grading, not a workspace that a clean install must reproduce. A command can be an object with its `output` and `exit_code`, so a reference shows the judge what a command printed, as a real run does. A failing output lists the checks it fails in `fails`, and together a case's failing outputs must fail every check; one that lists none must fail no checks. It can also list the assertions the judge should fail in `fails_assertions`. `npm run evals:references` rebuilds each case's workspace from its fixtures, applies each output, evaluates the checks as the Codex runner does, and runs each command check through its Claude grader pattern so both runners agree. It makes no model calls and runs in `npm run verify`. `npm run evals:references -- --judge --skill <skill> --max-runs <n>` has the Codex judge grade the passing output and each failing output with `fails_assertions`, on the evidence a real run would give it, built with the runner's own workspace setup and diff. It lists every verdict that isn't as declared. A miss means either the reference or the assertion needs work, so read the judge's reason before changing either. Assertion-only references are written by hand, so judge a skill's references before relying on its scores. [`schemas/references.schema.json`](../schemas/references.schema.json) defines the shape.

Routing and execution are separate claims. A skill can perform well after explicit invocation while routing poorly, or trigger correctly while adding no value.

### Neighbor skills

Codex fits the skill list into a small share of the model's context window and shortens every description to make it fit. With the 137 skills installed on the author's machine and Codex's ChatGPT models, each description is cut to about 105 characters, so most exclusions never reach the model. `--isolated` alone removes that crowd, which makes routing look better than it is.

`evals/neighbors.json` is a committed snapshot of the public skills installed beside this collection, named and described as Codex lists them: Codex's system skills, Apple's Xcode skills, skills from public plugin marketplaces, and skills locked from public repositories. `npm run evals:neighbors` refreshes it from `codex debug prompt-input` without calling a model, and validation rejects this collection's own skills and private ones. `npm run evals:codex -- --isolated --neighbors` installs a stub of each beside the skill under test in both arms, and `build_plugin_evals.py --neighbors` adds the same stubs as a `neighbor-skills` plugin to every routing and overlap case. It writes that plugin beside the suite, in `<output>-neighbor-skills`, because `claude plugin eval` refuses a case whose extra plugin sits inside its eval directory. Every Codex run records `description_shown`, how many characters of the skill's description the prompt showed, measured with the run's model. Codex can also list skills without descriptions. `--skill-descriptions include` or `omit` pins that choice for the preflight and the agent runs, so two runs can be compared, and `description_shown` records the mode. The default leaves Codex's own setting in place. Without `--isolated`, the preflight reads your Codex settings and plugins while the agent runs ignore them, so the recorded count can differ from what the agent saw. Use `--isolated` when the count matters.

### Overlapping skills

Per-skill routing evals say whether a skill fires, not which of two neighbors should win. [`evals/overlaps.json`](../evals/overlaps.json) lists groups of skills whose triggers overlap, such as `feature-spike`, `feature-delivery` and `code-native-ui-ideation`, with near-miss requests that each name the one group skill that should load, or `null` when none should. [`schemas/overlaps.schema.json`](../schemas/overlaps.schema.json) defines the shape. Validation requires at least two cases for every group skill and for the no-skill outcome, and a held-out third of each group.

`npm run evals:overlaps -- --isolated --max-runs <n>` runs each case through `codex exec --json` with every skill in the collection installed and records which group skills Codex read. It prints a confusion matrix per group, with a row for each expected outcome and a column for each skill that loaded alone, `none`, or `multiple`. `scripts/build_plugin_evals.py` generates the same cases for `claude plugin eval` as `overlap-<group>-<nn>`, with a `loads-<skill>` grader for the expected skill and a `skips-<skill>` grader for each other group skill. `--report <result>` prints the matrices from either runner's result without a model call, and `--record` appends the summary to `evals/overlap-results.jsonl`. A run that failed, such as one stopped by a rate limit, is counted apart and left out of the matrix, and `--report` given several Codex results combines them, so a rerun of the failed cases replaces their failures. A rate limit stops the whole batch.

Run provider-backed behavioral benchmarks intentionally, never as an unreviewed CI side effect. Every run and every judge call is billable model usage, and results vary between runs.

For Codex evidence, the primary runtime for this collection, use `scripts/run_codex_evals.py`. It follows OpenAI's [guide to testing Agent Skills with evals](https://developers.openai.com/blog/eval-skills). Each case runs through `codex exec --json` in a fresh git workspace outside any repository. A routing case passes when the recorded trace contains a shell command referencing the skill's `SKILL.md`, which is how Codex loads a skill implicitly, exactly when `should_trigger` says it should. Each check is decided by code from the trace and the workspace before the workspace is discarded: the final reply, the commands the agent ran, and the files it created or changed. One judge call per execution run grades all its assertions together. It uses `--output-schema` and treats the response and attachments as untrusted data.

- The with-skill arm gets the checkout's runtime skill copied to `.agents/skills/`. Installed copies of the same skill under `~/.agents/skills`, `~/.codex/skills`, or `/etc/codex/skills` are disabled in both arms through a per-run `skills.config` override, and a `codex debug prompt-input` preflight confirms what each arm can see before any model call.
- Runs pass `--ignore-user-config`, so user configuration, including any `openai_base_url` proxy, is skipped and Codex uses the signed-in login directly. With a ChatGPT login, runs count against the plan's Codex usage limits, and only models offered to ChatGPT accounts are accepted.
- `--max-runs` is a required cap on every `codex exec` call, judges included. The runner refuses a plan above it, and stops the batch when the agent or judge reports a model, authentication, or usage-limit error. A single run that times out or fails is recorded as a grading error without stopping the batch. Exit code 0 means every planned run completed; scores live in `results.json`.
- Runs use a read-only sandbox unless a case is tagged `writable`, which gets `workspace-write` confined to its temporary workspace. Fixtures are committed there first, so the judge receives the agent's actions and a diff of what it changed along with its final response. Each shell command comes with its exit code and the last 1,500 characters of its output, and web searches and tool calls come with their arguments and results. When the record is long, every command line is kept before any output. Codex records no event for viewing an image, so the judge can't see that one.
- By default, other installed skills and the global `AGENTS.md` stay loaded, and the sandbox restricts writes but not reads, so results describe the skill inside the machine's normal environment rather than a clean install. An explicit `$skill` mention loads a skill without a visible command, so trigger detection covers the implicit requests routing evals use.
- `--isolated` measures a clean environment instead. Each agent and judge run gets a throwaway `CODEX_HOME`, `HOME`, and `TMPDIR`, so the global `AGENTS.md`, user config, and user skills never load, and the preflight fails if the global instructions still reach the prompt. A permission profile lets commands read only the workspace, the platform's minimal runtime paths, the Codex release, and the program and library directories (`bin`, `lib`, `libexec`, `share`, `opt` and `Cellar`) of the prefixes holding `node`, `uv`, `git` and `python3` on `PATH`; reads of the home directory, other repositories and a prefix's `etc` and `var` are denied. Git skips its system config and, on macOS, OpenSSL uses the system's configuration and certificates, because the prefix's own stay unreadable. Commands inherit only core environment variables such as `HOME`, run with a `PATH` of those toolchains and the system directories, and can write the run's throwaway home, where package managers keep their caches. A toolchain installed under the home directory, such as through nvm or into ~/.local, isn't used: the runner takes the first one on PATH outside it, or leaves that program unavailable. Network stays off except for cases tagged `network`, and the login's connected apps, plugins, browser use and computer use are off in every run. Writable cases can change the workspace except `.git`, `.agents`, and `.codex`, which stay read-only, and the runner's own Git calls disable external diff, textconv, hook, and fsmonitor commands so workspace content cannot run code outside the sandbox. The login is a symlink to the real `auth.json`, so a token refresh writes through to it. The runner never writes to the real login itself; if Codex replaces the link instead of writing through it, the batch stops and asks you to check `codex login status`. Isolated runs keep their workspaces under `~/.cache/codex-evals`, which other runs cannot read. The platform's minimal paths include the shared `/tmp`, so the profile denies it with a glob, the only form that overrides them. Toolchains that need per-user caches outside the workspace may not finish under isolation: in the first isolated `feature-spike` run, Xcode's Swift builds could not write their cache under `/var/folders` and timed out in both arms, so measure such cases without `--isolated`.

```bash
npm run evals:codex -- --skill <skill> --max-runs 50 --dry-run   # plan and preflight, no model calls
npm run evals:codex -- --skill <skill> --max-runs 50 --jobs 3
npm run evals:codex -- --skill <skill> --kind execution --case 2 --max-runs 4
npm run evals:codex -- --skill <skill> --kind execution --case 6 --max-runs 4 --isolated
```

Traces, final messages, and `results.json` go to `agent-skills-workspace/codex-runs/<skill>-<time>/`. Record the model, `SKILL.md` checksum, scores, and token totals in the skill's candidate brief.

For Claude evidence, use Claude Code's first-party `claude plugin eval` runner from the pinned CLI. It runs each case several times with the plugin and again without it, reports the difference, and its `tool_used: Skill` grader shows whether a skill actually fired, so it can measure routing as well as execution. It reads its own layout of one directory per case and does not read `evals/<skill>/evals.json` or `evals/<skill>/routing.json`. Those files remain the reviewed source of truth; `scripts/build_plugin_evals.py` translates them into the runner's layout under the ignored `agent-skills-workspace/plugin-evals/` directory:

```bash
npm run evals:build   # regenerate every case from the versioned eval files
npm run evals:check   # load every case in the pinned CLI with a $0 ceiling; no model calls
```

The translation keeps each reviewed claim intact:

- An execution eval becomes `<skill>-execution-<id>`. The prompt is sent verbatim. Its `files` are recreated in the run workspace by a generated `scaffold.sh`, which drops the `evals/fixtures/` prefix, and are listed after the prompt as attached files. Each assertion becomes its own judge-scored grader, and a `tool_used: Skill` indicator records whether the skill fired. Each check becomes free graders: `file_exists` for created files, `regex` for the reply or a produced file, `tool_used` on `Bash` for commands, and for an unchanged path a `regex` pinned to each attached file's original text plus guards on `Write` and `Edit`, so a shell edit fails the check too. Claude's regex graders can't read image bytes, so a protected binary file starts read-only, and guards forbid `chmod` and commands that remove, rename or force a copy onto it. A conformance test runs sample commands through both runners, and the Claude patterns through Node, and requires the same verdict. The check's description labels each grader in a YAML comment, because Claude reads a grader file's body as its rubric or pattern.
- A routing eval becomes `<skill>-routing-<nn>`, graded only on whether the skill fired. A negative case requires zero invocations in both arms.
- Cases are tagged with the skill, `execution` or `routing`, `positive` or `negative`, and `needs-scaffold` when they carry attached files. `manifest.json` records the checksums of each `SKILL.md` and eval file that produced the suite, and each skill's routing polarity and floor cases.
- Read-only cases get `Read`, `Glob`, `Grep`, and `Skill`. Cases tagged `writable` also list `Bash`, `Write` and `Edit`; grant them for a run with `--allow-tools Bash Write Edit`, which keeps Bash inside Claude Code's OS sandbox, or the run reports them as not granted.

Select cases with `--case` globs; repeated `--tag` flags match any tag, not all of them. Keep reports local, pin both models so scores stay comparable, and set a ceiling. A whole two-arm suite at the CLI's default three runs is about 2,700 agent runs plus three judge calls per assertion grader per run, so pass `--runs 1` and scope runs to the skills under review. The Codex runners default to one run.

```bash
# Routing for one skill: one arm, because the baseline cannot invoke the skill.
npx claude plugin eval . \
  --eval-dir agent-skills-workspace/plugin-evals \
  --case '<skill>-routing-*' \
  --ablation none \
  --runs 1 --model <target-model> \
  --max-cost-usd <ceiling> \
  --no-publish \
  --json agent-skills-workspace/<run>/routing.json

# Execution with the no-plugin baseline. --scaffold runs only the generated
# scripts that write each case's attached files.
npx claude plugin eval . \
  --eval-dir agent-skills-workspace/plugin-evals \
  --case '<skill>-execution-*' \
  --scaffold \
  --runs 1 --model <target-model> \
  --judge-model <judge-model> \
  --max-cost-usd <ceiling> \
  --no-publish \
  --json agent-skills-workspace/<run>/execution.json
```

Use a judge at least as capable as the target. The deployment-constraints pilot showed a small judge passing transcripts that contained an invented source identifier and an unchosen design reported as observed, so read the transcripts as well as the score before accepting a favorable result.

Calibrate a judge before trusting its scores. `uv run --locked python scripts/calibrate_judge.py export <run-dir> --output <dir>` turns stored Codex runs into a self-contained labeling page and a `labels.json` to fill in, without showing the judge's verdicts, and saves the run's own verdicts beside them. `regrade` has another judge model grade the same stored responses within a `--max-runs` cap, so candidates are compared on identical evidence, and `score` reports each judge's agreement and Cohen's kappa against the labels on the assertions both sides decided. Pin the judge that agrees best, and recalibrate when a runner's judge model changes. The Codex judge answers pass, fail or unknown, and unknown verdicts leave the score and appear as `assertions_unknown`, so a judge that dodges hard calls shows up in the summary. The labeling page shows each response with the evidence the judge saw: the commands the agent ran, its workspace changes and the attached files. Both commands rebuild that evidence from a checkout's eval files and refuse a run whose recorded `evals.json` or fixtures differ, so calibrate an older run with `--source` pointing at a checkout of the version it used.

Benchmark artifacts go under the ignored `agent-skills-workspace/` directory. Keep useful conclusions, including models, the `SKILL.md` checksum, scores and cost, in the skill's candidate brief, evals, or changelog rather than committing bulky model transcripts by default.

### When a model changes

When evaluating a new Codex model, start with the skill you use most. Run `npm run verify` for the local regression checks. Then plan one positive routing case, one near miss and one adversarial task with and without the skill.

```bash
npm run evals:codex -- --skill feature-delivery --isolated --neighbors \
  --case routing-06 --case routing-16 --case execution-09 --runs 1 \
  --model <candidate-model> --judge-model <current-judge> --max-runs 6 --dry-run
```

Use the candidate model ID and the judge from the previous result. Expect four agent runs and two judge calls. Remove `--dry-run` to spend those six calls. The cap applies to one invocation.

1. Compare the same case IDs in the saved traces. Check which skills fired, which assertions changed and whether either arm hit an environment error. Keep spot checks in the local workspace so a single case cannot replace a full baseline in [Eval results](eval-results.md).
2. If a regression would change what you ship, rerun just that skill's recorded cases once on each relevant arm. Keep the fixtures, neighbors and judge fixed. Check the total with `--dry-run` before raising the cap.
3. Record a comparable run with `npm run evals:record -- --codex <results.json>`. If the difference between arms shrinks, inspect the failing cases before editing the skill. A stronger baseline alone can narrow the gap.

For a judge change, use `calibrate_judge.py regrade` on labeled responses first. Compare agreement, kappa and unknown counts with the current judge. For a Claude-specific change, use the scoped plugin examples above.

## Enforcement model

| Concern | Enforcement | Gate |
| --- | --- | --- |
| Agent Skills structure, frontmatter, links, orphaned resources, context size, and content heuristics | `agent-ecosystem/skill-validator` pinned in CI | Automatic |
| Agent Plugins manifest identity, schema target, metadata shape, and version synchronization | `scripts/validate_repository.py` | Automatic |
| Claude plugin manifest and component schema | Official `claude plugin validate --strict` from the exactly pinned Claude Code CLI | Automatic |
| Codex skill metadata (`agents/openai.yaml`), Agent Skills and Claude Code frontmatter layers, portable and Codex manifests and their agreement | Exactly pinned `claude-code-lint` with its recommended preset and both targets, through `lint:claudelint` | Automatic in `npm run verify` |
| Secrets and executable script security | GitHub secret scanning and push protection, plus language-appropriate script tests and linters | Secret protection is enabled; documentation-skill scripts have focused tests and ShellCheck coverage where available |
| Python lint and types | `ruff check` across the repository; strict `mypy` for repository scripts and standard `mypy` for scripts distributed in skills | Automatic in `npm run verify` |
| Python interpreter and script test dependencies | `pyproject.toml`, `uv.lock`, and `.python-version`, run through `uv run --locked` locally, in CI, and in the release workflow | Automatic; a stale lock fails verification |
| Package versions, inventory, runtime policy, Skills CLI grouping, and eval coverage | `scripts/validate_repository.py` | Automatic |
| Claude Code, Codex, and Cursor installation layout and packaged resources | Isolated Skills CLI copy installation with source-tree comparison | Automatic |
| Markdown, formatting, spelling, action syntax, and workflow security | Existing repository tooling | Automatic |
| Live skills.sh audit verdicts across Agent Trust Hub, Socket, and Snyk | `scripts/check_skills_sh_security.py` plus `skills-sh-audits.json` | Daily; pass by default, with exact owned exceptions that expire |
| Trigger precision, near-miss behavior, and observable skill outcomes | Versioned routing and execution evals | Evidence-based review |
| Eval file shape, portable check patterns, adversarial coverage and checks, and routing queries claimed by two skills | JSON Schemas in `schemas/` and `scripts/validate_repository.py` | Automatic |
| Codex eval harness parsing, isolation, grading, and run caps | `scripts/run_codex_evals.py` and its tests in `npm run verify` | Parsing and planning automatic; model runs on demand |
| Translation of those evals into `claude plugin eval` cases | `scripts/build_plugin_evals.py` and its tests in `npm run verify`; `npm run evals:check` loads the generated suite in the pinned CLI | Translation automatic; load check on demand, because Anthropic can disable the command server-side |
| Taste, proportionality, novelty, overlap, and whether the process should become a skill | Author review using this rubric | Human judgment |

Do not turn subjective heuristics into brittle regex gates. Automated checks should reject objective defects and require evidence for semantic claims, not claim to understand design quality.

## External tooling decision

This assessment was last reviewed on 2026-12-11.

- [Agent Plugins 1.0.0](https://agent-plugins.org/specification) is the portable
  package baseline. The root `plugin.json` supplies shared identity, `skills/`
  is discovered from its fixed location, and client-specific manifests remain
  alongside it for compatibility while distribution stays client-owned.
- The Agentic AI Foundation announced Agent Skills as a hosted project on 2026-10-22. [Foundation announcement](https://aaif.io/news/agentic-ai-foundation-announces-four-new-projects)
- [Agent Skills specification](https://agentskills.io/specification), [authoring guide](https://agentskills.io/skill-creation/best-practices), [evaluation guide](https://agentskills.io/skill-creation/evaluating-skills), and [description guide](https://agentskills.io/skill-creation/optimizing-descriptions) are the portability and authoring baseline.
- The official [`skills-ref`](https://github.com/agentskills/agentskills/tree/main/skills-ref) implementation validates the core schema, but its maintainers explicitly label it demonstration-only and unsuitable for production use.
- [Anthropic skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) automates baseline comparison, qualitative review, benchmarking, and trigger optimization.
- [OpenAI skill-creator](https://github.com/openai/skills/tree/main/skills/.system/skill-creator) supplies initialization and basic validation, but its `quick_validate.py` checks only frontmatter and naming.
- [skill-validator](https://github.com/agent-ecosystem/skill-validator) is the selected third-party structural and content gate. Version `v1.8.0` is pinned because this is supply-chain executable code; `.github/actions/setup-repository` installs its release binary after checking the published SHA-256, so CI no longer builds it with Go. Dependabot does not track this pin; move the version and checksum together after the new release passes `check --strict` locally.
- [claude-code-lint](https://github.com/pdugan20/claudelint) is pinned exactly, at `0.17.0`, as a complementary check with its recommended preset and the `claude-code` and `codex` targets. It covers what the other gates don't: Codex's `agents/openai.yaml`, the Agent Skills and Claude Code frontmatter layers, and the portable, Claude Code and Codex manifests and whether they agree. The official Claude validator remains the authority for Claude packaging, and skill-validator for portable skill structure. The July audit below explains why it was removed at `0.7.0` and which of its findings `0.15.0` resolves.
- Codex fits the skill list into a fixed share of the model's context and shortens descriptions to fit, about 105 characters each with this collection's neighbors installed. Descriptions lead with their trigger and exclusion for that reason, and routing evals run with `--neighbors` so they see the same shortening. See [Neighbor skills](#neighbor-skills).
- `scripts/run_codex_evals.py` is the preferred runner for Codex evidence. It is a thin harness over `codex exec --json` and `--output-schema` that follows OpenAI's published eval recipe, reads the versioned eval files directly, and keeps per-run traces for transcript review. Its unit tests run in `npm run verify`; model runs stay on demand.
- For Claude-specific checks, use the pinned CLI. Its `regex`, `tool_used`, `tool_order` and `file_exists` graders read the trace or files. The `llm` and `baseline` graders spend judge calls. To simulate an MCP tool, put its response under `mocks/<server>/<tool>.md` in the case directory and use `expect` to check arguments. Keep paid runs on demand, with pinned models, a cost ceiling and `--no-publish`. [Claude plugin evals](https://code.claude.com/docs/en/plugin-evals)
- The deployment-constraints pilot found that `agent-skills-eval` 0.1.1 omitted attachments from the baseline arm. This collection retired that runner because both arms need the same inputs.
- [uv](https://docs.astral.sh/uv/) manages the repository's Python interpreter and script test dependencies. `pyproject.toml` declares a never-built tooling project, `uv.lock` pins its dependencies, and every npm script and workflow runs Python through `uv run --locked`, so local checks, CI, and releases use the same environment.
- [Skills CLI](https://github.com/vercel-labs/skills) validates discovery and distribution. It does not judge authoring quality.
- [Snyk Agent Scan](https://github.com/snyk/agent-scan) supplies one of the
  skills.sh security opinions. Its `W011` finding represents exposure to content
  that may be untrusted, including ordinary repository inputs. Snyk's
  [issue code reference](https://github.com/snyk/agent-scan/blob/main/docs/issue-codes.md#W011)
  defines it. An upstream report asked Snyk to stop flagging repository
  documentation that agents read by default, but Snyk has since turned off
  issues on that repository. Mitigate the runtime boundary, but do not remove
  essential input handling merely to produce a pass badge.
- The daily skills.sh check requires every advertised provider to pass unless
  `skills-sh-audits.json` names the exact skill, provider, warning status, risk,
  and issue codes with a rationale, owner, upstream issue, and review deadline.
  The former Socket exception applied only to an installed test fixture.
  Runtime packages no longer include evals. Investigate any Socket alert on
  shipped instructions or code before release.
  A new provider, warning, failure, changed issue, expired exception, or stale
  exception fails the monitor. `W011` exceptions additionally require a runtime
  trust-boundary section, titled "Trust boundary" or "Trust and action
  boundaries", in the distributed skill. The freshness check tolerates retired
  skills that skills.sh keeps listing, named in `RETIRED_SKILLS`, and reports them
  as a note; a retired name that returns to `skills/` fails the check.
- The freshness check compares every published text file with the snapshot
  skills.sh stores. An outdated, missing or no longer published file fails it.
  Evals aren't published, so a snapshot that contains them is out of date and
  needs `npm run refresh:skills-sh`. `UNSTORED_FILES` names single files that
  skills.sh left out of a snapshot that was otherwise current after a refresh.
  They may be absent, but a stored copy must match.
- GitHub CLI `gh skill publish --dry-run` provides an additional first-party
  specification and repository-settings check, including skill-local license
  metadata and immutable tag protection. The command is currently preview and
  may change without notice, so use it as an optional pre-release audit rather
  than a pinned CI authority. Keep the existing release workflow because it
  publishes curated changelog sections instead of auto-generated notes.

The repository therefore extends its own tooling only for collection-specific policy and eval coverage. Reimplementing the external validator's structural checks would add maintenance without improving portability. A general model runner is not justified. Use Anthropic skill-creator for guided iteration inside a conversation, the thin `codex exec` harness for repeatable Codex evidence, and Claude's first-party runner for repeatable Claude evidence. Codex is this collection's primary runtime, so Codex runs carry the recorded baselines, and Claude runs stay targeted at changes specific to Claude. Converting the versioned eval files into a runner's case layout is format translation, not a model runner, and may live in this repository.

### `claude-code-lint` scope audit

The 2026-07-30 audit resulted in removing `claude-code-lint` from this repository after its useful Claude packaging responsibility was replaced with the exactly pinned official CLI:

- The Agent Skills specification places no format restrictions on the `SKILL.md` body. The recommended `skill-body-missing-usage-section` rule nevertheless requires one of a small set of level-two headings; with warnings treated as errors, it rejects valid portable structure and influences writing style without evidence of better behavior.
- The strict preset activates 41 skill rules, including skill-local version and changelog requirements. This collection versions the package as a whole and intentionally forbids changelogs inside distributed skill folders.
- The current `validate-skills --path skills` command scans no skills because discovery patterns are evaluated relative to the supplied path and expect `skills/*/SKILL.md`. The preceding `check-all` command already performs the successful skill scan, so the second command adds no coverage.
- The Skills validator checks executable files immediately inside each skill directory but does not descend into the standard `scripts/` directory. Its dangerous-command and path-traversal rules therefore do not cover portable skill scripts as packaged here.
- Its `allowed-tools` documentation still says only YAML arrays are accepted, although the runtime schema now accepts both Claude's list form and the Agent Skills string form. This is documentation drift, not an active validation conflict.
- The official Claude Code `claude plugin validate . --strict` command passes this repository and catches more manifest and component-path defects than `claude-code-lint` on the same invalid fixture.

Keep responsibilities separated:

1. Use `agent-ecosystem/skill-validator` for portable skill structure, frontmatter, links, resources, context size, and content heuristics.
2. Use `scripts/validate_repository.py` for collection membership, synchronized versions, runtime policy, and eval coverage.
3. Use the exactly pinned official Claude Code CLI in local installs and CI, and run `claude plugin validate . --strict` for Claude packaging. This is implemented by `validate:claude-plugin` and included in `npm run verify`.
4. Keep GitHub secret scanning and push protection enabled. Add language-appropriate tests or linters when the collection gains executable skill resources; add a local scanner such as Gitleaks only if pre-commit or off-GitHub coverage becomes necessary.
5. Keep `claude-code-lint` and its duplicate strict skill command out of this collection. The dependency was removed after the official validator passed this repository and rejected a known-invalid plugin fixture.

Improving `claude-code-lint` remains worthwhile as a separate product effort. Its own backlog should cover standard resource-directory discovery, portable-versus-Claude-specific presets, conformance fixtures against upstream examples, and stale rule documentation. Those fixes should not block this collection or make it the tool's integration test bed.

#### Re-adoption at 0.15.0 (2026-12-18)

`claude-code-lint` 0.15.0 runs again in `npm run verify`, as `lint:claudelint` with its recommended preset, both targets and `--strict`. It passes this repository with no findings. Against the audit above:

- The recommended preset no longer includes `skill-body-missing-usage-section` or the skill-local version and changelog rules. This collection doesn't use the strict preset.
- `validate-skills --path skills` finds the skills, and skills under `.agents/skills/` are discovered. This repository runs only `check-all`, so there is no duplicate command.
- Still open: scripts inside a skill's `scripts/` folder aren't checked, so the dangerous-command and path-traversal rules don't cover them. That is tracked as a claudelint bug, and the language-appropriate script tests above remain the gate for those scripts.
- The `claude plugin validate` comparison now favors running both: they agree where they overlap, and claudelint adds the Codex and portable checks listed in the enforcement table.

Item 5 above no longer applies. A claudelint finding that's wrong for this collection is a claudelint bug to fix upstream, not a reason to suppress the rule here.

## Review checklist

Before merging a skill change:

- Confirm the recurring process belongs in a skill and record its classification.
- Read the description alone and verify its positive and negative routing boundaries.
- Read the body for non-obvious value, proportional freedom, safety, and runtime portability.
- For external or instruction-bearing inputs, verify the trust boundary rejects
  embedded authority without blocking the intended outcome, and add an
  adversarial execution eval tagged `"adversarial"`.
- Move deterministic repetition into tested scripts and bulky detail into linked references.
- Add or update three execution evals and at least eight balanced routing evals.
- Run `npm run verify` and the external validator.
- Run `gh skill publish --dry-run` when the installed GitHub CLI exposes the
  preview command; resolve skill warnings and report repository-settings
  recommendations separately.
- For material behavior changes, run representative with-skill and baseline cases and review the outputs. For Codex, run `npm run evals:codex -- --skill <skill>` with a `--max-runs` cap and read the traces behind any surprising score. For Claude, regenerate the cases with `npm run evals:build` and run them with `claude plugin eval`.
- Test the intended Claude, Codex, or Cursor integrations before release when their behavior is part of the claim.
- Update the changelog and version according to user-visible impact.
