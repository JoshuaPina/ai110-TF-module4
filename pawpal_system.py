"""Core logic layer for the PawPal+ backend.

This file defines the MVP class skeleton from uml_v2.0.0.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta


@dataclass
class Task:
    task_id: str
    title: str
    category: str
    duration_minutes: int
    priority: int
    is_recurring: bool = False
    is_completed: bool = False
    time: str = "09:00"
    frequency: str = "once"
    due_date: date = field(default_factory=date.today)

    def __post_init__(self) -> None:
        """Validate core task fields so downstream scheduling can assume sane values."""
        self.task_id = self.task_id.strip()
        self.title = self.title.strip()
        self.category = self.category.strip()

        if not self.task_id:
            raise ValueError("task_id cannot be empty")
        if not self.title:
            raise ValueError("title cannot be empty")
        if not self.category:
            raise ValueError("category cannot be empty")
        if self.duration_minutes <= 0:
            raise ValueError("duration_minutes must be greater than 0")
        if self.priority < 1:
            raise ValueError("priority must be at least 1")

        self.time = self.time.strip()
        if not self.time:
            raise ValueError("time cannot be empty")
        try:
            datetime.strptime(self.time, "%H:%M")
        except ValueError as error:
            raise ValueError("time must be in HH:MM 24-hour format") from error

        allowed_frequencies = {"once", "daily", "weekly"}
        self.frequency = self.frequency.strip().lower()
        if self.is_recurring and self.frequency == "once":
            self.frequency = "daily"
        if self.frequency not in allowed_frequencies:
            raise ValueError("frequency must be one of: once, daily, weekly")

    def mark_completed(self) -> None:
        """Mark this task as completed for the current day."""
        self.is_completed = True

    def reset_for_new_day(self) -> None:
        """Reset completion state for recurring tasks on a new day."""
        if self.is_recurring:
            self.is_completed = False

    def next_due_date(self, from_date: date | None = None) -> date | None:
        """Return the next due date for recurring tasks, if applicable."""
        anchor = from_date or self.due_date
        if self.frequency == "daily":
            return anchor + timedelta(days=1)
        if self.frequency == "weekly":
            return anchor + timedelta(weeks=1)
        return None

    def is_due_on(self, target_date: date) -> bool:
        """Check if the task should appear in plans for target_date."""
        return self.due_date <= target_date and not self.is_completed


@dataclass
class Pet:
    pet_id: str
    name: str
    species: str
    age: int
    tasks: list[Task] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Normalize and validate pet fields after initialization."""
        self.pet_id = self.pet_id.strip()
        self.name = self.name.strip()
        self.species = self.species.strip()

        if not self.pet_id:
            raise ValueError("pet_id cannot be empty")
        if not self.name:
            raise ValueError("name cannot be empty")
        if not self.species:
            raise ValueError("species cannot be empty")
        if self.age < 0:
            raise ValueError("age cannot be negative")

    def add_task(self, task: Task) -> None:
        """Attach a task to this pet."""
        if any(existing.task_id == task.task_id for existing in self.tasks):
            raise ValueError(f"Task with id '{task.task_id}' already exists for pet '{self.name}'.")
        self.tasks.append(task)

    def remove_task(self, task_id: str) -> bool:
        """Remove a task by ID. Returns True if removed, else False."""
        for index, task in enumerate(self.tasks):
            if task.task_id == task_id:
                self.tasks.pop(index)
                return True
        return False

    def list_tasks(self) -> list[Task]:
        """Return all tasks currently associated with this pet."""
        return list(self.tasks)


class Owner:
    def __init__(
        self,
        owner_id: str,
        name: str,
        daily_available_minutes: int,
        preferred_time_of_day: str,
    ) -> None:
        """Initialize owner profile and scheduling preferences."""
        owner_id = owner_id.strip()
        name = name.strip()
        preferred_time_of_day = preferred_time_of_day.strip()

        if not owner_id:
            raise ValueError("owner_id cannot be empty")
        if not name:
            raise ValueError("name cannot be empty")
        if daily_available_minutes < 0:
            raise ValueError("daily_available_minutes cannot be negative")
        if not preferred_time_of_day:
            raise ValueError("preferred_time_of_day cannot be empty")

        self.owner_id = owner_id
        self.name = name
        self.daily_available_minutes = daily_available_minutes
        self.preferred_time_of_day = preferred_time_of_day
        self.pets: list[Pet] = []

    def add_pet(self, pet: Pet) -> None:
        """Attach a pet profile to this owner."""
        if any(existing.pet_id == pet.pet_id for existing in self.pets):
            raise ValueError(f"Pet with id '{pet.pet_id}' already exists for owner '{self.name}'.")
        self.pets.append(pet)

    def update_preferences(
        self,
        daily_available_minutes: int,
        preferred_time_of_day: str,
    ) -> None:
        """Update scheduling preferences used by the planner."""
        preferred_time_of_day = preferred_time_of_day.strip()
        if daily_available_minutes < 0:
            raise ValueError("daily_available_minutes cannot be negative")
        if not preferred_time_of_day:
            raise ValueError("preferred_time_of_day cannot be empty")

        self.daily_available_minutes = daily_available_minutes
        self.preferred_time_of_day = preferred_time_of_day

    def get_all_tasks(self) -> list[Task]:
        """Gather all tasks across every pet for this owner."""
        all_tasks: list[Task] = []
        for pet in self.pets:
            all_tasks.extend(pet.list_tasks())
        return all_tasks


