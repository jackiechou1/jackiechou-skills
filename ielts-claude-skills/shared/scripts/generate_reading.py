#!/usr/bin/env python3
"""
generate_reading.py -- IELTS Reading passage format converter.

Converts a Markdown reading practice file into PDF, LaTeX, and/or Word formats.

Usage:
    python generate_reading.py INPUT_MD [--formats md pdf latex word] [--output-dir DIR]

Requires:
    - fpdf2       (pip install fpdf2)       for PDF
    - pandoc      (system install)          for Word (.docx)
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Markdown to PDF
# ---------------------------------------------------------------------------

def md_to_pdf(md_path: Path, pdf_path: Path) -> None:
    try:
        from fpdf import FPDF, XPos, YPos
    except ImportError:
        print("ERROR: fpdf2 is required for PDF output.  pip install fpdf2", file=sys.stderr)
        sys.exit(1)

    lines = md_path.read_text(encoding="utf-8").splitlines()

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Font setup -- prefer Microsoft YaHei (Chinese + English) on Windows
    # Fallback chain: msyh -> arial -> Helvetica
    font_name = "Helvetica"

    msyh_regular = r"C:\Windows\Fonts\msyh.ttc"
    msyh_bold = r"C:\Windows\Fonts\msyhbd.ttc"
    arial_regular = r"C:\Windows\Fonts\arial.ttf"
    arial_bold = r"C:\Windows\Fonts\arialbd.ttf"
    arial_italic = r"C:\Windows\Fonts\ariali.ttf"

    if os.path.exists(msyh_regular):
        font_name = "MsYaHei"
        pdf.add_font(font_name, "", msyh_regular, uni=True)
        if os.path.exists(msyh_bold):
            pdf.add_font(font_name, "B", msyh_bold, uni=True)
        pdf.set_font(font_name, size=11)
    elif os.path.exists(arial_regular):
        font_name = "ArialUni"
        pdf.add_font(font_name, "", arial_regular, uni=True)
        if os.path.exists(arial_bold):
            pdf.add_font(font_name, "B", arial_bold, uni=True)
        if os.path.exists(arial_italic):
            pdf.add_font(font_name, "I", arial_italic, uni=True)
        pdf.set_font(font_name, size=11)
    else:
        pdf.set_font(font_name, size=11)

    def _clean(text: str) -> str:
        return (
            text
            .replace("\u2014", "--")
            .replace("\u2013", "-")
            .replace("\u201c", '"')
            .replace("\u201d", '"')
            .replace("\u2018", "'")
            .replace("\u2019", "'")
        )

    for line in lines:
        s = line.strip()
        if not s:
            pdf.ln(2)
            continue

        pdf.set_x(10)

        if s.startswith("### "):
            pdf.ln(2)
            pdf.set_font(font_name, "B", 12)
            pdf.set_text_color(0, 51, 102)
            pdf.multi_cell(0, 7, _clean(s[4:]))
            pdf.set_font(font_name, "", 11)
            pdf.set_text_color(0, 0, 0)
        elif s.startswith("## "):
            pdf.ln(3)
            pdf.set_font(font_name, "B", 14)
            pdf.set_text_color(0, 51, 102)
            pdf.multi_cell(0, 8, _clean(s[3:]))
            pdf.set_font(font_name, "", 11)
            pdf.set_text_color(0, 0, 0)
        elif s.startswith("# "):
            pdf.set_font(font_name, "B", 16)
            pdf.set_text_color(0, 51, 102)
            pdf.multi_cell(0, 9, _clean(s[2:]))
            pdf.set_font(font_name, "", 11)
            pdf.set_text_color(0, 0, 0)
        elif s == "---":
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(3)
        elif s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(set(c) <= set(" -:|") for c in cells):
                continue
            n = max(len(cells), 1)
            col_w = min(90, int(190 / n))
            for c in cells:
                pdf.cell(col_w, 6, _clean(c), border=1, new_x=XPos.RIGHT, new_y=YPos.TOP)
            pdf.ln()
        elif s.startswith("```"):
            continue
        elif re.match(r"^\*\*.+\*\*$", s):
            pdf.set_font(font_name, "B", 11)
            pdf.multi_cell(0, 6, _clean(s.strip("*").strip()))
            pdf.set_font(font_name, "", 11)
        else:
            pdf.multi_cell(0, 6, _clean(s))

    pdf.output(str(pdf_path))
    print(f"  PDF  -> {pdf_path}")


# ---------------------------------------------------------------------------
# Markdown to LaTeX
# ---------------------------------------------------------------------------

_LATEX_ESCAPE_RE = re.compile(r"([&%$#_{}~^])")
_LATEX_ESCAPE_MAP = {
    "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
    "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def _tex_escape(text: str) -> str:
    return _LATEX_ESCAPE_RE.sub(lambda m: _LATEX_ESCAPE_MAP[m.group()], text)


def md_to_latex(md_path: Path, tex_path: Path) -> None:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    out = []

    out.append(r"""\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[margin=2.5cm]{geometry}
\usepackage{enumitem}
\usepackage{booktabs}
\usepackage{hyperref}
\usepackage{xcolor}
\definecolor{heading}{RGB}{0,51,102}

\setlength{\parindent}{0pt}
\setlength{\parskip}{6pt}

