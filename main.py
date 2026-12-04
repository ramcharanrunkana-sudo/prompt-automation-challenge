"""Command-line entry point.

    python main.py run         # run the 3 task prompts through Gemini (LangChain)
    python main.py compare     # rule-based vs Gemini action classification
    python main.py identify    # interactive rule-based demo (no API key needed)

Add --verbose before the command for debug details, e.g.  python main.py --verbose run
"""

from __future__ import annotations

import argparse
import logging
import sys
import warnings
from pathlib import Path

from prompt_automation.actions import run_interactive
from prompt_automation.config import ConfigError, load_settings

BASE_DIR = Path(__file__).resolve().parent
PROMPT_DIR = BASE_DIR / "prompts"
OUTPUT_DIR = BASE_DIR / "outputs"

EXIT_OK, EXIT_FAILED, EXIT_CONFIG = 0, 1, 2

# Newer Gemini models fix their own sampling settings and ignore `temperature`.
# LangChain warns about this on every call, so the single known warning is hidden.
warnings.filterwarnings("ignore", message=".*fixed sampling defaults.*")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Gemini + LangChain prompt automation.")
    parser.add_argument("--verbose", action="store_true", help="show debug details")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("run", help="run the task prompts and save answers to outputs/")
    sub.add_parser("compare", help="compare rule-based and Gemini classification")
    sub.add_parser("identify", help="interactive rule-based demo (no API key)")
    return parser


def cmd_run(settings) -> int:
    from prompt_automation.chains import build_llm, build_report_chain
    from prompt_automation.runner import run_all

    chain = build_report_chain(build_llm(settings, temperature=0.3))
    try:
        summary = run_all(chain, PROMPT_DIR, OUTPUT_DIR, settings.model)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_FAILED

    print(f"\nSaved {len(summary.saved)} file(s), {len(summary.failed)} failed.")
    return EXIT_OK if summary.ok else EXIT_FAILED


def cmd_compare(settings) -> int:
    from prompt_automation.chains import build_classifier_chain, build_llm
    from prompt_automation.runner import (SAMPLE_MESSAGES, agreement,
                                          compare_classifiers, format_table)

    chain = build_classifier_chain(build_llm(settings, temperature=0))
    rows = compare_classifiers(chain, SAMPLE_MESSAGES, settings.max_input_chars)
    table = format_table(rows)
    print(table)

    agreed, compared = agreement(rows)
    print(f"\nBoth methods agreed on {agreed} of {compared} compared messages.")

    errors = {row.error for row in rows if row.error}
    for message in sorted(errors):
        print(f"Note: {message}", file=sys.stderr)

    if compared:
        OUTPUT_DIR.mkdir(exist_ok=True)
        (OUTPUT_DIR / "comparison.md").write_text(table + "\n", encoding="utf-8", newline="\n")
        print("Saved outputs/comparison.md")
    return EXIT_OK if compared else EXIT_FAILED


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

    if args.command is None:
        parser.print_help()
        return EXIT_OK

    if args.command == "identify":
        run_interactive()
        return EXIT_OK

    try:
        settings = load_settings()
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return EXIT_CONFIG

    try:
        return cmd_run(settings) if args.command == "run" else cmd_compare(settings)
    except ImportError:
        print("A package is missing. Run: pip install -r requirements.txt", file=sys.stderr)
        return EXIT_FAILED
    except KeyboardInterrupt:
        print("\nStopped by user.", file=sys.stderr)
        return EXIT_FAILED


if __name__ == "__main__":
    sys.exit(main())
