<!-- 
SYNC IMPACT REPORT
Version change: N/A -> 1.0.0
Modified principles: 
- Spec-Driven Development (new)
- Iterative Evolution (new) 
- Cloud-Native Ready (new)
- Error-Free Development (new)
- Best Practices Compliance (new)
- .env Integration (new)
Added sections: Technology Stack Requirements, Architecture and State Management
Removed sections: None
Templates requiring updates: 
- .specify/templates/plan-template.md ✅ reviewed - constitution check section aligns
- .specify/templates/spec-template.md ✅ reviewed - requirements section aligns  
- .specify/templates/tasks-template.md ✅ reviewed - task organization aligns
- .qwen/commands/*.toml files ✅ reviewed - no outdated references found
Follow-up TODOs: None
-->

# AI-Powered Todo Chatbot Constitution

## Core Principles

### Spec-Driven Development
All development starts from specs, using reusable intelligence via agents and subagents.

### Iterative Evolution
Build from basic to advanced, but ensure the final deliverable includes all basic level functionality, with hooks for advanced (recurring tasks, due dates).

### Cloud-Native Ready
Design for Docker/Kubernetes deployment, but implement core functionality first.

### Error-Free Development
Validate all code, handle errors gracefully, check database connectivity.

### Best Practices Compliance
Use environment variables for secrets, include migration scripts, full README.

### .env Integration
Automatically create and populate .env file with DATABASE_URL and OPENAI_API_KEY, load via dotenv, test connectivity to Neon DB, verify OpenAI API key.

## Technology Stack Requirements

Agentic Dev Stack: OpenAI ChatKit for frontend, FastAPI for backend, OpenAI Agents SDK for AI logic, Official MCP SDK for MCP server, SQLModel for ORM, Neon Serverless PostgreSQL for database, and Better Auth for authentication.

## Architecture and State Management

Architecture must be stateless, with conversation state persisted in the database. Ensure MCP tools are exposed for task operations, and the agent uses them intelligently.

## Governance
All development follows the Agentic Dev Stack principles. AI agent understands natural language for add/list/complete/delete/update tasks, confirms actions, handles errors, chains tools if needed. Database models include Task, Conversation, and Message with specified fields. MCP Tools implement add_task, list_tasks, complete_task, delete_task, update_task. Chat endpoint handles conversation statelessly.

**Version**: 1.0.0 | **Ratified**: 2026-01-17 | **Last Amended**: 2026-01-17