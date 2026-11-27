"""Copy the finished front-page image into the make.fun output folder."""

import os
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(reason: str) -> int:
    print(f"error: {reason}", file=sys.stderr)
    return 1


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"

    if not source.is_file():
        return fail(f"entry.png not found next to main.py ({source})")

    try:
        payload = source.read_bytes()
    except OSError as exc:
        return fail(f"could not read entry.png: {exc}")

    if not payload:
        return fail("entry.png is empty, so it cannot be a valid PNG file")

    if len(payload) < len(PNG_MAGIC) or payload[: len(PNG_MAGIC)] != PNG_MAGIC:
        return fail(
            "entry.png is not a valid PNG file: the first 8 bytes do not "
            "match the PNG signature"
        )

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return fail(f"could not create output directory {out_dir}: {exc}")

    destination = out_dir / "entry.png"
    try:
        destination.write_bytes(payload)
    except OSError as exc:
        return fail(f"could not write {destination}: {exc}")

    if destination.stat().st_size != len(payload):
        return fail(f"written file {destination} has the wrong size")

    print(f"wrote {destination} ({len(payload)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
