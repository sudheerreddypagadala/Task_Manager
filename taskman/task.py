# taskman/task.py
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional, Dict, Any
import json

DATE_FMT = "%Y-%m-%d"
ISO_FMT = "%Y-%m-%dT%H:%M:%S%z"  # for timestamps we'll use ISO (naive UTC possible)

def _now_iso() -> str:
    # Use ISO-ish format without timezone for simplicity
    return datetime.utcnow().replace(microsecond=0).isoformat()

@dataclass
class Task:
    id: int
    title: str
    priority: str = "Low"        # Low, Medium, High
    due_date: Optional[date] = None
    status: str = "Pending"      # Pending, Completed
    created_at: str = field(default_factory=_now_iso)
    updated_at: str = field(default_factory=_now_iso)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "priority": self.priority,
            "due_date": self.due_date.strftime(DATE_FMT) if self.due_date else None,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        dd = data.get("due_date")
        due_date = None
        if dd:
            try:
                due_date = datetime.strptime(dd, DATE_FMT).date()
            except Exception:
                due_date = None
        return cls(
            id=int(data["id"]),
            title=str(data["title"]),
            priority=str(data.get("priority", "Low")),
            due_date=due_date,
            status=str(data.get("status", "Pending")),
            created_at=str(data.get("created_at", _now_iso())),
            updated_at=str(data.get("updated_at", _now_iso())),
        )

    def update_timestamp(self):
        self.updated_at = _now_iso()
