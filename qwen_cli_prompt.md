# Qwen CLI Prompt for AI Todo Chatbot Project

## Overview
This prompt is designed for the Qwen CLI to assist with the AI-Powered Todo Chatbot project built with Spec-Driven Development. The project integrates OpenAI agents, MCP tools, and Neon PostgreSQL database to create an intelligent task management system.

## Project Components
- **Backend**: FastAPI with /api/{user_id}/chat endpoint
- **AI**: OpenAI Agents SDK (Agent + Runner) to process messages and invoke MCP tools
- **MCP**: Tools for add_task, list_tasks, etc., using SQLModel and Neon DB
- **Flow**: Fetch history from DB → build messages → run agent → invoke tools → generate response → store in DB
- **Agent Prompt**: "You are a helpful Todo assistant. Use tools to manage tasks based on user intent. Confirm actions. User_id is always required."
- **Behaviors**: Detect intents for add/list/complete/delete/update, chain tools if needed, confirm actions
- **Frontend**: OpenAI ChatKit, sending to endpoint

## Common Issues and Solutions

### Issue: Chatbot Returns Placeholder Responses
**Problem**: The chatbot always gives a placeholder response like "Hello! This is a placeholder response."
**Solution**: 
1. Check that the correct backend file is running (ai_agent_main.py)
2. Verify the OpenAI API key is properly set in .env
3. Ensure the database connection is working
4. Confirm the agent is properly configured with tools

### Issue: Database Connection Problems
**Problem**: Cannot connect to Neon database
**Solution**:
1. Verify the DATABASE_URL in .env is correct
2. Check that the Neon database is accessible
3. Ensure asyncpg is properly installed

### Issue: OpenAI API Errors
**Problem**: OpenAI API calls fail
**Solution**:
1. Verify OPENAI_API_KEY is valid and set in .env
2. Check account billing status
3. Verify the model name is correct and accessible

## Commands for Development

### Starting the Backend
```bash
backend_env\Scripts\activate && cd backend && uvicorn ai_agent_main:app --reload
```

### Starting the Frontend
```bash
cd frontend && npm run dev
```

### Testing the API
```bash
curl -X POST http://localhost:8000/api/test-user/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"add buy groceries to my list"}'
```

## Troubleshooting Steps

1. **Check Environment Variables**:
   - Verify DATABASE_URL and OPENAI_API_KEY in .env file
   - Ensure they are loaded properly in the application

2. **Verify Database Connection**:
   - Test that the Neon database is accessible
   - Check that tables are created properly

3. **Test OpenAI Integration**:
   - Verify the API key works with a simple test call
   - Check that function calling is properly configured

4. **Review Agent Configuration**:
   - Ensure tools are properly registered with the agent
   - Verify the system prompt is correctly set

5. **Check Frontend-Backend Communication**:
   - Verify CORS settings allow communication
   - Check that the frontend is calling the correct backend URL

## Key Files
- `ai_agent_main.py` - Main backend with OpenAI agent integration
- `.env` - Environment variables including API keys and database URL
- `frontend/index.html` - Frontend interface

## Best Practices
- Always use environment variables for sensitive information
- Implement proper error handling for API calls
- Log important events for debugging
- Test database operations independently
- Verify OpenAI function calls work as expected

## Quick Fixes
- If chatbot returns placeholder responses: Ensure ai_agent_main.py is running
- If database errors occur: Check connection string in .env
- If OpenAI errors occur: Verify API key and model access
- If frontend can't connect: Check CORS settings and backend URL

Use this prompt when working with the Qwen CLI to get specific help with any aspect of the AI Todo Chatbot project.