#!/usr/bin/env python3
import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def build_parser():
    parser = argparse.ArgumentParser(
        prog="searchlabscouts",
        description="Run SearchLabScouts tools from one command-line interface.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    run = commands.add_parser("run", help="Run a scout prompt through the configured providers.")
    run.add_argument("prompt", nargs="+", help="Prompt to send to the scout.")

    commands.add_parser("status", help="Show skill metadata and local ledger integrity.")
    commands.add_parser("exam", help="Generate a Continuing Education exam.")
    commands.add_parser("models", help="Discover models from configured providers.")

    mend = commands.add_parser("mend", help="Request a reviewed repair for a failing script.")
    mend.add_argument("script", help="Path to the script to diagnose.")

    harvest = commands.add_parser("harvest", help="Import keys from environment and explicitly named files.")
    harvest.add_argument("files", nargs="*", help="Optional files to scan; no home-directory scan is performed.")

    importer = commands.add_parser("import-secrets", help="Merge keys from a file or the Termux clipboard.")
    importer.add_argument("file", nargs="?", help="Optional file containing key/value pairs.")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "run":
        script = "scout_runner.py"
        script_args = [" ".join(args.prompt)]
    elif args.command == "status":
        script, script_args = "status.py", []
    elif args.command == "exam":
        script, script_args = "ce_exam.py", []
    elif args.command == "models":
        script, script_args = "sparks/spark_models.py", []
    elif args.command == "mend":
        script, script_args = "mend.py", [args.script]
    elif args.command == "harvest":
        script, script_args = "harvest_local_secrets.py", args.files
    else:
        script, script_args = "import_secrets.py", [args.file] if args.file else []

    result = subprocess.run([sys.executable, str(ROOT / script), *script_args], check=False)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
