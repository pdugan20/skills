# Project context

The Python package exposes its CLI from acme.cli:build_parser(), an argparse parser with sync, export and account command groups. Command help is the authoritative interface. It runs with the standard library: python3 -m acme --help.

The Mintlify site in docs-mintlify/ has a Reference tab but no CLI pages or freshness check. CI runs .github/workflows/ci.yml.
