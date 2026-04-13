# Mergington High School Activities API

A FastAPI application that allows students to view and sign up for extracurricular activities at Mergington High School.

## 🚀 Architecture Overview

This project has been **enhanced with Phase 1 & Phase 2 improvements**:

### Phase 1: Validation & Error Handling ✅
- **Input Validation**: Email format validation using Pydantic's `EmailStr`
- **Capacity Enforcement**: Checks `max_participants` before adding students
- **CORS Support**: Configured CORS middleware for frontend integration
- **Structured Logging**: All operations logged with timestamps and levels
- **Error Handling**: Meaningful error messages with appropriate HTTP status codes

### Phase 2: Modular Architecture ✅
```
src/
├── app.py                      # Main FastAPI application orchestration
├── models.py                   # Pydantic schemas & data models
├── services/
│   └── activity_service.py     # Business logic layer
├── routes/
│   └── activities.py           # API endpoint definitions
├── static/                     # Frontend files
│   ├── index.html
│   ├── app.js
│   └── styles.css
├── tests/                      # Test suite
│   └── test_api.py
└── README.md                   # This file
```

## 🎯 Features

- ✅ **View all activities** with participant counts and available spots
- ✅ **Sign up for activities** with email validation
- ✅ **Unregister from activities** with proper state management
- ✅ **Capacity limits** enforced per activity
- ✅ **Comprehensive API documentation** at `/docs` and `/redoc`
- ✅ **Health check endpoint** for monitoring

## 🚦 Quick Start

### 1. Install Dependencies

```bash
pip install -r ../requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

Or with uvicorn directly:

```bash
uvicorn app:app --reload
```

### 3. Access the Application

- **Web UI**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 📊 API Endpoints

### Get All Activities
```
GET /activities
```

**Response:**
```json
{
  "Chess Club": {
    "description": "Learn strategies and compete in chess tournaments",
    "schedule": "Fridays, 3:30 PM - 5:00 PM",
    "max_participants": 12,
    "participants": ["michael@mergington.edu", "daniel@mergington.edu"],
    "spots_available": 10
  }
}
```

### Sign Up for Activity
```
POST /activities/{activity_name}/signup?email={student_email}
```

**Query Parameters:**
- `email` (required): Valid email address ending in `@mergington.edu`

**Response:**
```json
{
  "message": "Successfully signed up student@mergington.edu for Chess Club",
  "activity_name": "Chess Club",
  "email": "student@mergington.edu"
}
```

**Error Cases:**
- `400`: Email already signed up or activity at capacity
- `404`: Activity not found

### Unregister from Activity
```
DELETE /activities/{activity_name}/unregister?email={student_email}
```

**Response:**
```json
{
  "message": "Successfully unregistered student@mergington.edu from Chess Club",
  "activity_name": "Chess Club",
  "email": "student@mergington.edu"
}
```

### Health Check
```
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Mergington High School API"
}
```

## 🧪 Testing

### Run the Test Suite

```bash
cd src
python -m pytest tests/test_api.py -v
```

### Test Coverage

The test suite includes:

- **API Endpoint Tests**: Verify all endpoints work correctly
- **Service Layer Tests**: Test business logic isolation
- **Integration Tests**: Full workflow verification
- **Error Handling Tests**: Capacity limits, validation, edge cases

## 📚 Architecture Details

### Pydantic Models (models.py)

```python
class SignupRequest(BaseModel):
    email: EmailStr  # Validates email format

class ActivityResponse(BaseModel):
    description: str
    schedule: str
    max_participants: int
    participants: List[str]
    spots_available: int  # Calculated field
```

### Activity Service (services/activity_service.py)

Encapsulates all business logic:
- `signup_student()` - Validates capacity, checks duplicates
- `unregister_student()` - Removes participants safely
- `get_all_activities()` - Returns with calculated spots
- `get_student_activities()` - Lists student enrollments

Custom exceptions for precise error handling:
- `ActivityNotFoundError`
- `ActivityAtCapacityError`
- `StudentAlreadySignedUpError`
- `StudentNotSignedUpError`

### Routes (routes/activities.py)

API endpoints with:
- Request/response validation via Pydantic
- Service injection for testability
- Comprehensive documentation
- Error mapping to HTTP status codes

## 🔍 Key Improvements

| Issue | Phase 1 Solution | Status |
|-------|-----------------|--------|
| No input validation | Pydantic EmailStr | ✅ |
| No capacity checks | Pre-signup validation | ✅ |
| No CORS | Middleware configured | ✅ |
| No logging | Structured logging added | ✅ |
| Monolithic code | Services + routes separation | ✅ |
| No tests | Comprehensive test suite | ✅ |

## 📈 Planned Improvements

### Phase 3: Database Persistence
- [ ] SQLAlchemy ORM models
- [ ] PostgreSQL/SQLite support
- [ ] Alembic migrations
- [ ] Transaction support

### Phase 4: Production Ready
- [ ] Unit test coverage > 90%
- [ ] Integration tests
- [ ] Performance testing
- [ ] Docker configuration
- [ ] CI/CD pipeline

## 🛠️ Development

### Adding a New Endpoint

1. Define request/response models in `models.py`
2. Add service method in `services/activity_service.py`
3. Create route in `routes/activities.py`
4. Add tests in `tests/test_api.py`
5. Include router in `app.py`

### Code Quality

Run linting (if configured):
```bash
pylint src/
black src/
```

## 📝 Notes for MCP Integration

When integrating with Model Context Protocol:
- All endpoints have clear schemas (Pydantic models)
- Structured error responses for LLM handling
- Comprehensive docstrings for tool descriptions
- Service layer is easily mockable for LLM testing

## 📄 Data Model

### Activities
- Uses activity name as identifier
- Description and schedule information
- Maximum participant limit enforcement
- Current participant tracking

### Students
- Identified by email address
- Can be signed up for multiple activities
- Email format validated at signup

All data is stored **in-memory** (Phase 3 will add persistence)

## 💚 Contributors

Built with attention to clean architecture, testability, and scalability.

---

**Last Updated**: April 2026
**Version**: 2.0.0 (Phase 1 & 2 Complete)

