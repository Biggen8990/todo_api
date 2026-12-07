# To-Do API

A personal to-do list REST API built with Python and Flask.

## Technology Stack

- Python 3.12
- Flask
- SQLAlchemy
- Flask-Migrate
- PostgreSQL
- JWT authentication
- Gunicorn
- Docker and Docker Compose

## Running with Docker Compose

### 1. Prerequisites

- Docker installed and running
- Docker Compose available
- Git installed

### 2. Clone the Repository

```bash
git clone -b unit-04-docker https://github.com/Biggen8990/todo_api.git
cd todo_api
```

### 3. Environment Setup

```bash
cp .env.example .env
```

Update the variables in `.env` using the following format:

```env
JWT_SECRET=your_secret_key
POSTGRES_USER=todo_user
POSTGRES_PASSWORD=your_database_password
POSTGRES_DB=todo_db
DATABASE_URL=postgresql+psycopg://todo_user:your_database_password@db:5432/todo_db
```

Use a long, random JWT secret.

The database credentials in DATABASE_URL must match the
PostgreSQL environment variables. URL-encode any special
characters in the password when used in DATABASE_URL.

Do not commit or share the actual .env file.

### 4. Build and Run

Start the database first using a separate Compose project name:

```bash
docker compose -p todo_fresh up -d db
```

Wait until PostgreSQL is ready to accept connections.
You can check its status using:

```bash
docker compose -p todo_fresh logs db
```

Then build and start the application:

```bash
docker compose -p todo_fresh up --build
```

Database migrations run automatically through entrypoint.sh
before Gunicorn starts the application.

### 5. Verify the Application

Open a second terminal in the project root.

Check the health endpoint:

```bash
curl -i http://localhost:8000/health
```

Expected response: HTTP 200 OK

```json
{"status":"ok"}
```

Register a test user:

```bash
curl -i -X POST http://localhost:8000/register -H "Content-Type: application/json" -d '{"username":"compose_test","password":"ComposeTest123456!"}'
```

Log in:

```bash
curl -i -X POST http://localhost:8000/login -H "Content-Type: application/json" -d '{"username":"compose_test","password":"ComposeTest123456!"}'
```

Copy the JWT from the login response and store it
temporarily in a terminal variable:

```bash
TOKEN="your_access_token"
```

Create a task:

```bash
curl -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -d '{"title":"Compose persistence test"}'
```

Retrieve the tasks:

```bash
curl -i http://localhost:8000/tasks -H "Authorization: Bearer $TOKEN"
```

### 6. Verify Database Persistence

Stop the containers:

```bash
docker compose -p todo_fresh down
```

Restart the database:

```bash
docker compose -p todo_fresh up -d db
```

Wait until PostgreSQL is ready, then restart the application:

```bash
docker compose -p todo_fresh up -d
```

Retrieve the tasks again:

```bash
curl -i http://localhost:8000/tasks -H "Authorization: Bearer $TOKEN"
```

The previously created task should still exist with its
original ID and creation timestamp.

PostgreSQL data is preserved using the named Docker
volume todo_pg_data.

Do not use docker compose down -v unless you intend
to delete the stored database data.

## Authentication and Ownership

Protected routes require a valid JWT.

Users can only access, update, or delete their own tasks.

- 401: Missing or invalid authentication.
- 403: Authenticated user does not own the requested task.
- 404: Requested task does not exist.

## Error Handling

Task validation and access errors use a consistent JSON
response containing three fields:

- code: Identifies the type of error.
- field: Identifies the associated field or resource.
- message: Provides a readable explanation of the error.

Centralized Flask error handlers are configured for
HTTP status codes 400, 401, 403, 404, 405, and 500.

## Live Deployment

The application is deployed on Render using Docker
and Gunicorn, with PostgreSQL hosted on Neon.

Database credentials and JWT secrets are supplied
through environment variables.

Base URL:
https://todo-api-i9js.onrender.com

Health endpoint:
https://todo-api-i9js.onrender.com/health