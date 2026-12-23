from datetime import date

from langchain_core.tools import tool
from pydantic import Field

import db
import rag


@tool
def search_lectures(query: str) -> str:
    """Search the uploaded lecture notes. Use for any question about course content. If the student names a file, include that name in the query."""
    return rag.search(query)


@tool
def list_tasks() -> list[dict]:
    """List all study tasks with their ids, deadlines and status."""
    return db.rows("SELECT * FROM tasks ORDER BY deadline") or [{"message": "No tasks yet."}]


@tool
def add_task(title: str, subject: str, deadline: date) -> str:
    """Queue a new task for the student to approve. Deadline is YYYY-MM-DD."""
    if deadline < date.today():
        return "Error: that deadline is in the past."
    return db.queue("add", {"title": title, "subject": subject, "deadline": deadline.isoformat()})


def change_task(action, task_id):
    if not db.rows("SELECT id FROM tasks WHERE id=?", (task_id,)):
        return f"Error: there is no task with id {task_id}."
    return db.queue(action, {"task_id": task_id})


@tool
def complete_task(task_id: int = Field(gt=0)) -> str:
    """Queue marking a task as done, for the student to approve."""
    return change_task("complete", task_id)


@tool
def delete_task(task_id: int = Field(gt=0)) -> str:
    """Queue deleting a task, for the student to approve."""
    return change_task("delete", task_id)


LOCAL_TOOLS = [search_lectures, list_tasks, add_task, complete_task, delete_task]
