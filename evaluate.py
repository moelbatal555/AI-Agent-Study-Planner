import asyncio

from agent import build_agent, run

CASES = [
    ("What is the difference between short-term and long-term memory in agents?", "search_lectures"),
    ("How many study hours do I have from 2027-01-01 to 2027-01-10 at 3 hours a day?", "calculate_study_time"),
    ("Plan my study: AI exam 2027-01-15 needs 12 hours, I have 2 hours a day from 2027-01-02.", "make_study_plan"),
    ("Add a task: finish the report for AIM414, due 2027-01-20.", "add_task"),
    ("Show me my tasks.", "list_tasks"),
]


async def main(agent):
    passed = 0
    for number, (question, expected) in enumerate(CASES):
        answer, steps = await run(agent, question, f"eval-{number}")
        ok = any(s.startswith(f"Action: {expected}(") for s in steps)
        passed += ok
        print("PASS" if ok else "FAIL", expected, "|", answer[:100].replace("\n", " "))
    print(f"{passed}/{len(CASES)} used the expected tool")


if __name__ == "__main__":
    asyncio.run(main(build_agent()))
