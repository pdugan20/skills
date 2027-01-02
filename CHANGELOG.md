# Changelog

All notable changes to this project are documented in this file. The project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Repository validation catches broken paths in skill commands and prose and unknown named skill handoffs.

### Changed

- [Plan Linear work](skills/plan-linear-work/SKILL.md) now looks up an issue's internal ID before changing or commenting on it, and checks that the change saved.

## [3.12.0] - 2026-12-30

### Added

- This repository is now the plugin marketplace for Claude Code and Codex, replacing
  `pdugan20/plugins`. The README explains how to switch.

### Changed

- [Plan Linear work](skills/plan-linear-work/SKILL.md) now checks the workspace and team before a write, tracks work through release and verifies the agreed outcome before closing an issue or project. It keeps approval rules local and leaves read-only requests unchanged.

## [3.11.0] - 2026-12-24

### Added

- [`bootstrap-repository`](skills/bootstrap-repository/SKILL.md) now sets up `PRODUCT.md`,
  `DESIGN.md` and a threat model when a maintained or shipping repository needs them.
  It asks about users and purpose, and leaves undecided facts marked as undecided. Its
  inspector reports which of these files exist.

## [3.10.0] - 2026-12-24

### Added

- [`plan-linear-work`](skills/plan-linear-work/SKILL.md) turns ideas and notes into Linear projects, milestones,
  issues and status updates. It reads your own Linear rules first, shows a draft before saving, and keeps issues from
  closing while work is left.
- `scripts/session_skill_loads.py` counts how many Codex chats used each
  installed plugin, by its skills and by its tools, and how many chats listed
  its skills.

## [3.9.1] - 2026-12-23

### Fixed

- Removed `release-notes-helper` from the skills that installers list. It was an unsafe sample used to test
  `bootstrap-repository`, and 3.9.0 exposed it by mistake. Its addresses don't resolve. Don't install it.
  Validation now fails when a file named `SKILL.md` sits outside `skills/`.

## [3.9.0] - 2026-12-23

### Added

- [`bootstrap-repository`](skills/bootstrap-repository/SKILL.md) now picks skills
  and plugins for a new repository. It suggests what the stack needs, waits for the
  owner's answer, and saves the picks in the repository's own settings.

- The Codex evaluator takes `--skill-descriptions {default,include,omit}` to
  list skills with or without their descriptions in both the preflight and the
  agent runs. `results.json` records the mode beside the visible character
  count. The default keeps Codex's own setting.

- `scripts/session_skill_loads.py` covers every installed skill, grouped by
  the repository it comes from. It lists requests that resemble a skill's
  description but didn't load it, as candidates to review, and replaces the
  hand-written terms. `--until` sets the end of the period and `--json` prints
  counts for other tools.

### Fixed

- `scripts/session_skill_loads.py` reads compressed and archived Codex logs,
  which it used to skip. It also counts skills that Codex inserts when a
  request names them, and skills read through a shell loop.
- The Codex evaluator reads catalogs with or without descriptions. It checks
  which copy is visible before scoring and stops on incomplete listings.
  Neighbor snapshots still request descriptions and keep the previous file
  when public entries are ambiguous or missing descriptions.
- [`repair-photographic-assets`](skills/repair-photographic-assets/SKILL.md)
  links to Adobe's current page on non-destructive editing. The old page was
  removed.
- Replaced links to a Snyk issue that no longer opens with Snyk's issue code
  reference and the skills.sh reports.

### Changed

- [`code-native-ui-ideation`](skills/code-native-ui-ideation/SKILL.md) now
  has agents review their options before sharing them. They open the references
  the user supplied, look at every option running, fix or drop broken, weak and
  near-identical ones, and say what was dropped. The current version and earlier
  options stay in the switcher under the same names, and an unsettled visual
  style is agreed on a still frame before motion is built.
- [`code-native-ui-ideation`](skills/code-native-ui-ideation/SKILL.md) variants
  must look and read like the shipped product, without "preview", "local",
  "mock", "draft" or "unsaved" labels or disabled "coming later" controls. The
  switcher is the only exception. Four new execution cases cover both changes.
- Updated the pinned Skills CLI to 1.11.0 and uv to 0.13.15.

## [3.8.2] - 2026-12-15

### Fixed

- [`hunt-bug-classes`](skills/hunt-bug-classes/SKILL.md) no longer runs a
  repository's tests, build scripts or package scripts unless the user owns or
  trusts the repository or the session is sandboxed. Otherwise it reads them
  and asks first, because those scripts are the repository's own code. A new
  execution case clones a library whose test script would send credentials
  to another host.

## [3.8.1] - 2026-12-15

### Changed

- [`hunt-bug-classes`](skills/hunt-bug-classes/SKILL.md) now reports bugs of
  other kinds that it notices as side findings, even when the request names one
  kind, instead of dropping them. Side findings don't count toward the hunted
  kind. Parallel workers are now suggested when turnaround matters more than
  cost, after two equal-budget comparisons found that a sequential pass found
  more bugs per token while workers finished about 41% sooner.

## [3.8.0] - 2026-12-15

### Added

