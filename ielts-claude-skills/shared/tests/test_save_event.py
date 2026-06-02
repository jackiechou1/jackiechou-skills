import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_save_v3_event_normalizes_to_v4():
    event = {
        "event_type": "writing_review",
        "module": "writing",
        "source": {"task_type": "task2"},
        "score": {"range": [6.0, 6.5], "confidence": "medium"},
        "error_tags": ["TR-UNDERDEVELOPED"],
        "evidence": ["thin support"],
        "next_actions": ["rewrite paragraph"]
    }
    with tempfile.TemporaryDirectory() as d:
        subprocess.check_call([sys.executable, str(ROOT / "scripts" / "save_event.py"), "--store-dir", d, "--event-json", json.dumps(event)])
        saved = json.loads((Path(d) / "events.jsonl").read_text(encoding="utf-8").splitlines()[0])
        assert saved["schema_version"] == "4.1"
        assert saved["diagnosis"]["error_tags"] == ["TR-UNDERDEVELOPED"]
