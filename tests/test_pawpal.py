from datetime import date, timedelta

from pawpal_system import Owner, Pet, Scheduler, Task


def test_task_completion_changes_status() -> None:
    task = Task(
        task_id="task-1",
        title="Evening Walk",
        category="exercise",
        duration_minutes=30,
        priority=3,
    )

    assert task.is_completed is False
    task.mark_completed()
    assert task.is_completed is True


def test_adding_task_increases_pet_task_count() -> None:
    pet = Pet(pet_id="pet-1", name="Mochi", species="dog", age=2)
    task = Task(
        task_id="task-2",
        title="Breakfast",
        category="feeding",
        duration_minutes=10,
        priority=5,
    )

    before_count = len(pet.list_tasks())
    pet.add_task(task)
    after_count = len(pet.list_tasks())

    assert after_count == before_count + 1


def test_sort_by_time_orders_hhmm_values() -> None:
    scheduler = Scheduler()
    tasks = [
        Task("a", "Late Walk", "exercise", 15, 2, time="18:00"),
        Task("b", "Breakfast", "feeding", 10, 4, time="07:30"),
        Task("c", "Noon Check", "health", 5, 3, time="12:00"),
    ]

    sorted_tasks = scheduler.sort_by_time(tasks)

    assert [task.task_id for task in sorted_tasks] == ["b", "c", "a"]


def test_filter_tasks_by_pet_and_status() -> None:
    scheduler = Scheduler()
    owner = Owner("owner-1", "Sam", 60, "morning")
    dog = Pet("pet-1", "Mochi", "dog", 3)
    cat = Pet("pet-2", "Nori", "cat", 5)

    dog_task = Task("t-dog", "Dog Walk", "exercise", 20, 5)
    cat_task = Task("t-cat", "Cat Feed", "feeding", 10, 4)
    cat_task.mark_completed()

    dog.add_task(dog_task)
    cat.add_task(cat_task)
    owner.add_pet(dog)
    owner.add_pet(cat)

    filtered = scheduler.filter_tasks(owner, is_completed=False, pet_name="Mochi")

    assert [task.task_id for task in filtered] == ["t-dog"]


def test_mark_task_complete_creates_next_daily_instance() -> None:
    scheduler = Scheduler()
    owner = Owner("owner-1", "Sam", 60, "morning")
    pet = Pet("pet-1", "Mochi", "dog", 3)

    task = Task(
        task_id="daily-walk",
        title="Daily Walk",
        category="exercise",
        duration_minutes=20,
        priority=5,
        is_recurring=True,
        frequency="daily",
        due_date=date(2026, 3, 31),
        time="08:00",
    )
    pet.add_task(task)
    owner.add_pet(pet)

    scheduler.mark_task_complete(owner, "daily-walk", completed_on=date(2026, 3, 31))

    all_tasks = pet.list_tasks()
    next_tasks = [item for item in all_tasks if item.task_id.startswith("daily-walk-next-")]

    assert task.is_completed is True
    assert len(next_tasks) == 1
    assert next_tasks[0].due_date == date(2026, 4, 1)
    assert next_tasks[0].time == "08:00"


def test_mark_task_complete_creates_next_weekly_instance() -> None:
    scheduler = Scheduler()
    owner = Owner("owner-1", "Sam", 60, "morning")
    pet = Pet("pet-1", "Nori", "cat", 5)

    task = Task(
        task_id="weekly-clean",
        title="Weekly Grooming",
        category="grooming",
        duration_minutes=30,
        priority=3,
        is_recurring=True,
        frequency="weekly",
        due_date=date(2026, 3, 31),
        time="10:30",
    )
    pet.add_task(task)
    owner.add_pet(pet)

    scheduler.mark_task_complete(owner, "weekly-clean", completed_on=date(2026, 3, 31))
    spawned = [item for item in pet.list_tasks() if item.task_id.startswith("weekly-clean-next-")]

    assert len(spawned) == 1
    assert spawned[0].due_date == date(2026, 3, 31) + timedelta(weeks=1)


def test_detect_conflicts_returns_warning_for_matching_time_slots() -> None:
    scheduler = Scheduler()
    tasks = [
        Task("a", "Morning Walk", "exercise", 20, 5, time="08:00", due_date=date(2026, 3, 31)),
        Task("b", "Medication", "health", 5, 4, time="08:00", due_date=date(2026, 3, 31)),
        Task("c", "Lunch", "feeding", 10, 3, time="12:00", due_date=date(2026, 3, 31)),
    ]

    warnings = scheduler.detect_conflicts(tasks)

    assert len(warnings) == 1
    assert "Conflict warning" in warnings[0]


def test_generate_daily_plan_only_includes_due_incomplete_tasks() -> None:
    scheduler = Scheduler()
    owner = Owner("owner-1", "Sam", 60, "morning")
    pet = Pet("pet-1", "Mochi", "dog", 3)

    today = date.today()
    due_today = Task("today", "Today Task", "care", 20, 5, due_date=today, time="08:30")
    future_task = Task("future", "Future Task", "care", 20, 5, due_date=today + timedelta(days=2), time="08:00")
    completed_task = Task("done", "Done Task", "care", 10, 5, due_date=today, time="07:00", is_completed=True)

    pet.add_task(due_today)
    pet.add_task(future_task)
    pet.add_task(completed_task)
    owner.add_pet(pet)

    selected = scheduler.generate_daily_plan(owner)

    assert [task.task_id for task in selected] == ["today"]
