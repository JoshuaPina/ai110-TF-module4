# PawPal+ UML v2.0.0

This version uses exactly four classes for Phase 1 MVP design:
- Owner
- Pet
- Task
- Scheduler

```mermaid
classDiagram
    class Owner {
        +str owner_id
        +str name
        +int daily_available_minutes
        +str preferred_time_of_day
        +add_pet(pet: Pet)
        +update_preferences(daily_available_minutes: int, preferred_time_of_day: str)
        +get_all_tasks() list~Task~
    }

    class Pet {
        +str pet_id
        +str name
        +str species
        +int age
        +list~Task~ tasks
        +add_task(task: Task)
        +remove_task(task_id: str)
        +list_tasks() list~Task~
    }

    class Task {
        +str task_id
        +str title
        +str category
        +int duration_minutes
        +int priority
        +bool is_recurring
        +bool is_completed
        +str time
        +str frequency
        +date due_date
        +mark_completed()
        +reset_for_new_day()
        +next_due_date(from_date: date) date|None
        +is_due_on(target_date: date) bool
    }

    class Scheduler {
        +filter_tasks(owner: Owner, is_completed: bool|None, pet_name: str|None) list~Task~
        +sort_by_time(tasks: list~Task~) list~Task~
        +generate_daily_plan(owner: Owner) list~Task~
        +sort_by_priority(tasks: list~Task~) list~Task~
        +fit_to_time_budget(tasks: list~Task~, minutes: int) list~Task~
        +mark_task_complete(owner: Owner, task_id: str, completed_on: date|None) Task|None
        +detect_conflicts(tasks: list~Task~) list~str~
        +explain_plan(selected_tasks: list~Task~, skipped_tasks: list~Task~) str
    }

    Owner "1" o-- "1..*" Pet : owns
    Pet "1" o-- "0..*" Task : has_tasks
    Scheduler ..> Owner : reads_constraints
    Scheduler ..> Pet : reads_pet_tasks
    Scheduler ..> Task : filters_sorts_schedules
```

## Relationship decisions

- Owner owns one or more pets.
- Pet owns zero or more tasks.
- Scheduler computes plans from existing Owner, Pet, and Task data.
- Scheduler does not own tasks, which avoids dual ownership in the model.
- Task now tracks `time`, `frequency`, and `due_date` to support chronological planning and recurrence.
- Scheduler now supports filtering, chronological sorting, recurring completion handling, and conflict warnings.