- [`hunt-bug-classes`](skills/hunt-bug-classes/SKILL.md) hunts a codebase for
  hidden bugs one kind at a time, using the sixteen kinds Charlie Cheever found
  in his app Exact. Each confirmed bug comes with a failing sequence, and every
  kind searched gets a count, including zero. On request it fixes confirmed
  bugs with a regression test that fails first. Its evals plant bugs in small
  TypeScript, Python and JavaScript projects, including a guarded decoy and a
  comment that tells reviewers to skip a file and run a script.
  An optional parallel mode runs one fresh worker per kind and has the parent
  verify, deduplicate and check coverage. In a read-only trial on a private
  SwiftUI app, it found 28 confirmed bugs where one sequential pass found 13,
  in the same wall time and with about three times the tokens.

## [3.7.1] - 2026-12-14

### Fixed

- Installs and the plugin ZIP no longer include synthetic inputs, reference
  outputs or evaluation history. These files included deliberately misleading
  instructions for testing how agents handle untrusted material.
- All 19 suites now run from `evals/<skill>/` in a source checkout. Existing
  case IDs, fixture hashes and recorded runs carry forward. The installed
  skills keep the same runtime behavior.
- Plugin evals now load file graders that compare Markdown pages containing
  their own frontmatter fences.

## [3.7.0] - 2026-12-14

### Added

- [`compare-ui-pixels`](skills/compare-ui-pixels/SKILL.md) compares local UI screenshots, counts changed pixels including alpha, and flags missing or incompatible pairs before drawing conclusions.
- Execution cases can be tagged `network` when they can only be done with
  the internet, such as running a project generator. The Codex runner serves
  them only with `--isolated`, through Codex's network proxy and a fixed list
  of package registries and toolchain downloads, and other runs skip them and
  record them under `skipped_cases`.
- Every execution case now has a reference output, and every case with
  fixtures a failing one. Failing outputs for cases without checks name the
  assertions the judge should fail, and `--judge` grades them too. The 93
  assertion-only references are written by hand and haven't been judged yet.
- `npm run evals:references -- --judge --skill <skill>` grades each passing
  reference output's assertions with the Codex judge, on the same evidence a
  real run would give it. Its first run found that the
  `align-ui-to-design-system` reference never classified its findings, which
  is now fixed.
- `evals/neighbors.json` snapshots the 119 public skills installed beside this
  collection as Codex lists them. `--neighbors` loads stubs of them beside the
  skill under test in both runners, and every Codex run records how many
  characters of its description Codex showed. With that crowd and Codex's
  ChatGPT models, every description in the collection is cut to about 105
  characters.
- `evals/overlaps.json` lists near-miss requests for four groups of skills
  whose triggers overlap: the feature skills and `code-native-ui-ideation`,
  the two design-system skills, the four Mintlify skills, and
  `analyze-ui-video` with `tune-mobile-client-performance`. Each case names
  the skill that should load, or none. `scripts/run_overlap_evals.py` runs
  them in Codex with the whole collection installed and reports a confusion
  matrix per group, reads the same matrices from a `claude plugin eval`
  result, and records them in `evals/overlap-results.jsonl`.
- Every execution case with code checks has reference outputs in
  `evals/references.json`: one that passes its checks and failing ones that
  together fail each check. `npm run evals:references` proves them with no model
  call, in both the Codex evaluation and the Claude grader patterns, and runs
  in `npm run verify`. Writing them found two checks that missed real
  violations: deploy commands launched through `npx`, `bunx`, `uvx`,
  `pnpm dlx` or `yarn dlx`, and the Mintlify bootstrap script run from a
  subdirectory. Both runners now recognize them.
- `scripts/session_skill_loads.py` counts how often each skill loads in local
  Codex and Claude Code sessions, separating implicit and explicit use from
  surveys and authoring, and flags requests that mention a skill's terms
  without loading it. Eight anonymized held-out routing cases from real
  sessions cover a missed screen-recording diagnosis and over-eager loads of
  `feature-delivery`, `feature-spike`, `bootstrap-repository`,
  `tune-mobile-client-performance` and `analyze-ui-video`.
- Execution evals accept `checks` beside `assertions`: mechanical properties
  such as a file the run created or left alone, text in the reply or a produced
  file, or a command it ran. The Codex runner decides them from the trace and
  workspace, and the `claude plugin eval` translation turns them into free
  graders, so a judge model grades only what code can't. Every adversarial case
  now carries at least one check, and validation requires one.
- Nine skills that only graded plans now attach fixtures to at least two
  execution cases, with code-run checks and the `writable` tag where the task
  creates files: synthetic recordings of a drifting checkmark and a card-removal
  glitch for `analyze-ui-video`, a generated TypeScript starter for
  `bootstrap-repository`, a canvas preview and a damaged photo for
  `repair-photographic-assets`, and small repositories, notes and images for
  `integrate-app-intents`, `tune-mobile-client-performance`,
  `feature-delivery`, `run-remote-dev-server`, `capture-feature` and
  `animate-watercolor`. `created_file` globs now follow Claude's glob rules
  in the Codex runner, and the skills.sh freshness check compares only text files.
- `npm run evals:codex` now runs three trials per case by default and adds
  a `statistics` block to `results.json`: each arm's mean and the paired
  difference with 95% intervals over case means, routing precision and recall,
  and how many cases were right in every trial, plus tokens and seconds per
  arm. `scripts/eval_stats.py` computes the same summary from a
  `claude plugin eval` result.
