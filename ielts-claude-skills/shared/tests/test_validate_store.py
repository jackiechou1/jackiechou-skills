import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_validate_store_accepts_sample():
    with tempfile.TemporaryDirectory() as d:
        store = Path(d)
        shutil.copy2(ROOT / "fixtures" / "sample_profile.json", store / "profile.json")
        shutil.copy2(ROOT / "fixtures" / "sample_events_v4.jsonl", store / "events.jsonl")
        out = subprocess.check_output([sys.executable, str(ROOT / "scripts" / "validate_store.py"), "--store-dir", d], text=True, encoding="utf-8")
        assert "VALID" in out
