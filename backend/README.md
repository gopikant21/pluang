# HR Buddy Backend

## Quick Start

1. **Install dependencies:**

```bash
pip install -r requirements.txt
```

2. **Setup environment:**

```bash
cp .env.example .env
# Edit .env with your Google API key
```

3. **Run the server:**

```bash
python main.py
# or
uvicorn main:app --reload
```

4. **Access the API:**

- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health

## Key Features

✅ **LangGraph Agent Workflow** - Orchestrated AI agent processing  
✅ **Intent Classification** - Detects user intentions  
✅ **Parameter Extraction** - Extracts structured data  
✅ **SOLID Principles** - Clean, maintainable architecture  
✅ **Database Logging** - Full audit trail  
✅ **FastAPI** - Modern async web framework

## Architecture

- **Agents**: Intent classification and parameter extraction
- **Workflows**: LangGraph orchestration
- **API**: RESTful endpoints
- **Models**: Database schemas and Pydantic models
- **Core**: Configuration and utilities

## Example Usage

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "I want to apply for leave tomorrow"}'
```
