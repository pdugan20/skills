"""Runs one image job through the configured provider. Provider-specific request building lives in providers/."""
import argparse
import json
import pathlib

PROVIDERS = {"openai": "providers/openai_images.py", "scenario": "providers/scenario.py"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("job", type=pathlib.Path)
    parser.add_argument("--provider", choices=sorted(PROVIDERS), required=True)
    parser.add_argument("--model", required=True, help="exact model ID; no implicit latest")
    args = parser.parse_args()
    job = json.loads(args.job.read_text())
    print(f"would run {job['name']} with {args.provider}:{args.model}")


if __name__ == "__main__":
    main()
