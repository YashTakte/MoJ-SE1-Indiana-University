# MoJ Capstone – Final Architectural Report (A18)

**Team:** Commit Crew (Team 3)  
**Repository:** FA25-SE1-Team03-moj  
**Branch:** final-submission-A18

---

## Getting Started

To run the entire application, simply execute:

```bash
docker-compose up --build
```

This single command starts all services (web, db, ai-service, frontend), runs database migrations automatically, and makes the app ready to use.

---

## Section A: Architectural Blueprint

### System Architecture Diagram

![Architecture Diagram](https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/assets/29249/06098287-8c13-4c89-98a5-7459a3983b8c)

### The 4-Layer Stack

Our MoJ application follows a clean 4-layer architecture:

**Layer 1: Presentation Layer (Frontend)**
- The user interface that runs in the browser
- Shows jokes, ratings, and user interactions
- Communicates with the backend through HTTP/JSON requests

**Layer 2: Application Layer (Web Service)**
- Flask application that handles all business logic
- Manages authentication, authorization, and API endpoints
- Acts as the brain of the application

**Layer 3: Data Layer (Database)**
- PostgreSQL database storing all persistent data
- Holds users, jokes, ratings, and audit logs
- Only the Web Service talks to the database

**Layer 4: External Services (AI Service)**
- Independent microservice for joke rating
- Analyzes jokes and returns ratings with scores
- Runs separately so it can be updated or scaled independently

### How Components Communicate

**Frontend ↔ Web Service**
- Communication: HTTP/JSON requests
- The frontend sends requests like "get all jokes" or "submit a new joke"
- The web service responds with JSON data

**Web Service ↔ Database**
- Communication: SQLAlchemy ORM
- Web service reads and writes data using Python objects
- Database handles persistence and enforces data integrity

**Web Service ↔ AI Service**
- Communication: HTTP POST requests
- When a joke needs rating, web service sends it to AI service
- AI service analyzes the joke and returns a rating (G, PG, PG-13, R) with a score

**Key Point:** Only the Web Service talks to both the Database and AI Service. This keeps things organized and secure.

---

## Section B: Security and Auditing Narrative

### Authentication with Flask-Login

**Why Flask-Login?**

We chose Flask-Login because it's reliable, well-tested, and handles user sessions without us having to reinvent the wheel. It integrates smoothly with Flask and provides everything we need for user authentication.

**How Authentication Works:**

1. **User Registration:**
   - User submits username, email, and password
   - Password is hashed using `generate_password_hash()` from Werkzeug
   - Only the hash is stored in the database—never the plain password

2. **User Login:**
   - User enters credentials
   - We verify the password using `check_password_hash()`
   - If correct, we call `login_user()` which creates a session
   - Flask stores a signed cookie (protected by `SECRET_KEY`) in the browser

3. **Protected Routes:**
   - Routes with `@login_required` check if the user is logged in
   - If not authenticated, Flask redirects to the login page
   - The session cookie tells Flask who the current user is

