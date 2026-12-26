#!/usr/bin/env python3
"""What an Empty Coffee Cup Would Text You at 3 PM.

Pure-standard-library program that prints one witty text message
from an empty desk mug at 3 PM -- empty since noon, down to optimism
and a brown ring, openly threatening to gossip to the stapler --
and writes that exact message to ``entry.txt``. The text is
validated against the competition gate (UTF-8 text, 1-160
characters, one short message) and the brief (it must sound like
the mug, name the 3pm check-in and the empty-since-noon grievance,
and beg for a refill) before anything is written, and the written
file is read back and compared verbatim.

Pass ``--check`` to validate and report the character count without
writing anything; ``--quiet`` (or ``MAKEFUN_QUIET=1``) skips the
little typing animation.

Environment variables:
    MAKEFUN_OUTPUT_DIR: directory for ``entry.txt`` (default
        ``/output``; created if missing).
    MAKEFUN_QUIET: ``1``/``true``/``yes`` skips the animation.
"""

import argparse
import os
import sys
import time
from pathlib import Path

MAX_CHARS = 160  # competition gate: entry.txt must be 1-160 characters

# The mug's voice in one message: a formal "check-in" that curdles
# fast -- the grievance (empty since noon), the pathetic inventory
# (optimism and a brown ring), then the ultimatum: the stapler will
# hear that the human only loves the mug before standup.
TEXT = (
    "3pm check-in from your mug: empty since noon, still down to "
    "optimism and a brown ring. refill me, or i tell the stapler "
    "you only love me before standup. ☕"
)

# (step text, pause after printing it) -- the mug composing itself,
# then not composing itself at all.
STEPS = (
    ("12:00 -- mug emptied. Mug waits, politely.", 0.3),
    ("13:30 -- mug rehearses a casual reminder.", 0.35),
    ("14:45 -- mug deletes the casual reminder.", 0.35),
    ("15:00 -- mug is typing...", 0.5),
)


def _quiet_requested(cli_quiet: bool) -> bool:
    """--quiet wins; otherwise honour MAKEFUN_QUIET=1/true/yes."""
    if cli_quiet:
        return True
    return os.environ.get("MAKEFUN_QUIET", "").strip().lower() in {
        "1", "true", "yes",
    }


def validate_entry() -> int:
    """Check TEXT against the gate and brief; return its length.

    Fails fast (before any file is written) if the message is empty,
    over the limit, padded, multi-line, or if any beat -- the 3pm
    check-in, the mug sender, empty since noon, the brown ring, the
    refill demand, the stapler threat -- has been edited out.
    """
    problems = []
    if not 1 <= len(TEXT) <= MAX_CHARS:
        problems.append(f"{len(TEXT)} characters, gate is 1-{MAX_CHARS}")
    if TEXT != TEXT.strip() or not TEXT.strip():
        problems.append("blank or padded with leading/trailing whitespace")
    if "\n" in TEXT or "\r" in TEXT:
        problems.append("not a single short message")
    if "\t" in TEXT or "  " in TEXT or any(ord(ch) < 32 for ch in TEXT):
        problems.append("tab, double space, or control character")
    for fragment in ("3pm", "your mug", "empty since noon",
                     "brown ring", "refill me", "stapler",
                     "before standup"):
        if fragment not in TEXT:
            problems.append(f"missing required beat: {fragment!r}")
    # Keep the texting voice: the demand stays lowercase (no capital
    # after the full stop) and the message signs off with ☕.
    if ". refill me, or i " not in TEXT or not TEXT.endswith("☕"):
        problems.append("lost the lowercase texting voice or ☕ sign-off")
    if problems:
        print(f"error: invalid entry: {'; '.join(problems)}", file=sys.stderr)
        raise SystemExit(1)
    return len(TEXT)


def write_entry() -> Path:
    """Write TEXT verbatim to entry.txt; exit cleanly on I/O errors."""
    validate_entry()
    # An empty/whitespace MAKEFUN_OUTPUT_DIR means "unset", not a
    # directory literally named with spaces.
    output_dir = Path(
        (os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip() or "/output"
    )
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        target = output_dir / "entry.txt"
        target.write_text(TEXT, encoding="utf-8")
        if target.read_text(encoding="utf-8") != TEXT:
            print(f"error: {target} does not match the text verbatim",
                  file=sys.stderr)
            raise SystemExit(1)
    except OSError as exc:
        print(f"error: cannot write entry.txt under {output_dir}: {exc}",
              file=sys.stderr)
        raise SystemExit(1) from exc
    return target


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Print the empty mug's 3pm text and write it to entry.txt.",
        epilog="Set MAKEFUN_OUTPUT_DIR to choose where entry.txt goes "
               "(default /output); MAKEFUN_QUIET=1 also skips the animation.",
    )
    parser.add_argument("--quiet", action="store_true",
                        help="skip the animation, print only the text")
    parser.add_argument("--check", action="store_true",
                        help="validate the text and report its length; write nothing")
    args = parser.parse_args(argv)

    if args.check:
        print(f"ok: {validate_entry()}/{MAX_CHARS} characters")
        return

    if not _quiet_requested(args.quiet):
        for step, pause in STEPS:
            print(f"[...] {step}", flush=True)
            time.sleep(pause)
        print("[...] delivered. Read receipts are on. The mug knows.", flush=True)
        print()
    print(f'📱 mug: "{TEXT}"')
    write_entry()


if __name__ == "__main__":
    main()
