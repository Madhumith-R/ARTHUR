# Course Automation Platform - Backend

## Overview
FastAPI backend for AI-powered course automation platform with hybrid LLM integration (Ollama for dev, OpenAI for prod).

## Features
- SQLite database with SQLAlchemy ORM
- Hybrid LLM provider (`LLM_PROVIDER=ollama|openai`)
- RESTful API design with async support
- Adaptive learning, localization, and Bloom taxonomy services
- LMS export with JSX compliance validation and ZIP packaging

## Setup

### 1. Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure LLM Provider
Development (local Ollama):
```bash
set LLM_PROVIDER=ollama
set OLLAMA_BASE_URL=http://localhost:11434
```

Production-style (OpenAI):
```bash
set LLM_PROVIDER=openai
set OPENAI_API_KEY=your_key_here
set OPENAI_MODEL=gpt-4o-mini
set OPENAI_BASE_URL=https://api.openai.com/v1
```

### 3. Ensure Ollama is Running (when `LLM_PROVIDER=ollama`)
```bash
ollama serve
```

### 4. Verify Models are Available
```bash
ollama list
```

### 5. Run the Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

### Health
- `GET /`
- `GET /health`

### Courses
- `POST /api/courses`
- `GET /api/courses`
- `GET /api/courses/{id}`
- `PUT /api/courses/{id}`
- `DELETE /api/courses/{id}`

### Lessons
- `POST /api/lessons/generate`
- `POST /api/lessons/adapt`
- `GET /api/lessons/{id}`

### Assessments
- `POST /api/assessments/generate`
- `POST /api/assessments/rubric`
- `POST /api/assessments/feedback`
- `GET /api/assessments/{id}`

### Adaptive Learning
- `GET /api/adaptive/path/{user_id}/{course_id}`
- `POST /api/adaptive/adjust-difficulty`

### Localization
- `GET /api/localization/languages`
- `POST /api/localization/translate`
- `POST /api/localization/course`

### Bloom's Taxonomy
- `POST /api/blooms/classify`
- `POST /api/blooms/classify-multiple`
- `POST /api/blooms/balanced-assessment`
- `GET /api/blooms/course/{course_id}/depth`

### Content Generators
- `POST /api/mindmaps/generate`
- `POST /api/mentor-scripts/generate`

### LMS Export
- `POST /api/export/course`
- `GET /api/export/course/{course_id}/files`
- `GET /api/export/download/{filename}`
- `GET /api/export/artifact/{filename}`

## Environment Variables
```env
DATABASE_URL=sqlite:///./course_automation.db
AUTO_CREATE_SCHEMA=true

LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434

OPENAI_API_KEY=
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

## Development

### Run Tests
```bash
pytest
```

### Run Full Backend Test Slice
```bash
pytest -q tests/test_api_smoke.py tests/test_new_routes_smoke.py tests/test_courses_contract.py tests/test_phase2_routes.py tests/test_jsx_validator.py tests/test_e2e_workflow_smoke.py
```

### Run Load Test (Locust)
```bash
locust -f loadtest/locustfile.py --host http://localhost:8000
```

### Database Migrations
```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

## Containerized Run (Project Root)
```bash
docker compose up --build
```

## License
MIT