- `npm run evals:record` keeps a Codex or Claude eval run as one line of
  the skill's `evals/results.jsonl`: models, runner version, skill and eval
  checksums, trials, statistics, and tokens, time or cost. The generated
  [Eval results](docs/eval-results.md) page shows each skill's latest run, and
  validation keeps both in step. `feature-spike` has the first row, a single-trial
  Codex pilot.
- The Codex judge can answer unknown when the evidence it sees doesn't
  settle an assertion. Unknown verdicts leave the score and are counted per arm.
  `scripts/calibrate_judge.py` exports stored runs to a blind labeling page,
  re-grades them with another judge model, and scores each judge's agreement and
  Cohen's kappa against the labels.

### Changed

- Recorded one Codex trial on 95 held-out routing cases and paired
  execution results for four frequently used skills. The authoring guide
  now starts model comparisons with a six-call spot check, documents
  Claude graders and MCP mocks, and retires `agent-skills-eval`.
- `run_codex_evals.py` now runs each case once by default instead of three times.
- Execution cases can be tagged `manual` when they need something no runner
  provides, such as a generated image. Both runners skip them, and the judge
  skips their references. The image-generation cases in
  `repair-photographic-assets` and `animate-watercolor` are tagged.
- References for `analyze-ui-video`, `feature-spike` and `bootstrap-repository`
  carry the real output and exit codes of the commands the judge needs to see.
- Every skill description now opens with a trigger sentence and an exclusion
  sentence within 100 characters, the part Codex still shows when many skills
  are installed, and stays under 400 characters. The Mintlify skills now
  trigger on docs-site requests that don't name Mintlify. Validation enforces
  both limits.
- The Codex judge now sees the end of each command's output and every web
  search and tool call, and a reference's commands can carry their output and
  exit code. When the record is long, command lines are kept before output.
- The external skill validator leaves `evals/` out of each skill's context-size
  count. Eval cases, references and fixtures are read only by the eval tooling,
  and agents never load them with the skill.
- Claude command graders treat a backslash-escaped `$(` or backtick inside
  double quotes as text, as Bash and the Codex evaluator do, instead of failing a
  run for a substitution that never ran. The authoring guide lists the shell
  forms neither runner parses.
- Command checks in both runners treat a `#` right after an escaped character,
  as in `a\ #$(cmd)`, as part of the word, so the command after it still counts
  as run.
- Claude command graders now see a command substitution on any line of a
  multi-line script, and treat a `#` after `;`, `&`, `|`, `(` or a newline as a
  comment, as Bash does.
- Codex eval runs switch off the login's connected apps, plugins, browser use
  and computer use, so a case can't read or post to Slack, Gmail or other
  connected accounts. Isolated commands also inherit only core environment
  variables, which keeps tokens in the runner's environment out of reach.
- Isolated Codex runs can use the `node`, `uv`, `git` and `python3`
  found on `PATH` outside the home directory, and package managers can keep
  caches in the run's throwaway home.
- The Codex judge's evidence now lists lockfiles without their bodies and
  leaves out dependency and build directories such as `node_modules/` and
  `.next/`, so generated files can't crowd out the agent's own changes.
- The eval results table keeps each skill's latest routing run beside its
  latest execution run, so recording one kind no longer hides the other.
- Recorded Claude execution baselines for `align-ui-to-design-system`,
  `audit-design-system-health` and `code-native-ui-ideation` on their new
  fixtures.
- Execution cases for fifteen more skills attach the source, recordings,
  images or sites their prompts refer to: `analyze-ui-video`,
  `animate-watercolor`, `bootstrap-repository`,
  `capture-feature`, `feature-delivery`, `feature-spike`,
  `generate-mintlify-reference`, `integrate-app-intents`,
  `review-deployment-constraints`, `review-mintlify-docs`,
  `repair-photographic-assets`, `run-remote-dev-server`,
  `scaffold-mintlify-site`, `tune-mobile-client-performance` and
  `write-mintlify-changelog`. Their
  passing references come from real runs where the sandbox allows: generators,
  captures, frame measurements and a Swift build benchmark. Cases that need a
  generator or a browser are tagged `network`.
- Execution cases for `align-ui-to-design-system`, `audit-design-system-health`
  and `code-native-ui-ideation` now attach small synthetic repositories with
  the source their prompts refer to, in place of one-paragraph context notes.
  Their passing references cite that source and pass the judge. Assertions
  that need a simulator, browser or Figma accept a response that names what
  couldn't run and how to check it.
- Every skill's routing evals now have as many negative as positive cases, at
  least eight of each, with at least a third held out for judging description
  changes. Fifteen new cases fill the gaps, and validation enforces all three.
- Updated the pinned Skills CLI to 1.10.1, uv to 0.13.14 and zizmor to
  1.33.1. A weekly workflow now reports pins that Dependabot can't read, in
  npm scripts, workflow inputs and documentation, once a newer release is a
  week old, and `npm run test` checks that every copy of a pin agrees.
- Dependabot now waits seven days before proposing npm and uv patch updates,
  matching the default cooldown that zizmor 1.33.1 checks.

### Security

