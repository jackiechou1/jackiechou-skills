# 知识卡 schema

## 推荐必备字段
- `card_id`
- `type`: source / claim / model / principle / heuristic / concept / decision / misconception / drill / preference / mastery
- `title`
- `canonical_key`
- `summary`
- `source`
- `evidence`
- `boundary`
- `confidence`
- `status`: candidate / active / merged / superseded / parallel / archived

## 推荐增强字段
- `scope`
- `scenario`
- `decision_stage`
- `assumptions`
- `transfer_to`
- `aliases`
- `retrieval_triggers`
- `updated_from`
- `supersedes`
- `conflicts_with`
- `last_updated`

## vnext 专业判断字段
当你希望记忆支持更专业的战略 / 工程 / 研究判断时，优先补这些字段：
- `goal_function`：本卡到底优化什么
- `owner_role`：这张卡最服务于哪个视角，例如 ceo / engineer / pm
- `kill_criteria`：什么条件出现时判断失效
- `review_cadence`：多久应该复查一次
- `risk_flags`：最主要的失败模式或风险标签
- `evidence_lineage`：当前结论依赖哪几类证据
- `applicability_score`：对相邻场景的可迁移强度

## 设计原则
- `canonical_key` 用于匹配近似卡片，避免只靠标题字符串。
- `status` 用于控制召回，不是所有历史卡都该 active。
- `boundary` 必须写清楚，避免高价值卡被过度泛化。
- `retrieval_triggers` 只写能真实触发召回的词，不堆砌标签。
- `scenario` 与 `decision_stage` 能显著提升 strategic / engineering 场景下的召回精度。
- `goal_function` 与 `owner_role` 能显著提升角色化回答下的召回精度。
