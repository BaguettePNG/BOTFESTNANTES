"""Split one PDF into one file per page.

Examples:
    python split_pdf.py --input Ressource_PDF/Feuille-de-score-unearthed.pdf
    python split_pdf.py --input OUTPUT_PDF/1_Feuille_Score_Olympic_Lego_Match1.pdf --output-dir OUTPUT_PDF/pages
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PyPDF2 import PdfReader, PdfWriter


def split_pdf(input_pdf: Path, output_dir: Path | None = None, prefix: str | None = None) -> list[Path]:
    """Split *input_pdf* and return the list of generated page files."""
    if not input_pdf.exists():
        raise FileNotFoundError(f"Input file not found: {input_pdf}")
    if input_pdf.suffix.lower() != ".pdf":
        raise ValueError(f"Input file is not a PDF: {input_pdf}")

    reader = PdfReader(str(input_pdf))
    page_count = len(reader.pages)
    if page_count == 0:
        raise ValueError(f"Input PDF has no pages: {input_pdf}")

    if output_dir is None:
        output_dir = input_pdf.parent / f"{input_pdf.stem}_pages"
    output_dir.mkdir(parents=True, exist_ok=True)

    file_prefix = prefix.strip() if prefix else input_pdf.stem
    pad = max(3, len(str(page_count)))

    created_files: list[Path] = []
    for i, page in enumerate(reader.pages, start=1):
        writer = PdfWriter()
        writer.add_page(page)

        output_file = output_dir / f"{file_prefix}_page_{i:0{pad}d}.pdf"
        with output_file.open("wb") as f:
            writer.write(f)

        created_files.append(output_file)

    return created_files


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Split a PDF into one output PDF per page.")
    parser.add_argument("--input", required=True, help="Path to the source PDF.")
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Directory where split pages are written (default: <input_name>_pages next to source).",
    )
    parser.add_argument(
        "--prefix",
        default=None,
        help="Prefix for generated files (default: source PDF file name).",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    input_pdf = Path(args.input)
    output_dir = Path(args.output_dir) if args.output_dir else None

    created_files = split_pdf(input_pdf=input_pdf, output_dir=output_dir, prefix=args.prefix)

    resolved_output_dir = output_dir if output_dir else input_pdf.parent / f"{input_pdf.stem}_pages"
    print(f"OK: {len(created_files)} page files generated in {resolved_output_dir}")
    for created in created_files:
        print(f" - {created.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
