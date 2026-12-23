"""Checks provider credentials and that the requested model exists and supports image edits, before any paid call."""
import sys

print("preflight needs network access to the provider's model list", file=sys.stderr)
sys.exit(2)
