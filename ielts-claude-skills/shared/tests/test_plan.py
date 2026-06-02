import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_plan_outputs_priority_task():
    with tempfile.TemporaryDirectory() as d:
        store = Path(d)
        (store / "events.jsonl").write_text((ROOT / "fixtures" / "sample_events_v4.jsonl").read_text(encoding="utf-8"), encoding="utf-8")
        out = subprocess.check_output([sys.executable, str(ROOT / "scripts" / "plan.py"), "--store-dir", d, "today", "--minutes", "60"], text=True, encoding="utf-8")
        assert "TR-UNDERDEVELOPED" in out
        assert "Today's IELTS Plan" in out
