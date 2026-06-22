# PawPal+ (Module 2 Project)

You are building **PawPal+**, a Streamlit app that helps a pet owner plan care tasks for their pet.

## Scenario

A busy pet owner needs help staying consistent with pet care. They want an assistant that can:

- Track pet care tasks (walks, feeding, meds, enrichment, grooming, etc.)
- Consider constraints (time available, priority, owner preferences)
- Produce a daily plan and explain why it chose that plan

Your job is to design the system first (UML), then implement the logic in Python, then connect it to the Streamlit UI.

## What you will build

Your final app should:

- Let a user enter basic owner + pet info
- Let a user add/edit tasks (duration + priority at minimum)
- Generate a daily schedule/plan based on constraints and priorities
- Display the plan clearly (and ideally explain the reasoning)
- Include tests for the most important scheduling behaviors

## Getting started

### Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Suggested workflow

1. Read the scenario carefully and identify requirements and edge cases.
2. Draft a UML diagram (classes, attributes, methods, relationships).
3. Convert UML into Python class stubs (no logic yet).
4. Implement scheduling logic in small increments.
5. Add tests to verify key behaviors.
6. Connect your logic to the Streamlit UI in `app.py`.
7. Refine UML so it matches what you actually built.

## Smarter Scheduling

The scheduler now includes a lightweight set of algorithmic improvements for better day planning:

- Sort tasks by due date and `HH:MM` time for a natural daily order.
- Filter tasks by pet name and completion status.
- Handle recurring tasks (`daily`/`weekly`) by creating the next occurrence when a recurring task is completed.
- Detect basic conflicts by warning when multiple tasks share the same date + start time.
- Build a daily plan using due/incomplete tasks within the owner's time budget.

You can verify these behaviors in the CLI demo by running `python main.py`.

## Features

- Owner profile management with configurable daily time budget and preferred time of day.
- Multi-pet task management with validation and duplicate ID protection.
- Chronological scheduling using due date plus `HH:MM` sorting.
- Task filtering by pet and completion status for focused planning.
- Recurring task automation (`daily` and `weekly`) that creates the next occurrence when completed.
- Lightweight conflict detection that warns when two tasks share the same date and start time.
- Priority-aware daily plan generation constrained by available minutes.
- Explainable planning output that summarizes selected vs skipped tasks.

## 📸 Demo

<a href="/course_images/ai110/pawpal_app_screenshot.png" target="_blank"><img src='/course_images/ai110/pawpal_app_screenshot.png' title='PawPal App' width='' alt='PawPal App' class='center-block' /></a>

## Testing PawPal+

Run the automated tests with:

```bash
python -m pytest
```

The tests currently cover:

- Task completion state changes.
- Pet task list updates when adding tasks.
- Chronological task sorting by `HH:MM` time.
- Task filtering by pet name and completion status.
- Recurrence logic for daily and weekly tasks when marked complete.
- Conflict detection warnings for duplicate date/time task slots.
- Daily plan eligibility rules (due today, incomplete, and within time budget).

Confidence Level: 5/5 stars based on all current tests passing and core scheduling paths being validated.
