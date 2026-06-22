"""Temporary terminal demo for validating PawPal scheduling logic."""

from datetime import date

from pawpal_system import Owner, Pet, Scheduler, Task

try:
    from tabulate import tabulate
except ImportError:  # pragma: no cover - optional fallback for environments without tabulate
    tabulate = None


def category_emoji(category: str) -> str:
    mapping = {
        "exercise": "🚶",
        "feeding": "🍽️",
        "health": "💊",
        "hygiene": "🧼",
        "grooming": "✂️",
        "enrichment": "🧩",
    }
    return mapping.get(category.strip().lower(), "📌")


def status_icon(task: Task) -> str:
    if task.is_completed:
        return "✅"
    if task.due_date < date.today():
        return "🔴"
    return "🟡"


def print_table(headers: list[str], rows: list[list[object]]) -> None:
    if tabulate:
        print(tabulate(rows, headers=headers, tablefmt="rounded_grid"))
        return

    # Fallback to plain formatting if tabulate is unavailable.
    print(" | ".join(headers))
    print("-" * (sum(len(header) for header in headers) + 3 * (len(headers) - 1)))
    for row in rows:
        print(" | ".join(str(cell) for cell in row))


def main() -> None:
    owner = Owner(
        owner_id="owner-001",
        name="Jordan",
        daily_available_minutes=50,
        preferred_time_of_day="morning",
    )

    dog = Pet(pet_id="pet-001", name="Mochi", species="dog", age=3)
    cat = Pet(pet_id="pet-002", name="Nori", species="cat", age=5)

    dog.add_task(
        Task(
            task_id="task-001",
            title="Morning Walk",
            category="exercise",
            duration_minutes=20,
            priority=5,
            is_recurring=True,
            time="08:30",
            frequency="daily",
        )
    )
    dog.add_task(
        Task(
            task_id="task-002",
            title="Breakfast",
            category="feeding",
            duration_minutes=10,
            priority=4,
            is_recurring=True,
            time="07:45",
            frequency="daily",
        )
    )
    dog.add_task(
        Task(
            task_id="task-004",
            title="Medication",
            category="health",
            duration_minutes=5,
            priority=5,
            is_recurring=True,
            time="08:30",
            frequency="daily",
        )
    )
    cat.add_task(
        Task(
            task_id="task-003",
            title="Litter Box Cleaning",
            category="hygiene",
            duration_minutes=15,
            priority=3,
            is_recurring=True,
            time="09:15",
            frequency="weekly",
        )
    )

    owner.add_pet(dog)
    owner.add_pet(cat)

    scheduler = Scheduler()
    all_tasks = owner.get_all_tasks()

    print("All Tasks (Input Order)")
    print("-" * 24)
    print_table(
        ["Pet", "Time", "Category", "Task", "Status"],
        [
            [
                "Mochi" if task in dog.tasks else "Nori",
                task.time,
                f"{category_emoji(task.category)} {task.category}",
                task.title,
                status_icon(task),
            ]
            for task in all_tasks
        ],
    )

    print()
    print("All Tasks (Sorted By Time)")
    print("-" * 27)
    print_table(
        ["Time", "Task", "Priority", "Category"],
        [
            [
                task.time,
                task.title,
                task.priority,
                f"{category_emoji(task.category)} {task.category}",
            ]
            for task in scheduler.sort_by_time(all_tasks)
        ],
    )

    print()
    print("Mochi Incomplete Tasks (Filter)")
    print("-" * 31)
    filtered = scheduler.filter_tasks(owner, is_completed=False, pet_name="Mochi")
    print_table(
        ["Time", "Task", "Priority", "Status"],
        [[task.time, task.title, task.priority, status_icon(task)] for task in filtered],
    )

    print()
    print("Recurring Task Demo")
    print("-" * 19)
    completed = scheduler.mark_task_complete(owner, "task-001", completed_on=date.today())
    if completed is not None:
        print(f"Completed: {completed.title}")
        spawned_tasks = [task for task in dog.list_tasks() if task.task_id.startswith("task-001-next-")]
        if spawned_tasks:
            newest = scheduler.sort_by_time(spawned_tasks)[-1]
            print(f"Spawned next occurrence on {newest.due_date.isoformat()} at {newest.time}")

    print()
    print("Conflict Warnings")
    print("-" * 17)
    warnings = scheduler.detect_conflicts(owner.get_all_tasks())
    if warnings:
        for warning in warnings:
            print(f"- {warning}")
    else:
        print("- No conflicts detected")

    print()
    todays_tasks = scheduler.generate_daily_plan(owner)
    selected_ids = {task.task_id for task in todays_tasks}
    todays_eligible = [task for task in owner.get_all_tasks() if task.is_due_on(date.today()) and not task.is_completed]
    skipped_tasks = [task for task in todays_eligible if task.task_id not in selected_ids]

    print("Today's Schedule")
    print("-" * 16)
    print_table(
        ["#", "Time", "Task", "Category", "Minutes", "Priority", "Status"],
        [
            [
                index,
                task.time,
                task.title,
                f"{category_emoji(task.category)} {task.category}",
                task.duration_minutes,
                task.priority,
                status_icon(task),
            ]
            for index, task in enumerate(todays_tasks, start=1)
        ],
    )

    if not todays_tasks:
        print("No tasks fit within today's time budget.")

    print()
    print(scheduler.explain_plan(todays_tasks, skipped_tasks))


if __name__ == "__main__":
    main()
