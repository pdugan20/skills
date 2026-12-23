# Skills and plugins

A new repository should load the skills and plugins its stack needs and leave the
rest off. Long lists crowd out useful ones, and clients shorten or drop
descriptions to make them fit.

## Pick

1. Check the shared agent instructions for a tool that maps stacks to skills and
   plugins. If the owner has one, use its suggestions and its way of saving them.
2. Otherwise list the stack from the generator's output and dependency files.
   For each part, look for a plugin or skill from the vendor or a source the
   owner already uses. Suggest nothing for a part that has none.
3. Leave out anything that repeats what the repository's scripts, linters or
   tests already enforce.

Show the owner the picks before saving them, with a few words on why each one is
there. A pick they turn down stays off, and the saved settings record that so
nobody suggests it again.

## Save

- **Codex:** turn plugins off by default in `.codex/config.toml`, then turn on each
  pick by name. Codex ignores this file until the folder is trusted.

  ```toml
  [plugins._default]
  enabled = false

  [plugins."firebase@firebase"]
  enabled = true
  ```

- **Claude Code:** set `enabledPlugins` in `.claude/settings.json` when the owner
  uses it for this repository.
- **Skills for this repository only:** install with the Skills CLI from an exact
  tag or commit, and commit `skills-lock.json` with the files. Read a skill before
  installing it, because it's instructions an agent will follow. Leave out one
  that asks for credentials or runs a script from somewhere else, and say why.

## Keep it current

- Add the repository to the owner's scheduled skill updates if it has a lockfile
  and they run one.
- Lint agent files in CI, for example with claudelint. Fail when a listed skill is
  missing.
- Open a new chat and confirm that it lists the picks. An already open chat keeps
  its old list.
