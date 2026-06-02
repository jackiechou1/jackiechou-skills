# 用户画像 schema

## 推荐字段
- focus_domains
- current_stage
- stable_preferences
- temporary_preferences
- style_preference
- favored_explanation_style
- common_blindspots
- current_learning_goal
- decision_risk_tolerance
- recent_shifts
- last_updated

## 说明
- `stable_preferences` 只收长期反复出现的偏好。
- `temporary_preferences` 用于本阶段偏好，不应长期污染画像。
- `recent_shifts` 用于记录用户正在变化中的目标或约束。
