# Natural Language Examples Specification

## Overview
This specification defines the natural language commands that the AI agent must handle intelligently. These examples cover all basic todo operations and demonstrate the variety of ways users might express their intentions.

## Command Categories

### 1. Add Task Commands
The AI agent must recognize various ways users request to add tasks.

#### Simple Additions
- "Add buy groceries to my list"
- "Create a task to call mom"
- "I need to schedule a meeting with John"
- "Don't forget to pay the electricity bill"
- "Add 'walk the dog' to my tasks"
- "Remind me to book flights for vacation"

#### Additions with Descriptions
- "Add buy groceries to my list - need milk, eggs, and bread"
- "Create a task: finish project proposal - deadline is Friday"
- "Add workout to my list - 30 minutes cardio and strength training"
- "Schedule dentist appointment - Dr. Smith, 123 Main St"

#### Priority-Based Additions
- "Add urgent task: call the doctor"
- "Add high priority: finish presentation"
- "Add low priority: organize desk"

### 2. List Tasks Commands
The AI agent must recognize various ways users request to see their tasks.

#### General Listing
- "Show me my tasks"
- "What do I need to do?"
- "Display my todo list"
- "What's on my list?"
- "Show my pending tasks"
- "What are my outstanding tasks?"

#### Filtered Listing
- "Show me my completed tasks"
- "What tasks did I finish?"
- "Show me work-related tasks"
- "Display urgent tasks only"
- "Show tasks due today"
- "List tasks with 'grocery' in the title"

#### Count-Based Requests
- "How many tasks do I have?"
- "Count my pending tasks"
- "How many items are on my list?"

### 3. Complete Task Commands
The AI agent must recognize various ways users request to mark tasks as completed.

#### By Number/Index
- "Complete task 1"
- "Mark task 2 as done"
- "Finish the third task"
- "Check off item number 4"
- "Complete the first task on my list"

#### By Description
- "Complete the grocery task"
- "Mark 'call mom' as done"
- "Finish the project proposal"
- "Complete the task about booking flights"
- "Mark the urgent task as completed"

#### Partial Matching
- "Complete the task about groceries"
- "Finish the one about calling John"
- "Complete anything about the dentist"

#### Multiple Tasks
- "Complete tasks 1, 3, and 5"
- "Mark all work tasks as done"
- "Complete everything on my list"

### 4. Delete Task Commands
The AI agent must recognize various ways users request to remove tasks.

#### By Number/Index
- "Delete task 2"
- "Remove item 3 from my list"
- "Get rid of the fourth task"
- "Cancel the first task"

#### By Description
- "Delete the meeting reminder"
- "Remove the grocery task"
- "Delete the task about calling mom"
- "Remove anything about the dentist appointment"

#### Partial Matching
- "Delete tasks about shopping"
- "Remove all work-related tasks"
- "Get rid of the urgent tasks"

#### Confirmation Required
- "Delete the task about groceries" (when multiple grocery tasks exist)
- "Remove task 2" (when confirmation is needed for important tasks)

### 5. Update Task Commands
The AI agent must recognize various ways users request to modify existing tasks.

#### Title Updates
- "Change task 1 to 'buy organic groceries'"
- "Update the grocery task to 'buy milk, eggs, and bread'"
- "Modify the title of task 3 to 'finish quarterly report'"
- "Rename the meeting task to 'team sync meeting'"

#### Description Updates
- "Add a note to task 2: 'call before 5pm'"
- "Update the description of the project task to include deadline"
- "Add details to the dentist appointment: 'bring insurance card'"

#### Combined Updates
- "Update task 1 to 'buy healthy groceries' and add 'organic options preferred'"
- "Change the meeting task to 'weekly team sync' and set time for 10am"

### 6. Help and Information Commands
The AI agent must recognize requests for assistance or information.

#### Help Requests
- "What can you do?"
- "Help me"
- "How do I add a task?"
- "What commands are available?"
- "Show me examples of what I can say"

