# Backend Component Specification: FastAPI Server

## Overview
The backend component implements a stateless FastAPI server that serves as the central hub for the AI-Powered Todo Chatbot. It handles the chat endpoint, integrates with the OpenAI Agents SDK, manages MCP tools, and persists state in Neon DB via SQLModel.

## Architecture
- **Framework**: FastAPI
- **Runtime**: Python 3.11+
- **Database**: Neon Serverless PostgreSQL via SQLModel ORM
- **AI Integration**: OpenAI Agents SDK
- **MCP Integration**: Official MCP SDK
- **Authentication**: Better Auth integration

## Core Components

### 1. Chat Endpoint
- **Route**: `POST /api/{user_id}/chat`
- **Functionality**: 
  - Accepts user messages and user_id from authentication
  - Retrieves conversation history from database
  - Invokes AI agent with MCP tools
  - Stores user and AI messages in database
  - Returns AI response to frontend
- **Parameters**:
  - `user_id` (path): Authenticated user identifier
  - `message` (body): User's natural language message
  - `conversation_id` (optional, body): Existing conversation ID or null for new
- **Response**: JSON with AI-generated response and conversation metadata

### 2. AI Agent Integration
- **Component**: OpenAI Agents SDK + Runner
- **Functionality**:
  - Load conversation history from DB
  - Append user message to conversation
  - Run agent to potentially invoke MCP tools
  - Generate AI response based on tool outputs
  - Store assistant message in DB
- **Error Handling**: Graceful degradation when OpenAI API is unavailable

### 3. Database Layer
- **ORM**: SQLModel
- **Database**: Neon Serverless PostgreSQL
- **Connection**: Async connections with connection pooling
- **Models**: Task, Conversation, Message as specified

### 4. Authentication Middleware
- **Integration**: Better Auth
- **Functionality**: 
  - Verify authentication tokens
  - Extract user_id from authenticated requests
  - Enforce access controls
  - Handle unauthenticated requests

## API Endpoints

### Main Chat Endpoint
```
POST /api/{user_id}/chat
Content-Type: application/json
Authorization: Bearer <token>

{
  "message": "Add buy groceries to my list",
  "conversation_id": "uuid-or-null-for-new"
}

Response:
{
  "response": "Task 'buy groceries' has been added to your list.",
  "conversation_id": "new-or-existing-conversation-id",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Configuration
1. **Environment Variables**
   - DATABASE_URL: Connection string for Neon PostgreSQL
   - OPENAI_API_KEY: API key for OpenAI services
   - BETTER_AUTH_URL: Base URL for Better Auth service
   - BETTER_AUTH_TOKEN: Authentication token for Better Auth API

2. **Startup Checks**
   - Verify database connectivity
   - Test OpenAI API key validity
   - Validate MCP server availability

## Error Handling
1. **Database Errors**
   - Connection failures with retry logic
   - Transaction rollbacks on failures
   - Proper error logging and reporting

2. **API Errors**
   - OpenAI API rate limits and failures
   - Invalid user inputs
   - Authentication failures

3. **MCP Errors**
   - MCP server unavailability
   - Tool execution failures
   - Invalid tool parameters

## Performance Considerations
- Async request handling for scalability
- Database connection pooling
- Caching for frequently accessed data
- Efficient serialization/deserialization

## Security Considerations
- Input validation and sanitization
- SQL injection prevention via ORM
- Secure API key storage and handling
- Rate limiting to prevent abuse
- Proper authentication and authorization

## Logging and Monitoring
- Structured logging for debugging
- Performance metrics collection
- Error tracking and alerting
- Audit trails for user actions