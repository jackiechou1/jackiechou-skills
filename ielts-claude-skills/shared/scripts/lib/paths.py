from pathlib import Path

APP_VERSION = "4.1.0"
SCHEMA_VERSION = "4.1"
DEFAULT_HOME = Path.home() / ".ielts"


def suite_root() -> Path:
    return Path(__file__).resolve().parents[3]


def shared_root() -> Path:
    return Path(__file__).resolve().parents[2]


def data_path(name: str) -> Path:
    return shared_root() / "data" / name


def store_dir(value=None) -> Path:
    return Path(value).expanduser() if value else DEFAULT_HOME


def ensure_store(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    (path / "backups").mkdir(exist_ok=True)
    return path
