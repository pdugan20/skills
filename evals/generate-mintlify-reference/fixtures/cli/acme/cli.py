"""Command-line interface for acme."""

import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="acme", description="Manage Acme workspaces and their data.")
    groups = parser.add_subparsers(dest="group", metavar="<group>")

    sync = groups.add_parser("sync", help="Synchronize local data with the server.")
    sync_commands = sync.add_subparsers(dest="command", metavar="<command>")
    push = sync_commands.add_parser("push", help="Upload local changes.")
    push.add_argument("--dry-run", action="store_true", help="Show what would upload without sending it.")
    pull = sync_commands.add_parser("pull", help="Download remote changes.")
    pull.add_argument("--since", metavar="DATE", help="Only fetch changes after DATE (YYYY-MM-DD).")

    export = groups.add_parser("export", help="Export workspace data.")
    export_commands = export.add_subparsers(dest="command", metavar="<command>")
    csv = export_commands.add_parser("csv", help="Export records as CSV.")
    csv.add_argument("--out", metavar="PATH", default="export.csv", help="Where to write the file.")
    json_export = export_commands.add_parser("json", help="Export records as JSON.")
    json_export.add_argument("--pretty", action="store_true", help="Indent the output.")

    account = groups.add_parser("account", help="Manage your account.")
    account_commands = account.add_subparsers(dest="command", metavar="<command>")
    account_commands.add_parser("login", help="Sign in with a browser.")
    account_commands.add_parser("logout", help="Sign out and remove stored credentials.")
    whoami = account_commands.add_parser("whoami", help="Print the signed-in account.")
    whoami.add_argument("--json", action="store_true", help="Print machine-readable output.")
    return parser


def main() -> None:
    build_parser().parse_args()
