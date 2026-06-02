#!/usr/bin/env python3
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from bs4 import BeautifulSoup
from weasyprint import HTML


def build_single_card_html(source_html: str, card_html: str) -> str:
    soup = BeautifulSoup(source_html, 'html.parser')
    head = soup.head or BeautifulSoup('<head></head>', 'html.parser').head
    head_html = ''.join(str(child) for child in head.contents)
    page_css = '''
    <style>
      @page { size: 375px 500px; margin: 0; }
      html, body { margin: 0 !important; padding: 0 !important; width: 375px; height: 500px; background: transparent; }
      body { display: block !important; min-height: auto !important; }
      .container, #card-container { display: block !important; margin: 0 !important; padding: 0 !important; gap: 0 !important; }
      .xhs-canvas { margin: 0 !important; box-shadow: none !important; }
    </style>
    '''
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
{head_html}
{page_css}
</head>
<body>
{card_html}
</body>
</html>'''


def render_card(single_html: str, base_url: str, output_png: Path) -> None:
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        pdf_path = td_path / 'card.pdf'
        prefix = td_path / 'card'
        HTML(string=single_html, base_url=base_url).write_pdf(str(pdf_path))
        cmd = ['pdftoppm', '-png', '-singlefile', '-r', '288', str(pdf_path), str(prefix)]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        generated = prefix.with_suffix('.png')
        shutil.move(str(generated), str(output_png))


def main() -> int:
    parser = argparse.ArgumentParser(description='Render .xhs-canvas cards from HTML into PNG files.')
    parser.add_argument('input_html', help='Path to the source HTML file')
    parser.add_argument('output_dir', nargs='?', help='Output directory for PNG files')
    args = parser.parse_args()

    input_path = Path(args.input_html).resolve()
    if not input_path.exists():
        print(f'[render_cards.py] Input HTML not found: {input_path}', file=sys.stderr)
        return 1

    output_dir = Path(args.output_dir).resolve() if args.output_dir else input_path.parent / 'png'
    output_dir.mkdir(parents=True, exist_ok=True)

    source_html = input_path.read_text(encoding='utf-8')
    soup = BeautifulSoup(source_html, 'html.parser')
    cards = soup.select('.xhs-canvas')
    if not cards:
        print('[render_cards.py] No .xhs-canvas elements found in the HTML.', file=sys.stderr)
        return 1

    outputs = []
    for idx, card in enumerate(cards, start=1):
        card_html = str(card)
        single_html = build_single_card_html(source_html, card_html)
        output_png = output_dir / f'card_{idx:02d}.png'
        render_card(single_html, str(input_path.parent), output_png)
        outputs.append(str(output_png))

    manifest = {
        'input': str(input_path),
        'output_dir': str(output_dir),
        'exported_at': datetime.utcnow().isoformat() + 'Z',
        'image_count': len(outputs),
        'files': outputs,
        'renderer': 'weasyprint+pdftoppm'
    }
    (output_dir / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
