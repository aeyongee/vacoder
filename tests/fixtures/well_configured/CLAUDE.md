# Project Guidelines

## Architecture

This project follows a layered architecture pattern with clear separation of concerns.

- **Frontend**: React with TypeScript
- **Backend**: Python FastAPI
- **Database**: PostgreSQL

## Build & Test

```bash
npm run build
npm run test
pytest tests/
```

## Code Style

- Use snake_case for Python, camelCase for TypeScript
- Follow PEP 8 conventions
- Indent with 4 spaces

## Environment Variables

- `DATABASE_URL` — PostgreSQL connection string
- `API_KEY` — External service API key
- `SECRET_KEY` — JWT signing secret

IMPORTANT: Never commit .env files to the repository.
ALWAYS run tests before pushing.
