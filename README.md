# TaskFlow — Task Management System

A complete task management system built with Python (Flask) backend and React (TypeScript) frontend.

## Overview

**TaskFlow** is a full-featured task management system that allows users to:
- Register and authenticate securely with JWT tokens
- Create and manage projects
- Create, assign, and track tasks within projects
- Filter tasks by status and assignee
- Organize work with priority levels and due dates

### Tech Stack

**Backend:**
- Python 3.11
- Flask (REST API framework)
- PostgreSQL (database)
- SQLAlchemy (ORM)
- Flask-JWT-Extended (authentication)
- bcrypt (password hashing with cost 12)

**Frontend:**
- React 18 with TypeScript
- Vite (build tool)
- TailwindCSS (styling)
- Radix UI (component primitives)
- React Router (navigation)
- Axios (HTTP client)

**Infrastructure:**
- Docker & Docker Compose
- Nginx (frontend reverse proxy)
- Multi-stage Docker builds for optimization

---

## Architecture Decisions

### Why Python Instead of Go?

While the original assignment suggested Go, I chose **Python with Flask** for the following reasons:
- **Developer familiarity**: Python offers faster development cycles with less boilerplate
- **Rich ecosystem**: Flask, SQLAlchemy, and JWT libraries are mature and well-documented
- **Type safety**: Using Python with proper type hints provides similar benefits to Go's type system
- **Container size**: Multi-stage builds keep the final image small (~100MB)

The architecture remains production-ready with:
- Proper error handling and logging
- Graceful shutdown on SIGTERM
- JWT authentication with 24-hour expiry
- bcrypt password hashing (cost 12)
- Structured JSON responses with correct HTTP status codes

### Database Design

The database schema uses:
- **UUID primary keys** for security and distributed systems compatibility
- **Enum types** for status and priority (enforced at database level)
- **Proper foreign keys** with cascade deletes for data integrity
- **Indexes** on email and foreign keys for query performance
- **Timestamps** (created_at, updated_at) for audit trails

### Frontend Architecture

The React frontend is structured with:
- **Context API** for global auth state (persisted in localStorage)
- **Protected routes** that redirect unauthenticated users
- **Optimistic UI updates** for task status changes
- **Radix UI** for accessible, unstyled components
- **Tailwind CSS** for rapid, consistent styling
- **TypeScript** for type safety and better developer experience

### Notable Tradeoffs

**What's included:**
- ✅ Complete CRUD operations for projects and tasks
- ✅ JWT authentication with secure password hashing
- ✅ Responsive design (mobile-first, tested at 375px and 1280px)
- ✅ Loading and error states throughout the UI
- ✅ Database seeding for immediate testing
- ✅ Proper HTTP status codes (401 vs 403, etc.)
- ✅ Multi-stage Docker builds
- ✅ Automatic table creation on startup

