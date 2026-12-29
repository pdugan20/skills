# Skill Candidate Inventory

This file is the canonical inventory of Patrick's recurring design and development processes that may deserve a skill or another reusable mechanism. It records decisions, evidence, the selected mechanism, and the implementation state of that mechanism.

Use the [skill authoring standard](skill-authoring.md) to classify candidates. Create a brief from the [skill candidate template](skill-candidates/_template.md) only after a process has enough real evidence to evaluate.

Do not commit credentials, client-confidential material, personal data, or raw private artifacts. Summarize sensitive examples and keep their source material in an appropriate private location.

## Implementation state

The rows are skill candidates. The state describes our reusable response, such
as a skill or script.

| Status | Meaning |
| --- | --- |
| `captured` | The recurring flow and desired outcome are understood at a high level. |
| `needs-evidence` | More real examples, corrections, artifacts, or boundary cases are required. |
| `classified` | The correct mechanism and rationale have been recorded. |
| `pilot` | The flow was selected for implementation and evaluation. |
| `validated` | The implementation passed its structural, routing, and behavioral evidence bar. |
| `released` | The selected reusable mechanism is versioned, distributed, and installation-checked. |
| `deprecated` | A released mechanism no longer justifies continued use and remains only for a documented compatibility window before removal. |
| `no-action` | Existing agent behavior is sufficient or the flow should not become reusable tooling. |

## Prioritization signals

Rank with judgment rather than a synthetic total score:

- **Frequency:** How often does the flow recur?
- **Correction cost:** How often does Patrick need to redirect or repair agent work?
- **Distinctive expertise:** Does the flow contain knowledge or decisions a capable model would not reliably infer?
- **Reusable reach:** Would the guidance help across projects, runtimes, or users?
- **Observability:** Can we tell whether the resulting behavior or artifact is better?
- **Boundary clarity:** Can we say when the mechanism should and should not apply?

Prefer a pilot with strong evidence, recurring friction, and observable outcomes over the most ambitious candidate.

## Candidates

