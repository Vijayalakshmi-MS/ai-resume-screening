# AI Resume Screening Backend Overview

This document provides a detailed breakdown of the backend architecture. The backend is built using **FastAPI** and **PostgreSQL** (via SQLAlchemy ORM). 

The project follows a standard layered architecture, separating routing, business logic, database models, and data validation.

---

## 📂 Folder & File Breakdown

The code is organized into specific directories under `app/`. Each directory handles a distinct responsibility.

### 1. `app/main.py` (The Entry Point)
This is the heart of the backend. When you run `uvicorn app.main:app`, this file executes. It initializes the FastAPI application, ensures the database tables are created, and mounts all the routers (endpoints) so they are available over HTTP.

### 2. `app/core/` (Configuration & Shared Utilities)
This folder contains the core infrastructure that everything else relies on.
- **`config.py`**: Loads environment variables from your `.env` file (like `DATABASE_URL` and `SECRET_KEY`).
- **`database.py`**: Establishes the connection to PostgreSQL and sets up the SQLAlchemy ORM session factory (`SessionLocal`).
- **`dependencies.py`**: Contains functions that get injected into routes. The most important ones are `get_db` (provides a database connection per request) and the RBAC security checks (`get_current_user`, `require_admin`, `require_hr`, etc.) which verify JWT tokens and block unauthorized users.

### 3. `app/models/` (Database Tables)
This folder defines your database structure. Each Python class here directly maps to a table in PostgreSQL.
- **`user.py`**: Defines the `users` table for staff login credentials and roles.
- **`candidate.py`**: Defines the `candidates` table for candidate profiles.
- **`job.py`**: Defines the `jobs` table.
- **`application.py`**: Defines the `applications` table, tracking which candidate applied to which job.
- **`resume.py`**: Defines the `resumes` table, storing parsed resume text.
- **`screening_result.py`**: Defines the `screening_results` table, storing the AI scores linking a Candidate to a Job.

### 4. `app/schemas/` (Data Validation)
While models handle the database, schemas handle the **API payload validation**. Powered by **Pydantic V2**, these define what JSON the API expects in requests and what JSON it sends in responses.
- **`auth_schema.py` & `user_schema.py`**: Validates login payloads and registration requests.
- **`job_schema.py`**: Validates job creation data. Uses `from_attributes = True` to easily convert SQLAlchemy models into JSON.
- **`screening_schema.py`**: Validates AI screening results.

### 5. `app/routers/` (API Endpoints / Controllers)
This folder defines the actual API URLs (e.g., `POST /jobs/`). They receive requests, apply dependency checks (like "is this user HR?"), and call the database.
- **`auth.py`**: Handles public candidate registration and login (generating JWTs).
- **`users.py`**: Handles Admin-only tasks like creating staff accounts.
- **`jobs.py`**: Handles job creation and fetching lists.
- **`resumes.py`**: Handles resume uploading and checking application status.
- **`screening.py`**: The logic that triggers the AI matching algorithm to score applicants.

### 6. `app/services/` (Business Logic)
This is where reusable complex logic lives to keep the routers clean.
- **`auth_service.py`**: Handles the dirty work of querying users, hashing passwords securely, and creating new user records.

---

## 🔀 Application Flow Diagram

Here is a conceptual flow diagram showing how a single HTTP request travels through the layers of the backend structure.

```mermaid
graph TD
    %% Define User Interface / Client
    Client((Client App / Swagger UI))

    %% Define App Layers
    subgraph FastAPI Application
        Main[app/main.py]
        
        subgraph Routers Layer
            Router[app/routers/*.py]
        end

        subgraph Core Dependencies
            Auth[Dependencies: Token & Role Check]
            DB_Dep[Dependencies: get_db]
        end

        subgraph Validation Layer
            Schemas[app/schemas/*.py]
        end

        subgraph Business Logic Layer
            Service[app/services/*.py]
        end

        subgraph Database Models Layer
            Models[app/models/*.py]
        end
    end

    %% Define external database
    PostgreSQL[(PostgreSQL DB)]

    %% Flow of Request
    Client -- 1. HTTP Request (JSON) --> Main
    Main -- Routes Request --> Router
    
    %% Dependencies
    Router -- 2. Check Security --> Auth
    Router -- 3. Request DB Session --> DB_Dep
    Auth -. Validates JWT Token .-> Router
    
    %% Validation
    Router -- 4. Validate Input --> Schemas
    Schemas -. Returns Valid Data .-> Router

    %% Execution
    Router -- 5. Execute Logic --> Service
    Service -- 6. Interact with Data --> Models
    
    %% DB connection
    Models -- 7. SQLAlchemy ORM queries --> PostgreSQL
    PostgreSQL -- Returns DB Rows --> Models
    
    %% Response
    Models -. Mapped Data .-> Router
    Router -- 8. Format Output --> Schemas
    Schemas -. Valid JSON .-> Client
```

### Flow Breakdown (Step-by-Step)
1. The **Client** sends an HTTP request to `main.py`, which routes it to a specific **Router**.
2. The **Router** pauses and runs the `Depends()` functions from **`core/dependencies.py`** to check if the user is authorized.
3. The **Router** validates the incoming JSON against a **Schema**.
4. The **Router** calls a **Service** function (or runs logic directly).
5. The logic interacts with the database **Models** to construct an SQL query.
6. The query runs against **PostgreSQL** and returns rows to the Model.
7. The Model maps the data back through an output **Schema** and returns it as JSON to the Client.
