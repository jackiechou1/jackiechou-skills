import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_profile_init_and_update():
    with tempfile.TemporaryDirectory() as d:
        subprocess.check_call([sys.executable, str(ROOT / "scripts" / "profile.py"), "--store-dir", d, "init"])
        subprocess.check_call([sys.executable, str(ROOT / "scripts" / "profile.py"), "--store-dir", d, "update", "--target-writing", "7.0"])
        profile = json.loads((Path(d) / "profile.json").read_text(encoding="utf-8"))
        assert profile["target"]["writing"] == 7.0
