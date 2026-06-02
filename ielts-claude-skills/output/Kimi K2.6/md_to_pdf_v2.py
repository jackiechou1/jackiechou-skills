from fpdf import FPDF, XPos, YPos
import os, re

md_path = r'f:\Fireshot\Worldquant doc\ielts-claude-skills\output\reading-urban-rewilding.md'
pdf_path = r'f:\Fireshot\Worldquant doc\ielts-claude-skills\output\reading-urban-rewilding.pdf'

with open(md_path, 'r', encoding='utf-8') as f:
    lines = f.read().splitlines()

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.add_page()

font_path = r'C:\Windows\Fonts\arial.ttf'
font_bold_path = r'C:\Windows\Fonts\arialbd.ttf'
if os.path.exists(font_path):
    pdf.add_font('ArialUnicode', '', font_path, uni=True)
    if os.path.exists(font_bold_path):
        pdf.add_font('ArialUnicode', 'B', font_bold_path, uni=True)
    pdf.set_font('ArialUnicode', size=11)
else:
    pdf.set_font('Helvetica', size=11)

for line in lines:
    stripped = line.strip()
    if not stripped:
        pdf.ln(2)
        continue
    # Ensure we start from left margin
    pdf.set_x(10)
    if stripped.startswith('# '):
        pdf.set_font_size(16)
        pdf.set_text_color(0, 51, 102)
        pdf.cell(0, 8, stripped[2:], new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font_size(11)
        pdf.set_text_color(0, 0, 0)
    elif stripped.startswith('## '):
        pdf.set_font_size(14)
        pdf.set_text_color(0, 51, 102)
        pdf.cell(0, 7, stripped[3:], new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font_size(11)
        pdf.set_text_color(0, 0, 0)
    elif stripped == '---':
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)
    elif stripped.startswith('|'):
        cells = [c.strip() for c in stripped.strip('|').split('|')]
        # Skip markdown table separator rows
        if all(set(c) <= set(' -:|') for c in cells):
            continue
        for c in cells:
            pdf.cell(60, 6, c, border=1, new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.ln()
    elif re.match(r'^\*\*.+\*\*$', stripped):
        pdf.set_font('', 'B', 11)
        pdf.multi_cell(0, 6, stripped.strip('*'))
        pdf.set_font('', '', 11)
    else:
        text = stripped.replace('\u2014', '-').replace('\u201c', '"').replace('\u201d', '"').replace('\u2018', "'").replace('\u2019', "'")
        pdf.multi_cell(0, 6, text)

pdf.output(pdf_path)
print('PDF generated:', pdf_path)
