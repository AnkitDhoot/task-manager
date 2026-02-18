# Task Manager - Technical Walkthrough

## Project Overview

I built a task management system that focuses on demonstrating solid software engineering practices rather than feature complexity. The goal was to show how to structure a system that remains maintainable and correct as it evolves.

The stack is straightforward: Flask backend with SQLAlchemy, React frontend, and PostgreSQL/SQLite for the database. I used pytest for testing and JWT for authentication.

## Architecture & Structure

### Backend Organization

The backend follows Flask's application factory pattern, which lets me create multiple app instances for testing with different configurations. I organized routes using blueprints - one for authentication and one for task management.

```
backend/
├── app/
│   ├── models/          # User and Task models with validation
│   ├── routes/          # auth and tasks endpoints
│   └── __init__.py      # App factory
├── tests/               # 25+ tests
└── config.py
```

The key decision here was putting validation logic directly in the models. This means the database itself enforces business rules - you can't save a task with an invalid status or an empty title. It's more code upfront, but it prevents entire categories of bugs.

### Frontend Organization

The React side is component-based with a centralized API client. All HTTP calls go through one Axios instance that handles token injection and error responses automatically.

```
frontend/src/
├── components/          # TaskCard, TaskForm, TaskList, StatsCard
├── pages/               # Login, Register, Dashboard
├── services/            # API client
└── App.js
```

I kept components focused on single responsibilities. TaskCard displays a task, TaskForm handles creation/editing, TaskList renders the collection. This makes it easy to change one without affecting others.

## Key Technical Decisions

### Multi-Layer Validation

I validate data at three levels: frontend for immediate user feedback, backend for business rules, and database for data integrity. Here's an example from the Task model:

```python
class Task(db.Model):
    VALID_STATUSES = ['todo', 'in_progress', 'done']
    
    def validate(self):
        if not self.title or len(self.title.strip()) == 0:
            raise ValueError("Title cannot be empty")
        
        if self.status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status")
```

This approach means the system can't enter an inconsistent state. The tradeoff is more code, but I'd rather write validation once than debug data corruption issues later.

### JWT Authentication

I went with stateless JWT tokens instead of server-side sessions. Every protected route checks the token and extracts the user ID:

```python
@tasks_bp.route('', methods=['POST'])
@jwt_required()
def create_task():
    user_id = get_jwt_identity()  # From token, not request body
    task = Task(user_id=user_id, ...)
```

This scales horizontally since there's no session state to share between servers. The downside is you can't invalidate tokens immediately - they're valid until expiry. In production, I'd add refresh tokens and shorter expiry times to mitigate this.

### Testing Strategy

I wrote integration tests that hit the actual API endpoints with an in-memory database. This is slower than pure unit tests, but it catches real issues like missing authentication checks or incorrect query scoping.

The test suite covers:
- All API endpoints (success and error cases)
- Model validation logic
- User data isolation (users can't access each other's tasks)
- Authentication flows

Running `pytest -v` gives me confidence that changes haven't broken existing functionality.

## AI Usage in Development

I used Cascade (Claude-based AI) to generate initial boilerplate and scaffolding. This included:
- Model definitions
- Route handlers
- React components
- Test case templates
- Documentation structure

However, I reviewed every line of generated code. I ran tests to verify functionality, modified code to match project standards, and did security reviews to catch potential vulnerabilities.

The AI_GUIDANCE.md file documents the rules and constraints I gave the AI agent. It covers:
- What code patterns to follow
- Security requirements (authentication, validation, SQL injection prevention)
- Testing standards
- Common patterns for adding features

This file serves two purposes: it constrained the AI's behavior during development, and it documents the project's coding standards for future work.

## Security Considerations

Security is built into every layer:

**Authentication & Authorization**: Every protected route requires a valid JWT token. User IDs come from the token, never from request data. All queries are scoped to the authenticated user.

**Password Security**: Passwords are hashed using Werkzeug's PBKDF2 implementation. Minimum length is enforced at both frontend and backend.

**SQL Injection Prevention**: I use SQLAlchemy's ORM exclusively. No raw SQL with user input.

**Input Validation**: Every endpoint validates input before processing. Invalid data returns 400 errors with clear messages.

## Risks & Mitigation

### Database Performance

As data grows, queries could slow down. I've added indexes on foreign keys and use efficient query patterns (no N+1 queries). For future scaling, I'd add pagination and caching.

### Token Theft

If someone steals a JWT token, they can impersonate the user until it expires. I've set a 24-hour expiry and use secure password hashing. For production, I'd add refresh tokens and token rotation.

### Data Loss

Currently there's no backup strategy. In production, I'd implement regular database backups and replication.

## Extension Approach

The system is designed to be extended without major rewrites. Here are some examples:

**Task Tags**: Add a JSON column to the Task model, update validation, add filtering to the API, and update the frontend. Maybe a few hours of work.

**Task Comments**: Create a new Comment model with a foreign key to Task, add CRUD routes, and build a comment thread component. Probably half a day.

**Team Workspaces**: This is more involved. I'd need a Workspace model, a many-to-many relationship between users and workspaces, and a permission system. A couple of days of work.

**Real-time Updates**: Add WebSocket support with Flask-SocketIO, broadcast events on task changes, and update the frontend to listen for events. A few days to implement properly.

## System Correctness & Verification

I ensure correctness through:

**Type Hints**: Python functions document expected types, making it clear what data flows through the system.

**Multi-Layer Validation**: Frontend, backend, and database all enforce rules.

**Comprehensive Testing**: 25+ tests verify behavior. When I add a feature, I write tests first, then implement, then verify all tests pass.

**Error Handling**: Every endpoint has try-catch blocks, specific error messages, and appropriate HTTP status codes. Database transactions roll back on errors.

Here's my workflow for adding a new field:

1. Add field to model
2. Update validation method
3. Write test for validation
4. Run tests - if they pass, the change is safe
5. Update API and frontend

## Observability & Debugging

The system has basic observability:

**Health Check**: `/api/health` returns system status

**Error Responses**: Clear error messages with appropriate status codes

**Statistics Endpoint**: `/api/tasks/stats` provides metrics on task counts by status

For production, I'd add structured logging (JSON format), error tracking (Sentry), application performance monitoring, and alerting for critical errors.

## Weaknesses & Tradeoffs

### No Real-time Updates

Users must refresh to see changes. I chose not to implement WebSockets because it adds significant complexity. I'd add it when multiple users need to collaborate on the same tasks.

### No Pagination

All tasks load at once. This is fine for small datasets but would slow down with thousands of tasks. I'd add pagination when users report performance issues.

### Simple Authentication

No refresh tokens, no OAuth, no multi-factor authentication. I kept it simple to focus on core architecture. I'd enhance this based on security requirements.

### Monolithic Architecture

Everything runs in one application. This is simpler to develop and deploy, but harder to scale individual components. I'd split into microservices only when scaling demands it.

### SQLite Default

SQLite is great for development (zero configuration), but not suitable for production. The system supports PostgreSQL, and I'd recommend using it in production.

## Summary

This system demonstrates that small, well-structured code is better than large, feature-rich code. The focus is on:

- Clear boundaries between components
- Validation that prevents invalid states
- Security built into every layer
- Comprehensive tests that verify behavior
- Patterns that make extension straightforward
- Documentation that explains decisions

I used AI tools to generate boilerplate, but reviewed and verified everything. The AI_GUIDANCE.md file documents the constraints I placed on the AI agent to maintain code quality and security.

The system isn't perfect - it has known limitations and tradeoffs. But it's honest about them, and it's structured in a way that makes improvements straightforward when they're needed.
