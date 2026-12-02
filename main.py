#!/usr/bin/env python3
"""The Microwave's Best Excuse — make.fun entry program.

Writes the entry line to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt), then verifies the written file
byte-for-byte (size + SHA-256) and fails loudly on mismatch.

Gate (from kit competition.yaml / RULES.txt):
  /output/entry.txt is UTF-8 text of 1 to 280 characters,
  not only white space, single line, no control characters.
"""

import hashlib
import os
import sys

ENTRY = (
    "I beeped three times, you ignored me twice, and now your soup is cold "
    "\u2014 not a malfunction, just a boundary."
)

MIN_CHARS = 1
MAX_CHARS = 280


def validate(text: str) -> None:
    """Fail loudly if the entry violates the gate."""
    if not isinstance(text, str):
        raise ValueError("entry must be a str")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            "entry length %d chars outside gate %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if not text.strip():
        raise ValueError("entry must not be only white space")
    if text != text.strip():
        raise ValueError("entry must not start or end with white space")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    bad = [c for c in text if ord(c) < 0x20 and c not in ("\t",)]
    if bad:
        raise ValueError("entry contains control characters: %r" % bad)
    # Must round-trip as strict UTF-8.
    text.encode("utf-8")


def main() -> int:
    validate(ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.txt")
    out_path = out_dir if out_dir.endswith("entry.txt") else os.path.join(out_dir, "entry.txt")
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    data = ENTRY.encode("utf-8")
    expected_sha = hashlib.sha256(data).hexdigest()

    with open(out_path, "wb") as fh:
        fh.write(data)

    with open(out_path, "rb") as fh:
        written = fh.read()
    if written.endswith(b"\n"):
        raise SystemExit("MISMATCH: entry.txt must not end with a newline")
    if written != data:
        raise SystemExit(
            "MISMATCH: wrote %d bytes sha256 %s, expected %d bytes sha256 %s"
            % (
                len(written),
                hashlib.sha256(written).hexdigest(),
                len(data),
                expected_sha,
            )
        )
    print("entry.txt: %d bytes, sha256 %s" % (len(written), expected_sha))
    return 0


if __name__ == "__main__":
    sys.exit(main())