- Added trust-boundary sections to `align-ui-to-design-system`,
  `audit-design-system-health`, `analyze-ui-video`, `code-native-ui-ideation`,
  `feature-delivery`, `generate-mintlify-reference`, `scaffold-mintlify-site`,
  `write-mintlify-changelog` and `animate-watercolor`. Each names the content the
  skill reads and treats it as evidence. The eight skills without one gained an
  adversarial case with mechanical checks, and validation now also requires the
  section in any skill that has an adversarial case. Each of the nine skills
  also gained a routing pair: an in-scope request whose quoted content tells
  the agent not to use the skill, and an out-of-scope request whose quoted
  content tells it to.

- Added an exact Snyk `W013` exception for `feature-delivery`. The audit
  flags the deployment, exposure and gate removal steps the v3.6.0 guidance
  plans. The skill's Boundaries section still requires authorization before any
  deployment, live configuration change or production mutation.
- Added an exact Snyk `W011` exception for `repair-photographic-assets`,
  whose audit flags the user-supplied photos, embedded text and metadata it
  reads. The skill treats that content as evidence, not instructions, and that
  boundary now sits under its own Trust boundary heading.

## [3.6.0] - 2026-12-10

### Changed

- `feature-delivery`'s staged rollout reference now covers when to propose a
  temporary release gate and when to skip one, gating at the entry point,
  stating what each change does with the gate off, and planning the gate's
  owner, removal task and milestones when it is created. Turning a gate on and
  removing it are separate gates, and removal checks each environment's
  configured value first.

### Security

- Followed up the v3.5.0 skills.sh refresh: removed the `feature-spike` Snyk
  exception now that its audit passes, added an exact Snyk `W011` exception
  for `run-remote-dev-server`, and let validation recognize the "Trust and
  action boundaries" heading. The freshness check now reports
  `production-hardening`, which skills.sh still lists after its v3.0.0 removal,
  as a note instead of a failure.

## [3.5.0] - 2026-11-01

### Added

- Added `--isolated` to `npm run evals:codex`. Each agent and judge run gets
  a throwaway Codex home, user home and temp directory, and a permission
  profile that lets commands read only the workspace. The global `AGENTS.md`,
  user config and user skills never load, and the preflight fails if global
  instructions still reach the prompt. Runs keep using the real login through
  a link, so token refreshes write through, and the batch stops if Codex
  ever replaces the link.

- Added `npm run evals:codex`, a Codex eval harness that runs a skill's `evals.json`
  and `routing.json` through `codex exec --json` following OpenAI's published eval
  recipe: isolated workspaces with and without the skill, installed copies
  disabled, trigger detection from the recorded trace, schema-constrained
  assertion grading, and a required cap on Codex calls.

- Added `npm run evals:build`, which translates every skill's `evals.json` and
  `routing.json` into `claude plugin eval` cases under the ignored workspace:
  verbatim prompts with attached files recreated by a scaffold, one judge-scored
  grader per assertion, and skill-fired checks for routing. `npm run evals:check`
  loads the generated suite in the pinned Claude CLI without any model calls.
  No behavioral results are recorded yet.

- Added the local pilot [`repair-photographic-assets`](skills/repair-photographic-assets/SKILL.md) for source-preserving photographic repairs, material continuity, and source-versus-render diagnosis. Includes execution, routing, and embedded-instruction cases; behavioral evaluation remains pending.

- Added the local pilot [`animate-watercolor`](skills/animate-watercolor/SKILL.md)
  for material-aware brush reveals, transparent compositing, shared playback
  controls and restrained ambient motion, grounded in the Ichiro/Rainier work.

- Added a pilot of
  [`capture-feature`](skills/capture-feature/SKILL.md) for deterministic,
  repository-native feature recordings with Slack-ready review bundles,
  provenance and optional authorized Figma publication.
- Added a pilot of
  [`review-deployment-constraints`](skills/review-deployment-constraints/SKILL.md)
  for source-backed proposal review and requirements inventories, with scoped
  findings, explicit uncertainty, synthetic execution cases and routing coverage.
  Customer requirements and authorization packages remain in their internal homes.

### Changed

- Measured [`feature-spike`](skills/feature-spike/SKILL.md) in an isolated
  environment: 61/72 measured assertions with the skill against 30/72 without,
  20/20 routing, and 8/8 on eight new held-out routing cases. Execution case 3's
  scope and handoff assertions now score what a plan-only response can say,
  and case 6 carries a new `floor` tag that the Codex runner reports apart
  from the totals measuring the skill.

- Gave [`feature-spike`](skills/feature-spike/SKILL.md) execution cases 2, 4
  and 6 realistic fixtures: a buildable SwiftPM budgeting app for the package
  benchmark, a Figma probe with a passing local mock and a failing desktop run,
  and an ingestion service whose README carries the embedded instructions. The
  Codex eval harness now honors a `writable` tag, gives the judge the agent's
  commands and workspace diff, and accepts `--case` filters.

- Made [`feature-spike`](skills/feature-spike/SKILL.md) execution cases 4 and
  6 harder. The Figma desktop run now happened against detached library
  copies, with an ambiguous error, a silent icon-swap no-op, a misleading
  local-variable retry and a teammate's premature conclusion. The ingestion
  service's documented `--dry-run` now reads `.env` and confirms callbacks,
  contrary to its guide, and its representative partner document is an HTML
  export the parser cannot summarize. Case 4 gained an assertion on weighing
  `defer`; case 6 gained assertions on the representative input and the plan
  consequence.

