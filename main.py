#!/usr/bin/env python3
"""news-26 b29 — entry runner (STDLIB ONLY: os / shutil / sys / hashlib).

The artwork is rendered at build time by gen.py (PIL) and committed as
entry.png next to this file. At grade time this script only copies that
committed PNG into the grader-supplied output directory.

Contract (grader):
  - No third-party imports: no PIL, no numpy, nothing outside stdlib.
  - Destination is MAKEFUN_OUTPUT_DIR/entry.png (default: ./out/entry.png).
  - The repo copy may be read-only; we never write next to main.py.
  - Exit 0 only when the copy exists and its SHA-256 matches the source.

Layout V27 (news-image-20261126, 50 stories):
  masthead + 2-line DATE CHECK -> full-width Macy's art band with a solid
  dark text band below the art -> Hormuz 50% + tariffs 50% -> 10 cards
  (2x5) -> world map + 37 ALSO items in 3 columns -> timeline + footer.
"""
import hashlib
import os
import shutil
import sys

ENTRY = "entry.png"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, ENTRY)
    if not os.path.isfile(src):
        print(f"error: {ENTRY} missing next to main.py", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, ENTRY)

    # The output directory may not exist yet; create it (never touch the repo).
    # Grader copies may be read-only, so all writes go to out_dir only.
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        print(f"error: cannot create output dir {out_dir!r}: {exc}", file=sys.stderr)
        return 1

    try:
        shutil.copyfile(src, dst)
    except OSError as exc:
        print(f"error: copy failed: {exc}", file=sys.stderr)
        return 1

    # Verify the copy byte-for-byte before reporting success.
    # A silent partial copy must never be reported as a finished entry.
    src_hash = sha256_of(src)
    dst_hash = sha256_of(dst)
    if src_hash != dst_hash:
        print("error: sha256 mismatch after copy", file=sys.stderr)
        return 1

    size = os.path.getsize(dst)
    print(f"copied {ENTRY} -> {dst}")
    print(f"size_bytes {size}")
    print(f"sha256 {dst_hash}")
    print("stories 50")
    return 0


if __name__ == "__main__":
    sys.exit(main())
