# To-Do API

A personal to-do list REST API built with Python and Flask.

## Setup

Python version: 3.12

1. Create a virtual environment:
   `python3 -m venv .venv`

2. Activate the virtual environment on macOS/Linux:
   `source .venv/bin/activate`

3. Install the project dependencies:
   `pip install -r requirements.txt`

4. Start the Flask application:
   `flask --app "app:create_app('development')" run`


## Environment Variables

Copy `.env.example` to `.env` using:

`cp .env.example .env`

Then replace the placeholder values with your own settings.

- `JWT_SECRET` – A secret key used to sign authentication tokens so they can't be forged without the key. It should be long and random.
- `DATABASE_URL` – Tells the application which database to connect to. For local development, you can use `sqlite:///dev.db`.


## Migrations

Migrations are not set up yet for this project. Flask-Migrate has been configured, but no migrations have been created or ran yet.

## Error Handling

Task validation and access errors use a consistent JSON response containing three fields:

- `code`: Identifies the type of error.
- `field`: Identifies the field or resource associated with the error.
- `message`: Provides a readable explanation of the error.

Centralized Flask error handlers were added to the app factory in `app/__init__.py` for the following HTTP status codes:

- 400 – Bad Request
- 401 – Unauthorized
- 403 – Forbidden
- 404 – Not Found
- 405 – Method Not Allowed
- 500 – Internal Server Error

These handlers return standardized JSON responses instead of Flask's default HTML error pages when the corresponding HTTP errors are raised.

## Running with Docker Compose

### 1. Prerequisites

- Docker installed and running
- Docker Compose available
- Project repository cloned locally

Open a terminal in the project root directory.

### 2. Environment Setup

Create a local environment file by running:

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

The database credentials in DATABASE_URL must match the
PostgreSQL environment variables. URL-encode any special
characters in the password when used in DATABASE_URL.

Do not commit or share the actual .env file.

### 3. Build and Run

```bash
docker compose up --build
```

This builds the application image and starts the Flask
application and PostgreSQL containers.

### 4. Apply Database Migrations

Open a second terminal in the project root and run:

```bash
docker compose exec web flask --app "app:create_app('production')" db upgrade
```

Run this during the initial setup and whenever new
database migrations need to be applied.

### 5. Verify the Application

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
curl -i -X POST http://localhost:8000/register -H "Content-Type: application/json" -d '{"username":"compose_test","email":"compose@test.com","password":"ComposeTest123!"}'
```

Log in:

```bash
curl -i -X POST http://localhost:8000/login -H "Content-Type: application/json" -d '{"username":"compose_test","password":"ComposeTest123!"}'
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

Retrieve the task:

```bash
curl -i http://localhost:8000/tasks -H "Authorization: Bearer $TOKEN"
```

Stop and restart the containers:

```bash
docker compose down
docker compose up -d
```

Once both containers are running, retrieve the tasks again:

```bash
curl -i http://localhost:8000/tasks -H "Authorization: Bearer $TOKEN"
```

The previously created task should still exist with its
original ID and creation timestamp.

PostgreSQL data is preserved using the named Docker
volume todo_pg_data.

Do not use docker compose down -v unless you intend
to delete the stored database data.