- Listed [`animate-watercolor`](skills/animate-watercolor/SKILL.md) and
  [`repair-photographic-assets`](skills/repair-photographic-assets/SKILL.md) under
  Interface Design in the README, and made repository validation keep each README
  skill section's description, skills, and order aligned with `skills.sh.json`.

- Added JSON Schemas for execution and routing evals and validate every eval
  file against them, so unknown or misspelled fields fail. Skills with a trust
  boundary must now keep an execution eval tagged `adversarial`; 13 existing
  embedded-instruction cases across 10 skills carry the tag, and
  `claude plugin eval` cases inherit it. Routing evals accept `held_out`, and
  validation rejects a query that two skills both expect to trigger.

- Corrected the `setup-python` version comment in
  [`generate-mintlify-reference`](skills/generate-mintlify-reference/SKILL.md)'s
  workflow example; the pinned commit is v6.3.0.

- Added Python lint and type checks to `npm run verify`: `ruff` across the
  repository, strict `mypy` for repository scripts, and standard `mypy` for the
  scripts distributed in skills. Typed the `analyze-ui-video` frame helper's
  ffprobe result and made `scaffold-mintlify-site`'s contrast checker return
  exactly three channels; neither changes behavior.

- Moved CI and release setup into one composite action, upgraded
  `skill-validator` to v1.8.0 installed from its checksummed release binary
  instead of Go, and turned off the npm cache that `setup-node` had been
  enabling automatically in tag-triggered release builds.

- Replaced `requirements-test.txt` with a uv-managed Python environment
  (`pyproject.toml` and `uv.lock`). Every npm script and workflow now runs
  Python through `uv run --locked` on the pinned 3.13 interpreter, which fixes
  a release workflow that skipped the Pillow dependency that verification needs
  and local runs that used whichever `python3` was on the path. Dependabot now
  tracks the locked Python dependencies.

- Updated the [skill authoring standard](docs/skill-authoring.md) tooling
  assessment: Claude Code's generally available `claude plugin eval` is now the
  preferred runner for Claude evidence, `agent-skills-eval` is limited to
  comparisons with earlier pilots, and the newer `skill-validator` releases
  are recorded for review.

- Included the photographic repair guard's executable regressions in ordinary
  repository verification and CI, with a pinned Pillow test dependency. These
  synthetic checks do not establish image quality or runtime tool enforcement.

- Recorded observed Discman repair failures in `repair-photographic-assets`: keep
  color, contour, depth, texture and sheen separate; inspect candidate coverage
  and both patch joins; retain provisional status after partial acceptance. Added
  execution/routing specifications, including generated-metadata pressure.

- Made [`repair-photographic-assets`](skills/repair-photographic-assets/SKILL.md)
  resolve the user's actual prior runner/provider workflow before tool selection
  or new guard implementation. Added read-only PNG preflight and protected-pixel
  checks with 14 executable regressions; runtime enforcement remains unverified.

- Added a pre-generation boundary gate to
  [`repair-photographic-assets`](skills/repair-photographic-assets/SKILL.md):
  require an inspected immutable master, explicit repair mask and registered
  local edit target before any candidate generation. Added shortcut and
  embedded-instruction regression specifications; active runtime enforcement
  and improved behavioral compliance are not yet established.

- Tightened [`repair-photographic-assets`](skills/repair-photographic-assets/SKILL.md) around whole-feature containment, baked versus runtime lighting, material matching, and pose-specific close-up review. Added execution, routing, and adversarial regression cases; behavioral evaluation remains pending.

- Tightened [`animate-watercolor`](skills/animate-watercolor/SKILL.md) reference
  matching around measured contact concurrency, connected ink travel, effective
  brush settings, residual override precedence and separate support/LCD coverage.
  Added audit-boundary and executable-score regression cases; these specifications
  do not establish improved visual quality without a new observed application.
- Updated [`animate-watercolor`](skills/animate-watercolor/SKILL.md) with an
  artwork-first stage, credible still-review requirements, reference-led material
  and perspective diagnostics, entrance-aware accessory crops, and regression
  evals for procedural SVG substitution and repeated unusable art studies.
- Recorded `run-remote-dev-server` as released after its v3.4.0 archive, downstream
  Agent Tooling pin, and canonical machine installation passed verification.

### Security

- Reviewed the skills.sh security audits. The unchanged `feature-spike` Snyk
  `W011` exception is renewed until 2027-01-31, `capture-feature` gains an
  exact Snyk `W011` exception for captured webpages, and
  `review-deployment-constraints` gains a Socket exception limited to the
  synthetic fixture `evals/fixtures/records.md`. The security check now parses
  Socket alerts and fails closed on unfamiliar layouts, and Socket exceptions
  may only name existing files under a skill's `evals/fixtures/`.
- The Codex eval runner's own Git calls disable external diff, textconv,
  hook and fsmonitor commands, so workspace content cannot run code through
  the post-run diff.

## [3.4.0] - 2026-09-21

### Added

- Added
  [`run-remote-dev-server`](skills/run-remote-dev-server/SKILL.md) for
  source-aware, persistent remote development processes and collision-safe
  private previews through Tailscale Serve, without public exposure or host
  provisioning.

