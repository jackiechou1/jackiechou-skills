#!/usr/bin/env python3
"""Build a markdown skeleton for role debate and fusion output."""
from __future__ import annotations

import argparse

from parse_slash_command import parse_style
from resolve_role_combo import resolve
from skill_manifest import role_lookup


ROLE_LOOKUP = role_lookup()
DEFAULT_LINES = [
    '最关注',
    '如何定义问题',
    '支持什么',
    '反对什么',
    '主要风险',
]



def lines_for(role: str) -> list[str]:
    spec = ROLE_LOOKUP.get(role, {})
    prompt_outline = list(spec.get('prompt_outline', []))
    return prompt_outline or DEFAULT_LINES



def role_section(role: str) -> str:
    spec = ROLE_LOOKUP.get(role, {})
    goal = str(spec.get('goal_function', '')).strip()
    veto = str(spec.get('veto_boundary', '')).strip()
    bullets = '\n'.join(f'- {item}' for item in lines_for(role))
    extra = []
    if goal:
        extra.append(f'- 目标函数: {goal}')
    if veto:
        extra.append(f'- veto 边界: {veto}')
    extra_block = '\n'.join(extra)
    if extra_block:
        extra_block = extra_block + '\n'
    return f'## {role} 视角\n{extra_block}{bullets}\n'



def _single_role(role: str) -> str:
    spec = ROLE_LOOKUP.get(role, {})
    non_goals = spec.get('non_goals', [])
    non_goal_block = '\n'.join(f'- 不优化: {item}' for item in non_goals[:2])
    if non_goal_block:
        non_goal_block += '\n'
    return (
        role_section(role)
        + f'## 角色边界\n{non_goal_block}'
        + '\n## 教练补充\n'
        + '- 为什么这么看\n'
        + '- 边界提醒\n'
        + '- 下一步\n'
    )



def _combo_or_panel(style: str) -> str:
    combo = resolve(style)
    sections = [role_section(role) for role in combo.order]
    tensions = '\n'.join(f'- {t}' for t in combo.tensions)
    questions = '\n'.join(f'- {q}' for q in combo.focus_questions)
    variables = '\n'.join(f'- {v}' for v in combo.arbitration_variables)
    deliverables = '\n'.join(f'- {d}' for d in combo.deliverables)
    frameworks = '\n'.join(f'- {f}' for f in combo.frameworks)
    required_flags = combo.required_flags or {}

    if combo.is_panel:
        conflict_block = (
            '## 冲突矩阵\n'
            '- 谁和谁在哪个变量上分歧最大\n'
            '- 哪些观点可以并存\n'
            '- 哪个目标函数本轮权重最高\n\n'
        )
    else:
        conflict_block = f'## 关键冲突\n{tensions}\n\n'

    gate_blocks: list[str] = []
    if required_flags.get('stage_gate'):
        gate_blocks.append(
            '## 阶段闸门\n'
            '- 当前阶段真正要买到什么\n'
            '- 进入下一阶段必须看到什么\n'
            '- 哪个信号意味着继续加码 / 降级 / 停止\n\n'
        )
    if required_flags.get('execution_gate'):
        gate_blocks.append(
            '## 执行闸门\n'
            '- 最小可行实现\n'
            '- 上线前必须满足的条件\n'
            '- 观测 / 回滚 / owner 机制\n\n'
        )

    return (
        f'# {combo.style} debate skeleton\n\n'
        + f'## 联合使命\n- {combo.mission}\n\n'
        + ''.join(sections)
        + conflict_block
        + f'## 裁决变量\n{variables}\n\n'
        + f'## 关键问题\n{questions}\n\n'
        + f'## 建议 framework\n{frameworks}\n\n'
        + f'## 交付契约\n{deliverables}\n\n'
        + ''.join(gate_blocks)
        + '## 融合结论\n'
        + '- 一句话判断\n'
        + '- 综合理由\n'
        + '- 成立前提\n'
        + '- 风险与边界\n'
        + '- 下一步\n'
    )



def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('style')
    args = parser.parse_args()
    parsed = parse_style(args.style)

    if not parsed.is_combo:
        print(_single_role(parsed.roles[0]))
        return
    print(_combo_or_panel(parsed.style))


if __name__ == '__main__':
    main()
