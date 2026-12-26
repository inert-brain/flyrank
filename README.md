# Task API

A FastAPI to-do list API for creating, listing, updating, and deleting tasks. Tasks are persisted in **PostgreSQL** running in **Docker** with a named volume (`pgdata`), and the app + database start together with one command (`docker compose up`).

## Run with Docker Compose (recommended)

1. Copy `.env.example` to `.env` and adjust the values if needed (`.env` is gitignored):

```bash
cp .env.example .env
```

2. Start both PostgreSQL and the FastAPI app:

```bash
docker compose up --build
```

- FastAPI runs at [http://localhost:3000](http://localhost:3000) (interactive Swagger UI at [http://localhost:3000/docs](http://localhost:3000/docs)).
- PostgreSQL runs as the `db` service on port `5432` with data persisted in the named Docker volume `pgdata`.
- A `healthcheck` (`pg_isready`) ensures the app waits until PostgreSQL is ready before starting.
- On startup, `initialize_db(db_url)` creates the `tasks` table if it does not exist and seeds three example tasks only when the table is empty.

## Swapping storage to PostgreSQL

The storage layer in [database.py](database.py) was migrated from `sqlite3` to `psycopg` (PostgreSQL).

**Honest note on what changed in `main.py`:** the route paths, HTTP methods, request bodies, and validation logic stayed the same. Only small wiring updates were made in `main.py`: loading `DATABASE_URL` from `.env` via `python-dotenv`, passing `db_url` instead of a filename into the `database.py` functions, and returning `500` if `insert_task` returns `None`.

## Proving persistence across restarts

To verify data survives restarting both the app and the PostgreSQL container:

1. Start the stack with `docker compose up --build`.
2. Open [http://localhost:3000/docs](http://localhost:3000/docs) and create or delete a task (for example, `POST /tasks` or `DELETE /tasks/1`).
3. Stop and restart both containers **without** removing the volume:

```bash
docker compose down
docker compose up
```

4. Call `GET /tasks` again — the previous changes are still present because Postgres stores its data in the `pgdata` Docker volume.

*(Note: `docker compose down -v` **removes** the named volume and resets the database to a fresh state.)*

## Swagger UI check (current run)

Verified against `http://localhost:3000/docs`:

- `PUT /tasks/2` with invalid JSON (`{"done": fafds}`) → `400 Bad Request` (`{"error": "Invalid request body"}`)
- `DELETE /tasks/1` → `204 No Content`
- `GET /tasks` → `200 OK`, returning the remaining tasks (`id` 2 and 3)

## Previous stage: Database (SQLite)

### Why SQLite
- **Single file:** The entire database lives in one local file (`tasks.db`).
- **Zero setup:** No separate database server to install or run, and Python includes `sqlite3` in its standard library.
- **Persistence:** Unlike the previous in-memory list, tasks survive server restarts while keeping the API endpoints unchanged.

### Where the database file is stored
- The database file is stored at `tasks.db` in the repository root.
- It is created automatically the first time the server starts (via `initialize_db("tasks.db")` in `main.py`).
- It is typically added to `.gitignore` so each fresh clone starts cleanly with the three seeded example tasks.

### Database viewer screenshot

![SQLite database viewer showing the tasks table](screenshots/db_crud.png)

### Example SQL queries (Stage 4)

Queries executed against `tasks.db` and their observed outputs:

```sql
-- 1. List every task (returned the entire table)
SELECT * FROM tasks;

-- 2. Show only completed tasks (returned none when no task was marked done)
SELECT * FROM tasks WHERE done = 1;

-- 3. Count all tasks (returned a COUNT(*) column with value 4)
SELECT COUNT(*) FROM tasks;

-- 4. Mark every task as completed (succeeded with a confirmation line in the terminal)
UPDATE tasks SET done = 1;

-- 5. Delete all completed tasks (succeeded with a confirmation line in the terminal)
DELETE FROM tasks WHERE done = 1;
```

## Endpoints

| Method | Path | Description | Success |
| --- | --- | --- | --- |
| GET | `/` | Get the API name, version, and task path | `200 OK` |
| GET | `/health` | Check that the server is running | `200 OK` |
| GET | `/tasks` | List all tasks | `200 OK` |
| GET | `/tasks/{id}` | Get a task by ID | `200 OK` |
| POST | `/tasks` | Create a task from a JSON body with a `title` | `201 Created` |
| PUT | `/tasks/{id}` | Update a task's `title`, `done`, or both | `200 OK` |
| DELETE | `/tasks/{id}` | Remove a task by ID | `204 No Content` |
| GET | `/docs` | Open the interactive Swagger UI | `200 OK` |
| GET | `/redoc` | Open the ReDoc API reference | `200 OK` |
| GET | `/openapi.json` | Get the generated OpenAPI schema | `200 OK` |

## curl example

In a second terminal, list the tasks:

```bash
curl -i http://localhost:3000/tasks
```

Output captured after deleting the test task:

```http
HTTP/1.1 200 OK
date: Wed, 25 Nov 2026 16:04:00 GMT
server: uvicorn
content-length: 205
content-type: application/json

[{"id":1,"title":"Create weekly progress reports for my group thesis","done":false},{"id":2,"title":"Check my email inbox","done":true},{"id":3,"title":"Search for tech-related internships ","done":false}]
```

## Swagger UI

With the server running, open [Swagger UI](http://localhost:3000/docs).

Use **Try it out** on `POST /tasks` to create a task, then use `GET /tasks`
to find it. Use the ID returned by POST to update the task with
`PUT /tasks/{id}` and remove it with `DELETE /tasks/{id}`.

![Swagger UI showing the task creation response](screenshots/Screenshot%20From%202026-11-26%2000-30-25.png)

| Endpoint | Screenshots |
| --- | --- |
| `GET /` | [API information](screenshots/Screenshot%20From%202026-11-26%2000-29-37.png) |
| `GET /health` | [Health check](screenshots/Screenshot%20From%202026-11-26%2000-29-56.png) |
| `GET /tasks` | [Task list](screenshots/Screenshot%20From%202026-11-26%2000-30-05.png) |
| `POST /tasks` | [Request](screenshots/Screenshot%20From%202026-11-26%2000-30-16.png), [response](screenshots/Screenshot%20From%202026-11-26%2000-30-25.png) |
| `GET /tasks/{id}` | [Task details](screenshots/Screenshot%20From%202026-11-26%2000-30-33.png) |
| `PUT /tasks/{id}` | [Request](screenshots/Screenshot%20From%202026-11-26%2000-30-39.png), [response](screenshots/Screenshot%20From%202026-11-26%2000-30-45.png) |
| `DELETE /tasks/{id}` | [Delete response](screenshots/Screenshot%20From%202026-11-26%2000-31-40.png), [repeat request](screenshots/Screenshot%20From%202026-11-26%2000-32-04.png) |
