# -*- coding: utf-8 -*-
"""S5M - reusable pure-Python PDF utility (PyMuPDF / fitz). No Inventor, no COM.

CLI
---
  python tmt_pdf_merge.py merge out.pdf in1.pdf in2.pdf ...
      Concatenate PDFs in the given order into out.pdf.

  python tmt_pdf_merge.py render in.pdf out_dir [dpi] [--pages 1,3]
      Rasterise every page (or the listed 1-based pages) of in.pdf to PNG:
      <out_dir>/<pdf_stem>_p01.png, _p02.png, ...

Exit code 0 on success, 1 on any error (message on stderr).
"""
from __future__ import annotations

import os
import sys

try:  # PyMuPDF >= 1.24 prefers the 'pymupdf' name; 'fitz' still works
    import pymupdf as fitz
except ImportError:  # pragma: no cover - older PyMuPDF
    import fitz


def merge_pdfs(out_path, in_paths):
    """Merge in_paths (in order) into out_path. Returns (pages_out, page_counts)."""
    if not in_paths:
        raise ValueError("merge: at least one input PDF is required")
    out_dir = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(out_dir, exist_ok=True)
    out = fitz.open()
    counts = []
    try:
        for p in in_paths:
            if not os.path.isfile(p):
                raise FileNotFoundError("input PDF not found: %s" % p)
            src = fitz.open(p)
            try:
                if src.needs_pass:
                    raise ValueError("input PDF is password protected: %s" % p)
                n = src.page_count
                out.insert_pdf(src)
                counts.append((p, n))
            finally:
                src.close()
        out.set_metadata({"title": os.path.splitext(os.path.basename(out_path))[0],
                          "creator": "S5M tmt_pdf_merge.py (PyMuPDF)"})
        out.save(out_path, garbage=3, deflate=True)
        pages = out.page_count
    finally:
        out.close()
    return pages, counts


def render_pdf(pdf_path, out_dir, dpi=150, pages=None):
    """Render PDF pages to PNG files. pages = iterable of 1-based page numbers or None.
    Returns list of (page_no, png_path, width_px, height_px)."""
    if not os.path.isfile(pdf_path):
        raise FileNotFoundError("input PDF not found: %s" % pdf_path)
    dpi = int(dpi)
    if dpi < 20 or dpi > 1200:
        raise ValueError("dpi out of range (20..1200): %s" % dpi)
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(pdf_path))[0]
    doc = fitz.open(pdf_path)
    results = []
    try:
        if doc.needs_pass:
            raise ValueError("PDF is password protected: %s" % pdf_path)
        total = doc.page_count
        if pages is None:
            selection = list(range(1, total + 1))
        else:
            selection = []
            for p in pages:
                p = int(p)
                if p < 1 or p > total:
                    raise ValueError("page %d out of range (document has %d pages)" % (p, total))
                selection.append(p)
        for no in selection:
            page = doc.load_page(no - 1)
            pix = page.get_pixmap(dpi=dpi, alpha=False)
            png = os.path.join(out_dir, "%s_p%02d.png" % (stem, no))
            pix.save(png)
            results.append((no, png, pix.width, pix.height))
    finally:
        doc.close()
    return results


def _parse_pages(text):
    out = []
    for tok in text.split(","):
        tok = tok.strip()
        if not tok:
            continue
        if "-" in tok:
            a, b = tok.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(tok))
    return out


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 1
    cmd = argv[0].lower()
    try:
        if cmd == "merge":
            if len(argv) < 3:
                raise ValueError("usage: merge out.pdf in1.pdf [in2.pdf ...]")
            out_path, inputs = argv[1], argv[2:]
            pages, counts = merge_pdfs(out_path, inputs)
            for p, n in counts:
                print("  + %-55s %3d page(s)" % (os.path.basename(p), n))
            print("MERGED -> %s  (%d page(s), %d bytes)" % (out_path, pages, os.path.getsize(out_path)))
            return 0
        if cmd == "render":
            if len(argv) < 3:
                raise ValueError("usage: render in.pdf out_dir [dpi] [--pages 1,3]")
            pdf_path, out_dir = argv[1], argv[2]
            rest = argv[3:]
            dpi, pages = 150, None
            i = 0
            while i < len(rest):
                if rest[i] == "--pages":
                    if i + 1 >= len(rest):
                        raise ValueError("--pages needs a value, e.g. --pages 1,3")
                    pages = _parse_pages(rest[i + 1])
                    i += 2
                else:
                    dpi = int(rest[i])
                    i += 1
            res = render_pdf(pdf_path, out_dir, dpi=dpi, pages=pages)
            for no, png, w, h in res:
                print("  page %2d -> %s  (%dx%d px)" % (no, png, w, h))
            print("RENDERED %d page(s) at %d dpi -> %s" % (len(res), dpi, out_dir))
            return 0
        raise ValueError("unknown command %r (expected 'merge' or 'render')" % cmd)
    except Exception as exc:  # noqa: BLE001 - CLI boundary
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
