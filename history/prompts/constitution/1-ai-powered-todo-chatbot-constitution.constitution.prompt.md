---
id: 1
title: "AI-Powered Todo Chatbot Constitution"
stage: constitution
date: "2026-01-17"
surface: agent
model: "Qwen Code"
feature: "ai-todo-chatbot"
branch: "main"
user: "wellbornsonAi"
command: "/sp.constitution"
labels: ["constitution", "spec-driven-development", "ai-chatbot", "todo-app"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - ".specify/memory/constitution.md"
tests: []
outcome: "Successfully created the initial constitution for the AI-Powered Todo Chatbot project, establishing core principles and guidelines for development."
evaluation: "The constitution was successfully created with 6 core principles and governance guidelines, following the template structure and incorporating the user's requirements for the Agentic Dev Stack."
---

# Prompt History Record

## Original Prompt

```
/sp.constitution You are an expert AI architect using Spec-Driven Development with Claude Code and Spec-Kit Plus to build the ultimate AI-Powered Todo Chatbot. This project evolves a simple Todo app into a cloud-native AI system, but for this phase (Phase III), focus on creating a stateless AI-powered chatbot for managing todos through natural language. Use the Agentic Dev Stack: OpenAI ChatKit for frontend, FastAPI for backend, OpenAI Agents SDK for AI logic, Official MCP SDK for MCP server, SQLModel for ORM, Neon Serverless PostgreSQL for database, and Better Auth for authentication. The architecture must be stateless, with conversation state persisted in the database. Ensure MCP tools are exposed for task operations, and the agent uses them intelligently.
Key Principles (Constitution):

Spec-Driven: All development starts from specs, using reusable intelligence via agents and subagents.
Iterative Evolution: Build from basic to advanced, but ensure the final deliverable includes all basic level functionality, with hooks for advanced (recurring tasks, due dates).
Cloud-Native Ready: Design for Docker/Kubernetes deployment, but implement core functionality first.
Error-Free: Validate all code, handle errors gracefully, check database connectivity.
Best Practices: Use environment variables for secrets, include migration scripts, full README.
.env Integration: Automatically create and populate .env file with DATABASE_URL and OPENAI_API_KEY. In code, load these via dotenv, test connectivity to Neon DB (create tables if needed), and verify OpenAI API key by making a simple test call.
Completeness: The final GitHub repo must have /frontend (ChatKit UI), /backend (FastAPI + Agents + MCP), /specs (spec files), database migrations, README with setup (including domain allowlist for ChatKit), and everything working out-of-the-box. No details missed—make this the best Todo Chatbot ever, smart, intuitive, with beautiful interface.
Agent Behavior: AI agent understands natural language for add/list/complete/delete/update tasks, confirms actions, handles errors, chains tools if needed (e.g., list then delete).
Database Models: Exactly as specified—Task (user_id, id, title, description, completed, created_at, updated_at), Conversation (user_id, id, created_at, updated_at), Message (user_id, id, conversation_id, role, content, created_at).
MCP Tools: Implement exactly add_task, list_tasks, complete_task, delete_task, update_task with params/returns as specified.
Chat Endpoint: POST /api/{user_id}/chat, handles conversation_id (create new if none), processes message statelessly.
Proceed to next phases only after confirming this constitution.
```

## Response Summary

Successfully created the initial constitution for the AI-Powered Todo Chatbot project with the following core principles:

1. Spec-Driven Development: All development starts from specs, using reusable intelligence via agents and subagents.
2. Iterative Evolution: Build from basic to advanced, but ensure the final deliverable includes all basic level functionality, with hooks for advanced features.
3. Cloud-Native Ready: Design for Docker/Kubernetes deployment, but implement core functionality first.
4. Error-Free Development: Validate all code, handle errors gracefully, check database connectivity.
5. Best Practices Compliance: Use environment variables for secrets, include migration scripts, full README.
6. .env Integration: Automatically create and populate .env file with DATABASE_URL and OPENAI_API_KEY, load via dotenv, test connectivity to Neon DB, verify OpenAI API key.

The constitution also includes sections on Technology Stack Requirements, Architecture and State Management, and Governance guidelines, all aligned with the Agentic Dev Stack requirements specified in the prompt.