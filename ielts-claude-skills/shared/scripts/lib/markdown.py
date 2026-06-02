def fenced_json(title, data):
    import json
    return f"## {title}\n```json\n{json.dumps(data, ensure_ascii=False, indent=2)}\n```"
