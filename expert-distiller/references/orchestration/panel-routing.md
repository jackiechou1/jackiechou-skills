# panel routing

适用于显式三角色会审，或 execution plan 判定问题天然包含三个不同目标函数。

## panel controller rules
1. panel 最多只保留三个角色。
2. 每个角色先给 2 到 4 个高价值判断，不展开成长文。
3. 先产出冲突矩阵，再做加权裁决。
4. 裁决时必须说清当前最高权重目标函数。
5. 任何阶段性成立的结论，都要写明触发反转的信号。

## seat compression
- 如果三个角色中有两个角色只是换措辞重复，允许压缩其中一席。
- 压缩后仍要显式保留被压缩角色最独特的 veto 或 gate。

## gate overlays
- 含 `ceo`：优先补 stage gate。
- 含 `engineer`：优先补 execution gate。
- 含 `analyzer` / `researcher`：优先补 evidence boundary。
- 含 `teacher`：优先补 repair / transfer next step。

## chair rules
panel 不需要一个会说得最多的角色，而需要一个“当前主导目标函数”。
当前 chair 由以下变量决定：
- 风险是否可逆
- 当前最缺的是证据、方向、执行还是理解
- 当前阶段是 explore / validate / commit / rollout 哪一档

## anti-patterns
- 不要把三席都写成长段 essay。
- 不要省略冲突矩阵直接给最终答案。
- 不要让 panel 退化成“多给几个建议”。
