# taskman/cli.py
import sys
from datetime import datetime
from typing import Optional
from .manager import TaskManager, PRIORITY_OPTIONS, STATUS_OPTIONS
from .task import DATE_FMT
from .task import Task
from datetime import datetime as dt

def parse_date(s: str):
    s = s.strip()
    if not s:
        return None
    try:
        return datetime.strptime(s, DATE_FMT).date()
    except Exception:
        return None

def print_table(tasks):
    if not tasks:
        print("\nNo tasks.\n")
        return
    headers = ["ID", "Title", "Priority", "Due", "Status", "Created", "Updated"]
    rows = []
    for t in tasks:
        rows.append([
            str(t.id),
            t.title,
            t.priority,
            t.due_date.strftime(DATE_FMT) if t.due_date else "-",
            t.status,
            t.created_at,
            t.updated_at,
        ])
    widths = [max(len(r[i]) for r in ([headers] + rows)) for i in range(len(headers))]
    header_line = " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers)))
    sep = "-+-".join("-" * widths[i] for i in range(len(headers)))
    print()
    print(header_line)
    print(sep)
    for r in rows:
        print(" | ".join(r[i].ljust(widths[i]) for i in range(len(headers))))
    print()

def menu():
    print("""
=== Task Manager ===
1) Add task
2) View all
3) Search by keyword
4) Filter by status
5) Due: Today / This week
6) Update task
7) Mark complete
8) Delete task
9) Save
0) Exit
""")

def prompt_priority(default="Low"):
    while True:
        v = input(f"Priority (Low/Medium/High) [{default}]: ").strip()
        if v == "":
            return default
        v = v.capitalize()
        if v in PRIORITY_OPTIONS:
            return v
        print("Invalid priority.")

def prompt_status(default="Pending"):
    while True:
        v = input(f"Status (Pending/Completed) [{default}]: ").strip()
        if v == "":
            return default
        v = v.capitalize()
        if v in STATUS_OPTIONS:
            return v
        print("Invalid status.")

def main(argv=None):
    tm = TaskManager()
    while True:
        menu()
        cmd = input("Choose: ").strip()
        if cmd == "1":
            title = input("Title: ").strip()
            if not title:
                print("Title required.")
                continue
            pr = prompt_priority()
            d = input("Due date YYYY-MM-DD (blank none): ").strip()
            dd = parse_date(d)
            if d and dd is None:
                print("Invalid date.")
                continue
            t = tm.add_task(title=title, priority=pr, due_date=dd)
            print(f"Added task {t.id}.")

        elif cmd == "2":
            by = input("Sort by (due_date/priority/created_at) [due_date]: ").strip() or "due_date"
            tasks = tm.sort_tasks(by=by)
            print_table(tasks)

        elif cmd == "3":
            kw = input("Keyword: ").strip()
            results = tm.search(kw)
            print_table(results)

        elif cmd == "4":
            s = input("Status (Pending/Completed) [Pending]: ").strip() or "Pending"
            if s.capitalize() not in STATUS_OPTIONS:
                print("Invalid status.")
                continue
            results = tm.filter_by_status(s)
            print_table(results)

        elif cmd == "5":
            sub = input("a) Today  b) This week\nChoose: ").strip().lower()
            if sub == "a":
                res = tm.filter_due_today()
                print_table(res)
            elif sub == "b":
                res = tm.filter_due_week()
                print_table(res)
            else:
                print("Invalid.")

        elif cmd == "6":
            try:
                tid = int(input("Task ID to update: ").strip())
            except ValueError:
                print("Invalid ID.")
                continue
            t = tm.find(tid)
            if not t:
                print("Not found.")
                continue
            print(f"Current title: {t.title}")
            new_title = input("New title (blank keep): ").strip() or None
            new_pr = input(f"New priority (Low/Medium/High) [{t.priority}]: ").strip() or None
            if new_pr is not None:
                new_pr = new_pr.capitalize()
                if new_pr not in PRIORITY_OPTIONS:
                    print("Invalid priority.")
                    continue
            new_due = input(f"New due date YYYY-MM-DD (blank keep/remove): ").strip()
            if new_due == "":
                new_due_date = None if t.due_date is None else t.due_date
            elif new_due == "-":
                new_due_date = None
            else:
                parsed = parse_date(new_due)
                if parsed is None:
                    print("Invalid date.")
                    continue
                new_due_date = parsed
            new_status = input(f"New status (Pending/Completed) [{t.status}]: ").strip() or None
            if new_status is not None:
                new_status = new_status.capitalize()
                if new_status not in STATUS_OPTIONS:
                    print("Invalid status.")
                    continue
            changed = tm.update(tid, title=new_title, priority=new_pr, due_date=new_due_date, status=new_status)
            print("Updated." if changed else "No changes made / failed.")

        elif cmd == "7":
            try:
                tid = int(input("Task ID to mark complete: ").strip())
            except ValueError:
                print("Invalid ID.")
                continue
            ok = tm.mark_complete(tid)
            print("Marked complete." if ok else "Not found.")

        elif cmd == "8":
            try:
                tid = int(input("Task ID to delete: ").strip())
            except ValueError:
                print("Invalid ID.")
                continue
            confirm = input("Type 'yes' to confirm deletion: ").strip().lower()
            if confirm != "yes":
                print("Cancelled.")
                continue
            ok = tm.delete(tid)
            print("Deleted." if ok else "Not found.")

        elif cmd == "9":
            tm.save()
            print("Saved.")

        elif cmd == "0":
            tm.save()
            print("Goodbye.")
            break

        else:
            print("Unknown option.")
