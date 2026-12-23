from datetime import date, timedelta

from pydantic import BaseModel, Field


class Subject(BaseModel):
    name: str = Field(min_length=1, description="Subject name")
    deadline: date = Field(description="Exam or due date, YYYY-MM-DD")
    hours_needed: float = Field(gt=0, le=200, description="Study hours still needed")


class Session(BaseModel):
    day: date
    subject: str
    hours: float


class StudyPlan(BaseModel):
    sessions: list[Session]
    unscheduled_hours: dict[str, float]


def available_hours(start: date, end: date, hours_per_day: float, days_off: list[str]):
    if end <= start:
        raise ValueError("The deadline must be after the start date.")
    if not 0 < hours_per_day <= 16:
        raise ValueError("Hours per day must be between 0 and 16.")
    off = {d.strip().lower() for d in days_off}
    days = [start + timedelta(i) for i in range((end - start).days)]
    study_days = [d for d in days if d.strftime("%A").lower() not in off]
    return {"study_days": len(study_days), "total_hours": len(study_days) * hours_per_day}


def build_plan(subjects: list[Subject], hours_per_day: float, start: date, days_off: list[str]) -> StudyPlan:
    if not subjects:
        raise ValueError("Give at least one subject.")
    available_hours(start, max(s.deadline for s in subjects), hours_per_day, days_off)
    off = {d.strip().lower() for d in days_off}
    queue = sorted(subjects, key=lambda s: s.deadline)
    left = [s.hours_needed for s in queue]
    sessions, day = [], start
    while day < queue[-1].deadline:
        free = 0 if day.strftime("%A").lower() in off else hours_per_day
        for i, subject in enumerate(queue):
            if free <= 0:
                break
            if day >= subject.deadline or left[i] <= 0:
                continue
            block = min(2, free, left[i])
            sessions.append(Session(day=day, subject=subject.name, hours=block))
            left[i] -= block
            free -= block
        day += timedelta(1)
    missing = {s.name: round(h, 2) for s, h in zip(queue, left) if h > 0}
    return StudyPlan(sessions=sessions, unscheduled_hours=missing)
