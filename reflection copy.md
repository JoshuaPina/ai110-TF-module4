# PawPal+ Project Reflection

## 1. System Design

---
#### **Step 1 Response [Joshua Pina]:** 

Three core user actions from the project requirements are:

- Enter basic owner and pet information.
- Add and edit pet care tasks, including at least duration and priority.
- Generate and view a daily care plan based on constraints and priorities, with a clear explanation of why tasks were chosen.
---

**a. Initial design**

- Briefly describe your initial UML design.
- What classes did you include, and what responsibilities did you assign to each?


**b. Design changes**

- Did your design change during implementation?
- If yes, describe at least one change and why you made it.

#### **Step 5 Response [Joshua Pina]:** 

For section 1a (Initial design), I chose four classes: Owner, Pet, Task, and Scheduler.

- Owner stores user-level preferences (time budget and preferred time of day) and manages one or more pets.
- Pet stores pet profile details and owns that pet's list of care tasks.
- Task stores the core scheduling data (duration, priority, recurring/completed status) and supports task state updates.
- Scheduler reads Owner and Pet task data to sort, filter, and generate a daily plan with a plain-language explanation.

For section 1b (Design changes), I refined the design to improve relationship clarity and avoid ownership confusion:

- Owner relates to multiple pets (not just one).
- Pet is the primary owner of tasks.
- Scheduler depends on Owner, Pet, and Task data for planning, but does not own tasks directly.
- I used dataclasses for Pet and Task to keep the model clean and lightweight.
---

---

## 2. Scheduling Logic and Tradeoffs

**a. Constraints and priorities**

- What constraints does your scheduler consider (for example: time, priority, preferences)?
- How did you decide which constraints mattered most?

**b. Tradeoffs**

- Describe one tradeoff your scheduler makes.
- Why is that tradeoff reasonable for this scenario?

#### **Step 5 Response [Joshua Pina]:**

One tradeoff in my scheduler is that conflict detection is intentionally lightweight: it only flags tasks that share the exact same due date and start time, instead of performing full overlap math based on duration windows.

This is reasonable for the current project stage because it keeps the algorithm simple, predictable, and easy to explain while still catching the most obvious scheduling mistakes. It also leaves room for a future upgrade to interval-based overlap detection once the app introduces richer time-window planning.

---

## 3. AI Collaboration

**a. How you used AI**

- How did you use AI tools during this project (for example: design brainstorming, debugging, refactoring)?
- What kinds of prompts or questions were most helpful?

**b. Judgment and verification**

- Describe one moment where you did not accept an AI suggestion as-is.
- How did you evaluate or verify what the AI suggested?

#### **Step 4 Response [Joshua Pina]:**

For section 3a, the Copilot features that were most effective were:

- Inline Chat for focused method work such as sorting by `HH:MM` strings.
- Agent Mode for coordinated multi-file updates across `pawpal_system.py`, `tests/test_pawpal.py`, and `app.py`.
- Copilot test drafting to quickly scaffold behavioral tests for recurrence and conflicts.

The prompts that worked best were concrete and method-focused, for example: "Sort Task objects by time and keep tie-breakers deterministic" and "Create tests that prove daily recurrence generates tomorrow's task."

For section 3b, one AI suggestion I modified was conflict detection. A more complex overlap-duration algorithm was suggested, but I kept an exact time-slot warning strategy in this iteration to preserve readability and MVP scope. I validated that choice by running tests and checking UI output with same-time tasks to confirm warnings appeared clearly.

Using separate chat sessions per phase helped me stay organized because each session had one objective (logic, tests, UI, docs) and produced cleaner decisions without mixing requirements.

My lead-architect takeaway is that AI is strongest when given precise constraints, but I still need to decide boundaries, keep the model coherent, and verify every change with tests before accepting it.

---

## 4. Testing and Verification

**a. What you tested**

- What behaviors did you test?
- Why were these tests important?

**b. Confidence**

- How confident are you that your scheduler works correctly?
- What edge cases would you test next if you had more time?

#### **Step 4 Response [Joshua Pina]:**

For section 4a, I tested chronological sorting, filtering by pet/status, recurring task rollover for daily and weekly tasks, conflict warnings for duplicate times, and plan eligibility rules (due today + incomplete tasks).

These tests matter because they cover the core scheduling decisions users rely on each day.

For section 4b, my confidence level is 5/5 for the implemented MVP behaviors because all tests pass and the CLI plus Streamlit outputs match expected behavior. If I had more time, I would add edge-case tests for invalid time formats, multiple conflicts in one day, and future upgrade paths for overlap-by-duration detection.

---

## 5. Reflection

**a. What went well**

- What part of this project are you most satisfied with?

**b. What you would improve**

- If you had another iteration, what would you improve or redesign?

**c. Key takeaway**

- What is one important thing you learned about designing systems or working with AI on this project?
