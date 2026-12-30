# skills

[![CI](https://github.com/pdugan20/skills/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/pdugan20/skills/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/pdugan20/skills)](https://github.com/pdugan20/skills/releases/latest)
[![skills.sh](https://skills.sh/b/pdugan20/skills)](https://skills.sh/pdugan20/skills)
[![License](https://img.shields.io/github/license/pdugan20/skills)](LICENSE)

Portable skills for code-native design exploration, production software delivery, and technical documentation. They work with Claude Code, Codex, Cursor, and other Agent Skills clients.

The repository root is also a portable [Agent Plugin](https://agent-plugins.org/),
with the canonical skills discovered from `skills/`. The portable `plugin.json`
coexists with the Claude Code and Codex manifests so current client-specific
installation and presentation metadata remain available.

## Who is this for?

These skills are for designers and engineers who build products directly in code and use agents across design, implementation, release, and documentation—not just code generation.

They help an agent recognize what kind of work it is doing and apply the right level of rigor:

- Explore runnable alternatives before choosing one.
- Analyze a finished interface or recording against repository evidence.
- Trace one mobile interaction from a visible hitch to its causal boundary.
- Distinguish a feature spike from production delivery.
- Stand up a new repository with rigor that matches its intended maturity.
- Produce documentation grounded in the actual product instead of generic filler.

The collection does not impose one visual style or stack. It encodes repeatable decision points, evidence standards, and approval boundaries so an agent can work more like a thoughtful collaborator.

## Install

```bash
npx skills@latest add pdugan20/skills
```

### As a plugin

This repository is also a plugin marketplace. It lists these skills as `patrick-skills`, and
[ClaudeLint](https://claudelint.com) as `claudelint`.

In Claude Code:

```text
/plugin marketplace add pdugan20/skills
/plugin install patrick-skills@patrick-plugins
/plugin install claudelint@patrick-plugins
```

In Codex:

```bash
codex plugin marketplace add pdugan20/skills
codex plugin add patrick-skills@patrick-plugins
codex plugin add claudelint@patrick-plugins
```

### Move from pdugan20/plugins

The marketplace used to live in `pdugan20/plugins`. Plugin names haven't changed.

- **Claude Code:** run `/plugin marketplace add pdugan20/skills`. Installed plugins update from the new place.
- **Codex:** remove the old one first, then add it and the plugins again with the commands above.

  ```bash
  codex plugin marketplace remove patrick-plugins
  ```

## Available skills

### Interface Design

Explore interface directions, capture review evidence, understand existing systems, and diagnose UI behavior.

- [`code-native-ui-ideation`](skills/code-native-ui-ideation/SKILL.md) — Brainstorm and compare runnable UI directions in the product before choosing one.
- [`align-ui-to-design-system`](skills/align-ui-to-design-system/SKILL.md) — Review one completed UI surface against its repository's design system and apply only approved corrections.
- [`audit-design-system-health`](skills/audit-design-system-health/SKILL.md) — Audit repository-wide design drift, missing system capabilities, consolidation candidates, and enforceable rules.
- [`analyze-ui-video`](skills/analyze-ui-video/SKILL.md) — Dissect UI recordings against a target repository before diagnosing or reconstructing behavior.
- [`capture-feature`](skills/capture-feature/SKILL.md) — Record reproducible feature-review bundles for Slack with optional Figma publication. Pilot.
- [`compare-ui-pixels`](skills/compare-ui-pixels/SKILL.md) — Check exact pixel parity between UI screenshots and locate changes in matched PNG files.
- [`animate-watercolor`](skills/animate-watercolor/SKILL.md) — Extend an existing watercolor illustration family with matching still art, authored reveals, and quiet ambient motion. Local pilot.
- [`repair-photographic-assets`](skills/repair-photographic-assets/SKILL.md) — Repair localized defects in photographic product assets while preserving approved detail, geometry, materials, typography, and alpha. Local pilot.

### Product Development

Start repositories, run private remote previews, plan work, validate ideas, tune mobile interactions, integrate platform experiences, hunt hidden bugs, and deliver production software.

- [`bootstrap-repository`](skills/bootstrap-repository/SKILL.md) — Scaffold new repositories with proportional local tooling, CI, conventions, and GitHub policy.
- [`run-remote-dev-server`](skills/run-remote-dev-server/SKILL.md) — Run an existing project on a remote development host and expose a verified private preview through Tailscale Serve.
- [`plan-linear-work`](skills/plan-linear-work/SKILL.md) — Turn ideas and notes into Linear projects, milestones, issues and status updates that someone can act on. Pilot.
- [`feature-spike`](skills/feature-spike/SKILL.md) — Test a feature's value or technical feasibility with a small runnable slice before production investment.
- [`tune-mobile-client-performance`](skills/tune-mobile-client-performance/SKILL.md) — Trace jittery or late mobile interactions to their causal boundary and verify the smallest supported adjustment.
- [`integrate-app-intents`](skills/integrate-app-intents/SKILL.md) — Add Apple system experiences without bypassing app-owned data, routing, privacy, or availability boundaries.
- [`review-deployment-constraints`](skills/review-deployment-constraints/SKILL.md) — Review proposals against sourced environment requirements, distinguishing confirmed conflicts from unresolved applicability. Pilot; customer policy stays in its internal source.
- [`hunt-bug-classes`](skills/hunt-bug-classes/SKILL.md) — Hunt a codebase for hidden bugs one kind at a time, from Charlie Cheever's list, and fix confirmed ones with regression tests on request. Pilot.
- [`feature-delivery`](skills/feature-delivery/SKILL.md) — Take substantial features from idea through specification, coordinated implementation, integration, and staged rollout.

### Documentation

Create, review, and maintain documentation sites, reference material, and changelogs.

- [`scaffold-mintlify-site`](skills/scaffold-mintlify-site/SKILL.md) — Create a project-specific Mintlify site with its information architecture, starter pages, assets, and local tooling.
- [`review-mintlify-docs`](skills/review-mintlify-docs/SKILL.md) — Review Mintlify content, navigation, source fidelity, editorial quality, and launch readiness.
- [`generate-mintlify-reference`](skills/generate-mintlify-reference/SKILL.md) — Generate drift-checked CLI, MCP, and API reference pages from authoritative project sources.
- [`write-mintlify-changelog`](skills/write-mintlify-changelog/SKILL.md) — Write concise reader-facing Mintlify changelog entries with clear headings, useful tags, and consistent voice.

The Mintlify skills use the official Mintlify capability for current component and schema mechanics when it is available, while keeping Patrick's editorial guidance portable and self-contained.

## Versioning

Releases version the collection as a whole. Install a release tag when reproducibility matters, and see the [changelog](CHANGELOG.md) for skill-specific history.

## Development

Use a source checkout for development. Test cases, synthetic inputs and
recorded results live in `evals/<skill>/` alongside the installable `skills/`
tree. The plugin archive includes only the runtime skills and plugin metadata,
license, readme and changelog.

```bash
npm ci
npm run verify
```

You need Node.js and [uv](https://docs.astral.sh/uv/). `.nvmrc` has the Node.js version for
development, and `engines` in `package.json` has the oldest one supported. See
[CONTRIBUTING.md](https://github.com/pdugan20/skills/blob/main/CONTRIBUTING.md) for setup, common commands, the check only CI
runs, and the maintainer guides.
