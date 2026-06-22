classDiagram
    class Owner {
        +String name
        +int available_minutes_per_day
        +String preferences
        +update_profile(name, preferences)
        +set_time_budget(minutes)
        +set_preferences(preferences)
    }

    class Pet {
        +String name
        +String species
        +int age
        +float weight
        +String notes
        +update_info(name, species, age, weight, notes)
        +care_profile_summary()
    }

    class CareTask {
        +String id
        +String title
        +String category
        +int duration_minutes
        +int priority
        +bool is_required
        +String preferred_time_window
        +String recurrence
        +validate()
        +mark_completed()
        +estimate_impact()
    }

    class TaskManager {
        +List~CareTask~ tasks
        +String last_updated
        +add_task(task)
        +edit_task(task_id, updates)
        +remove_task(task_id)
        +list_tasks()
        +get_required_tasks()
    }

    Owner "1" --> "1" Pet : cares_for
    Owner "1" --> "1" TaskManager : manages
    TaskManager "1" o-- "0..*" CareTask : contains
    Pet "1" --> "0..*" CareTask : needs