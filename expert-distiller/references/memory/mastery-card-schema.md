# 用户掌握度 schema

## 推荐字段
- concept
- level: know / understand / explain / example / transfer / judge
- recent_errors
- evidence_of_mastery
- better_teaching_style
- next_drill
- next_best_action
- decay_risk: low / medium / high
- last_success_signal
- last_updated

## 说明
- `evidence_of_mastery` 记录用户最近一次真正表现出掌握的证据，不只记主观感觉。
- `decay_risk` 用于决定下次要不要先热身复习。
- `next_best_action` 比空泛的“继续练习”更重要，应该明确到再解释 / 再举例 / 再迁移 / 进入下一概念。
