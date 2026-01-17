# Data Model: AI-Powered Todo Chatbot

## Overview
This document defines the data models for the AI-Powered Todo Chatbot, including entities, relationships, and validation rules based on the feature specification.

## Entity Definitions

### 1. Task Entity
**Description**: Represents a todo item in the system

**Fields**:
- `user_id` (string): ID of the user who owns this task (foreign key reference)
- `id` (UUID): Unique identifier for the task (primary key)
- `title` (string, 1-255 chars): Title of the task (required)
- `description` (string, 0-1000 chars): Detailed description of the task (optional)
- `completed` (boolean): Whether the task is completed (default: false)
- `created_at` (datetime): Timestamp when task was created (default: now)
- `updated_at` (datetime): Timestamp when task was last updated (default: now)
- `due_at` (datetime, optional): When this task is due (advanced feature)
- `reminder_at` (datetime, optional): When to remind the user about this task (advanced feature)
- `notification_preference` (string): Preferred notification method (default: "email", enum: email|push|sms|none)
- `category` (string, 0-50 chars): Category for this task (optional)
- `tags` (JSON string): Comma-separated tags for this task (optional)
- `dependency_ids` (JSON string): List of task IDs this task depends on (optional)
- `collaborator_ids` (JSON string): List of user IDs collaborating on this task (optional)
- `permission_level` (string): Permission level for collaborators (default: "view", enum: view|comment|edit|admin)
- `cron_expression` (string, 0-100 chars): CRON expression for recurring tasks (optional)
- `is_recurring` (boolean): Whether this task is recurring (default: false)
- `parent_task_id` (UUID, optional): For recurring tasks, reference to the parent recurring task

**Relationships**:
- Belongs to one user (via user_id)
- Part of one conversation (via conversation_id in Message entity)

**Validation Rules**:
- Title must be 1-255 characters
- Description must be ≤ 1000 characters if provided
- Category must be ≤ 50 characters if provided
- User_id must correspond to an existing user

### 2. Conversation Entity
**Description**: Represents a conversation thread between user and AI agent

**Fields**:
- `user_id` (string): ID of the user who owns this conversation (foreign key reference)
- `id` (UUID): Unique identifier for the conversation (primary key)
- `created_at` (datetime): Timestamp when conversation was created (default: now)
- `updated_at` (datetime): Timestamp when conversation was last updated (default: now)

**Relationships**:
- Belongs to one user (via user_id)
- Has many messages (one-to-many relationship)

**Validation Rules**:
- User_id must correspond to an existing user

### 3. Message Entity
**Description**: Represents individual messages in a conversation

**Fields**:
- `user_id` (string): ID of the user who owns this message (foreign key reference)
- `id` (UUID): Unique identifier for the message (primary key)
- `conversation_id` (UUID): ID of the conversation this message belongs to (foreign key reference)
- `role` (string): Role of the message sender (enum: user|assistant|system)
- `content` (string, 1-10000 chars): Content of the message (required)
- `created_at` (datetime): Timestamp when message was created (default: now)

**Relationships**:
- Belongs to one user (via user_id)
- Belongs to one conversation (via conversation_id)
- References conversation (many-to-one relationship)

**Validation Rules**:
- Content must be 1-10000 characters
- Role must be one of: user, assistant, system
- Conversation_id must correspond to an existing conversation
- User_id must correspond to the conversation owner

## Indexes

### Task Entity
- Index on `user_id` for efficient user-based queries
- Index on `completed` for filtering completed/incomplete tasks
- Index on `created_at` for chronological ordering
- Index on `due_at` for due date queries (advanced feature)

### Conversation Entity
- Index on `user_id` for efficient user-based queries
- Index on `created_at` for chronological ordering

### Message Entity
- Index on `user_id` for efficient user-based queries
- Index on `conversation_id` for conversation-based queries
- Index on `role` for role-based filtering
- Index on `created_at` for chronological ordering

## State Transitions

### Task State Transitions
- `pending` → `completed`: When task is marked as done
- `completed` → `pending`: When task is marked as undone (optional feature)

### Message State Transitions
- `created` → `processed` (by AI agent)
- `processed` → `delivered` (to frontend)

## Relationships

### User → Conversation (One-to-Many)
- One user can have multiple conversations
- Each conversation belongs to exactly one user

### Conversation → Message (One-to-Many)
- One conversation can have multiple messages
- Each message belongs to exactly one conversation

### User → Task (One-to-Many)
- One user can have multiple tasks
- Each task belongs to exactly one user

## Advanced Features (Future Implementation)

### Recurring Tasks
- Tasks with `is_recurring` = true will generate child tasks based on `cron_expression`
- Child tasks will have `parent_task_id` pointing to the recurring task template

### Task Dependencies
- Tasks can depend on other tasks via `dependency_ids`
- System will enforce dependency order when completing tasks

### Collaborative Tasks
- Tasks can have multiple collaborators via `collaborator_ids`
- Each collaborator has a `permission_level` determining their access rights