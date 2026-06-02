# prompt assembly policy

`assemble_prompt_context.py` 的职责是把 execution plan 装配成真正可执行的 prompt pack，而不是把 references 原样拼接。

## assembly order
1. task object
2. route trace：entry route、escalation reasons、workflow、budget
3. mode file
4. role controller / kernel / capability / playbook
5. combo / orchestration policy
6. workflow document
7. frameworks
8. output contracts
9. selected examples
10. selected memory cards

## assembly requirements
- loaded files 必须带 category 与 reason，便于调试。
- 每个文件只放必要片段；长文件应裁剪但保留标题与关键规则。
- prompt pack 至少应暴露：`plan_summary`、`assembly_order`、`loaded_files`、`prompt_markdown`。
- 缺失文件应显式进入 `missing_files`，不要默默吞掉。

## file ordering rules
- mode 永远先于角色层。
- role depth 永远先于 combo / panel 的结论模板。
- workflow 在 orchestration 之后、framework 之前。
- output 在 frameworks 之后。
- examples 与 memory 默认位于尾部，避免它们主导事实层。

## clipping rules
- 截断时保留标题、协议、步骤、anti-patterns。
- examples 至少保留 task signature、response blueprint、transfer rule。
- memory cards 至少保留 identity fields、scenario/stage、goal_function、score detail。

## prompt pack 目标
prompt pack 的目标是：
- 让执行顺序稳定
- 让角色冲突先显性化
- 让 workflow 真正进入回答结构
- 让 example 和 memory 成为补强层，而不是事实替代层
