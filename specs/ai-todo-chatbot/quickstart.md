# Quickstart Guide: AI-Powered Todo Chatbot

## Overview
This guide provides a quick path to getting the AI-Powered Todo Chatbot up and running for development and testing.

## Prerequisites
- [Node.js](https://nodejs.org/) (v18 or higher)
- [Python](https://www.python.org/) (v3.11 or higher)
- [Poetry](https://python-poetry.org/) (for Python dependency management)
- [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/)
- An [OpenAI API key](https://platform.openai.com/api-keys)

## Setup Steps

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/todo-chatbot.git
cd todo-chatbot
```

### 2. Obtain Required API Keys

#### OpenAI API Key
1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create a new secret key
3. Copy the key (it starts with `sk-`)

#### Neon Database URL
1. Sign up at [Neon](https://neon.tech/)
2. Create a new project
3. Copy the connection string from the project dashboard

### 3. Configure Environment Variables
The application will automatically generate a `.env` file if one doesn't exist, but you should customize it with your specific credentials:

1. Copy the example environment file:
   ```bash
   # From the project root
   cp .env.example .env
   ```

2. Edit the `.env` file with your specific values:
   ```env
   # Database Configuration
   DATABASE_URL="your-neon-database-url-here"
   
   # AI Service Configuration
   OPENAI_API_KEY="your-openai-api-key-here"
   
   # Authentication Configuration
   BETTER_AUTH_URL="http://localhost:3000"  # Adjust as needed
   BETTER_AUTH_SECRET="your-very-long-secret-key-here"
   
   # Application Configuration
   APP_ENV="development"
   LOG_LEVEL="INFO"
   ```

### 4. Start the Backend Server
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install Python dependencies using Poetry:
   ```bash
   poetry install
   ```

3. Activate the virtual environment:
   ```bash
   poetry shell
   ```

4. Run database migrations:
   ```bash
   python -m alembic upgrade head
   ```

5. Start the backend server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

### 5. Start the Frontend
1. Open a new terminal window and navigate to the frontend directory:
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

### 6. Alternative: Using Docker
Instead of setting up components individually, you can use Docker Compose:

1. From the project root, build and start the services:
   ```bash
   docker-compose up --build
   ```

2. The application will be available at `http://localhost:3000`

## First Interaction
Once both frontend and backend are running:

1. Visit the frontend application (usually at `http://localhost:3000`)
2. Register a new account or log in if you already have one
3. Try these sample commands:
   - "Add buy groceries to my list"
   - "Show me my tasks"
   - "Complete task 1"
   - "Update task 2 to 'Buy organic groceries'"
   - "Delete the meeting reminder"

## Troubleshooting

### Common Issues
1. **Port Already in Use**: Make sure ports 3000 (frontend) and 8000 (backend) are available
2. **Environment Variables**: Ensure all required environment variables are set
3. **Database Connection**: Verify your Neon database URL is correct and accessible
4. **API Key Issues**: Check that your OpenAI API key is valid and has sufficient credits

### Verification Steps
1. Check that the backend server is running and accessible at `http://localhost:8000/docs`
2. Verify that the frontend is accessible at `http://localhost:3000`
3. Test the API endpoints using the FastAPI documentation
4. Try a simple command like "Add a test task" to verify the full stack is working

## Next Steps
- Explore the full [README](../../README.md) for detailed setup instructions
- Review the [API documentation](contracts/api-contracts.yml) for endpoint details
- Check out the [data models](data-model.md) to understand the system structure
- Look at the [implementation plan](plan.md) for the complete development roadmap