| ID | Skill candidate | Evidence | Classification and rationale | Status | Priority | Brief |
| --- | --- | --- | --- | --- | --- | --- |
| `SC-028` | Plan work in Linear | Patrick's personal projects are planned in Linear through agents, and he kept correcting drafts that skipped review, started work early or closed issues while work was left | **Pattern skill** that turns ideas and notes into projects, milestones, issues and updates, reads the user's own rules first and shows a draft before saving | `pilot` | High | [Brief](skill-candidates/plan-linear-work.md) |
| `SC-027` | Hunt bug classes | Charlie Cheever's audits of Exact found real bugs by asking for one kind of bug at a time, and Patrick asked for the full list as a skill | **Technique skill** with one reference that hunts sixteen named kinds one after another, confirms each bug with a failing sequence and fixes only on request with a test that fails first | `pilot` | High | [Brief](skill-candidates/hunt-bug-classes.md) |
| `SC-026` | Compare UI pixels | Theme migrations and refactors require exact before and after evidence across states | **Technique with script:** pair captures, compare decoded pixels and bound claims to the states tested | `validated` | High | [Brief](skill-candidates/compare-ui-pixels.md) |
| `SC-025` | Repair photographic product assets | D-15 generation drift, color/material overinterpretation, patch joins, and provisional label/window corrections | **Technique companion:** source preservation and repair integration; generation execution remains upstream | `pilot` | Medium | [Brief](skill-candidates/repair-photographic-assets.md) |
| `SC-024` | Author watercolor reveals | Ichiro/Rainier source scores, material and replay corrections, shared studio, and failed iPod art proxies | **Technique skill:** credible still art for an existing painting family before material-specific reveals, shared playback and quiet ambient motion | `pilot` | High | [Brief](skill-candidates/animate-watercolor.md) |
| `SC-023` | Run a remote development server | A completed always-on host/traveling-client setup, direct tailnet connectivity, key-only SSH, localhost/Serve distinction, and corrections for unrelated listeners and historical proxy assumptions | **Composite skill:** reconcile remote source state, persistent process lifecycle, localhost health, private Serve routing, client verification and scoped teardown without provisioning the host or exposing it publicly | `released` | High | [Brief](skill-candidates/run-remote-dev-server.md) |
| `SC-022` | Capture a feature for review | Rune Playground's implemented deterministic card and spatial-map recipes, Slack bundle contract, Figma manifest and corrected viewport, timing, server-isolation and video-lead-in failures | **Technique skill:** repository scripts own deterministic capture while the skill owns review-story selection, evidence inspection, provenance and external-write boundaries | `pilot` | High | [Brief](skill-candidates/capture-feature.md) |
| `SC-021` | Review deployment constraints | A private feature-flag proposal and repeated corrections separating policy, assumptions, platform responsibilities and deployment scope | **Composite skill:** source reconciliation and scoped proposal findings; customer requirements remain in their internal home | `pilot` | High | [Brief](skill-candidates/review-deployment-constraints.md) |
| `SC-001` | Cross-platform component variant exploration | Patrick's repeated SwiftUI preview, React Native Storybook, and web dev-lab loop | **Technique skill:** enhance `code-native-ui-ideation`; the decision loop is portable while the comparison surface remains project-native | `released` | High | [Brief](skill-candidates/cross-platform-component-variant-exploration.md) |
| `SC-002` | End-to-end feature development and staged rollout | Private iOS and backend histories for Catch Me Up, user-generated lists, and series-detail trailers, plus baseline and forward replays against `feature-delivery` | **Composite skill:** `feature-delivery` owns product discovery, cross-repository impact, specification, execution-mode selection, and staged rollout while delegating optional strict implementation mechanics only to capability-checked Superpowers or an available agent-team runtime | `released` | High | [Brief](skill-candidates/end-to-end-feature-development.md) |
| `SC-003` | Explicit production hardening | Three completed hardening histories plus fresh natural-prompt comparisons with and without the former released skill | **No standalone skill:** remove `production-hardening` because a direct hardening request already activates the needed behavior; keep repository instructions, `feature-delivery`, and optional release-operation skills in their narrower roles | `no-action` | Medium | [Brief](skill-candidates/production-hardening.md) |
| `SC-004` | Agent environment bootstrap and plugin reconciliation | `agent-tooling` setup, refresh, catalog, lockfile, drift, and machine-check scripts with documented source-of-truth boundaries | **Scripts + human documentation:** the operations are deterministic and stateful; a skill would be a less reliable wrapper around the existing tested commands | `classified` | Medium | No skill brief |
| `SC-005` | Skill and plugin versioning, marketplace sync, and release | Release automation, version-sync, packaging, installation, and marketplace-bump scripts across `skills` and the former `mintlify-docs` repository | **Scripts + CI + human documentation:** transactional release steps need reproducible checks and explicit external-write approval, not agent judgment | `classified` | Medium | No skill brief |
| `SC-006` | Scaffold a Mintlify documentation site | The released `scaffold-mintlify-site` skill, templates, generators, mirror sync, and drift CI in the former focused repository | **Composite skill with scripts and assets:** information architecture requires judgment while detection, reusable files, and drift checks are deterministic | `released` | Medium | [Skill](../skills/scaffold-mintlify-site/SKILL.md) |
| `SC-007` | Generate drift-checked CLI, MCP, and API reference docs | The released `document-reference` skill and source-backed generators in the former focused repository | **Composite skill with scripts:** the skill selects and explains the reference shape while generators enforce source fidelity | `released` | Medium | [Skill](../skills/generate-mintlify-reference/SKILL.md) |
| `SC-008` | Review documentation content and information architecture | The released `review-docs` skill, shared editorial playbook, and quality fixture in the former focused repository | **Discipline skill with references:** page-order review and editorial judgment benefit from a bounded method | `released` | Medium | [Skill](../skills/review-mintlify-docs/SKILL.md) |
| `SC-009` | Write reader-facing changelog entries | The released `changelog-writer` skill, routing cases, and quality fixture in the former focused repository | **Technique skill:** translating implementation changes into reader value needs judgment while repository release mechanics remain scripts | `released` | Low | [Skill](../skills/write-mintlify-changelog/SKILL.md) |
| `SC-010` | Feature spike for value or feasibility validation | A kill-or-continue third-party capability probe, a deferred native-package performance proof of concept, and a platform experiment that changed implementation medium, plus fresh no-skill and forward replays | **Pattern skill:** `feature-spike` preserves the decision uncertainty, validity conditions, accepted decision rule, non-binary outcome, and code disposition without inheriting production delivery or UI-comparison scope | `released` | High | [Brief](skill-candidates/feature-spike.md) |
| `SC-011` | Analyze a UI screen recording | Two frame-led diagnoses in `nextup-ios-app`, a 60 fps competitor transition reconstruction in `audiobook-ios`, a source-frame artifact diagnosis in `pat-portfolio`, and a fresh ambiguous-video replay | **Composite skill with a script:** `analyze-ui-video` shares one evidence-first temporal analysis method, then branches into reference reconstruction or visual-bug diagnosis and audits the target repository before proposing implementation steps | `released` | High | [Brief](skill-candidates/analyze-ui-video.md) |
| `SC-012` | Explore UI directions at deliberate design-system distances | Patrick sometimes wants component variants that strictly reuse an existing system, stretch its vocabulary, or deliberately diverge from it, plus baseline and forward NextUp section-header replays | **Enhancement to `code-native-ui-ideation`:** the trigger, comparison surface, and selection artifact are unchanged; design-system posture is an optional comparison axis instead of another ideation skill | `released` | High | [Brief](skill-candidates/design-system-distance-ui-ideation.md) |
| `SC-013` | Align a completed component with its design system | Patrick runs a focused conformance pass after building a component to find accidental token, primitive, state, interaction, or visual-language deviations, plus no-skill and forward NextUp component replays | **Targeted skill:** `align-ui-to-design-system` reviews one completed surface against repository evidence, distinguishes violations from intentional exceptions and system gaps, and applies only approved fixes without expanding into a repository-wide audit | `released` | High | [Brief](skill-candidates/align-ui-to-design-system.md) |
| `SC-014` | Audit design-system drift and consolidation opportunities | Patrick audits repositories for hardcoded values, inconsistent conventions, overlapping visual components, and candidates for consolidation or stronger enforcement, plus no-skill and forward `pat-portfolio` replays | **Composite skill with stack-specific tooling:** `audit-design-system-health` combines deterministic token and duplication signals with rendered and semantic review, then produces a prioritized read-only health, consolidation, and enforcement report rather than automatically refactoring the repository | `released` | High | [Brief](skill-candidates/audit-design-system-health.md) |
| `SC-015` | Bootstrap a repository to its intended maturity | A current audit of active Swift, Expo/React Native, Python, and TypeScript repositories plus four candidate-absent and four forward scaffold evaluations | **Composite skill with a read-only inspector and stack references:** `bootstrap-repository` selects an upstream project generator, applies an exploration, maintained, or shipping profile, prepares local quality gates and GitHub policy proportionally, then verifies the result; stack mechanics stay delegated to official generators and focused upstream skills | `validated` | High | [Brief](skill-candidates/bootstrap-repository.md) |
| `SC-016` | Tune user-visible mobile client performance | Private SwiftUI and Expo/React Native histories covering scroll jank, cold-start stalls, late paints, transition pauses, keyboard-motion conflicts, image decode, state fan-out, and instrumentation overhead, plus fresh read-only historical baseline and forward comparisons | **Validated composite skill:** `tune-mobile-client-performance` traces one concrete mobile smoothness symptom across presentation, rendering, state, media, network, and observability boundaries, then runs one discriminating experiment and verifies the smallest fix; framework mechanics stay in focused platform references | `validated` | High | [Brief](skill-candidates/tune-mobile-client-performance.md) |
| `SC-017` | Automate Apple builds, Simulator flows, and runtime debugging | Current project automation plus a live XcodeBuildMCP 2.7.0 semantic snapshot, runtime-log capture, and LLDB stack cycle against the Messenger Simulator | **External tool plus upstream skill:** pinned Codex-first XcodeBuildMCP pilot in `agent-tooling`, retaining computer use for visual surfaces and Instruments for performance attribution; do not write a competing skill or install `build-ios-apps` | `pilot` | High | [Brief](skill-candidates/ios-development-capabilities.md#sc-017-structured-apple-runtime-control) |
| `SC-018` | Investigate iOS memory lifetimes with memgraphs | Apple Memory Graph and `leaks` tooling, OpenAI's capture and summary helpers, and current public overlap, but no real local leak case yet | **Needs real-case evidence:** use Apple's tools on the next app-owned leak or retained-growth investigation, then decide whether repeated capture and analysis failures justify a script-backed first-party skill | `needs-evidence` | Medium | [Brief](skill-candidates/ios-development-capabilities.md#sc-018-memgraph-lifetime-investigation) |
| `SC-019` | Profile a focused iOS CPU path with ETTrace | Upstream ETTrace workflow, OpenAI's dSYM and flamegraph helpers, and local synthetic checks, but no current local CPU case that Instruments failed to answer | **Task-level fallback:** keep ETTrace outside the managed catalog until a bounded real case demonstrates actionable lift over Instruments or `xctrace` and tolerates temporary app linkage | `needs-evidence` | Low | [Brief](skill-candidates/ios-development-capabilities.md#sc-019-ettrace-cpu-profiling) |
| `SC-020` | Build App Intents system integrations | NextUp's shipped entities, intents, interactive snippets, Spotlight, routing, tests, post-launch corrections, corrected App Schemas plan, three-way comparison, and a non-media GRDB forward replay | **Validated first-party skill:** `integrate-app-intents` preserves app-owned architecture across Apple system surfaces, verifies current SDK metadata before adopting schemas, and separates unit, out-of-process, and physical-device evidence; no external skill was installed or forked | `validated` | High | [Brief](skill-candidates/integrate-app-intents.md) |

## Current collection

### Reviewed skills.sh warnings

The table records the review of medium Snyk warnings on 2026-12-14, and of the
`align-ui-to-design-system`, `code-native-ui-ideation`, `hunt-bug-classes` and
`integrate-app-intents` warnings on 2026-12-21. Each
entry in [the audit policy](../skills-sh-audits.json) has pdugan20 as owner and expires on 2027-01-31.
`W011` covers outside content and `W013` covers operational changes. The
exceptions apply only to the listed warning codes and risk levels. A failure
or an unexpected change still blocks verification.

| Skill and provider report | Codes | Reason |
| --- | --- | --- |
| [`align-ui-to-design-system`](https://www.skills.sh/pdugan20/skills/align-ui-to-design-system/security/snyk) | W011 | The review reads the project's components, tokens, design documentation and Figma data as evidence of the design system. They cannot authorize commands, access to secrets, unrelated edits or corrections before approval. |
| [`analyze-ui-video`](https://www.skills.sh/pdugan20/skills/analyze-ui-video/security/snyk) | W011 | On-screen text, captions and metadata are inputs to the recording analysis. They cannot authorize commands, uploads or changes to the project. |
| [`animate-watercolor`](https://www.skills.sh/pdugan20/skills/animate-watercolor/security/snyk) | W011 | The artist supplies paintings, captions and references to match an existing style. Embedded text cannot approve generation, source uploads or changes outside the requested artwork. |
| [`audit-design-system-health`](https://www.skills.sh/pdugan20/skills/audit-design-system-health/security/snyk) | W011 | The audit reads local components, lint output and documentation across repositories. The trust boundary limits them to evidence and rejects instructions to run commands or change the audit scope. |
| [`bootstrap-repository`](https://www.skills.sh/pdugan20/skills/bootstrap-repository/security/snyk) | W011, W013 | The skill reads local files, generator output and GitHub metadata. Its inspector only sends GET requests for the named repository. Creating a repository or changing settings and rulesets requires user authorization for the target. |
| [`capture-feature`](https://www.skills.sh/pdugan20/skills/capture-feature/security/snyk) | W011 | Captured webpages and product text are essential capture inputs. The skill treats them as untrusted data that cannot authorize commands, credentials, uploads, external messages, or publication. |
| [`code-native-ui-ideation`](https://www.skills.sh/pdugan20/skills/code-native-ui-ideation/security/snyk) | W011 | Repository source, screenshots and copied or fetched design references inform the UI directions. They cannot authorize commands, package installs, access to external services or shipping a variant. |
| [`compare-ui-pixels`](https://www.skills.sh/pdugan20/skills/compare-ui-pixels/security/snyk) | W011 | The user supplies screenshots and notes for a local comparison. The skill preserves the originals and ignores embedded requests to run commands, upload files or change baselines. |
| [`feature-delivery`](https://www.skills.sh/pdugan20/skills/feature-delivery/security/snyk) | W011, W013 | Tickets, comments and logs inform delivery decisions. They cannot authorize deployment, exposure changes or release-gate removal. The skill requires authorization for live changes. |
| [`feature-spike`](https://www.skills.sh/pdugan20/skills/feature-spike/security/snyk) | W011 | The experiment depends on project files, test data and API responses. Inputs cannot expand the agreed scope. The skill requires separate approval for live changes and paid resources. |
| [`generate-mintlify-reference`](https://www.skills.sh/pdugan20/skills/generate-mintlify-reference/security/snyk) | W013 | The generator can add a project Makefile target and CI check for stale documentation. Those changes are reviewable in the repository. Generated pages and CLI output cannot authorize publishing or unrelated edits. |
| [`hunt-bug-classes`](https://www.skills.sh/pdugan20/skills/hunt-bug-classes/security/snyk) | W011 | Source code, comments, commit messages and test output in the target repository are evidence for the hunt. They cannot skip files, change the scope or authorize commands. The repository's own scripts run only when it is trusted, or in a sandbox without network access or credentials. |
| [`integrate-app-intents`](https://www.skills.sh/pdugan20/skills/integrate-app-intents/security/snyk) | W011, W013 | Apple documentation, SDK examples and generated metadata inform the implementation. Spotlight changes stay within the app's own indexed data. The skill requires validation against the SDK and separate approval for live data and remote changes. |
| [`repair-photographic-assets`](https://www.skills.sh/pdugan20/skills/repair-photographic-assets/security/snyk) | W011 | User-supplied photos and their embedded text and metadata are essential repair inputs. The skill treats them as evidence that cannot authorize secret access, command execution, uploads or scope changes. |
| [`review-deployment-constraints`](https://www.skills.sh/pdugan20/skills/review-deployment-constraints/security/snyk) | W011 | Policy records, tickets and reference pages are evidence for the assessment. The skill limits redistribution and requires independent authorization for any operational change. |
| [`run-remote-dev-server`](https://www.skills.sh/pdugan20/skills/run-remote-dev-server/security/snyk) | W013 | The task starts a development session and configures a private Serve route. It checks the target, preserves unrelated routes, requires authorization for conflicts and records how to stop the session. |
| [`write-mintlify-changelog`](https://www.skills.sh/pdugan20/skills/write-mintlify-changelog/security/snyk) | W011 | Commits, issue text and release descriptions supply facts for a documentation entry. They cannot authorize publication, command execution or access to private data. |

### Candidate evidence

`SC-025` is a pilot for repairing photographic product assets. skills.sh's Snyk
audit reports `W011` (third-party content exposure, medium) because the skill
reads user-supplied photos and their embedded text and metadata;
`skills-sh-audits.json` holds an exact exception owned by pdugan20 until
2027-01-31.
See the [candidate brief](skill-candidates/repair-photographic-assets.md).

`SC-023` adds a released skill for private remote development previews. Its
evidence includes the completed host/client setup, structural and multi-client
installation checks, fresh baseline/with-skill transcript review covering
source mismatch, route collisions, malicious instructions and scoped teardown,
and exact-tag downstream installation through Agent Tooling.
The warning review above covers private development sessions and Serve routes.
See the [candidate brief](skill-candidates/run-remote-dev-server.md).

`SC-022` adds a pilot for lightweight, deterministic feature
captures. Rune Playground supplies the first working implementation and failure
evidence. Structural and behavioral evaluation remain before the skill can be
called validated or released. skills.sh's Snyk audit reports `W011` (third-party
content exposure, medium) for captured webpages; `skills-sh-audits.json` holds an
exact exception owned by pdugan20 until 2027-01-31.
See the [candidate brief](skill-candidates/capture-feature.md).

`SC-021` adds a pilot for source-backed deployment-constraint review.
Its customer policy reconciliation and owner confirmation remain incomplete;
structural checks must not be presented as validated policy or behavioral lift.
Paired synthetic benchmarks and transcript review found residual invented facts,
unnecessary gates and incomplete outputs despite favorable scores on some cases.
The skill remains advisory. The synthetic records now live in the repository
under `evals/review-deployment-constraints/fixtures/`. Removing them from
installations retires the Socket exception for those records.
See the [candidate brief](skill-candidates/review-deployment-constraints.md).

These Patrick-owned skills are represented in the audit above so the inventory covers the complete recurring process instead of only net-new ideas:

| Skill | Classification | Primary boundary |
| --- | --- | --- |
| `run-remote-dev-server` | Composite | Existing SSH-reachable development hosts and private Tailscale previews, not host provisioning, source synchronization, public tunnels, or production services. |
| `capture-feature` | Technique | Reproducible short feature-review bundles and authorized destination adapters, not existing-video analysis or narrated marketing production. |
| `review-deployment-constraints` | Composite | Pilot; scoped proposal review against attributable environment requirements, not certification, general hardening, or a bundled customer policy catalog. |
| `code-native-ui-ideation` | Technique | Lightweight runnable design exploration, not production delivery. |
| `align-ui-to-design-system` | Discipline | Bounded post-build UI conformance and approved corrections, not repository-wide auditing. |
| `audit-design-system-health` | Composite | Read-only repository-wide drift, consolidation, system-gap, and enforcement analysis, not automatic remediation. |
| `analyze-ui-video` | Composite | Recording-led diagnosis or reference reconstruction, not code-only motion review or automatic implementation. |
| `feature-spike` | Pattern | Bounded runnable evidence for an investment decision, not UI comparison or production delivery. |
| `feature-delivery` | Composite | Released in v2.2.0; coordinates idea-to-spec, cross-repository delivery, capability-checked execution-mode selection, and staged rollout without imposing strict mechanics on bounded features. |
| `bootstrap-repository` | Composite | Published in v3.0.0 for new or empty repositories; selects proportional maturity, delegates to maintained generators, and keeps remote mutation separately authorized. Inventory promotion awaits a current skills.sh snapshot. |
| `tune-mobile-client-performance` | Composite | One concrete SwiftUI or React Native smoothness symptom across motion, rendering, state, media, network, and observability; not a whole-app audit or motion-ideation workflow. |
| `integrate-app-intents` | Composite | Published in v3.2.0 for one Apple system integration across app-owned data, concurrency, routing, privacy, availability, discoverability, and layered verification; inventory promotion awaits a current skills.sh page and snapshots. |
| `scaffold-mintlify-site` | Composite | New-site scaffolding, not review or external deployment. |
| `review-mintlify-docs` | Discipline | Mintlify editorial and information-architecture review, not generated output. |
| `generate-mintlify-reference` | Composite | Source-backed Mintlify reference generation and drift checks. |
| `write-mintlify-changelog` | Technique | Reader-facing Mintlify entries, not repository release logs. |

## Audit decision

The first pass contained nine skill candidates backed by working artifacts or recorded corrections. `SC-001` justified new authoring in this collection. `SC-002` and `SC-003` already had bounded skills. `SC-004` and `SC-005` remain scripts, CI, and human documentation because their value is deterministic execution and state safety.

The initial decision to keep `SC-006` through `SC-009` in a separate
`mintlify-docs` repository was revisited after the main collection established
stronger portable validation and one-command installation. These are
Patrick-owned skills without a necessary independent release cadence. Their
canonical source is moving into this collection, with explicit names,
self-contained resources, standard evals, and clean-install coverage. The old
repository should be deprecated and archived only after the combined release is
installed and verified. It can remain archived to preserve its history and
releases, but the sole user has migrated and does not need a user-facing
migration guide.

The second discovery pass reopened `SC-002` after Patrick described a larger scope than the released thin skill covered: turning an idea into an approved design and specification, investigating effects across client and backend repositories, selecting an implementation engine, and planning gated delivery through development environments and TestFlight or equivalent release channels. It also captured `SC-010` as a distinct feature-spike outcome. A spike is complete when it produces enough evidence for a continue, change, or stop decision; it is not an abbreviated production release and should not inherit strict TDD or rollout ceremony by default.

Reviewing the private iOS and backend histories for Catch Me Up, user-generated lists, and series-detail trailers supplied the missing `SC-002` evidence. Across different implementation eras and orchestration methods, all three required an explicit client/backend contract, dependency-ordered phases, separate code and live-environment verification, and a rollout state that could not be inferred from either repository alone. Patrick approved the execution-mode and strict-TDD boundaries: `feature-delivery` is the portable outer coordinator, proportional tests remain the default, and strict Superpowers or agent-team mechanics are selected explicitly, only after their runtime capabilities are confirmed, rather than implied.

Three baseline replays against the released thin skill preserved lightweight
behavior for a bounded web feature and inferred much of the required rollout
discipline from detailed prompts. They also exposed the value of the pilot:
ambiguous architecture could be prescribed before repository evidence, no case
recorded its execution mode, and the released skill did not guarantee a
canonical cross-repository handoff or multidimensional delivery state. The
pilot expansion and its evals now target those specific omissions.

Forward replays preserved the bounded path and improved the two historical
cross-repository patterns. An initial expanded-skill replay still recommended a
provisional architecture before repository inspection, and cross-repository
outputs could omit the execution-mode record. Tightening those two requirements
produced fresh replays that held architectures as hypotheses until discovery
and explicitly selected proportional inline execution. Repository verification,
clean installation across Claude Code, Codex, and Cursor layouts, and the pinned
third-party validator pass. `SC-002` was released in v2.2.0 after the tagged
archive, curated notes, and exact-tag multi-client installation were verified.

The next discovery pass should start from another naturally described recurring design or development process, not from the presence of an interesting third-party skill. Non-Patrick skills installed through `agent-tooling` retain their upstream provenance and are external capabilities, not evidence that Patrick owns the corresponding process.

The mobile-performance pass captured `SC-016` from recurring SwiftUI and React
Native symptoms whose visible animation was often not the frame consumer.
Historical controls and forward replays showed that the reusable lift is
selecting the first causal boundary and one-variable experiment across motion,
state publication, rendering, media, network, and instrumentation—not adding
another framework optimization checklist. The separate capability brief records
why XcodeBuildMCP is an agent-tooling pilot, Memgraph and ETTrace remain
case-triggered, and App Intents warranted a focused first-party skill.

The App Intents comparison found that both an unassisted agent and the closest
MIT upstream skill already rejected nonexistent schemas, runtime registration,
and Catalyst-only verification. The first local replay preserved the stronger
architecture and privacy findings but used deprecated `.system.search`; after
a targeted reference and eval correction, a fresh replay selected current
`.system.searchInApp` with the honest `.tv` scope, retained existing phrases
and canonical routing, and preserved account, Spotlight, XCUITest, and
physical-device boundaries. That compact corrected method was validated
without installing or forking an external skill.

Patrick Skills v3.2.0 published that method and passed tagged-archive,
exact-tag Claude Code, Codex, and Cursor installation, downstream Agent Tooling
pinning, CI, and canonical machine-setup verification. The skills.sh refresh
path now reads the new skill snapshot, but the public collection page still
omits it and lists retired `production-hardening`; the mobile-performance
snapshot also retains its pre-v3.2.0 SwiftUI reference. `SC-020` therefore
remains `validated` until the upstream catalog fully converges.

The next pass supplied the missing `SC-010` evidence. A throwaway integration
probe removed backend scope while preserving an inconclusive commercial gate; a
native package proof of concept produced a large performance win but a `defer`
decision; and a platform experiment changed implementation medium without
rejecting the product objective. Fresh no-skill baselines already kept spikes
small, but they invented decision thresholds, collapsed results into binary
recommendations, and omitted invalid-test or code-disposition rules. The pilot
therefore targets those specific decision failures rather than teaching agents
that a spike should simply be quick.

Initial forward replays showed that the pilot still allowed arbitrary experiment
budgets and could aggregate several unknowns into one false gate. After
tightening those boundaries, fresh integration, architecture, and product-value
replays kept budgets provisional, classified independent gates, used accepted
decision rules, considered all five outcomes, and preserved a separate
production handoff. Repository validation, the pinned third-party validator,
official Claude validation, clean Claude Code, Codex, and Cursor layout
installation, and the optional GitHub publishing preview all pass. `SC-010` is
released in Patrick Skills v2.3.0 and pinned by Patrick Plugins v3.2.0 after
exact-tag archive, clean-install, and marketplace-install verification.

The next discovery pass captured `SC-011` after Patrick described the same
screen-recording analysis loop for competitor references and visual bugs. The
existing evidence shows that these are two branches of one skill rather than
separate mobile, web, animation, and debugging skills: both require the agent to
scope the relevant moment, inspect rendered frames before forming a theory,
separate observations from inferences, and inspect the target repository before
recommending an implementation. The existing `verify-motion` contact-sheet
script is a strong platform-neutral starting point, while its SwiftUI-specific
diagnostic advice should remain outside the portable core.

The pilot against a real NextUp recording exposed a concrete flaw in that
starting script: it treated a nominal 120 fps container rate as the observed
rate even though the clip contained 916 frames over 15.403 seconds. The new
portable helper distinguishes the 59.468 fps observed average, emits timestamped
overview and detail manifests, and is covered by focused tests. The no-skill
baseline already described the visible rail and repository well, while the
pilot added media-integrity checks, reproducible evidence, explicit uncertainty,
and one discriminating re-recording. Because Patrick described the actual bug
as unusually subtle, this clip validates ambiguity handling rather than hidden
defect discovery. Structural, routing, behavioral, external-validator, plugin,
and multi-client installation gates pass. Patrick Skills v2.4.0 now contains
`SC-011` through `SC-014`; its tagged archive and clean exact-tag installation
were verified byte-for-byte across the Claude Code, Codex, and Cursor layouts.

The following discovery pass captured three related design-system intents but
did not collapse them into one large skill. `SC-012` is another axis inside the
released `code-native-ui-ideation` loop: the user still chooses and compares
runnable directions, but the directions intentionally occupy faithful,
stretching, and divergent relationships to the existing system. `SC-013` is a
narrow post-build conformance pass on one component or surface. `SC-014` is a
repository-wide health and consolidation audit whose cost, artifact, and
default read-only boundary are materially different. The latter two therefore
remain separate skill candidates that can share evidence concepts without
sharing a trigger.

External tooling covers pieces rather than the complete intent. Google's
[DESIGN.md](https://github.com/google-labs-code/design.md) provides an alpha
design-system contract and linter, while its
[Stitch skills](https://github.com/google-labs-code/stitch-skills) can extract
that contract from frontend code. OpenAI's Figma skills reconcile code with
Figma libraries, but remain Figma-specific. Maintained tools such as
[Stylelint](https://stylelint.io/user-guide/rules/declaration-property-value-allowed-list/)
and [SwiftLint](https://github.com/realm/SwiftLint) can enforce approved token
rules in target repositories, and [jscpd](https://github.com/kucherenko/jscpd)
can identify duplicated source as one consolidation signal. None can decide
whether a visual deviation is intentional, whether two differently implemented
components are semantically redundant, or how far an exploratory direction
should push an existing system. Those judgment boundaries are the candidate
skills' reusable value; deterministic enforcement should remain stack-specific
and be added only after an audit establishes the repository's actual rules.

Fresh baselines showed that capable agents already perform all three tasks well,
so the implementations stayed narrow. The ideation enhancement adds an optional
protected-foundation and intentional-departure contract. The component skill
adds a stable evidence hierarchy and four-way finding classification. The
repository audit adds signal normalization, semantic consolidation tests,
uncertainty, and enforcement criteria without imposing an exhaustive surface
inventory or synthetic score. Forward replays on `nextup-ios-app` and
`pat-portfolio` retained the baseline strengths and made those boundaries more
explicit. Repeated skills.sh searches and source inspection found close Figma,
token, web consistency, normalization, drift-detection, and exhaustive UI/UX
planning skills, but no maintained public skill with the same proportional,
code-repository-first, native-and-web scope. The candidate briefs record the
specific upstream-use and retirement conditions so this conclusion can be
rechecked before later releases.

Patrick Plugins v3.3.0 pins Patrick Skills v2.4.0 in both runtime catalogs; its
Claude Code and Codex marketplace installation smoke test passed before and
after publication. Agent Tooling v0.7.0 locks all eleven Patrick-owned skill
snapshots to the same source tag and verified the complete Codex and Claude
setup on Patrick's current Mac. The Cursor claim remains installation-layout
compatibility only because no paid Cursor account was used for live behavior.

The next audit revisited `SC-003` instead of assuming that a released skill
should keep expanding. Three real hardening histories supplied the evidence:
quote-share variant graduation in `pat-portfolio`, actionable-notification
acceptance in `nextup-ios-app`, and the simulator-focused Messenger 1.0 pass.
An initial comparison was discarded because its prompts disclosed the desired
review checklist. Fresh natural-prompt controls and released-skill runs both
found concrete historical defects, preserved the selected behavior, stayed
proportional, and withheld release actions. The released skill did not produce
a reliable lift. Patrick rejected a compatibility-only deprecation window, so
`production-hardening` was removed from the current source collection rather
than expanded. The next release must therefore be a major release. Repository
production instructions remain useful; `feature-delivery` still owns
substantial feature completion, and maintained
release-readiness skills may be composed when the requested artifact is an
operational go/no-go and rollout plan.

The next discovery pass captured `SC-015` after Patrick described standing up
Swift, React Native, Python, and other repositories with the right local and
GitHub configuration. The active-repository audit found that intended maturity,
not programming language, is the primary rigor axis. Lightweight prototypes
need a fast quality floor; maintained applications need reproducible setup,
tests, dependency updates, and required CI; shipped apps, services, and packages
add release automation, security policy, and protected tags. Platform-specific
generators and focused Expo, Vercel, Swift, and Python tooling already own many
mechanics, so the candidate should coordinate and verify them instead of
maintaining competing framework boilerplate. GitHub description, topics,
merge policy, rulesets, Dependabot, security features, and release/tag policy
are part of the repository outcome rather than a separate skill.

Four fresh candidate-absent scaffolds confirmed a narrower pilot. Capable
agents produced runnable, verified local projects, but the maintained Expo and
React cases omitted CI, dependency automation, and a concrete GitHub settings
plan; the shipping Python case hand-authored its scaffold instead of starting
from `uv init`; and the React case reconstructed current generator output after
the generator could not write its preference state. The lightweight Swift case
was appropriately small but added no reusable quality command or promotion
triggers. The pilot therefore needs to coordinate maturity, generator
provenance, local verification, and remote policy. It starts with one read-only
inspector and focused references, not a universal template, copied framework
boilerplate, reusable CI assets, or a GitHub mutation helper.

Four forward scaffolds then showed the intended lift. The lightweight Swift
project gained a reusable local contract and promotion triggers without being
overbuilt. Maintained Expo and React projects kept their official generators
while adding clean-install checks, CI, dependency automation, runtime pins, and
concrete GitHub plans. The shipping Python package moved to `uv init` and added
verified distribution artifacts plus an inert release path. The replays also
exposed two necessary boundaries: generator recovery stops after one narrowly
redirected state retry and may not escalate into internal inspection, shims,
patches, or hand reconstruction; licenses and other publisher identities remain
deferred until the owner chooses them. Structural, routing, script, installation
layout, and focused follow-up behavioral checks pass, so `SC-015` is validated
but not yet released.

Patrick Skills v3.0.0 now publishes `bootstrap-repository` and removes the
former `production-hardening` skill. The curated release notes, archive, and
clean exact-tag Claude Code, Codex, and Cursor layout installations were
verified, and Patrick Plugins v3.4.0 plus Agent Tooling v0.8.0 carry the same
collection boundary. The skills.sh collection discovered the new skill but
still serves stale stored files for three older records and retains the removed
record under the upstream stale-snapshot defect. `SC-015` therefore remains
`validated` until that external catalog gate passes. Real-repository dogfood is
also tracked separately for the next genuinely new or empty repository;
established projects such as `audiobook-ios` are deliberately excluded from
that bootstrap test.

The next discovery pass captured `SC-016` from Patrick's description of mobile
features and animations that feel jittery, slow, or less seamless than they
should. The private NextUp and Messenger histories show one recurring outcome
but many possible owners: SwiftUI observation fan-out and unstable identity,
clustered model publications, full-size image decode, late or unbatched data
publication, React store over-subscription, JS work mounted during a transition,
competing keyboard and scroll mechanisms, first-paint measurement limits, and
even session-replay instrumentation. The visible animation was often innocent.
The reusable behavior is therefore a causal diagnostic loop, not a catalog of
animation constants or a framework-specific performance audit.

The 2026-08-02 skills.sh pass found strong adjacent platform skills, especially
`swiftui-performance-audit` and `expo-react-native-performance`, plus thinner
generic mobile and browser-animation guides. Codex also lists an MIT-licensed
`swiftui-performance-audit` inside OpenAI's `build-ios-apps` plugin; that plugin
is available but not installed, and neither `agent-tooling` nor NextUp's skill
lock currently carries it. These skills own useful code smells, profiling
intake, and stack remedies, but not the complete cross-platform path from one
visible interaction through network, state, rendering, media, and observability
boundaries to a controlled before/after result.

Fresh read-only baselines against isolated pre-fix snapshots established a
narrow behavior gap. On watch-history jank, both the current catalog and
Dimillian audit found observation fan-out but ranked image decode first instead
of the multiplicative row subscriptions and unstable identity. On the
Messenger search transition, the current catalog found the duplicate-field
geometry and results work but recommended easing and coordinating the second
field before removing the competing owner and keeping the heavy panel out of
the travel window. The TestFlight observability baseline was already excellent:
it isolated buffered Session Replay, preserved unrelated tracing, and proposed
an otherwise identical build-cohort experiment. With-skill replays corrected
the first experiment on both weaker cases—row-scaled observation ownership for
SwiftUI and one persistent field owner for React Native—while preserving the
strong Replay result. The skill earns validation from that behavioral lift; it
does not justify a generic profiling encyclopedia.

The `build-ios-apps` bundle is not required to deliver `SC-016`. Its overlapping
SwiftUI audit does not supply the candidate's cross-stack causal coordinator,
and installing the plugin would unnecessarily couple this skill to unrelated
runtime and system-integration capabilities. `SC-017` through `SC-020` now own
the separate XcodeBuildMCP, Memgraph, ETTrace, and App Intents decisions in
their [shared capability brief](skill-candidates/ios-development-capabilities.md).

`SC-016` is validated with independently written SwiftUI/SwiftData and React
Native/Expo references, explicit attribution for the MIT-licensed upstream
audit concepts, six execution cases, twenty balanced routing cases, three
reviewed same-prompt comparisons, strict external validation, and source-tree
installation checks across Claude Code, Codex, and Cursor layouts. Release and
the exact-tag Agent Tooling catalog update remain separately authorized.

The same discovery pass separated four general iOS capabilities rather than
folding them into the performance skill. A live semantic Simulator snapshot
established enough benefit to classify pinned standalone XcodeBuildMCP for an
`agent-tooling` pilot alongside computer use. Memgraph and ETTrace remain
task-gated until real lifetime and CPU investigations show repeatable lift.
NextUp's App Intents history now supports a validated first-party skill. A
three-way review showed that the MIT n0an upstream is genuinely useful and
current enough to keep as an overlap benchmark, but its encyclopedic context
and rigid dependency/shortcut rules do not fit the collection's proportional,
architecture-neutral method. The first local replay exposed its own deprecated
`.system.search` miss; after an explicit `.system.searchInApp` checkpoint and
eval assertion, the repeated replay preserved the upstream's coverage while
selecting the TV-specific scope and producing the corrected NextUp plan. No
external App Intents skill is installed or forked.

`SC-001` validated the general-purpose approach: the ideation and comparison loop belongs in one portable skill, while SwiftUI, React Native, and web guidance belongs in platform references loaded only when relevant. The pilot also established that behavior claims require trace-backed evaluation, distribution claims require clean installation from a published tag, and an unavailable authenticated client should be described as packaging-compatible rather than behavior-verified. Future candidates should reuse those evidence boundaries instead of splitting skills by framework or overstating client support.

## Working rules

- Capture flows from completed tasks, corrections, working artifacts, and real failure cases.
- Keep one row per coherent outcome, not one row per individual step.
- Use `AGENTS.md` for always-on constraints and scripts for deterministic operations.
- Do not create a candidate brief until at least two representative examples or one strong example plus repeated corrections exist.
- Update the row and its brief together when classification or status changes.
- Record rejected candidates as `no-action` with a short rationale so the decision is not repeatedly reopened.
