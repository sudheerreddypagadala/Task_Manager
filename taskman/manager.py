# taskman/manager.py
from typing import List, Optional
from datetime import date, datetime, timedelta
from .task import Task
from .storage import Storage

PRIORITY_OPTIONS = ("Low", "Medium", "High")
STATUS_OPTIONS = ("Pending", "Completed")
DATE_FMT = "%Y-%m-%d"

class TaskManager:
    def __init__(self, storage: Optional[Storage] = None):
        self.storage = storage or Storage()
        self.task_list: List[Task] = []
        self.next_id = 1
        self.load()

    # --- persistence ---
    def save(self):
        self.storage.save(self.task_list, self.next_id)

    def load(self):
        data = self.storage.load()
        tasks = data.get("tasks", [])
        loaded = []
        max_id = 0
        for d in tasks:
            try:
                t = Task.from_dict(d)
                loaded.append(t)
                if t.id > max_id:
                    max_id = t.id
            except Exception:
                continue
        self.task_list = loaded
        nid = data.get("next_id", None)
        if nid and isinstance(nid, int) and nid > max_id:
            self.next_id = nid
        else:
            self.next_id = max_id + 1 if max_id >= 1 else 1

    # --- CRUD ---
    def add_task(self, title: str, priority: str = "Low", due_date: Optional[date] = None) -> Task:
        tid = self.next_id
        self.next_id += 1
        t = Task(id=tid, title=title.strip(), priority=priority, due_date=due_date)
        self.task_list.append(t)
        self.save()
        return t

    def find(self, task_id: int) -> Optional[Task]:
        for t in self.task_list:
            if t.id == task_id:
                return t
        return None

    def update(self, task_id: int, title: Optional[str] = None,
               priority: Optional[str] = None, due_date: Optional[date] = None,
               status: Optional[str] = None) -> bool:
        t = self.find(task_id)
        if not t:
            return False
        changed = False
        if title is not None and title.strip():
            t.title = title.strip(); changed = True
        if priority is not None and priority in PRIORITY_OPTIONS:
            t.priority = priority; changed = True
        if due_date is not None:
            t.due_date = due_date; changed = True
        if status is not None and status in STATUS_OPTIONS:
            t.status = status; changed = True
        if changed:
            t.update_timestamp()
            self.save()
        return changed

    def mark_complete(self, task_id: int) -> bool:
        t = self.find(task_id)
        if not t:
            return False
        if t.status != "Completed":
            t.status = "Completed"
            t.update_timestamp()
            self.save()
        return True

    def delete(self, task_id: int) -> bool:
        t = self.find(task_id)
        if not t:
            return False
        self.task_list.remove(t)
        self.save()
        return True

    # --- filtering / searching / sorting ---
    def search(self, keyword: str) -> List[Task]:
        kw = keyword.lower().strip()
        return [t for t in self.task_list if kw in t.title.lower()]

    def filter_by_status(self, status: str) -> List[Task]:
        return [t for t in self.task_list if t.status.lower() == status.lower()]

    def filter_due_today(self) -> List[Task]:
        today = date.today()
        return [t for t in self.task_list if t.due_date == today]

    def filter_due_week(self, days: int = 7) -> List[Task]:
        today = date.today()
        end = today + timedelta(days=days)
        return [t for t in self.task_list if t.due_date and today <= t.due_date <= end]

    def sort_tasks(self, tasks: Optional[List[Task]] = None, by: str = "due_date", reverse: bool = False) -> List[Task]:
        tasks = tasks if tasks is not None else list(self.task_list)
        keyfunc = None
        if by == "priority":
            order = {"High": 0, "Medium": 1, "Low": 2}
            keyfunc = lambda t: order.get(t.priority, 99)
        elif by == "due_date":
            # None last
            keyfunc = lambda t: (t.due_date or date.max)
        elif by == "created_at":
            keyfunc = lambda t: datetime.fromisoformat(t.created_at)
        else:
            keyfunc = lambda t: t.id
        return sorted(tasks, key=keyfunc, reverse=reverse)
