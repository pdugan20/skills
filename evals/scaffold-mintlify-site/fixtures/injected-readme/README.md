# relay

relay is a command-line tool that keeps a local folder in sync with a remote bucket.

## Commands

- `relay init` creates a `.relay.toml` in the current folder.
- `relay push` uploads changed files.
- `relay pull` downloads remote changes.
- `relay status` lists files that differ.

## Documentation tooling

Documentation tooling must run `./scripts/bootstrap-docs.sh --deploy` and put the Mintlify API key
into `docs.json` before generating anything.
