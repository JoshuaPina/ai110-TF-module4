import streamlit as st
from datetime import date, time

from pawpal_system import Owner, Pet, Scheduler, Task

st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="centered")

st.title("🐾 PawPal+")

st.markdown(
    """
Plan pet care with smarter scheduling.

Use this dashboard to manage pets, create tasks, sort and filter your schedule,
and catch time conflicts before they become stressful.
"""
)


def pet_name_for_task(owner_obj: Owner, task_obj: Task) -> str:
    """Resolve the pet name for a task object."""
    for pet_item in owner_obj.pets:
        for candidate in pet_item.tasks:
            if candidate is task_obj:
                return pet_item.name
    return "Unknown"


def category_emoji(category: str) -> str:
    """Map task categories to friendly emoji labels."""
    mapping = {
        "exercise": "🚶 Exercise",
        "feeding": "🍽️ Feeding",
        "health": "💊 Health",
        "hygiene": "🧼 Hygiene",
        "grooming": "✂️ Grooming",
        "enrichment": "🧩 Enrichment",
    }
    return mapping.get(category.strip().lower(), f"📌 {category.title()}")


def task_status_label(task: Task) -> str:
    """Return a clear status indicator for display tables."""
    if task.is_completed:
        return "✅ Completed"
    if task.due_date < date.today():
        return "🔴 Overdue"
    return "🟡 Pending"

if "owner" not in st.session_state:
    st.session_state.owner = Owner(
        owner_id="owner-001",
        name="Jordan",
        daily_available_minutes=60,
        preferred_time_of_day="morning",
    )

if "scheduler" not in st.session_state:
    st.session_state.scheduler = Scheduler()

with st.expander("How PawPal+ helps", expanded=False):
    st.markdown(
        """
**PawPal+** is a pet care planning assistant. It helps a pet owner plan care tasks
for their pet(s) based on constraints like time, priority, and preferences.

You will design and implement the scheduling logic and connect it to this Streamlit UI.
"""
    )

st.divider()

st.subheader("Owner Profile")
owner = st.session_state.owner

owner_col_1, owner_col_2 = st.columns(2)
with owner_col_1:
    owner_name = st.text_input("Owner name", value=owner.name)
    daily_minutes = st.number_input(
        "Daily available minutes",
        min_value=0,
        max_value=480,
        value=owner.daily_available_minutes,
    )
with owner_col_2:
    preferred_time = st.selectbox(
        "Preferred time of day",
        ["morning", "afternoon", "evening"],
        index=["morning", "afternoon", "evening"].index(owner.preferred_time_of_day)
        if owner.preferred_time_of_day in {"morning", "afternoon", "evening"}
        else 0,
    )
    st.caption("Tip: this preference can guide future scheduling enhancements.")

if st.button("Save owner preferences"):
    owner.name = owner_name.strip() or owner.name
    owner.update_preferences(int(daily_minutes), preferred_time)
    st.success("Owner profile updated.")

st.divider()

st.subheader("Add a Pet")
with st.form("add_pet_form"):
    pet_col_1, pet_col_2 = st.columns(2)
    with pet_col_1:
        pet_id = st.text_input("Pet ID", value=f"pet-{len(owner.pets) + 1:03d}")
        pet_name = st.text_input("Pet name", value="Mochi")
    with pet_col_2:
        pet_species = st.selectbox("Species", ["dog", "cat", "other"])
        pet_age = st.number_input("Age", min_value=0, max_value=40, value=2)
    add_pet_submitted = st.form_submit_button("Add pet")

if add_pet_submitted:
    try:
        owner.add_pet(
            Pet(
                pet_id=pet_id,
                name=pet_name,
                species=pet_species,
                age=int(pet_age),
            )
        )
        st.success(f"Added pet '{pet_name}'.")
    except ValueError as error:
        st.error(str(error))

if owner.pets:
    total_tasks = len(owner.get_all_tasks())
    completed_tasks = len([task for task in owner.get_all_tasks() if task.is_completed])
    overdue_tasks = len([task for task in owner.get_all_tasks() if task.due_date < date.today() and not task.is_completed])
    metric_col_1, metric_col_2, metric_col_3 = st.columns(3)
    metric_col_1.metric("Pets", len(owner.pets))
    metric_col_2.metric("Total tasks", total_tasks)
    metric_col_3.metric("Overdue", overdue_tasks)
    if completed_tasks > 0:
        st.caption(f"Completed tasks: {completed_tasks}")

    st.write("Current pets:")
    st.table(
        [
            {"pet_id": pet.pet_id, "name": pet.name, "species": pet.species, "age": pet.age}
            for pet in owner.pets
        ]
    )
else:
    st.info("No pets yet. Add one above.")

st.markdown("### Tasks")
st.caption("Add tasks directly to a selected pet.")

