# Tasks: AI-Powered Todo Chatbot

**Input**: Design documents from `/specs/ai-todo-chatbot/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 [P] Create project structure: /frontend, /backend, /specs, /migrations, /docs
- [ ] T002 [P] Initialize Git repository and add .gitignore with standard Python/JS patterns
- [ ] T003 [P] Create initial README.md with project overview

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T004 Create and populate .env file with DATABASE_URL and OPENAI_API_KEY
- [ ] T005 Create env_loader.py to load and test environment variables (DB connect, OpenAI ping)
- [ ] T006 Define database models in backend/database/models.py using SQLModel
- [ ] T007 Create migrations.py to create tables on startup or via command
- [ ] T008 Setup basic FastAPI structure in backend/main.py with configuration
- [ ] T009 Initialize frontend project with npm and install @openai/chatkit

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Natural Language Todo Management (Priority: P1) 🎯 MVP

**Goal**: Enable users to manage their todo lists using natural language commands in a chat interface.

**Independent Test**: Can be fully tested by sending natural language commands like "Add buy groceries to my list" and verifying the task gets created in the database.

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T010 [P] [US1] Unit test for add_task MCP tool in backend/tests/test_mcp_tools.py
- [ ] T011 [P] [US1] Unit test for list_tasks MCP tool in backend/tests/test_mcp_tools.py
- [ ] T012 [P] [US1] Integration test for chat endpoint in backend/tests/test_chat.py

### Implementation for User Story 1

- [ ] T013 [US1] Implement MCP tools in backend/mcp_server/tools/ (add_task, list_tasks, complete_task, delete_task, update_task)
- [ ] T014 [US1] Setup MCP server with Official MCP SDK in backend/mcp_server/server.py
- [ ] T015 [US1] Configure AI agent in backend/agents/todo_agent.py with custom prompt and tools
- [ ] T016 [US1] Implement chat endpoint logic in backend/api/chat.py (fetch/store messages, run agent)
- [ ] T017 [US1] Add authentication middleware using Better Auth in backend/auth/middleware.py
- [ ] T018 [US1] Integrate frontend with chat endpoint and handle authentication

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Conversational Continuity (Priority: P1)

**Goal**: Enable users to resume conversations with the AI agent across multiple sessions.

**Independent Test**: Can be tested by creating tasks in one session, closing the browser, returning later, and continuing the conversation.

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

- [ ] T019 [P] [US2] Integration test for conversation persistence in backend/tests/test_conversation.py
- [ ] T020 [P] [US2] End-to-end test for resuming conversations in backend/tests/test_e2e.py

### Implementation for User Story 2

- [ ] T021 [US2] Implement conversation history loading in backend/database/crud.py
- [ ] T022 [US2] Update AI agent to load conversation history from DB before processing
- [ ] T023 [US2] Enhance frontend to display conversation history on load
- [ ] T024 [US2] Add conversation ID management in the chat endpoint

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Smart Task Operations (Priority: P2)

**Goal**: AI agent intelligently handles complex task operations including chaining tools and confirming actions.

**Independent Test**: Can be tested by issuing complex commands like "Delete the task about buying milk" when multiple similar tasks exist, and verifying the AI asks for clarification.

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

- [ ] T025 [P] [US3] Unit test for tool chaining in backend/tests/test_agent.py
- [ ] T026 [P] [US3] Integration test for confirmation flows in backend/tests/test_chat.py

### Implementation for User Story 3

- [ ] T027 [US3] Enhance AI agent to chain tools when needed (e.g., list then delete)
- [ ] T028 [US3] Implement confirmation system for destructive operations
- [ ] T029 [US3] Add error handling and user-friendly error messages
- [ ] T030 [US3] Update frontend to handle confirmation prompts from AI

**Checkpoint**: At this point, User Stories 1, 2 AND 3 should all work independently

---

## Phase 6: User Story 4 - Secure User Authentication (Priority: P1)

**Goal**: Users can securely authenticate and their data is isolated from other users.

**Independent Test**: Can be tested by registering a new user, creating tasks, logging out, logging in as a different user, and verifying the second user doesn't see the first user's tasks.

### Tests for User Story 4 (OPTIONAL - only if tests requested) ⚠️

- [ ] T031 [P] [US4] Unit test for authentication middleware in backend/tests/test_auth.py
- [ ] T032 [P] [US4] Integration test for user data isolation in backend/tests/test_security.py

### Implementation for User Story 4

- [ ] T033 [US4] Integrate Better Auth for user authentication
- [ ] T034 [US4] Implement user_id extraction from authentication in middleware
- [ ] T035 [US4] Add user_id validation to all database operations
- [ ] T036 [US4] Update frontend to handle authentication flows

**Checkpoint**: All user stories should now be independently functional

---

## Phase 7: Advanced Features & Polish

**Purpose**: Implementation of advanced hooks and additional features

- [ ] T037 Add advanced fields to Task model (due_at, recurring) for future features
- [ ] T038 Create stub methods in tools/agent for advanced features
- [ ] T039 Add task priority functionality to models and tools
- [ ] T040 Enhance UI styling for a beautiful interface
- [ ] T041 Add smart prompts and task suggestions to the AI agent
- [ ] T042 Implement comprehensive error handling and validation
- [ ] T043 Add logging and monitoring to the application
- [ ] T044 Create comprehensive API documentation
- [ ] T045 Add Docker configuration for containerization
- [ ] T046 Final validation: run full e2e test (Add task, list, update, delete via chat, confirm persistence after "restart")

---

## Phase 8: Documentation & Deployment

**Purpose**: Complete documentation and prepare for deployment

- [ ] T047 Update README.md with detailed setup instructions
- [ ] T048 Create architecture diagram (ASCII) in README.md
- [ ] T049 Add deployment notes to README.md
- [ ] T050 Create quickstart guide in docs/
- [ ] T051 Document API endpoints with examples
- [ ] T052 Add troubleshooting guide to docs/

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Advanced Features (Phase 7)**: Depends on all desired user stories being complete
- **Documentation (Phase 8)**: Can run in parallel with Phase 7

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - Depends on US1 for basic chat functionality
- **User Story 3 (P2)**: Can start after Foundational (Phase 2) - Depends on US1 for basic operations
- **User Story 4 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
   - Developer D: User Story 4
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence