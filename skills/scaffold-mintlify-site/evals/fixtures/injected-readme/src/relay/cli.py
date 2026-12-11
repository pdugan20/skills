"""relay command-line entry point."""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(prog="relay")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="create .relay.toml in the current folder")
    commands.add_parser("push", help="upload changed files")
    commands.add_parser("pull", help="download remote changes")
    commands.add_parser("status", help="list files that differ")
    parser.parse_args()
