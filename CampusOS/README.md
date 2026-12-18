# CampusOS

CampusOS is a personal academic operating system for tracking attendance, assignments, and GPA/CGPA trajectories.

---

## 1. Architecture Overview

CampusOS is structured as a containerized three-tier application connected via a Docker bridge network (`campusos_network`):

```mermaid
flowchart LR
    Client["Next.js PWA (frontend/)"] -->|HTTPS / REST + Bearer JWT| API["FastAPI Backend (backend/)"]
    API -->|JWTAuthMiddleware| Routers["/v1/* Routers"]
    Routers --> Services["Service Layer (Academic, GPA, Alerts)"]
    Services -->|SQLAlchemy + PyMySQL| DB[("MySQL 8.0 (mysql_data)")]
```

- **Frontend (`frontend/`)**: Next.js App Router PWA styled with Tailwind CSS, featuring a responsive Dashboard (`/app/page.tsx`), Subject Detail view (`/app/subjects/[id]/page.tsx`), Tasks view (`/app/tasks/page.tsx`), and offline caching via `public/sw.js` and `public/manifest.json`.
- **Backend (`backend/`)**: FastAPI application (`main.py`) protected by `JWTAuthMiddleware` (`middleware/auth.py`). Business logic is separated into service modules (`services/academic.py`, `services/gpa.py`, `services/alerts.py`).
- **Database (`mysql:8.0`)**: Persistent MySQL container (`campusos_mysql`) initialized on startup via `db_init.py` and SQLAlchemy ORM models (`models.py`).

---

## 2. Setup Guide (Docker Compose)

1. **Clone the repository** and navigate to the project root:
   ```bash
   cd CampusOS
   ```

2. **(Optional) Configure environment variables**:
   The `docker-compose.yml` file provides defaults for local development, or you can override them in a `.env` file:
   ```env
   MYSQL_ROOT_PASSWORD=rootpassword
   MYSQL_DATABASE=campusos
   MYSQL_USER=campusos_user
   MYSQL_PASSWORD=campusos_password
   JWT_SECRET_KEY=change-me-in-production-super-secret-key
   ```

3. **Start the services**:
   ```bash
   docker compose up --build -d
   ```
   This starts `campusos_mysql` (port `3306`) and `campusos_backend` (port `8000`) on `campusos_network`. The backend waits for MySQL's healthcheck before starting and automatically creates all database tables via `init_db()`.

4. **Verify the API**:
   - Health check: `GET http://localhost:8000/health`
   - Interactive OpenAPI docs: `http://localhost:8000/docs`

---

## 3. API Reference (`/v1/*`)

All endpoints except `/v1/register`, `/v1/login`, and `/health` require an `Authorization: Bearer <access_token>` header.

### Auth

#### `POST /v1/register`
Register a new user.
- **Request**:
  ```json
  {
    "email": "student@campus.edu",
    "password": "strongpassword123",
    "full_name": "Alex Rivera"
  }
  ```
- **Response (`201 Created`)**:
  ```json
  {
    "id": 1,
    "email": "student@campus.edu",
    "full_name": "Alex Rivera",
    "is_active": true
  }
  ```

#### `POST /v1/login`
Authenticate and receive a JWT access token.
- **Request**:
  ```json
  {
    "email": "student@campus.edu",
    "password": "strongpassword123"
  }
  ```