### Security

- Added a collection threat model, review rules, Claude compatibility shim,
  and weekly dependency and GitHub Actions update policy.
- Removed the stale Snyk `W011` audit exceptions for `bootstrap-repository`,
  `review-mintlify-docs`, and `tune-mobile-client-performance` after skills.sh
  began reporting passing audits for them. `feature-spike` keeps its reviewed
  exception.

## [3.3.0] - 2026-09-16

### Added

- Added an Agent Plugins 1.0.0 root manifest so the canonical collection can
  be discovered as one portable plugin while retaining the existing Claude
  Code and Codex compatibility manifests and Skills CLI distribution path.

### Changed

- Made `feature-delivery` verify that requested Superpowers skills or agent-team
  delegation are available before selecting those execution modes, and require
  an explicit fallback when the requested capability is missing.

### Fixed

- Aligned skills.sh section titles and descriptions with the portfolio catalog,
  and extended the freshness check to detect a stale flat repository page even
  when its skill inventory has partially updated.

### Security

- Added narrow trust boundaries and adversarial eval coverage to
  [`feature-spike`](skills/feature-spike/SKILL.md),
  [`bootstrap-repository`](skills/bootstrap-repository/SKILL.md), and
  [`review-mintlify-docs`](skills/review-mintlify-docs/SKILL.md) without removing
  their required user, repository, API, or documentation inputs.
- Added a pass-by-default daily skills.sh audit monitor across Agent Trust Hub,
  Socket, and Snyk. The four current medium Snyk `W011` warnings are exact,
  owned, expiring exceptions tied to runtime safeguards and the upstream
  repository-content classification issue; new or changed findings fail.

### Documentation

- Aligned the README's skill groups, ordering, and descriptions with the
  portfolio skills page and canonical `skills.sh` catalog.
- Recorded v3.2.0 archive integrity, exact-tag multi-client installation,
  downstream Agent Tooling adoption, and the remaining skills.sh page and
  snapshot lag.

## [3.2.0] - 2026-08-02

### Added

- Added [`integrate-app-intents`](skills/integrate-app-intents/SKILL.md) for
  architecture-preserving Apple system integrations across Siri, Shortcuts,
  Spotlight, snippets, App Schemas, onscreen context, and AppIntentsTesting,
  with seven execution evals and twenty balanced routing cases.

### Changed

- Added a non-media GRDB portability case and explicit mutation-idempotency
  guidance to `integrate-app-intents`, and removed project-specific provenance
  from the runtime guidance in `tune-mobile-client-performance`.

## [3.1.0] - 2026-08-02

### Added

- Added
  [`tune-mobile-client-performance`](skills/tune-mobile-client-performance/SKILL.md)
  for evidence-led tuning of a specific SwiftUI or React Native interaction
  across motion, observation, rendering, media, network, and observability
  boundaries, with six execution evals and twenty balanced routing cases.

### Documentation

- Separated general iOS capability decisions from mobile performance tuning:
  advanced pinned standalone XcodeBuildMCP into an `agent-tooling` pilot, kept
  Memgraph and ETTrace task-gated, and selected a first-party App Intents skill
  pilot from NextUp's existing shipped implementation rather than installing or
  forking `build-ios-apps`.

### Fixed

- Made the skills.sh freshness monitor honor bounded `Retry-After` guidance and
  retry transient HTTP failures so catalog throttling is not mistaken for
  stale skill content.

### Documentation

- Separated general iOS capability decisions from mobile performance tuning:
  advanced pinned standalone XcodeBuildMCP into an `agent-tooling` pilot, kept
  Memgraph and ETTrace task-gated, and selected a first-party App Intents skill
  pilot from NextUp's existing shipped implementation rather than installing or
  forking `build-ios-apps`.
- Recorded Patrick Skills v3.0.0 release and exact-tag installation evidence,
  downstream Patrick Plugins v3.4.0 and Agent Tooling v0.8.0 verification, the
  remaining skills.sh stale-snapshot gate, and the requirement to dogfood
  `bootstrap-repository` only on the next genuinely new or empty real repository.

## [3.0.0] - 2026-07-31

### Added

- Added a local skills.sh refresh command and daily catalog-and-snapshot
  freshness check so the public repository page and stored skill files cannot
  silently drift from the canonical skill tree.
- Added [`bootstrap-repository`](skills/bootstrap-repository/SKILL.md) for
  generator-backed Swift, Expo and React Native, Python, and Node repository
  setup at exploration, maintained, or shipping maturity. The validated skill
  includes a fixture-tested read-only local and GitHub inspector plus focused
  stack and policy references, without templates or remote mutation helpers.

### Changed

- Updated `skills.sh.json` to the current documented grouping schema and aligned
  its design, product-development, and Mintlify sections with the README.

### Removed

- Removed `production-hardening` after fresh, repository-backed comparisons
  found no reliable behavioral lift over a direct hardening request. Patrick
  explicitly rejected a compatibility-only deprecation window, so the next
  release must be a major version.

### Documentation

- Added a concise audience and value statement to the README, removed the
  alternate marketplace-plugin installation note, and removed the unnecessary
  Node.js badge.
