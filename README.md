# AI-Powered Todo Chatbot

The ultimate AI-powered todo chatbot that transforms how you manage your tasks through natural language interactions. Built with the Agentic Dev Stack, this stateless chatbot leverages OpenAI's capabilities to understand and execute your todo commands intelligently.

## 🚀 Features

- **Natural Language Processing**: Add, list, complete, delete, and update tasks using everyday language
- **Intelligent Assistance**: The AI agent understands context and can chain operations together
- **Secure Authentication**: JWT-based authentication for secure user management
- **Persistent Conversations**: Resume conversations across sessions with full history
- **Beautiful Interface**: Modern, responsive chat UI with emoji support
- **Scalable Architecture**: Stateless design with database persistence for horizontal scaling
- **Smart Features**: Task suggestions, friendly responses, and intuitive interactions

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │────│    Backend       │────│   Neon DB       │
│ (HTML/CSS/JS)   │    │  (FastAPI)       │    │ (PostgreSQL)    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                       ┌──────────────────┐
                       │   AI Agent       │
                       │ (OpenAI SDK)     │
                       └──────────────────┘
                              │
                       ┌──────────────────┐
                       │   MCP Tools      │
                       │ (Custom Impl)    │
                       └──────────────────┘
```

- **Frontend**: HTML/CSS/JS with responsive design for natural language interactions
- **Backend**: FastAPI server handles API requests and orchestrates the AI agent
- **AI Agent**: Uses OpenAI API to interpret natural language and invoke tools
- **MCP Tools**: Custom implementation of tools for todo operations
- **Database**: Neon Serverless PostgreSQL stores all user data and conversation history
- **Authentication**: JWT-based system for secure user access

## 🛠️ Tech Stack

- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Backend**: FastAPI (Python 3.11+)
- **AI Logic**: OpenAI API
- **Database**: Neon Serverless PostgreSQL
- **ORM**: SQLModel
- **Authentication**: JWT-based system
- **Environment Management**: python-dotenv

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- [Python](https://www.python.org/) (v3.11 or higher)
- [Pip](https://pypi.org/project/pip/) (Python package installer)
- [Node.js](https://nodejs.org/) (v18 or higher) - for frontend serving
- An [OpenAI API key](https://platform.openai.com/api-keys)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/todo-chatbot.git
cd todo-chatbot
```

### 2. Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   - Copy `.env.example` to `.env`
   - Update the values with your actual credentials:
     ```bash
     # Database Configuration
     DATABASE_URL="your-neon-database-url-here"
     
     # AI Service Configuration
     OPENAI_API_KEY="your-openai-api-key-here"
     
     # Authentication Configuration
     BETTER_AUTH_SECRET="your-very-long-secret-key-here"
     
     # Application Configuration
     APP_ENV="development"
     LOG_LEVEL="INFO"
     ```

5. Start the backend server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

### 3. Frontend Setup

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd frontend  # From project root
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the frontend in development mode:
   ```bash
   npm run dev
   ```

### 4. Alternative: Using Python's Built-in Server

If you don't have Node.js installed, you can serve the frontend with Python:

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Serve the files:
   ```bash
   python -m http.server 3000
   ```

## 🎯 Usage

Once both frontend and backend are running:

1. Visit the frontend application (usually at `http://localhost:3000`)
2. Start interacting with the AI agent using natural language commands like:
   - "Add buy groceries to my list" 🛒
   - "Show me my tasks" 📋
   - "Complete task 1" ✅
   - "Update task 2 to 'Buy organic groceries'" ✏️
   - "Delete the meeting reminder" 🗑️

## 🔧 Natural Language Commands

The AI agent understands a wide variety of commands:

### Adding Tasks
- "Add buy groceries to my list" 
- "Create a task to call mom" ☎️
- "I need to schedule a meeting with John" 📅

### Listing Tasks
- "Show me my tasks" 
- "What do I need to do?" ❓
- "Display my todo list" 

### Completing Tasks
- "Complete task 1" 
- "Mark task 2 as done" 
- "Finish the grocery task" 

### Deleting Tasks
- "Delete task 2" 
- "Remove the meeting reminder" 
- "Get rid of the grocery task" 

### Updating Tasks
- "Change task 1 to 'buy organic groceries'" 
- "Update the grocery task to 'buy milk, eggs, and bread'" 
- "Add a note to task 2: 'call before 5pm'" 

## 🧪 Running Tests

From the backend directory:
```bash
python -m pytest tests/
```

## 🚢 Deployment

### Docker (Recommended)