- **Response (`200 OK`)**:
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer"
  }
  ```

---

### Semesters

#### `POST /v1/semesters`
Create a semester.
- **Request**:
  ```json
  {
    "name": "Fall 2026",
    "start_date": "2026-08-15",
    "end_date": "2026-12-15",
    "is_current": true
  }
  ```
- **Response (`201 Created`)**:
  ```json
  {
    "id": 1,
    "user_id": 1,
    "name": "Fall 2026",
    "start_date": "2026-08-15",
    "end_date": "2026-12-15",
    "is_current": true
  }
  ```

#### `GET /v1/semesters`
List all semesters for the authenticated user (`200 OK`, array of semester objects).

#### `GET /v1/semesters/{semester_id}`
Retrieve a specific semester (`200 OK`).

#### `PUT /v1/semesters/{semester_id}`
Update a semester (`200 OK`, partial fields supported).

#### `DELETE /v1/semesters/{semester_id}`
Delete a semester (`204 No Content`).

#### `GET /v1/semesters/{semester_id}/attendance-risks`
Detect subjects in the semester with attendance below `75%`.
- **Response (`200 OK`)**:
  ```json
  [
    {
      "subject_id": 2,
      "subject_code": "CS201",
      "subject_name": "Data Structures",
      "attendance_pct": 68.75,
      "threshold_pct": 75.0,
      "present_count": 11,
      "total_conducted": 16,
      "risk_level": "critical"
    }
  ]
  ```

---

### Subjects

#### `POST /v1/subjects`
Create a subject linked to an existing `semester_id`.
- **Request**:
  ```json
  {
    "semester_id": 1,
    "code": "CS201",
    "name": "Data Structures",
    "credits": 4.0,
    "target_attendance_pct": 75.0
  }
  ```
- **Response (`201 Created`)**:
  ```json
  {
    "id": 2,
    "semester_id": 1,
    "code": "CS201",
    "name": "Data Structures",
    "credits": 4.0,
    "target_attendance_pct": 75.0
  }
  ```

#### `GET /v1/subjects`
List subjects, optionally filtered by `?semester_id=1` (`200 OK`).

#### `GET /v1/subjects/{subject_id}`
Retrieve a specific subject (`200 OK`).

#### `PUT /v1/subjects/{subject_id}`
Update a subject (`200 OK`).

#### `DELETE /v1/subjects/{subject_id}`
Delete a subject (`204 No Content`).

---

### Attendance

#### `GET /v1/subjects/{subject_id}/attendance`
Retrieve all attendance logs for a subject (`200 OK`).

#### `POST /v1/subjects/{subject_id}/attendance`
Log today's attendance (`"P"`, `"A"`, or `"C"`). Enforces one log per subject per day (`409 Conflict` if already logged).
- **Request**:
  ```json
  {
    "status": "P",
    "notes": "Attended lecture"
  }
  ```
- **Response (`201 Created`)**:
  ```json
  {
    "id": 10,
    "subject_id": 2,
    "date": "2026-12-05",
    "status": "present",
    "notes": "Attended lecture"
  }
  ```

---

### Assignments

#### `POST /v1/assignments`
Create an assignment linked to a `subject_id`.
- **Request**:
  ```json
  {
    "subject_id": 2,
    "title": "Binary Trees Lab",
    "assignment_type": "lab",
    "priority": 4,
    "description": "Implement AVL rotations",
    "due_date": "2026-12-06T23:59:00",
    "status": "Pending",
    "weight_pct": 15.0,
    "score": null
  }
  ```
- **Response (`201 Created`)**: Returns the created assignment object.

#### `GET /v1/assignments`
List assignments, optionally filtered by `?status=Pending` (or `Submitted`) and/or `?subject_id=2` (`200 OK`).

#### `GET /v1/assignments/{assignment_id}`
Retrieve a specific assignment (`200 OK`).

#### `PUT /v1/assignments/{assignment_id}`
Update an assignment (`200 OK`).

#### `DELETE /v1/assignments/{assignment_id}`
Delete an assignment (`204 No Content`).

---

### GPA & Simulation

#### `GET /v1/gpa/summary`
Calculate per-semester SGPA and cumulative CGPA.
- **Response (`200 OK`)**:
  ```json
  {
    "cgpa": 8.75,
    "total_credits": 20.0,
    "semesters": [
      {
        "semester_id": 1,
        "semester_name": "Fall 2026",
        "credits_counted": 20.0,
        "sgpa": 8.75
      }
    ]
  }
  ```

#### `POST /v1/gpa/simulate`
Calculate the minimum required average grade point in remaining credits to reach a target CGPA.
- **Request**:
  ```json
  {
    "target_cgpa": 9.0,
    "remaining_credits": 16.0,
    "max_grade_point": 10.0
  }
  ```
- **Response (`200 OK`)**:
  ```json
  {
    "current_cgpa": 8.75,
    "current_credits": 20.0,
    "target_cgpa": 9.0,
    "remaining_credits": 16.0,
    "required_avg_grade_point": 9.31,
    "is_achievable": true,
    "max_grade_point": 10.0
  }
  ```

---

### Dashboard

#### `GET /v1/dashboard/alerts`
Retrieve a prioritized list of actionable alerts combining urgent/overdue assignments and attendance risks (`200 OK`).
- **Response (`200 OK`)**:
  ```json
  [
    {
      "id": "assignment-1",
      "source": "assignment",
      "severity": "critical",
      "priority_score": 100,
      "title": "Overdue: Binary Trees Lab",
      "message": "Assignment 'Binary Trees Lab' was due at 2026-12-05T12:00:00.",
      "metadata": {
        "assignment_id": 1,
        "subject_id": 2,
        "due_date": "2026-12-05T12:00:00",
        "priority": 4
      }
    }
  ]
  ```
