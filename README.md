# Task Manager

A modern, full-stack task management application built with Flask, React, and PostgreSQL/SQLite.

## 🎯 Project Overview

This is a task management system that demonstrates best practices in software engineering:
- Clean architecture with clear separation of concerns
- Type-safe interfaces with comprehensive validation
- Comprehensive test coverage
- Modern, responsive UI
- Security-first approach

## 🏗️ Architecture

### Backend (Flask + Python)
```
backend/
├── app/
│   ├── models/          # Database models with validation
│   ├── routes/          # API endpoints (auth, tasks)
│   └── __init__.py      # App factory pattern
├── tests/               # Comprehensive test suite
├── config.py            # Configuration management
└── run.py              # Application entry point
```

### Frontend (React)
```
frontend/
├── src/
│   ├── components/      # Reusable UI components
│   ├── pages/          # Page-level components
│   ├── services/       # API client with interceptors
│   └── App.js          # Main application component
└── public/             # Static assets
```

## 🔑 Key Technical Decisions

### 1. **Architecture & Structure**
- **Flask Application Factory Pattern**: Enables multiple app instances for testing and different configurations
- **Blueprint-based Routing**: Logical separation of concerns (auth, tasks)
- **Repository Pattern**: Database operations abstracted through SQLAlchemy models

**Rationale**: This structure ensures the system remains maintainable as it grows. Each component has a single responsibility and can be tested in isolation.

### 2. **Data Validation & Type Safety**
- **Model-level Validation**: All data validated before database operations
- **Enum-based Constraints**: Status and priority fields use predefined constants
- **Input Sanitization**: All user inputs are validated and sanitized
- **Error Handling**: Comprehensive error messages for debugging

**Rationale**: Prevents invalid states at the database level. The system cannot enter an inconsistent state because validation happens before any persistence.

### 3. **Security**
- **JWT Authentication**: Stateless authentication with token expiration
- **Password Hashing**: Werkzeug's secure password hashing
- **CORS Configuration**: Controlled cross-origin access
- **SQL Injection Prevention**: SQLAlchemy ORM prevents SQL injection
- **Authorization**: User-scoped queries ensure data isolation

**Rationale**: Security is built into every layer. Users can only access their own data, and all authentication is handled securely.

### 4. **Testing Strategy**
- **Unit Tests**: Model validation and business logic
- **Integration Tests**: API endpoints with database
- **Fixtures**: Reusable test data and authentication
- **In-Memory Database**: Fast test execution

**Rationale**: Comprehensive tests ensure correctness and prevent regressions. Tests run quickly and don't require external dependencies.

### 5. **Frontend Architecture**
- **TypeScript**: Full type safety across the frontend
- **Component-Based Design**: Reusable, composable components
- **Centralized API Client**: Single source of truth with typed responses
- **Interceptors**: Automatic token injection and error handling
- **Optimistic Updates**: Immediate UI feedback with server sync

**Rationale**: TypeScript catches errors at compile time and provides better IDE support. Modern React patterns ensure the UI is maintainable and performant. The component structure makes it easy to add new features.

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL (or use SQLite for development)

### Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your configuration

# Initialize database
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

# Run tests
pytest

# Start server
python run.py
```

The API will be available at `http://localhost:5000`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

The application will open at `http://localhost:3000`

## 🧪 Running Tests

### Backend Tests
```bash
cd backend
source venv/bin/activate
pytest -v
```

Test coverage includes:
- Authentication (register, login, token validation)
- Task CRUD operations
- Data validation
- User isolation
- Model relationships

### Frontend Tests
```bash
cd frontend
npm test
```

## 📡 API Documentation

### Authentication Endpoints

#### Register User
```http
POST /api/auth/register
Content-Type: application/json

{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "securepass123"
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "johndoe",
  "password": "securepass123"
}
```

#### Get Current User
```http
GET /api/auth/me
Authorization: Bearer <token>
```

### Task Endpoints

#### Get All Tasks
```http
GET /api/tasks?status=todo&search=project
Authorization: Bearer <token>
```

#### Create Task
```http
POST /api/tasks
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Complete project",
  "description": "Finish the task manager",
  "status": "todo",
  "priority": "high",
  "due_date": "2024-12-31T23:59:59Z"
}
```

#### Update Task
```http
PUT /api/tasks/{id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "status": "done"
}
```

#### Delete Task
```http
DELETE /api/tasks/{id}
Authorization: Bearer <token>
```

#### Get Task Statistics
```http
GET /api/tasks/stats
Authorization: Bearer <token>
```

## 🔒 Security Considerations

