# Auth Service

A FastAPI-based authentication service using Supabase for user management and JWT tokens for session management.

## Features

- User registration and login
- JWT token-based authentication
- User profile management
- Password reset functionality
- Account deletion
- Token refresh
- Supabase integration

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Supabase Setup

1. Create a Supabase project at [supabase.com](https://supabase.com)
2. Get your project URL and anon key from the project settings
3. Create the following table in your Supabase database:

```sql
-- Create users table
CREATE TABLE users (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT UNIQUE NOT NULL,
    username TEXT UNIQUE NOT NULL,
    full_name TEXT,
    avatar_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Enable Row Level Security
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

-- Create policies
CREATE POLICY "Users can view their own profile" ON users
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update their own profile" ON users
    FOR UPDATE USING (auth.uid() = id);

CREATE POLICY "Users can insert their own profile" ON users
    FOR INSERT WITH CHECK (auth.uid() = id);

-- Create function to handle user creation
CREATE OR REPLACE FUNCTION handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.users (id, email, username, full_name)
    VALUES (NEW.id, NEW.email, NEW.raw_user_meta_data->>'username', NEW.raw_user_meta_data->>'full_name');
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Create trigger for new user creation
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION handle_new_user();
```

### 3. Environment Configuration

Copy `env.example` to `.env` and fill in your values:

```bash
cp env.example .env
```

Required environment variables:
- `SUPABASE_URL`: Your Supabase project URL
- `SUPABASE_ANON_KEY`: Your Supabase anon key
- `JWT_SECRET`: A secure secret key for JWT signing

### 4. Run the Service

```bash
python main.py
```

The service will start on `http://localhost:8001`

## API Endpoints

### Authentication

#### POST /register
Register a new user.

**Request Body:**
```json
{
    "email": "user@example.com",
    "password": "securepassword",
    "username": "username",
    "full_name": "Full Name"
}
```

**Response:**
```json
{
    "access_token": "jwt_token_here",
    "token_type": "bearer",
    "expires_in": 86400,
    "user": {
        "id": "user_id",
        "email": "user@example.com",
        "username": "username",
        "full_name": "Full Name",
        "avatar_url": null,
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z"
    }
}
```

#### POST /login
Login with email and password.

**Request Body:**
```json
{
    "email": "user@example.com",
    "password": "securepassword"
}
```

**Response:** Same as register endpoint.

#### POST /logout
Logout user (client should discard token).

**Headers:** `Authorization: Bearer <token>`

#### POST /refresh
Refresh access token.

**Headers:** `Authorization: Bearer <token>`

### User Profile

#### GET /profile
Get current user profile.

**Headers:** `Authorization: Bearer <token>`

#### PUT /profile
Update user profile.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
    "username": "new_username",
    "full_name": "New Full Name",
    "avatar_url": "https://example.com/avatar.jpg"
}
```

### Password Management

#### POST /password/reset
Request password reset email.

**Request Body:**
```json
{
    "email": "user@example.com"
}
```

#### POST /password/update
Update user password.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
    "current_password": "oldpassword",
    "new_password": "newpassword"
}
```

### Account Management

#### DELETE /account
Delete user account.

**Headers:** `Authorization: Bearer <token>`

## Integration with Other Services

To integrate this auth service with other services in your application:

1. **Room Service Integration**: Update the room service to validate JWT tokens from the auth service
2. **Frontend Integration**: Use the auth service endpoints in your React/Next.js frontend
3. **Token Validation**: Other services can validate tokens by calling the auth service or implementing JWT validation

## Security Considerations

- Use HTTPS in production
- Set a strong JWT_SECRET
- Configure proper CORS origins
- Implement rate limiting
- Use environment variables for sensitive data
- Regularly rotate JWT secrets

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### API Documentation

Once the service is running, visit:
- Swagger UI: `http://localhost:8001/docs`
- ReDoc: `http://localhost:8001/redoc` 