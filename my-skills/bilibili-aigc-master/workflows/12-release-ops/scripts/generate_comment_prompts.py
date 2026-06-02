#!/usr/bin/env python3
import sys
from pathlib import Path


def extract_primary_title(path: Path) -> str:
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if line.startswith('- title text:'):
            return line.split(':', 1)[1].strip()
    return '这期视频'


def main() -> int:
    if len(sys.argv) != 4:
        print('Usage: generate_comment_prompts.py <title_options.md> <pinned_comment.md> <first_hour_response.md>')
        return 1
    title_path = Path(sys.argv[1])
    pinned_path = Path(sys.argv[2])
    response_path = Path(sys.argv[3])
    title = extract_primary_title(title_path)
    pinned_path.write_text(
        '# Pinned Comment\n\n'
        '## Main Version\n'
        f'- 这期围绕“{title}”展开。如果你最想看我继续拆哪一步，欢迎直接留言。\n\n'
        '## Short Fallback\n'
        '- 你最想继续看哪一步？留言告诉我。\n\n'
        '## Reply Prompts\n'
        '- 你觉得这期最有用的是哪一个具体点？\n'
        '- 如果你来做，会先改哪一步？\n'
        '- 下一期更想看方法拆解还是案例复盘？\n', encoding='utf-8')
    response_path.write_text(
        '# First Hour Response Playbook\n\n'
        '## Likely Questions\n'
        '- 这期最关键的方法点是什么？\n'
        '- 片中哪些环节用到了 AIGC？\n\n'
        '## Prepared Replies\n'
        '- 可以先从标题、封面、发布链路三个层看完整闭环。\n'
        '- AIGC 主要用于中段生产和后段包装，发布说明里有对应披露位。\n\n'
        '## Misunderstanding Watchlist\n'
        '- 误以为标题承诺了视频未展示的结论\n'
        '- 误以为所有素材都完全自动生成\n', encoding='utf-8')
    print(f'Wrote {pinned_path}')
    print(f'Wrote {response_path}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