1. Create a `Dockerfile` for the backend:
   ```dockerfile
   FROM python:3.11-slim
   
   WORKDIR /app
   
   COPY backend/requirements.txt .
   RUN pip install -r requirements.txt
   
   COPY backend/ .
   
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. Create a `docker-compose.yml`:
   ```yaml
   version: '3.8'
   
   services:
     backend:
       build:
         context: .
         dockerfile: Dockerfile
       ports:
         - "8000:8000"
       environment:
         - DATABASE_URL=${DATABASE_URL}
         - OPENAI_API_KEY=${OPENAI_API_KEY}
         - BETTER_AUTH_SECRET=${BETTER_AUTH_SECRET}
       depends_on:
         - db
       
     frontend:
       build:
         context: ./frontend
         dockerfile: Dockerfile
       ports:
         - "3000:3000"
       depends_on:
         - backend
   ```

3. Run with Docker Compose:
   ```bash
   docker-compose up --build
   ```

### Manual Deployment

1. Set up a production server with Python 3.11+
2. Clone the repository
3. Install dependencies: `pip install -r requirements.txt`
4. Set environment variables
5. Run the application: `uvicorn main:app --host 0.0.0.0 --port 8000`

## 🔐 Authentication

The application uses a JWT-based authentication system. In a production environment, you would integrate with a service like Better Auth, Auth0, or Firebase Auth. For development, the application generates temporary user IDs.

## 📊 Database Schema

The application uses SQLModel to define the following entities:

### Task
- `id`: UUID (Primary Key)
- `user_id`: String (Foreign Key)
- `title`: String (1-255 chars)
- `description`: String (optional, up to 1000 chars)
- `completed`: Boolean (default: false)
- `created_at`: DateTime
- `updated_at`: DateTime
- `due_at`: DateTime (optional)
- `category`: String (optional, up to 50 chars)
- Additional fields for advanced features

### Conversation
- `id`: UUID (Primary Key)
- `user_id`: String (Foreign Key)
- `created_at`: DateTime
- `updated_at`: DateTime

### Message
- `id`: UUID (Primary Key)
- `user_id`: String (Foreign Key)
- `conversation_id`: UUID (Foreign Key)
- `role`: String (user|assistant|system)
- `content`: String (1-10000 chars)
- `created_at`: DateTime

## 🤖 AI Agent Intelligence

The AI agent is designed with the following smart behaviors:

- **Intent Detection**: Identifies user's intent from natural language input
- **Tool Orchestration**: Invokes appropriate tools based on detected intent
- **Context Awareness**: Maintains conversation history and context
- **Error Handling**: Gracefully handles invalid commands and API failures
- **Confirmation System**: Asks for confirmation before destructive operations
- **Tool Chaining**: Performs multiple operations in sequence when needed

## 🚀 Advanced Features

The application is designed with hooks for advanced features:

- **Recurring Tasks**: Add `cron_expression` and `is_recurring` fields to Task model
- **Due Dates & Reminders**: Use `due_at` and `reminder_at` fields in Task model
- **Task Categories & Tags**: Use `category` and `tags` fields in Task model
- **Task Dependencies**: Use `dependency_ids` field in Task model
- **Collaboration**: Use `collaborator_ids` and `permission_level` fields in Task model

## 🧩 MCP Tools

The application implements the following MCP (Model Context Protocol) tools:

- `add_task`: Creates a new task in the database
- `list_tasks`: Queries and returns tasks from the database with optional filters
- `complete_task`: Updates a task's status to completed
- `delete_task`: Removes a task from the database
- `update_task`: Updates the title and/or description of a task

## 🧪 Testing

The application includes comprehensive tests:

- Unit tests for MCP tools
- Integration tests for API endpoints
- End-to-end tests for complete user workflows

Run tests with:
```bash
cd backend
python -m pytest tests/
```

## 📈 Performance Considerations

- **Async Operations**: FastAPI with async/await for high concurrency
- **Database Connections**: Connection pooling for efficient resource usage
- **Caching**: Implement Redis caching for frequently accessed data
- **CDN**: Use a CDN for static assets in production
- **Optimized Queries**: Proper indexing and query optimization

## 🔒 Security Considerations

- **Input Validation**: All user inputs are validated and sanitized
- **Authentication**: JWT-based authentication with proper token management
- **Data Isolation**: Users can only access their own data
- **Secret Management**: Environment variables for sensitive information
- **Rate Limiting**: Implement rate limiting to prevent abuse
- **HTTPS**: Always use HTTPS in production

## 🆘 Troubleshooting

### Common Issues

1. **Environment Variables Not Loading**
   - Ensure your `.env` file is in the correct location
   - Check that environment variables are properly formatted

2. **Database Connection Issues**
   - Verify your Neon database URL is correct
   - Ensure your IP address is whitelisted in Neon dashboard
   - Check that the database is running and accessible

3. **OpenAI API Errors**
   - Verify your API key is correct and has sufficient credits
   - Check that your account is verified and in good standing

4. **Authentication Problems**
   - Ensure JWT tokens are properly formatted
   - Check that token expiration is handled correctly

### Getting Help

- Check the [GitHub Issues](https://github.com/your-username/todo-chatbot/issues) for similar problems
- Review the [FastAPI documentation](https://fastapi.tiangolo.com/) for backend issues
- Consult the [OpenAI documentation](https://platform.openai.com/docs/) for API issues

## 🤝 Contributing

We welcome contributions to improve the AI-Powered Todo Chatbot! Please see our [contributing guidelines](CONTRIBUTING.md) for more information.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with the amazing [OpenAI](https://openai.com/) platform
- Powered by [Neon](https://neon.tech/) serverless PostgreSQL
- Designed with modern web standards in mind
- Inspired by the need for more intuitive task management