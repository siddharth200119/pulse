# Project Documentation

## Migrations

This project uses [yoyo-migrate](https://yoyo-migrate.readthedocs.io/) for database migrations.

### Migration Commands

| Command | Description |
|---------|-------------|
| `just migrate-new <name>` | Create a new migration |
| `just migrate-apply` | Apply all pending migrations |
| `just migrate-apply-one <id>` | Apply a specific migration by ID |
| `just migrate-rollback` | Rollback last migration |
| `just migrate-rollback-one <id>` | Rollback a specific migration by ID |
| `just migrate-list` | List all migrations |

### Migration Files

Migration files are stored in the `migrations/` directory.

---

## Folder Structure

- **`migrations/`** - Database migration files (yoyo-migrate)
- **`scripts/`** - Shell scripts for project initialization and database setup
- **`src/`** - Main application source code
  - **`api/`** - API route handlers
  - **`logics/`** - Business logic layer
  - **`models/`** - Data models (route, api_output, sse_output)
  - **`events/`** - Startup/shutdown event handlers
  - **`middlewares/`** - Middleware (logger)
  - **`sse/`** - Server-Sent Events handlers
  - **`workers/`** - Background workers
  - **`utils/`** - Utilities (redis, logger, database)
  - **`scripts/`** - Application scripts

---

## Root Files

- **`Justfile`** - Task automation commands
- **`pyproject.toml`** - Python project configuration
- **`yoyo.ini`** - Yoyo-migrate configuration
- **`main.py`** - Application entry point