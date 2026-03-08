# FastAPI CRUD API with JWT Authentication + Supabase

Complete REST API with user authentication, CRUD operations, and PostgreSQL database.

## Features

- ✅ JWT Authentication (Register + Login)
- ✅ Protected endpoints (Bearer token required)
- ✅ Full CRUD operations on notes
- ✅ User-specific data (each user sees only their notes)
- ✅ Supabase PostgreSQL database
- ✅ Password hashing (simple version for learning)
- ✅ Automatic API docs at `/docs`

## Tech Stack

- **FastAPI** - Modern Python web framework
- **Supabase** - PostgreSQL database
- **JWT** - Token-based authentication
- **Python-Jose** - JWT encoding/decoding
- **Pydantic** - Data validation

## Setup

### 1. Install dependencies:
```bash
pip install -r requirements.txt
```

### 2. Create `.env` file:
```
SUPABASE_URL=your-project-url
SUPABASE_KEY=your-anon-key
```

### 3. Create tables in Supabase:

**Users table:**
```sql
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Notes table:**
```sql
CREATE TABLE notes (
  id SERIAL PRIMARY KEY,
  title TEXT NOT NULL,
  content TEXT,
  user_email TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Disable RLS:**
```sql
ALTER TABLE users DISABLE ROW LEVEL SECURITY;
ALTER TABLE notes DISABLE ROW LEVEL SECURITY;
```

### 4. Run the app:
```bash
fastapi dev friday_auth_api.py
```

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register` | Create new user |
| POST | `/login` | Login & get JWT token |

### Notes (Protected - requires token)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/notes` | Create note |
| GET | `/notes` | Get all user's notes |
| GET | `/notes/{id}` | Get specific note |
| PUT | `/notes/{id}` | Update note |
| DELETE | `/notes/{id}` | Delete note |

## Usage Flow

### 1. Register
```json
POST /register
{
  "email": "user@test.com",
  "password": "password123"
}
```

### 2. Login
```json
POST /login
{
  "email": "user@test.com",
  "password": "password123"
}

Response:
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

### 3. Use Protected Endpoints
Add token to Authorization header:
```
Authorization: Bearer eyJhbGc...
```

Or use the 🔓 Authorize button in `/docs`!

### 4. Create Note
```json
POST /notes
{
  "title": "My Note",
  "content": "Note content"
}
```

## Security Features

- ✅ Password hashing (simple version for learning)
- ✅ JWT token expiration (30 minutes)
- ✅ User-specific data isolation
- ✅ Protected endpoints with Bearer authentication
- ✅ Email uniqueness validation

## Author

**Supraja R**  
Building production-ready APIs with FastAPI

## Date

March 2-6, 2026 (Week 3)