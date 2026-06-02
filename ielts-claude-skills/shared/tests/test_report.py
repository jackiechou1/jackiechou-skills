import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_report_dashboard():
    with tempfile.TemporaryDirectory() as d:
        store = Path(d)
        (store / "events.jsonl").write_text((ROOT / "fixtures" / "sample_events_v4.jsonl").read_text(encoding="utf-8"), encoding="utf-8")
        out = subprocess.check_output([sys.executable, str(ROOT / "scripts" / "report.py"), "--store-dir", d, "dashboard"], text=True, encoding="utf-8")
        assert "IELTS Dashboard" in out
        assert "TR-UNDERDEVELOPED" in out