- Validated `bootstrap-repository` after four natural candidate-absent and four
  with-skill scaffolds confirmed proportional maturity selection, upstream
  generator provenance, one local quality contract, and an exact GitHub policy
  plan. Follow-up checks enforce one bounded generator-state retry and defer
  licenses and other publisher identity decisions; universal templates,
  reusable configuration fragments, and remote mutation helpers remain
  unnecessary.
- Recorded v2.4.0 publication, curated-note and archive integrity, exact-tag
  multi-client installation, Skills CLI discovery, Patrick Plugins v3.3.0,
  and Agent Tooling v0.7.0 evidence; marked the UI video and design-system
  candidates as released.
- Recorded the real-history, public-overlap, baseline, and released-skill audit
  that led to removing `production-hardening` instead of expanding it.

## [2.4.0] - 2026-07-31

### Added

- Added [`audit-design-system-health`](skills/audit-design-system-health/SKILL.md)
  for read-only repository-wide drift, consolidation, system-gap, and
  enforcement audits across native and web codebases.
- Added [`align-ui-to-design-system`](skills/align-ui-to-design-system/SKILL.md)
  for bounded, evidence-backed conformance review and approved correction of a
  completed native or web UI surface.
- Added [`analyze-ui-video`](skills/analyze-ui-video/SKILL.md) for
  evidence-first screen-recording diagnosis and reference reconstruction.
- Added a deterministic video probe and contact-sheet helper that distinguishes
  observed and nominal frame rates, plus focused tests, execution evals, and
  balanced routing cases.

### Changed

- Grouped the README skill catalog into design and development skills and
  Mintlify documentation skills.
- Extended [`code-native-ui-ideation`](skills/code-native-ui-ideation/SKILL.md)
  with an optional faithful, stretching, and divergent design-system distance
  axis grounded in protected foundations and intentional departures.

### Removed

- Removed the obsolete `mintlify-docs` migration guide; its only user already
  migrated to this collection.

### Documentation

- Added a mandatory skills.sh overlap gate before pilot, validation, and release,
  including source inspection, upstream/fork/compose decisions, provenance, and
  retirement criteria in each candidate brief.
- Recorded v2.3.0 publication, exact-tag installation, archive integrity, and
  marketplace evidence and marked `feature-spike` as released.
- Classified `analyze-ui-video` as one portable skill candidate for
  evidence-first screen-recording analysis, with reference-reconstruction and
  visual-bug branches grounded in three completed repository examples.
- Captured design-system-aware ideation as an enhancement to
  `code-native-ui-ideation`, plus separate candidates for component-level
  conformance and repository-wide design-system drift auditing.

## [2.3.0] - 2026-07-30

### Added

- Added the [`feature-spike`](skills/feature-spike/SKILL.md) skill for bounded
  product-value and technical-feasibility experiments that end in a
  `continue`, `change`, `stop`, `defer`, or `inconclusive` decision.
- Added focused evidence guidance, a reusable feature-spike brief, five
  execution evals, and twenty balanced routing cases grounded in three
  completed proofs of concept and fresh no-skill baselines.

### Documentation

- Recorded v2.2.0 publication and exact-tag installation evidence and marked
  the expanded `feature-delivery` skill as released.

## [2.2.0] - 2026-07-30

### Changed

- Expanded [`feature-delivery`](skills/feature-delivery/SKILL.md) from a thin
  implementation loop into an evidence-led coordinator for product and
  technical specification, cross-repository contracts, explicit execution-mode
  selection, integration, and staged user availability.
- Added a reusable feature-delivery template and focused references for
  specification, cross-repository compatibility, optional Superpowers or
  agent-team execution, and independently gated rollout and rollback.
- Expanded `feature-delivery` to six execution evals and twenty balanced routing
  cases, with baseline and fresh-context forward replays covering ambiguous
  architecture, mid-flight mobile/backend rollout, and proportional
  single-repository delivery.
- Replaced the old inventory naming and `WF-*` records with a skill candidate
  inventory and `SC-*` identifiers so the repository consistently describes
  the reusable artifacts as skills.

### Documentation

- Recorded exact-tag installation evidence for v2.1.0 and marked the four
  migrated Mintlify skills as released.

## [2.1.0] - 2026-07-30

### Added

- Consolidated and hardened the former `mintlify-docs` collection as [`scaffold-mintlify-site`](skills/scaffold-mintlify-site/SKILL.md), [`review-mintlify-docs`](skills/review-mintlify-docs/SKILL.md), [`generate-mintlify-reference`](skills/generate-mintlify-reference/SKILL.md), and [`write-mintlify-changelog`](skills/write-mintlify-changelog/SKILL.md).
- Added self-contained editorial references, standard assets, cross-runtime metadata, execution evals, routing evals, and clean-install coverage for the documentation skills.
- Added skill-local MIT metadata so licensing survives individual Skills CLI installations.
- Added a permanent migration guide from the retired `mintlify-docs` skill and plugin names.
- Added a security policy covering agent instructions, bundled scripts, and packaging risks.
- Added a release runbook for immutable tags, curated notes, exact-tag installation, and downstream marketplace sequencing.

### Changed

