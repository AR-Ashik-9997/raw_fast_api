# FastAPI Todo API

A role-based REST API for user authentication and todo management, built with
FastAPI, SQLAlchemy, Pydantic, and JWT.

## Features

- User registration and login
- BCrypt password hashing
- OAuth2-compatible JWT authentication
- Personal todo creation, reading, updating, and deletion
- User-specific data isolation
- Admin access to all todos
- Automatic OpenAPI and Swagger documentation
- SQLAlchemy database models with SQL schema examples

## Technology Stack

- **FastAPI** - API framework
- **SQLAlchemy** - ORM and database access
- **PyMySQL** - MySQL database driver
- **Pydantic** - Request and response validation
- **python-jose** - JWT creation and validation
- **Passlib** - Password hashing
- **Uvicorn** - ASGI server
- **pytest** - Testing framework
- **Ruff** - Python linting and formatting
- **pre-commit** - Automated source checks

## Project Structure

```text
.
|-- main.py                  # Application entry point and todo endpoints
|-- database.py              # SQLAlchemy engine and session configuration
|-- models.py                # User and Todo database models
|-- router/
|   |-- auth.py              # Registration, login, and JWT utilities
|   `-- admin.py             # Administrative todo endpoints
|-- MySQLScript.sql          # Reference MySQL schema
|-- PostgreSQLScript.sql     # Reference PostgreSQL schema
|-- requirements.txt         # Python dependencies
|-- .pre-commit-config.yaml  # Pre-commit and Ruff configuration
`-- .gitignore               # Repository ignore rules
```

## Data Model

### Users

| Field | Type | Description |
| --- | --- | --- |
| `id` | Integer | Primary key |
| `email` | String | User email address |
| `username` | String | Unique login name |
| `firstname` | String | User first name |
| `lastname` | String | User last name |
| `hash_password` | String | BCrypt password hash |
| `is_active` | Boolean | Account status |
| `role` | String | User role, such as `user` or `admin` |

### Todos

| Field | Type | Description |
| --- | --- | --- |
| `id` | Integer | Primary key |
| `title` | String | Todo title |
| `description` | String | Todo description, limited to 100 characters |
| `priority` | Integer | Priority value from 1 to 5 |
| `completed` | Boolean | Completion status |
| `owner_id` | Integer | ID of the owning user |

## Getting Started

### Prerequisites

- Python 3.10 or newer
- A running MySQL server
- A MySQL database named `todoapplicationdatabase`

### Installation

1. Clone the repository and enter the project directory.

```powershell
cd E:\Project\API
```

2. Create and activate a virtual environment.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Install dependencies.

```powershell
python -m pip install -r requirements.txt
```

4. Configure the MySQL connection in `database.py` if the host, port,
   username, password, or database name differs from the current settings.

5. Start the application.

```powershell
uvicorn main:app --reload
```

The API is available at `http://127.0.0.1:8000`.

Interactive API documentation is available at:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## API Endpoints

### Authentication

| Method | Endpoint | Authentication | Description |
| --- | --- | --- | --- |
| `POST` | `/createuser` | None | Create a new user |
| `POST` | `/login` | None | Obtain a JWT access token |

Example registration body:

```json
{
  "email": "user@example.com",
  "username": "exampleuser",
  "firstname": "Example",
  "lastname": "User",
  "password": "strong-password",
  "role": "user"
}
```

The login endpoint uses form data rather than JSON:

```text
username=exampleuser
password=strong-password
```

Include the returned bearer token in protected requests:

```text
Authorization: Bearer <access-token>
```

### Todos

| Method | Endpoint | Authentication | Description |
| --- | --- | --- | --- |
| `GET` | `/` | User | List todos owned by the authenticated user |
| `GET` | `/todo/{todo_id}` | User | Get a specific owned todo |
| `POST` | `/create/` | User | Create a todo |
| `PUT` | `/edit/{todo_id}` | User | Update a todo owned by the user |
| `DELETE` | `/delete/{todo_id}` | User | Delete a todo owned by the user |

Example todo body:

```json
{
  "id": 1,
  "title": "Prepare project documentation",
  "description": "Write the API setup and usage guide",
  "priority": 3,
  "completed": false
}
```

The `id` field is currently included in the Pydantic create request model.
The application also assigns database ownership through the authenticated
user's ID.

### Admin

| Method | Endpoint | Authentication | Description |
| --- | --- | --- | --- |
| `GET` | `/admin/todo` | Admin | List todos for all users |
| `DELETE` | `/admin/delete/{todo_id}` | Admin | Delete any todo by ID |

## Development

Run the pytest suite:

```powershell
pytest
```

Install the pre-commit hooks:

```powershell
pre-commit install
pre-commit run --all-files
```

The configured hooks check trailing whitespace, file endings, YAML syntax,
large files, Ruff lint rules, and Ruff formatting.

Run tests:

```powershell
pytest
```

## Configuration Notes

The database URL and JWT settings are currently defined directly in
`database.py` and `router/auth.py`. For production use, move these values to
environment variables and exclude secrets from source control. The JWT secret
should be a strong, randomly generated value and the database credentials
should use a least-privilege account.

## License

No license is currently declared. Add a license file before distributing or
publishing the project.
