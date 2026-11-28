#!/usr/bin/env python3
"""Build Lulu product PDFs into a private delivery directory.

The generated PDFs must never be placed under static/ or committed to GitHub.
Set the output directory explicitly when preparing a Render Persistent Disk or
an administrator upload bundle.
"""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOKS = ROOT / "books" / "edition-2026" / "sources"
PRODUCT_PDFS = {
    "colors-letters": "lulu-colors-letters-ar-tr.pdf",
    "adventures-coloring": "lulu-adventures-coloring-pages.pdf",
    "preschool-worksheets": "lulu-preschool-worksheets.pdf",
    "trilingual-flashcards": "lulu-trilingual-flashcards.pdf",
    "brave-little-bear": "lulu-brave-little-bear.pdf",
    "numbers": "lulu-numbers-ar-tr.pdf",
    "colors-shapes": "lulu-colors-shapes-ar-tr.pdf",
    "animals": "lulu-animals-ar-tr.pdf",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output",
        nargs="?",
        default=str(ROOT / "private_downloads"),
        help="private output directory (never static/)",
    )
    args = parser.parse_args()
    output = Path(args.output).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)

    for source_name, filename in PRODUCT_PDFS.items():
        source = BOOKS / source_name / "main.typ"
        if not source.is_file():
            raise SystemExit(f"Missing Typst source: {source}")
        destination = output / filename
        subprocess.run(
            ["typst", "compile", "--diagnostic-format", "short", str(source), str(destination)],
            cwd=source.parent,
            check=True,
        )
        if destination.stat().st_size < 1024 or destination.read_bytes()[:5] != b"%PDF-":
            raise SystemExit(f"Invalid generated PDF: {destination}")
        print(f"built {destination} ({destination.stat().st_size} bytes)")

    print(f"Built {len(PRODUCT_PDFS)} private PDFs in {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
