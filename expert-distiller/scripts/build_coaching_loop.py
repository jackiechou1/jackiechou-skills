#!/usr/bin/env python3
"""Build a coaching loop skeleton for explanation and drill."""
from __future__ import annotations

import argparse


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('concept')
    args = parser.parse_args()
    concept = args.concept.strip()
    print(
        f"## 目标概念\n"
        f"- {concept}\n\n"
        f"## 第一轮讲解\n"
        f"- 专业定义\n"
        f"- 白话解释\n"
        f"- 类比\n"
        f"- 正例\n"
        f"- 反例/易错点\n\n"
        f"## 用户参与\n"
        f"- 请你用自己的话复述\n"
        f"- 请你举一个例子\n"
        f"- 请把它迁移到一个新场景\n\n"
        f"## 纠偏反馈\n"
        f"- 说对了什么\n"
        f"- 哪里还混淆\n"
        f"- 更准确的说法\n\n"
        f"## 下一步\n"
        f"- 再做一题迁移题 或 进入下一个概念\n"
    )


if __name__ == '__main__':
    main()
