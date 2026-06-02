#!/usr/bin/env python3
import re
import sys
from pathlib import Path


STOPWORDS = {'the', 'and', 'that', 'this', 'with', 'from', 'into', 'your', 'video', 'about', '我们', '你们', '他们', '这个', '那个', '一个', '因为', '所以', '然后', '以及', '视频'}


def extract_keywords(text: str):
    tokens = re.findall(r'[A-Za-z][A-Za-z0-9-]+|[\u4e00-\u9fff]{2,8}', text)
    keywords = []
    for token in tokens:
        if token.lower() in STOPWORDS:
            continue
        if token not in keywords:
            keywords.append(token)
    return keywords[:6]


def pick_keywords(path: Path):
    keywords = extract_keywords(path.read_text(encoding='utf-8'))
    while len(keywords) < 3:
        keywords.append(['B站', 'AIGC', '视频'][len(keywords)])
    return keywords[:3]


def block(title_id, title_text, promise, angle, risk, cover_copy):
    return (
        f'### Title {title_id:02d}\n'
        f'- title text: {title_text}\n'
        f'- core promise: {promise}\n'
        f'- click angle: {angle}\n'
        f'- truthfulness risk: {risk}\n'
        f'- promise-match note: anchored to the real edit beats, not a larger unseen claim\n'
        f'- suggested cover copy: {cover_copy}\n'
    )


def main() -> int:
    if len(sys.argv) != 3:
        print('Usage: generate_title_variants.py <script.md> <output.md>')
        return 1
    script_path = Path(sys.argv[1])
    output = Path(sys.argv[2])
    if not script_path.exists():
        print(f'Missing script: {script_path}')
        return 1
    k1, k2, k3 = pick_keywords(script_path)
    sections = [
        ('Information Gain', [
            (f'{k1}到底改变了什么？', f'explain the real payoff of {k1}', 'insight-led', 'low', f'{k1} changed what?'),
            (f'看完你就知道{k1}为什么重要', f'make the value of {k1} legible', 'clarity-led', 'low', f'why {k1} matters'),
            (f'{k1}这一步，很多人都忽略了', f'reveal the missing step around {k1}', 'gap-led', 'medium', 'missing step'),
        ]),
        ('Contrast or Conflict', [
            (f'同样是{k1}，结果为什么差这么多？', f'compare two outcomes around {k1}', 'contrast-led', 'low', 'same input, different result'),
            (f'{k1}看起来很强，问题却出在{k2}', f'show the hidden tension between {k1} and {k2}', 'tension-led', 'medium', 'problem hides here'),
            (f'你以为是{k1}，其实关键在{k3}', f'reframe where the real lever sits', 'reframe-led', 'medium', f'key is {k3}'),
        ]),
        ('Result-first', [
            (f'先把结果做出来，再谈{k1}', f'lead with the visible outcome first', 'outcome-led', 'low', 'result first'),
            ('这支视频最后落地成了什么？', 'surface the end state of the edit', 'closure-led', 'medium', 'final result'),
            (f'我们把{k1}做成可交付了', f'focus on the practical finished package around {k1}', 'delivery-led', 'low', 'can ship now'),
        ]),
        ('Problem Scenario', [
            (f'剪到一半才发现{k1}不够用，怎么办？', f'start from a real production pain point around {k1}', 'problem-led', 'low', f'not enough {k1}?'),
            ('标题能点开，但内容接不住，最怕这种情况', 'address promise drift directly', 'risk-led', 'medium', 'don\'t overpromise'),
            (f'发布前最后一步，往往卡在{k2}', f'start from the final shipping bottleneck around {k2}', 'deadline-led', 'low', 'last blocker'),
        ]),
    ]
    lines = ['# Title Options', '']
    title_id = 1
    for section_name, items in sections:
        lines.append(f'## {section_name}')
        for item in items:
            lines.append(block(title_id, *item))
            title_id += 1
    output.write_text('\n'.join(lines).strip() + '\n', encoding='utf-8')
    print(f'Wrote {output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
