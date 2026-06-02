# 记忆写回闭环

适用于：本轮对话产生了 durable insight，或回答前需要借助长期记忆。

## 回答前的 recall
1. 先判断本轮是否真的需要长期记忆。
2. 若需要，按 `retrieval-call-policy-v2.md` 只取 1 到 3 张最相关卡片。
3. 把记忆翻译成当前回答需要的前提、风格或边界，不直接暴露卡片系统。

## 回答后的 writeback
1. 判断本轮是否值得写回：create / update / merge / supersede / parallel / skip。
2. 先过 `writeback-gates.md`，再造卡。
3. 若命中已有近似卡片，优先 update 或 merge。
4. 若与旧卡冲突，先判定是表面冲突、边界冲突、阶段冲突还是事实冲突。
5. 对 preference、mastery、misconception 单独维护，不混进普通 claim 卡。
6. 下一轮回答时仍只取最相关卡片，不要把所有历史都带回来。