class Scheduler:
    def filter_tasks(
        self,
        owner: Owner,
        is_completed: bool | None = None,
        pet_name: str | None = None,
    ) -> list[Task]:
        """Filter tasks by completion status and/or pet name."""
        filtered_tasks: list[Task] = []
        name_filter = pet_name.strip().lower() if pet_name else None

        for pet in owner.pets:
            if name_filter and pet.name.lower() != name_filter:
                continue
            for task in pet.list_tasks():
                if is_completed is not None and task.is_completed != is_completed:
                    continue
                filtered_tasks.append(task)

        return filtered_tasks

    def sort_by_time(self, tasks: list[Task]) -> list[Task]:
        """Sort tasks by due date then HH:MM time."""
        return sorted(tasks, key=lambda task: (task.due_date, task.time, -task.priority, task.title.lower()))

    def generate_daily_plan(self, owner: Owner) -> list[Task]:
        """Generate a prioritized plan within the owner's time budget."""
        today = date.today()
        eligible_tasks = [task for task in self.filter_tasks(owner, is_completed=False) if task.is_due_on(today)]
        priority_sorted = self.sort_by_priority(eligible_tasks)
        selected_tasks = self.fit_to_time_budget(priority_sorted, owner.daily_available_minutes)
        return self.sort_by_time(selected_tasks)

    def sort_by_priority(self, tasks: list[Task]) -> list[Task]:
        """Sort tasks by priority (high to low), then shorter tasks first for better fit."""
        return sorted(tasks, key=lambda task: (-task.priority, task.duration_minutes, task.title.lower()))

    def fit_to_time_budget(self, tasks: list[Task], minutes: int) -> list[Task]:
        """Select tasks that fit in the available minutes using greedy inclusion."""
        if minutes <= 0:
            return []

        selected_tasks: list[Task] = []
        remaining_minutes = minutes

        for task in tasks:
            if task.is_completed:
                continue
            if task.duration_minutes <= remaining_minutes:
                selected_tasks.append(task)
                remaining_minutes -= task.duration_minutes

        return selected_tasks

    def mark_task_complete(
        self,
        owner: Owner,
        task_id: str,
        completed_on: date | None = None,
    ) -> Task | None:
        """Mark a task complete and create the next recurring instance when needed."""
        completion_date = completed_on or date.today()

        for pet in owner.pets:
            for task in pet.tasks:
                if task.task_id != task_id:
                    continue

                task.mark_completed()

                next_date = task.next_due_date(completion_date)
                if next_date is None:
                    return task

                new_task_id = f"{task.task_id}-next-{next_date.isoformat()}"
                next_task = Task(
                    task_id=new_task_id,
                    title=task.title,
                    category=task.category,
                    duration_minutes=task.duration_minutes,
                    priority=task.priority,
                    is_recurring=task.is_recurring,
                    is_completed=False,
                    time=task.time,
                    frequency=task.frequency,
                    due_date=next_date,
                )
                pet.add_task(next_task)
                return task

        return None

    def detect_conflicts(self, tasks: list[Task]) -> list[str]:
        """Return warnings for tasks with exact same due date and start time."""
        warnings: list[str] = []
        seen_slots: dict[tuple[date, str], Task] = {}

        for task in self.sort_by_time(tasks):
            slot = (task.due_date, task.time)
            if slot in seen_slots:
                other = seen_slots[slot]
                warnings.append(
                    f"Conflict warning: '{task.title}' and '{other.title}' are both scheduled at "
                    f"{task.time} on {task.due_date.isoformat()}."
                )
            else:
                seen_slots[slot] = task

        return warnings

    def explain_plan(self, selected_tasks: list[Task], skipped_tasks: list[Task]) -> str:
        """Return a brief explanation of why tasks were selected or skipped."""
        selected_names = ", ".join(task.title for task in selected_tasks) or "none"
        skipped_names = ", ".join(task.title for task in skipped_tasks) or "none"
        selected_minutes = sum(task.duration_minutes for task in selected_tasks)
        skipped_minutes = sum(task.duration_minutes for task in skipped_tasks)
        return (
            f"Selected tasks based on priority and available time ({selected_minutes} minutes total): "
            f"{selected_names}. "
            f"Skipped tasks due to lower priority or time constraints ({skipped_minutes} minutes total): "
            f"{skipped_names}."
        )
