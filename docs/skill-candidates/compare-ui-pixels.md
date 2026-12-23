# Compare UI pixels

SC-026 is a validated technique owned by Patrick. Reviewed 2026-12-14.

## Intent and evidence

A refactor can preserve every theme value and still move a control. Compare
the same state across revisions, locate any changed pixels and state what
the evidence covers. A local pilot detected a single alpha change and a
single red-channel change in separate four-by-three samples. It rejected
missing pairs, mismatched sizes and incompatible color metadata. Equal
captures of the wrong state remain a risk even when the script passes.

## Overlap decision

On 2026-12-14, Skills CLI 1.10.1 returned no exact match for
`compare-ui-pixels`. I also searched for `pixel perfect`, `screenshot diff`,
`visual regression` and `compare screenshots`.

- [compare-screenshots](https://skills.sh/dzhng/skills/compare-screenshots)
  compares a render with an intended design and uses landmarks, crops and
  visual metrics. Its judgement about which version is correct goes beyond
  checking a refactor for exact equality. The MIT repository was active in December.
- [visual-regression-testing](https://skills.sh/aj-geddes/useful-ai-prompts/visual-regression-testing)
  covers browser snapshots and baseline workflows with Playwright and hosted
  services. Its MIT repository last showed activity in March. Requiring a
  browser suite would exclude existing native app captures.
- The index listed `argent-screenshot-diff`, but the CLI could not retrieve
  that entrypoint. Its behavior remains unverified.
- [Capture feature](../../skills/capture-feature/SKILL.md) can supply the
  images. It owns recording and provenance. It does not establish equality.

Keep the independent local implementation. Retire it if a maintained alternative
covers exact decoded RGBA comparison, missing states, comparable inputs and
local-only reporting for both web and native captures without extra services.

## Scope and evaluation

Python and Pillow compare static PNG files and matched directories. The agent
checks provenance and coverage, keeps originals intact, and ignores instructions
embedded in evidence. The procedure grants no permission to publish or approve
a baseline. Capture requests and design critiques stay outside its scope.

## Validation on 2026-12-14

Codex CLI 0.153.4 ran six isolated calls with `gpt-5.6-luna` as agent and judge,
one trial per case, without neighboring skills. The live run preceded the switch to isolated Python, removal of the
automatic dependency fallback and rejection of symbolic links. Its `SKILL.md` SHA-256 was
`de53e8cf32e6c447f695ca0cbc52736cf51584b41a5ff052e356283872f5c208`.

Both arms passed both assertions and both checks on execution case 1. Both
found the single alpha change at (5, 8). The trace with the skill shows the
comparator returning exit 1 and writing a mask with bounds [5, 8, 6, 9).
Routing selected the skill for a screenshot comparison (case 1) and skipped
it for a walkthrough recording (case 9). The runner reported 371,315 input
tokens, including 291,072 cached, and 5,375 output tokens.

Keep the skill for its repeatable local comparison, masks and explicit
coverage checks. This sample showed no accuracy gain over the baseline.
The missing dark state and conflicting gamma cases have reference checks
but were outside the live sample.
