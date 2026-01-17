# Specifications Folder Structure

## Overview
The specifications folder contains all the YAML/JSON specifications for the AI-Powered Todo Chatbot project. These specifications define agent prompts, MCP tools, database schemas, API endpoints, and other configuration files that guide the implementation.

## Directory Structure
```
specs/
├── ai-todo-chatbot/
│   ├── spec.md                    # Main feature specification
│   ├── frontend-spec.md           # Frontend component specification
│   ├── backend-spec.md            # Backend component specification
│   ├── mcp-spec.md               # MCP Server component specification
│   ├── ai-agent-spec.md          # AI Agent component specification
│   ├── database-spec.md          # Database component specification
│   ├── auth-spec.md              # Authentication component specification
│   ├── env-config-spec.md        # Environment configuration specification
│   ├── plan.md                   # Implementation plan
│   ├── research.md               # Research findings
│   ├── data-model.md             # Data model documentation
│   ├── quickstart.md             # Quickstart guide
│   └── contracts/
│       ├── api-contracts.yml     # API endpoint specifications
│       └── mcp-tools.yml         # MCP tool specifications
├── agents/
│   ├── todo-agent.yml            # Main todo agent configuration
│   ├── prompts/
│   │   ├── system-prompt.txt     # System prompt for the AI agent
│   │   ├── user-intent-prompts.yml # Prompts for intent recognition
│   │   └── response-prompts.yml  # Prompts for response generation
│   └── tools/
│       ├── add-task.yml          # Specification for add_task tool
│       ├── list-tasks.yml        # Specification for list_tasks tool
│       ├── complete-task.yml     # Specification for complete_task tool
│       ├── delete-task.yml       # Specification for delete_task tool
│       └── update-task.yml       # Specification for update_task tool
├── database/
│   ├── schema.yml                # Database schema specification
│   ├── migrations/
│   │   ├── 001-initial-schema.yml
│   │   └── 002-additional-fields.yml
│   └── models/
│       ├── task-model.yml        # Task model specification
│       ├── conversation-model.yml # Conversation model specification
│       └── message-model.yml     # Message model specification
├── api/
│   ├── endpoints.yml             # API endpoint definitions
│   ├── auth-endpoints.yml        # Authentication endpoint definitions
│   └── swagger.yml               # OpenAPI/Swagger specification
└── config/
    ├── environment.yml           # Environment configuration specification
    └── deployment.yml            # Deployment configuration
```

## Specification Files

### 1. Agent Specifications (`specs/agents/`)
- **todo-agent.yml**: Complete configuration for the OpenAI agent including model selection, tools, and behavior parameters
- **Prompts Directory**: Contains all prompt templates used by the AI agent
  - System prompt defining the agent's role and behavior
  - Intent recognition prompts for understanding user commands
  - Response generation prompts for creating user-friendly responses
- **Tools Directory**: Detailed specifications for each MCP tool
  - Parameter definitions
  - Return value structures
  - Error handling specifications

### 2. Database Specifications (`specs/database/`)
- **schema.yml**: Complete database schema definition with tables, relationships, and constraints
- **Migrations Directory**: Versioned migration files for schema evolution
- **Models Directory**: Individual model specifications with field definitions and validation rules

### 3. API Specifications (`specs/api/`)
- **endpoints.yml**: Complete API endpoint definitions with request/response schemas
- **auth-endpoints.yml**: Authentication-specific endpoint definitions
- **swagger.yml**: OpenAPI specification for API documentation and client generation

### 4. Configuration Specifications (`specs/config/`)
- **environment.yml**: Environment variable definitions and requirements
- **deployment.yml**: Deployment configuration for different environments

### 5. Contract Specifications (`specs/ai-todo-chatbot/contracts/`)
- **api-contracts.yml**: Formal contracts for API endpoints with request/response schemas
- **mcp-tools.yml**: Formal contracts for MCP tools with parameter and return value definitions

## File Formats

### YAML Specifications
- Use YAML for structured configuration files
- Include detailed comments explaining each configuration option
- Follow consistent naming conventions
- Include examples where appropriate

### JSON Specifications (where required)
- Use JSON for configurations that require strict validation
- Include schema definitions for validation
- Maintain consistency with YAML specifications where possible

## Versioning
- Each specification file includes a version number
- Major version changes indicate breaking changes
- Minor version changes indicate additions or clarifications
- Patch version changes indicate corrections or typo fixes

## Validation
- All specification files must be validated against their respective schemas
- Include validation scripts in the repository
- CI/CD pipeline validates specifications during build

## Maintenance
- Update specifications when implementing new features
- Keep specifications in sync with implementation
- Document any deviations between specification and implementation
- Include deprecation notices when changing specifications