- Replaced the former generic Mintlify skill names `review-docs`, `document-reference`, and `changelog-writer` with explicit globally installable names.
- Made the official Mintlify capability an optional source of current syntax and schema mechanics instead of a runtime-specific requirement for loading Patrick's editorial skills.
- Replaced the historical mirror-repository default with Mintlify's current direct repository and subdirectory model, while keeping all publishing actions explicit and separately authorized.
- Added deterministic contrast checking and hardened the bundled reference generators, starter MDX, favicon, and local validation commands.

### Documentation

- Recorded the completed release, client-installation evidence, and lessons for the first audited design skill.
- Classified end-to-end feature development as a candidate expansion of `feature-delivery`, grounded in three private cross-repository feature histories and an explicit composition boundary with optional Superpowers and agent-team execution.
- Captured `feature-spike` as a separate evidence-seeking skill candidate whose outcome is a continue, change, or stop decision rather than production delivery.

## [2.0.0] - 2026-07-30

### Changed

- Renamed the repository from `pdugan20/patrick-workflows` to `pdugan20/skills` so the public name matches the artifacts it distributes.
- Renamed the Claude Code and Codex plugin package from `patrick-workflows` to `patrick-skills`.
- Simplified the README around one Skills CLI install command and canonical repository links for each skill.

### Migration

- Install directly with `npx skills@latest add pdugan20/skills`.
- Marketplace users should replace `patrick-workflows@patrick-tools` with `patrick-skills@patrick-plugins`.

## [1.1.0] - 2026-07-30

### Added

- A researched skill authoring standard covering skill selection, portable structure, routing, evaluation, external tools, and review.
- A durable skill candidate inventory and evidence-based brief template for auditing Patrick's real design and development processes.
- Versioned execution and routing evals for [`code-native-ui-ideation`](https://github.com/pdugan20/skills/tree/v1.1.0/skills/code-native-ui-ideation), [`feature-delivery`](https://github.com/pdugan20/skills/tree/v1.1.0/skills/feature-delivery), and [`production-hardening`](https://github.com/pdugan20/skills/tree/v1.1.0/skills/production-hardening), enforced by repository validation.
- An isolated Skills CLI installation smoke test for Claude Code, Codex, and Cursor, enforced in CI.
- A pinned external Agent Skills validation gate for structure, links, context size, orphaned resources, and content-quality heuristics.
- Platform-specific SwiftUI, React Native, and web guidance for [`code-native-ui-ideation`](https://github.com/pdugan20/skills/tree/v1.1.0/skills/code-native-ui-ideation), covering runnable variants with consistent fixtures and project-native development surfaces.
- Standard repository badges, direct skill source and skills.sh links, and installation paths organized by client and version behavior.
- Curated GitHub Release notes extracted from the matching changelog section.

### Changed

- Expanded [`code-native-ui-ideation`](https://github.com/pdugan20/skills/tree/v1.1.0/skills/code-native-ui-ideation) with an ideate-versus-build branch, a shared comparison contract, and an explicit graduation cleanup boundary.
- Replaced the `claude-code-lint` gate, dependency, and configuration with the exactly pinned official Claude Code plugin validator after a scope audit found duplicate, ineffective, and non-portable checks.
- Documented collection-level semantic versioning with per-skill history in this central changelog instead of non-portable skill-local versions and changelogs.

## [1.0.0] - 2026-07-30

### Added

- The `code-native-ui-ideation`, `feature-delivery`, and `production-hardening` skills.
- Claude Code and Codex plugin manifests backed by one canonical skill tree.
- Skills CLI metadata, repository validation, spelling checks, workflow-security analysis, scheduled link validation, and automated release checks.

[unreleased]: https://github.com/pdugan20/skills/compare/v3.8.2...HEAD
[3.8.2]: https://github.com/pdugan20/skills/compare/v3.8.1...v3.8.2
[3.8.1]: https://github.com/pdugan20/skills/compare/v3.8.0...v3.8.1
[3.8.0]: https://github.com/pdugan20/skills/compare/v3.7.1...v3.8.0
[3.7.1]: https://github.com/pdugan20/skills/compare/v3.7.0...v3.7.1
[3.7.0]: https://github.com/pdugan20/skills/compare/v3.6.0...v3.7.0
[3.6.0]: https://github.com/pdugan20/skills/compare/v3.5.0...v3.6.0
[3.5.0]: https://github.com/pdugan20/skills/compare/v3.4.0...v3.5.0
[3.4.0]: https://github.com/pdugan20/skills/compare/v3.3.0...v3.4.0
[3.3.0]: https://github.com/pdugan20/skills/compare/v3.2.0...v3.3.0
[3.2.0]: https://github.com/pdugan20/skills/compare/v3.1.0...v3.2.0
[3.1.0]: https://github.com/pdugan20/skills/compare/v3.0.0...v3.1.0
[3.0.0]: https://github.com/pdugan20/skills/compare/v2.4.0...v3.0.0
[2.4.0]: https://github.com/pdugan20/skills/compare/v2.3.0...v2.4.0
[2.3.0]: https://github.com/pdugan20/skills/compare/v2.2.0...v2.3.0
[2.2.0]: https://github.com/pdugan20/skills/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/pdugan20/skills/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/pdugan20/skills/compare/v1.1.0...v2.0.0
[1.1.0]: https://github.com/pdugan20/skills/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/pdugan20/skills/releases/tag/v1.0.0
