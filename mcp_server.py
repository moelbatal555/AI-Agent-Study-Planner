from datetime import date

from mcp.server.fastmcp import FastMCP

import planner

server = FastMCP("study-planner")


@server.tool()
def calculate_study_time(start: date, deadline: date, hours_per_day: float, days_off: list[str] = []) -> dict:
    """Count study days and total available hours between two dates. days_off are weekday names."""
    return planner.available_hours(start, deadline, hours_per_day, days_off)


@server.tool()
def make_study_plan(subjects: list[planner.Subject], hours_per_day: float, start: date, days_off: list[str] = []) -> dict:
    """Build a day by day study plan, earliest deadline first. days_off are weekday names."""
    return planner.build_plan(subjects, hours_per_day, start, days_off).model_dump(mode="json")


if __name__ == "__main__":
    server.run(transport="stdio")
