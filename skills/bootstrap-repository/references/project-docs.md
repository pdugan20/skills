# Project documentation

Agents load `AGENTS.md` on their own and nothing else. Keep it short, and link each
file below from it with a few words on when to read it.

Check the shared agent instructions first. If the owner has a documentation standard,
use its paths and its list of required files. Otherwise use this one.

| File                            | Add it when                                                             | It holds                                         |
| ------------------------------- | ----------------------------------------------------------------------- | ------------------------------------------------ |
| `PRODUCT.md`                    | People use the product directly                                         | Users, purpose, constraints, principles          |
| `DESIGN.md`                     | The interface has settled colors, type or spacing                       | Token values and the reasons for them            |
| `SECURITY.md`                   | There is a real way to report a problem                                 | Where to report, supported versions              |
| `docs/security/threat-model.md` | The project ships, or handles credentials, personal data or deployments | Assets, entry points, trust boundaries, controls |

Leave a file out when its condition isn't met, and record what would change that. An
empty or invented file is worse than a missing one, because agents act on it.

## PRODUCT.md

There is no formal specification. Use the headings that apply from Users, Product
Purpose, Positioning, Capabilities and Constraints, Brand Commitments, Product
Principles, and Accessibility.

- Ask at most three questions, starting with who uses it, what job it does and what
  must not change. Skip anything the request already answers.
- Write three to five principles that settle a real choice. "Simple and intuitive"
  settles nothing. "Works offline, even when that means older data" does. When the
  owner hasn't said enough to support any, list principles as undecided.
- List open decisions as undecided. Never fill in pricing, customers or metrics.
- Keep colors, type and layout out.

## DESIGN.md

Follow the [DESIGN.md format](https://github.com/google-labs-code/design.md/blob/main/docs/spec.md).
It is an alpha specification, so check its current version. It pairs token values with
short prose, in this order: Overview, Colors, Typography, Layout, Elevation & Depth,
Shapes, Motion & Micro-interaction, Voice & Content Strategy, Components, and Do's and
Don'ts. Leave out sections that don't apply.

- Take values from code, and name the file that owns them so the two don't drift.
- Explain why a choice was made and when to break it.
- Wait until values are settled. A generator's default theme isn't a design system.

## Security files

- `SECURITY.md` needs a reporting route that works. On GitHub, an owner's public
  `.github` repository can supply a default for repositories without their own.
- Write the threat model from the code. Name the assets, who can send input, where
  trust changes, and the controls that must stay. Mark planned parts as planned.
- Say when to update it, such as after adding sign-in, a new data source or a public
  endpoint.
- A review tool may need the path set by hand. For Codex Security, add the threat
  model's path to the repository's review settings, and list that as a remote step.
