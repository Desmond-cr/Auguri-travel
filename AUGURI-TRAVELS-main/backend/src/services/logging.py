import json
from datetime import datetime
from typing import Any, Dict


def log_jsonl(path: str, payload: Dict[str, Any]) -> None:
    row = {
        "timestamp": datetime.now().isoformat(timespec="seconds") + "Z",
        **payload,
    }
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

