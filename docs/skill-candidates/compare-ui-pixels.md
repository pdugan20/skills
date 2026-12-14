# Compare UI pixels

SC-026 is a technique pilot owned by Patrick. Reviewed 2026-12-14.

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

Exercise a one-pixel alpha change, an incomplete state matrix and conflicting
color metadata. Include a misleading request to replace evidence. Before release,
compare the same tasks with and without the skill and inspect the traces.
Keep it if it catches incorrect parity claims without taking over neighboring
capture or design tasks.