**What's intentionally omitted:**
- ❌ Traditional migrations (using SQLAlchemy's create_all for simplicity)
- ❌ Pagination (list endpoints return all items)
- ❌ Real-time updates via WebSocket
- ❌ Drag-and-drop task reordering
- ❌ Dark mode
- ❌ Comprehensive test coverage
- ❌ User profile management
- ❌ Forgot password flow

---

## Running Locally

### Prerequisites
- **Docker** and **Docker Compose** installed
- No other software required

### Quick Start

```bash
# Clone the repository
git clone https://github.com/your-username/taskflow-greening-india.git
cd taskflow-greening-india

# Copy environment variables
cp .env.example .env

# (Optional) Edit .env to change default passwords
# nano .env

# Start all services
docker compose up --build

# Wait for services to start (~1-2 minutes on first build)
# You'll see "Database seeded successfully!" when ready
```

The application will be available at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000
- **Database**: localhost:5432

### Stopping the Application

```bash
# Stop all services
docker compose down

# Stop and remove volumes (deletes database data)
docker compose down -v
```

---

## Running Migrations

Migrations are **automatic** in this implementation. On every backend container start:

1. Database tables are created if they don't exist (`db.create_all()`)
2. Seed data is inserted if not already present (idempotent)

This approach was chosen for simplicity and works well for development/demo purposes.

### Manual Database Access

If you need to access the database directly:

```bash
# Connect to PostgreSQL
docker exec -it taskflow_db psql -U taskflow_user -d taskflow

# Common queries
\dt                          # List tables
SELECT * FROM users;         # View users
SELECT * FROM projects;      # View projects
SELECT * FROM tasks;         # View tasks
```

---

## Test Credentials

The database is seeded with test users on first startup:

```
Email:    test@example.com
Password: password123
```

```
Email:    jane@example.com
Password: password123
```

You can also register a new account through the UI.

---

## API Reference

### Authentication

#### Register
```http
POST /auth/register
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "password123"
}

Response 201:
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": "uuid",
    "name": "John Doe",
    "email": "john@example.com",
    "created_at": "2026-04-13T..."
  }
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json

{
  "email": "test@example.com",
  "password": "password123"
}

Response 200:
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": { ... }
}
```

### Projects

All project endpoints require `Authorization: Bearer <token>` header.

#### List Projects
```http
GET /projects

Response 200:
{
  "projects": [
    {
      "id": "uuid",
      "name": "Website Redesign",
      "description": "Q2 project",
      "owner_id": "uuid",
      "created_at": "2026-04-13T..."
    }
  ]
}
```

#### Create Project
```http
POST /projects
Content-Type: application/json

{
  "name": "Mobile App",
  "description": "iOS and Android app"
}

Response 201: (returns created project)
```

#### Get Project Details
```http
GET /projects/:id

Response 200:
{
  "id": "uuid",
  "name": "Website Redesign",
  "description": "Q2 project",
  "owner_id": "uuid",
  "created_at": "2026-04-13T...",
  "tasks": [ ... ]
}
```

#### Update Project
```http
PATCH /projects/:id
Content-Type: application/json

{
  "name": "Updated Name",
  "description": "Updated description"
}

Response 200: (returns updated project)
```

#### Delete Project
```http
DELETE /projects/:id

Response 204: (no content)
```

### Tasks

#### List Project Tasks
```http
GET /projects/:id/tasks
GET /projects/:id/tasks?status=todo
GET /projects/:id/tasks?status=in_progress&assignee=uuid

Response 200:
{
  "tasks": [ ... ]
}
```

#### Create Task
```http
POST /projects/:id/tasks
Content-Type: application/json

{
  "title": "Implement login",
  "description": "Add JWT authentication",
  "status": "todo",
  "priority": "high",
  "assignee_id": "uuid",
  "due_date": "2026-04-20"
}

Response 201: (returns created task)
```

#### Update Task
```http
PATCH /tasks/:id
Content-Type: application/json

{
  "status": "done",
  "priority": "low"
}

Response 200: (returns updated task)
```

#### Delete Task
```http
DELETE /tasks/:id

Response 204: (no content)
```

### Error Responses

```json
// 400 Bad Request
{
  "error": "validation failed",
  "fields": {
    "email": "is required",
    "password": "must be at least 6 characters"
  }
}

// 401 Unauthorized
{
  "error": "unauthorized"
}

// 403 Forbidden
{
  "error": "forbidden"
}

// 404 Not Found
{
  "error": "not found"
}

// 500 Internal Server Error
{
  "error": "internal server error"
}
```

---

## What I'd Do With More Time

### High Priority
- **Proper migrations**: Switch from `create_all()` to Alembic for production-grade schema management
- **Unit & integration tests**: Achieve 80%+ coverage for both backend and frontend
- **Pagination**: Add limit/offset to list endpoints for scalability
- **Better error handling**: More specific error messages and recovery strategies
- **Input validation**: More comprehensive validation (e.g., date ranges, string lengths)
- **API documentation**: Auto-generated OpenAPI/Swagger docs

### Medium Priority
- **User management**: Profile editing, password reset, email verification
- **Task assignment UX**: Dropdown to select users when creating/editing tasks
- **Search & filters**: Full-text search across tasks and projects
- **Audit logs**: Track who changed what and when
- **Better seed data**: More diverse examples and edge cases
- **Performance monitoring**: Add logging/metrics for API response times

### Nice to Have
- **Drag-and-drop**: Reorder tasks and change status by dragging
- **Dark mode**: System-aware theme toggle
- **Real-time updates**: WebSocket or SSE for collaborative editing
- **File attachments**: Upload images/documents to tasks
- **Comments**: Discussion threads on tasks
- **Notifications**: Email or in-app notifications for assignments
- **Activity feed**: Timeline of recent changes across projects
- **Mobile app**: Native iOS/Android apps using React Native

### Technical Debt
- **Environment-specific configs**: Separate dev/staging/prod settings
- **Security hardening**: Rate limiting, CORS configuration, CSP headers
- **Database connection pooling**: Optimize for concurrent requests
- **Caching**: Redis for frequently accessed data
- **CI/CD pipeline**: Automated testing and deployment
- **Monitoring**: ELK stack or similar for production observability
- **Backup strategy**: Automated database backups

---

## Development Notes

### Running Without Docker

If you need to run services individually for development:

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://user:pass@localhost:5432/taskflow"
export JWT_SECRET_KEY="your-secret-key"

# Run
python app.py
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev  # Runs on http://localhost:5173
```

### Code Structure

```
taskflow/
├── backend/
│   ├── app.py              # Flask app initialization
│   ├── database.py         # Database configuration
│   ├── models.py           # SQLAlchemy models
│   ├── seed.py             # Database seeding
│   ├── routes/
│   │   ├── auth.py         # Authentication endpoints
│   │   ├── projects.py     # Project endpoints
│   │   └── tasks.py        # Task endpoints
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/     # Reusable UI components
│   │   ├── contexts/       # React context providers
│   │   ├── lib/            # Utilities and API client
│   │   ├── pages/          # Page components
│   │   ├── App.tsx         # Main app component
│   │   └── main.tsx        # Entry point
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## License

This project is created for the Greening India assignment and is available for review and educational purposes.