### Current Implementation
- ✅ JWT-based authentication
- ✅ Password hashing with Werkzeug
- ✅ User data isolation
- ✅ SQL injection prevention via ORM
- ✅ CORS configuration
- ✅ Input validation and sanitization

### Production Recommendations
- Add rate limiting (Flask-Limiter)
- Implement refresh tokens
- Add HTTPS enforcement
- Set up logging and monitoring
- Add API key rotation
- Implement CSRF protection for web forms

## 📈 Scalability & Performance

### Current Optimizations
- Database indexing on frequently queried fields
- Efficient query patterns (no N+1 queries)
- Stateless authentication (horizontal scaling ready)
- Connection pooling via SQLAlchemy

### Future Improvements
- Add Redis for caching
- Implement background job processing (Celery)
- Add database read replicas
- Implement CDN for static assets
- Add API response caching

## 🐛 Error Handling & Observability

### Error Handling
- Comprehensive try-catch blocks
- Meaningful error messages
- HTTP status codes follow REST conventions
- Database transaction rollbacks on errors

### Logging
- Structured logging ready to implement
- Error tracking integration points
- API request/response logging capability

### Monitoring
- Health check endpoint (`/api/health`)
- Statistics endpoint for metrics
- Ready for APM integration

## 🔄 Change Resilience

### How the System Handles Changes

1. **Adding New Task Fields**: 
   - Add column to model
   - Update validation in model
   - Migration handles database schema
   - Frontend automatically handles new fields

2. **Adding New Status Types**:
   - Update `VALID_STATUSES` constant
   - Validation automatically enforces
   - No route changes needed

3. **Adding New Endpoints**:
   - Create new route in appropriate blueprint
   - Tests are isolated and won't break
   - Frontend API client easily extended

### Design Patterns Used
- **Factory Pattern**: App creation
- **Repository Pattern**: Data access
- **Service Layer**: Business logic
- **Dependency Injection**: Configuration management

## 🧩 Extension Points

### Easy to Add
- New task fields (tags, attachments, comments)
- Task sharing between users
- Team/workspace functionality
- Email notifications
- Task templates
- Recurring tasks
- Task dependencies

### Architecture Supports
- Microservices migration (services already separated)
- GraphQL API (models already structured)
- Real-time updates (WebSocket ready)
- Mobile app (REST API ready)

## ⚠️ Known Limitations & Tradeoffs

### Current Limitations
1. **No Real-time Updates**: Requires manual refresh (WebSocket would add complexity)
2. **Single Database**: No sharding yet (premature for current scale)
3. **No File Uploads**: Would require storage service integration
4. **No Pagination**: All tasks loaded at once (fine for small datasets)

### Tradeoffs Made
1. **SQLite Default**: Easy setup vs production-ready (PostgreSQL recommended for production)
2. **Simple Auth**: JWT only vs OAuth (simpler but less flexible)
3. **Monolithic**: Single app vs microservices (easier to develop and deploy initially)
4. **Client-side Routing**: SPA vs SSR (better UX but SEO considerations)

## 📝 Development Workflow

### Adding a New Feature
1. Write tests first (TDD approach)
2. Implement model changes with validation
3. Create/update API endpoints
4. Update frontend components
5. Run tests to verify
6. Update documentation

### Code Review Checklist
- [ ] Tests added and passing
- [ ] Validation implemented
- [ ] Error handling in place
- [ ] Documentation updated
- [ ] No security vulnerabilities
- [ ] Performance considered

## 🎨 UI/UX Decisions

### Design Principles
- **Mobile-First**: Responsive design from the ground up
- **Accessibility**: Semantic HTML, keyboard navigation
- **Performance**: Optimistic updates, minimal re-renders
- **Feedback**: Loading states, error messages, success confirmations

### Component Library
- Custom components (no heavy dependencies)
- Lucide React for icons (lightweight, tree-shakeable)
- CSS modules for styling (scoped, maintainable)

## 📚 Learning Resources

### Technology Stack
- **Backend**: Python 3.8+, Flask, SQLAlchemy, JWT
- **Frontend**: React 18 with TypeScript, React Router, Axios, Lucide Icons
- **Database**: PostgreSQL/SQLite (flexible)
- **Testing**: pytest, React Testing Library

## 🤝 Contributing

This project demonstrates best practices for:
- Clean code architecture
- Test-driven development
- API design
- Modern frontend development
- Security practices

## 📄 License

This project was created as an assessment submission and is for demonstration purposes.

## 👤 Author

Ankit Dhoot - Senior Software Engineer Assessment

---

**Note**: This is a demonstration project showcasing software engineering best practices, not production code. For production use, additional hardening, monitoring, and infrastructure setup would be required.
