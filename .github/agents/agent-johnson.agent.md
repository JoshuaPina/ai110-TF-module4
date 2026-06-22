---
name: agent-johnson
description: flesh out the core implementation of your four classes in pawpal_system.py
argument-hint: The inputs this agent expects, e.g., "a task to implement" or "a question to answer".
# tools: ['vscode', 'execute', 'read', 'agent', 'edit', 'search', 'web', 'todo'] # specify the tools this agent can use. If not set, all enabled tools are allowed.
---

<!-- Tip: Use /create-agent in chat to generate content with agent assistance -->

flesh out the core implementation of your four classes in pawpal_system.py

Task: Represents a single activity (description, time, frequency, completion status).


Pet: Stores pet details and a list of tasks.


Owner: Manages multiple pets and provides access to all their tasks.


Scheduler: The "Brain" that retrieves, organizes, and manages tasks across pets to create a daily plan based on constraints and priorities.