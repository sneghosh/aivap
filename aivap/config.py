from functools import lru_cache
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=1)
def settings() -> dict:
    with (ROOT / "config" / "app.yaml").open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def database_url() -> str:
    url = settings()["app"]["database_url"]
    if url.startswith("sqlite:///"):
        db_path = ROOT / url.replace("sqlite:///", "")
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{db_path.as_posix()}"
    return url
