# taskman/storage.py
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from .task import Task

DEFAULT_FILE = "tasks.json"

class Storage:
    def __init__(self, path: Optional[str] = None):
        self.path = Path(path or DEFAULT_FILE)

    def save(self, tasks: List[Task], next_id: int) -> None:
        payload = {
            "next_id": next_id,
            "tasks": [t.to_dict() for t in tasks],
        }
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self) -> Dict[str, Any]:
        if not self.path.exists():
            return {"next_id": 1, "tasks": []}
        raw = self.path.read_text(encoding="utf-8")
        return json.loads(raw)
