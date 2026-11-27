
# InsightHub-AI

A multi-tenant project management backend built using Python, Django, Django REST Framework, and PostgreSQL.

## Features

- JWT authentication using SimpleJWT
- Multi-tenant organization architecture
- Role-Based Access Control (ADMIN, MANAGER, EMPLOYEE)
- Organization membership management
- Project CRUD operations
- Organization-level tenant data isolation
- Project search, filtering, sorting, and pagination
- Swagger UI and ReDoc API documentation
- Automated API tests

## Technology Stack

- Python
- Django
- Django REST Framework
- PostgreSQL
- SimpleJWT
- django-filter
- drf-spectacular
- python-dotenv

## Project Structure

```text
InsightHub-AI/
├── backend/
│   ├── apps/
│   │   ├── projects/
│   │   └── users/
│   ├── organizations/
│   ├── config/
│   ├── manage.py
│   ├── requirements.txt
│   └── schema.yml
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd InsightHub-AI/backend
```

### 2. Create and activate virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file inside the backend directory:

```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=inhub
DB_USER=postgres
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=5432
```

Never upload your `.env` file to GitHub.

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Create superuser

```bash
python manage.py createsuperuser
```

### 7. Start server

```bash
python manage.py runserver
```

## API Documentation

- Swagger: http://127.0.0.1:8000/api/docs/
- ReDoc: http://127.0.0.1:8000/api/redoc/
- OpenAPI Schema: http://127.0.0.1:8000/api/schema/

## Main API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/token/` | Obtain JWT tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| GET | `/api/organizations/<id>/me/` | Organization membership |
| GET | `/api/organizations/<id>/projects/` | List projects |
| POST | `/api/organizations/<id>/projects/` | Create project |
| GET | `/api/organizations/<id>/projects/<project_id>/` | Retrieve project |
| PATCH | `/api/organizations/<id>/projects/<project_id>/` | Update project |
| DELETE | `/api/organizations/<id>/projects/<project_id>/` | Delete project |

## Role Permissions

| Operation | ADMIN | MANAGER | EMPLOYEE |
|---|---|---|---|
| View projects | Yes | Yes | Yes |
| Create projects | Yes | Yes | No |
| Update projects | Yes | Yes | No |
| Delete projects | Yes | No | No |

## Running Tests

```bash
python manage.py test apps.projects
```

## Security

- Environment-based secret key and database credentials
- JWT authentication
- Organization-level data isolation
- Role-based permissions
- `.env` excluded through `.gitignore`

## Project Status

Core backend functionality implemented. Deployment and additional features are ongoing.