**Security Features:**
- Passwords are hashed with strong algorithms (never stored in plain text)
- Session cookies are cryptographically signed (can't be tampered with)
- Automatic timeout and logout functionality

### Authorization with RBAC (Role-Based Access Control)

We implemented RBAC to separate regular users from administrators. Here's our decorator:

```python
from functools import wraps
from flask import abort
from flask_login import current_user

def admin_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        # Check if user is logged in AND has admin role
        if not current_user.is_authenticated or current_user.role != "admin":
            abort(403)  # Forbidden - access denied
        return view_func(*args, **kwargs)
    return wrapped_view
```

**How We Use It:**

```python
@app.route("/admin_panel")
@admin_required
def admin_panel():
    # Only admins can reach this code
    return render_template("admin.html")
```

**How It Protects Admin Routes:**

1. First, it checks if the user is logged in (`current_user.is_authenticated`)
2. Then, it checks if the user has the role of "admin" (`current_user.role != "admin"`)
3. If either check fails, it immediately returns HTTP 403 (Forbidden)
4. Only authenticated users with `role = "admin"` can access the route

This protects sensitive features like:
- Admin panel
- User management
- Audit log export
- History pruning

### Audit Logging

**Where Logs Are Stored:**

1. **Database (user_action table):** Structured audit logs for important events
2. **Docker Logs (stdout):** Application prints to standard output, captured by Docker

**What We Log:**

Every significant user action creates a database record with:
- **user_id** (who performed the action)
- **action_type** (what they did: LOGIN, CREATE_JOKE, EDIT_JOKE, DELETE_JOKE, etc.)
- **timestamp** (when it happened)
- **target_type** and **target_id** (what was affected)
- **details** (human-readable description)

**Example Audit Log Entry:**

```
user_id: 2
action_type: CREATE_JOKE
timestamp: 2025-12-09T14:30:45Z
target_type: joke
target_id: 17
details: User created a new joke via /submit_joke
```

**What This Tells Us:**
- **Who:** User with ID 2
- **What:** Created a joke
- **When:** December 9, 2025 at 2:30 PM
- **Target:** Joke #17

Admins can view these logs in the admin panel, export them as CSV, or prune old entries. This creates a clear audit trail for security reviews and debugging.

---

## Section C: Engineering Pragmatism Review

### Three 12-Factor App Principles

**1. Config – Store Configuration in the Environment**

**What We Do:**
- All configuration (SECRET_KEY, DATABASE_URI, AI service URL) comes from environment variables
- No secrets hardcoded in the code
- Set in `docker-compose.yml` and loaded by Flask

**Why This Matters:**
- Same code runs in development, staging, and production
- Just change environment variables, no code changes needed
- Secrets stay out of version control (Git)
- Makes deployment simpler and more secure

**Example:**
```python
SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key-change-me"
SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or _default_sqlite_uri
AI_SERVICE_URL = os.environ.get('AI_SERVICE_URL')
```
**Pragmatic Note:** We use `or` fallbacks for local development (like `"dev-secret-key-change-me"` and SQLite). In production (Docker), environment variables override these defaults. This balances the 12-Factor config principle with developer convenience.

**2. Dependencies – Explicitly Declare and Isolate Dependencies**

**What We Do:**
- All Python packages listed in `requirements.txt`
- Each service runs in its own Docker container
- Virtual environments for local development

**Why This Matters:**
- No "works on my machine" problems
- Anyone can run `docker-compose up` and get the exact same environment
- Clear visibility into what packages we use
- Easy to update or audit dependencies

**Example:**
```
Flask==3.1.2
Flask-Login==0.6.3
Flask-SQLAlchemy==3.1.1
psycopg2-binary
```

**3. Logs – Treat Logs as Event Streams**

**What We Do:**
- Application writes logs to stdout (standard output)
- Docker captures these logs automatically
- Structured audit events stored in database
- No log file management inside containers

**Why This Matters:**
- In production, logs can be shipped to centralized monitoring (like CloudWatch or Datadog)
- Docker handles log rotation and storage
- Easy to search and analyze logs
- Follows cloud-native best practices

### Decoupling: API-First Architecture Benefits

**The Evolution:**

**Before (Traditional Monolithic):**
- Frontend and backend tightly coupled
- HTML templates rendered on the server
- Hard to build mobile apps or other clients
- Everything had to be deployed together

**After (API-First Decoupled):**
- Backend exposes clean JSON API endpoints (`/api/jokes`)
- Frontend is a separate service
- AI Service runs independently
- Each component can be developed and deployed separately

**Engineering Benefits:**

**1. Multiple Clients with One Backend**
- Our JSON API can serve web browsers, mobile apps, CLI tools, or chatbots
- No backend changes needed for new clients
- Example: We could build an iOS app that uses `/api/jokes` without touching the Flask code

**2. Independent Scaling**
- If AI rating becomes slow, we can scale up just the AI Service
- Frontend can scale separately from backend
- More efficient use of resources

**3. Team Flexibility**
- Frontend team works on UI/UX independently
- Backend team focuses on APIs and business logic
- Teams don't block each other

**4. Technology Freedom**
- Frontend can be React, Vue, or plain JavaScript
- Could rebuild frontend without changing backend
- Can swap AI service for a better model later

**Future Feature Enabled by This Design:**

**Example: Mobile App for Joke Rating**

Because we have a clean API-first architecture, we could build a mobile app (iOS/Android) that:
- Authenticates users via `/api/login`
- Fetches jokes from `/api/jokes`
- Submits new jokes via POST to `/api/jokes`
- Displays ratings and scores

**Without changing a single line of backend code.**

The backend doesn't care whether the request comes from a web browser, mobile app, or command-line tool. As long as the client speaks HTTP/JSON, it works.

This is the power of decoupling: the same backend supports multiple frontends, making our application much more flexible and future-proof.

---

## Conclusion

This capstone project demonstrates the journey from a simple Flask application to a production-ready, scalable system. We learned to think about:

- **Architecture:** Clean separation of concerns across 4 layers
- **Security:** Proper authentication, authorization, and audit logging
- **Pragmatism:** Following 12-Factor principles for cloud-native design
- **Decoupling:** Building APIs that enable future growth

The result is not just working code, but code that's understandable, maintainable, and ready to evolve.