#### System Information
- "Who are you?"
- "What is this system?"
- "Tell me about yourself"
- "How does this work?"

### 7. Context-Aware Commands
The AI agent must understand commands that refer to previous interactions.

#### References to Previous Tasks
- "Complete the one about groceries" (after listing tasks)
- "Update the meeting task to 3pm" (after mentioning a meeting)
- "Delete the task I just added" (referring to the last action)

#### Follow-up Questions
- "Are there any tasks left?" (after completing some tasks)
- "What did we talk about?" (requesting conversation history)
- "Show me again" (asking for repetition)

### 8. Complex and Compound Commands
The AI agent must handle multi-part requests.

#### Sequential Actions
- "Add buy milk to my list and mark the eggs task as completed"
- "Show my tasks and delete the first one"
- "Add a new task and show me my updated list"

#### Conditional Actions
- "If I have a meeting task, mark it as completed"
- "Add groceries to my list only if it's not already there"
- "Complete the first task if it's about work"

### 9. Error Recovery Phrases
The AI agent must recognize when users try to correct mistakes.

#### Corrections
- "Never mind"
- "Ignore the last thing I said"
- "That was a mistake"
- "Actually, do the opposite"

#### Clarifications
- "I mean the other one"
- "Not that one, the other grocery task"
- "Let me rephrase that"

## AI Agent Response Patterns

### 1. Positive Confirmations
- "Task 'buy groceries' has been added to your list."
- "I've marked 'call mom' as completed."
- "The meeting reminder has been removed from your list."

### 2. Clarification Requests
- "I found multiple tasks about groceries. Which one would you like to delete?"
- "Did you mean to add this task or update an existing one?"
- "I couldn't find a task matching 'call dad'. Did you mean 'call mom'?"

### 3. Error Responses
- "I couldn't complete that task because it doesn't exist."
- "There was an issue connecting to the database. Please try again."
- "I didn't understand that command. You can say things like 'add buy groceries to my list'."

### 4. Helpful Suggestions
- "I've added 'buy groceries' to your list. Would you like to add anything else?"
- "You have 5 tasks remaining. The most urgent one is 'finish project proposal'."
- "I noticed you often add grocery tasks. Would you like me to create a recurring grocery list?"

## Handling Ambiguities

### 1. Similar Task Names
When multiple tasks match a description, the AI should:
- List the matching tasks
- Ask the user to specify which one
- Offer numbered options for selection

### 2. Unclear References
When a reference is unclear, the AI should:
- Ask for clarification
- Provide context from the conversation history
- Suggest the most likely interpretations

### 3. Conflicting Requests
When requests conflict with each other or system state:
- Explain the conflict
- Suggest alternatives
- Ask for user guidance on how to proceed

## Special Cases

### 1. Empty Lists
- "You don't have any pending tasks right now."
- "Your todo list is currently empty."

### 2. Large Lists
- "You have 15 tasks on your list. Would you like me to show them in groups of 5?"
- "I can show you your tasks filtered by priority or category."

### 3. Recurring Tasks (Future Feature)
- "I've added this as a recurring task: weekly groceries every Monday."
- "The recurring meeting task has been updated."

### 4. Tasks with Due Dates (Future Feature)
- "You have 3 tasks due today, with 'finish report' being the highest priority."
- "I've added 'dentist appointment' to your list, due tomorrow at 2pm."

## Training Data Format
Each example should be paired with the intended action:

```
User: "Add buy groceries to my list"
Intent: ADD_TASK
Parameters: { "title": "buy groceries", "description": null }
Expected Response: "Task 'buy groceries' has been added to your list."

User: "Show me my tasks"
Intent: LIST_TASKS
Parameters: { "filter": "pending" }
Expected Response: [List of pending tasks]

User: "Complete task 1"
Intent: COMPLETE_TASK
Parameters: { "task_id": "uuid-of-first-task" }
Expected Response: "Task 'buy groceries' has been marked as completed."
```

This comprehensive set of examples ensures the AI agent can handle the diverse ways users might interact with the todo management system through natural language.