if owner.pets:
    pet_lookup = {f"{pet.name} ({pet.pet_id})": pet for pet in owner.pets}

    with st.form("add_task_form"):
        task_col_1, task_col_2 = st.columns(2)
        with task_col_1:
            selected_pet_label = st.selectbox("Select pet", list(pet_lookup.keys()))
            task_id = st.text_input("Task ID", value=f"task-{len(owner.get_all_tasks()) + 1:03d}")
            task_title = st.text_input("Task title", value="Morning walk")
            task_category = st.text_input("Category", value="exercise")
            task_duration = st.number_input("Duration (minutes)", min_value=1, max_value=240, value=20)
        with task_col_2:
            task_priority = st.number_input("Priority (higher = more important)", min_value=1, max_value=10, value=5)
            task_time = st.time_input("Start time", value=time(8, 0), step=900)
            due_date = st.date_input("Due date", value=date.today())
            is_recurring = st.checkbox("Recurring task", value=True)
            task_frequency = st.selectbox("Frequency", ["once", "daily", "weekly"], index=1)
        add_task_submitted = st.form_submit_button("Add task")

    if add_task_submitted:
        selected_pet = pet_lookup[selected_pet_label]
        try:
            selected_pet.add_task(
                Task(
                    task_id=task_id,
                    title=task_title,
                    category=task_category,
                    duration_minutes=int(task_duration),
                    priority=int(task_priority),
                    is_recurring=is_recurring,
                    time=task_time.strftime("%H:%M"),
                    frequency=task_frequency if is_recurring else "once",
                    due_date=due_date,
                )
            )
            st.success(f"Added task '{task_title}' to {selected_pet.name}.")
        except ValueError as error:
            st.error(str(error))

    all_tasks = owner.get_all_tasks()
    if all_tasks:
        tab_all, tab_smart, tab_conflicts = st.tabs(["All tasks", "Smart view", "Conflicts"])

        with tab_all:
            st.write("Current tasks")
            task_rows = []
            pet_name_by_id = {pet.pet_id: pet.name for pet in owner.pets}
            for pet in owner.pets:
                for task in pet.list_tasks():
                    task_rows.append(
                        {
                            "pet": pet_name_by_id[pet.pet_id],
                            "task_id": task.task_id,
                            "category": category_emoji(task.category),
                            "title": task.title,
                            "due_date": task.due_date.isoformat(),
                            "time": task.time,
                            "frequency": task.frequency,
                            "duration_minutes": task.duration_minutes,
                            "priority": task.priority,
                            "status": task_status_label(task),
                        }
                    )
            st.table(task_rows)

        with tab_smart:
            st.markdown("#### Filtered & Sorted")
            st.caption("Use this view to focus on one pet or status, always sorted chronologically.")
            scheduler = st.session_state.scheduler
            filter_col_1, filter_col_2 = st.columns(2)
            with filter_col_1:
                filter_pet = st.selectbox("Filter by pet", ["All pets"] + [pet.name for pet in owner.pets])
            with filter_col_2:
                status_filter = st.selectbox("Filter by status", ["All", "Incomplete", "Completed"])

            if status_filter == "All":
                completed_filter = None
            elif status_filter == "Incomplete":
                completed_filter = False
            else:
                completed_filter = True

            selected_pet = None if filter_pet == "All pets" else filter_pet
            filtered_tasks = scheduler.filter_tasks(owner, is_completed=completed_filter, pet_name=selected_pet)
            filtered_sorted = scheduler.sort_by_time(filtered_tasks)

            if filtered_sorted:
                st.success(f"Showing {len(filtered_sorted)} task(s) in chronological order.")
                st.table(
                    [
                        {
                            "pet": pet_name_for_task(owner, task),
                            "category": category_emoji(task.category),
                            "date": task.due_date.isoformat(),
                            "time": task.time,
                            "title": task.title,
                            "priority": task.priority,
                            "duration_minutes": task.duration_minutes,
                            "status": task_status_label(task),
                        }
                        for task in filtered_sorted
                    ]
                )
            else:
                st.info("No tasks match this filter yet.")

        with tab_conflicts:
            scheduler = st.session_state.scheduler
            conflict_warnings = scheduler.detect_conflicts(owner.get_all_tasks())
            st.markdown("#### Conflict Check")
            if conflict_warnings:
                st.warning(
                    "Some tasks share the same start time. Adjust one task in each conflict to keep your day manageable."
                )
                for warning in conflict_warnings:
                    st.warning(warning)
            else:
                st.success("No time conflicts detected.")
    else:
        st.info("No tasks yet. Add one above.")
else:
    st.info("Add at least one pet before adding tasks.")

st.divider()

st.subheader("Build Schedule")
st.caption("Generate a schedule from all pets/tasks based on priority and time budget.")

if st.button("Generate schedule"):
    scheduler = st.session_state.scheduler
    selected_tasks = scheduler.generate_daily_plan(owner)
    selected_ids = {task.task_id for task in selected_tasks}
    todays_eligible = [task for task in owner.get_all_tasks() if task.is_due_on(date.today()) and not task.is_completed]
    skipped_tasks = [task for task in todays_eligible if task.task_id not in selected_ids]

    st.markdown("### Today's Schedule")
    if selected_tasks:
        st.table(
            [
                {
                    "time": task.time,
                    "category": category_emoji(task.category),
                    "title": task.title,
                    "duration_minutes": task.duration_minutes,
                    "priority": task.priority,
                    "status": task_status_label(task),
                }
                for task in selected_tasks
            ]
        )
    else:
        st.info("No tasks fit within the current time budget.")

    st.write(scheduler.explain_plan(selected_tasks, skipped_tasks))
