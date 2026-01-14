# User Microservice

A production-grade user microservice built with FastAPI, featuring complete user management, JWT authentication, and PostgreSQL integration.

## 🚀 Features

- **User Management**: Complete CRUD operations for user accounts
- **Authentication**: JWT-based authentication with secure password hashing
- **Authorization**: Role-based access control with user permissions
- **Database**: PostgreSQL integration with SQLAlchemy ORM and Alembic migrations
- **Validation**: Comprehensive input validation using Pydantic schemas
- **Security**: Industry-standard security practices including bcrypt password hashing
- **Logging**: Structured logging with configurable log levels
- **Documentation**: Auto-generated OpenAPI/Swagger documentation
- **Configuration**: Environment-based configuration management
- **Error Handling**: Centralized error handling with proper HTTP status codes

## 📋 Prerequisites

- Python 3.8+
- PostgreSQL (for production) or SQLite (for development)
- Virtual environment (recommended)

## 🛠️ Installation & Setup

### 1. Clone and Navigate to Project

```bash
cd python-microservice-project
```

### 2. Create and Activate Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate on macOS/Linux
source venv/bin/activate

# Activate on Windows
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit the .env file with your configuration
# IMPORTANT: Change the SECRET_KEY in production!
```

### 5. Set Up Database

#### For PostgreSQL (Production Recommended)

```bash
# Create database
createdb userdb

# Update DATABASE_URL in .env file
# DATABASE_URL=postgresql://username:password@localhost:5432/userdb
```

#### For SQLite (Development)

```bash
# Update DATABASE_URL in .env file
# DATABASE_URL=sqlite:///./user.db
```

### 6. Run Database Migrations

```bash
# Initialize Alembic (first time only)
alembic init alembic

# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

## 🏃‍♂️ Running the Application

### Development Mode

```bash
# Run with auto-reload
python -m app.main
```

### Production Mode

```bash
# Run with Uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

The application will be available at:
- **API**: `http://localhost:8000`
- **Documentation**: `http://localhost:8000/docs` (debug mode only)
- **Health Check**: `http://localhost:8000/health`

## 📚 API Documentation

### Authentication Endpoints

#### Register User
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "johndoe",
  "password": "SecurePass123",
  "first_name": "John",
  "last_name": "Doe"
}
```

#### Login
```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "username_or_email": "johndoe",
  "password": "SecurePass123"
}
```

### User Management Endpoints

#### Get Current User Profile
```http
GET /api/v1/users/me
Authorization: Bearer <token>
```

#### Update Current User Profile
```http
PUT /api/v1/users/me
Authorization: Bearer <token>
Content-Type: application/json

{
  "first_name": "John",
  "last_name": "Smith",
  "bio": "Software Developer"
}
```

#### Change Password
```http
POST /api/v1/users/me/change-password
Authorization: Bearer <token>
Content-Type: application/json

{
  "current_password": "SecurePass123",
  "new_password": "NewSecurePass456"
}
```

#### Get All Users (Paginated)
```http
GET /api/v1/users/?skip=0&limit=10
Authorization: Bearer <token>
```

#### Get User by ID
```http
GET /api/v1/users/1
Authorization: Bearer <token>
```

## 🏗️ Project Structure

```
python-microservice-project/
├── app/
│   ├── __init__.py              # Application package
│   ├── main.py                  # FastAPI application entry point
│   ├── api/                     # API endpoints
│   │   ├── __init__.py
│   │   ├── auth.py              # Authentication endpoints
│   │   └── users.py             # User management endpoints
│   ├── auth/                    # Authentication utilities
│   │   ├── __init__.py
│   │   └── jwt_handler.py       # JWT token handling
│   ├── core/                    # Core configuration
│   │   ├── __init__.py
│   │   ├── config.py            # Application settings
│   │   └── security.py          # Security utilities
│   ├── db/                      # Database layer
│   │   ├── __init__.py
│   │   └── database.py          # Database setup and sessions
│   ├── models/                  # SQLAlchemy models
│   │   ├── __init__.py
│   │   └── user.py              # User model
│   ├── schemas/                 # Pydantic schemas
│   │   ├── __init__.py
│   │   └── user.py              # User request/response schemas
│   └── services/                # Business logic layer
│       ├── __init__.py
│       └── user_service.py      # User business logic
├── alembic/                     # Database migrations
│   ├── versions/                # Migration files
│   ├── env.py                   # Alembic environment
│   └── script.py.mako           # Migration template
├── tests/                       # Test files
│   ├── unit/                    # Unit tests
│   └── integration/             # Integration tests
├── venv/                        # Virtual environment
├── .env.example                 # Environment variables template
├── alembic.ini                  # Alembic configuration
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🔧 Configuration

The application uses environment variables for configuration. Key settings:

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_NAME` | Application name | User Microservice |
| `DEBUG` | Enable debug mode | false |
| `DATABASE_URL` | Database connection string | postgresql://user:password@localhost/userdb |
| `SECRET_KEY` | JWT secret key | CHANGE IN PRODUCTION |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration time | 30 |
| `ALLOWED_ORIGINS` | CORS allowed origins | http://localhost:3000,http://localhost:8080 |
| `LOG_LEVEL` | Logging level | INFO |

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_users.py
```

## 🚀 Deployment

### Docker Deployment

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```bash
docker build -t user-microservice .
docker run -p 8000:8000 user-microservice
```

### Environment Variables for Production

- Set `DEBUG=false`
- Use a strong `SECRET_KEY`
- Configure production database URL
- Set appropriate `ALLOWED_ORIGINS`
- Configure `LOG_LEVEL=INFO` or `WARNING`

## 🔒 Security Features

- **Password Hashing**: Uses bcrypt for secure password storage
- **JWT Authentication**: Stateless authentication with configurable expiration
- **Input Validation**: Comprehensive validation using Pydantic
- **CORS Protection**: Configurable CORS origins
- **SQL Injection Prevention**: SQLAlchemy ORM provides protection
- **Error Handling**: Sanitized error messages to prevent information leakage

## 📈 Monitoring and Logging

- **Structured Logging**: JSON-formatted logs with structured data
- **Health Check**: `/health` endpoint for monitoring
- **Request Logging**: Automatic request/response logging
- **Error Tracking**: Comprehensive error logging with stack traces

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run tests and ensure they pass
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
- Check the API documentation at `/docs`
- Review the logs for error details
- Ensure all environment variables are properly configured
- Verify database connection and migrations