\begin{document}
""")

    in_table = False
    table_rows = []

    def _flush_table():
        nonlocal in_table, table_rows
        if not table_rows:
            return
        n_cols = max(len(r) for r in table_rows)
        col_spec = "l" * n_cols
        out.append(r"\begin{center}")
        out.append(r"\begin{tabular}{" + col_spec + r"}")
        out.append(r"\toprule")
        for i, row in enumerate(table_rows):
            out.append(" & ".join(_tex_escape(c) for c in row) + r" \\")
            if i == 0:
                out.append(r"\midrule")
        out.append(r"\bottomrule")
        out.append(r"\end{tabular}")
        out.append(r"\end{center}")
        out.append("")
        in_table = False
        table_rows.clear()

    for line in lines:
        s = line.strip()

        # Table handling
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(set(c) <= set(" -:|") for c in cells):
                continue
            in_table = True
            table_rows.append(cells)
            continue
        elif in_table:
            _flush_table()

        if not s:
            out.append("")
            continue
        if s == "---":
            out.append(r"\bigskip\hrule\bigskip")
            continue
        if s.startswith("### "):
            out.append(r"\subsection*{\textcolor{heading}{" + _tex_escape(s[4:]) + r"}}")
        elif s.startswith("## "):
            out.append(r"\section*{\textcolor{heading}{" + _tex_escape(s[3:]) + r"}}")
        elif s.startswith("# "):
            out.append(r"\begin{center}{\LARGE\textbf{\textcolor{heading}{" + _tex_escape(s[2:]) + r"}}}\end{center}")
        elif s.startswith("```"):
            continue
        elif s.startswith("- "):
            content = s[2:]
            # Handle bold prefix
            bold_match = re.match(r"\*\*(.+?)\*\*(.*)", content)
            if bold_match:
                out.append(r"\textbf{" + _tex_escape(bold_match.group(1)) + r"}" + _tex_escape(bold_match.group(2)))
            else:
                out.append(r"\begin{itemize}[nosep]")
                out.append(r"\item " + _tex_escape(content))
                out.append(r"\end{itemize}")
        elif re.match(r"^\*\*.+\*\*$", s):
            out.append(r"\textbf{" + _tex_escape(s.strip("*").strip()) + r"}")
        elif re.match(r"^\*\*\d+\.\*\*", s):
            out.append(_tex_escape(s.replace("**", "")))
        else:
            # Inline bold
            processed = re.sub(
                r"\*\*(.+?)\*\*",
                lambda m: r"\textbf{" + _tex_escape(m.group(1)) + r"}",
                s,
            )
            if processed == s:
                processed = _tex_escape(s)
            out.append(processed)

    if in_table:
        _flush_table()

    out.append(r"\end{document}")

    tex_path.write_text("\n".join(out), encoding="utf-8")
    print(f"  LaTeX -> {tex_path}")


# ---------------------------------------------------------------------------
# Markdown to Word (via pandoc)
# ---------------------------------------------------------------------------

def md_to_word(md_path: Path, docx_path: Path) -> None:
    # Try system pandoc first
    pandoc = shutil.which("pandoc")
    if pandoc:
        cmd = [pandoc, str(md_path), "-o", str(docx_path), "--from=markdown", "--to=docx"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  Word -> {docx_path}")
            return
        else:
            print(f"  WARN: system pandoc failed: {result.stderr}", file=sys.stderr)

    # Fallback: pypandoc (includes bundled pandoc binary)
    try:
        import pypandoc
        pypandoc.convert_file(str(md_path), "docx", outputfile=str(docx_path))
        print(f"  Word -> {docx_path}")
        return
    except ImportError:
        pass
    except Exception as e:
        print(f"  WARN: pypandoc failed: {e}", file=sys.stderr)
        return

    print("  WARN: pandoc not found. Install pandoc or pypandoc_binary for Word output.", file=sys.stderr)
    print("        pip install pypandoc_binary", file=sys.stderr)
    print("        https://pandoc.org/installing.html", file=sys.stderr)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

AVAILABLE_FORMATS = {"md", "pdf", "latex", "word"}


def main():
    parser = argparse.ArgumentParser(
        description="Convert IELTS Reading Markdown to PDF / LaTeX / Word."
    )
    parser.add_argument("input_md", help="Path to the source Markdown file.")
    parser.add_argument(
        "--formats",
        nargs="+",
        default=["md", "pdf", "latex", "word"],
        choices=sorted(AVAILABLE_FORMATS),
        help="Output formats (default: all).",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Output directory. Defaults to same directory as input.",
    )
    args = parser.parse_args()

    md_path = Path(args.input_md).resolve()
    if not md_path.exists():
        print(f"ERROR: {md_path} not found.", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.output_dir).resolve() if args.output_dir else md_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    stem = md_path.stem
    formats = set(args.formats)

    print(f"Source:  {md_path}")
    print(f"Output:  {out_dir}")
    print(f"Formats: {', '.join(sorted(formats))}")
    print()

    # MD -- copy if output dir differs
    if "md" in formats:
        target_md = out_dir / md_path.name
        if target_md != md_path:
            shutil.copy2(md_path, target_md)
            print(f"  MD   -> {target_md}")
        else:
            print(f"  MD   -> {target_md} (source)")

    if "pdf" in formats:
        md_to_pdf(md_path, out_dir / f"{stem}.pdf")

    if "latex" in formats:
        md_to_latex(md_path, out_dir / f"{stem}.tex")

    if "word" in formats:
        md_to_word(md_path, out_dir / f"{stem}.docx")

    print("\nDone.")


if __name__ == "__main__":
    main()
