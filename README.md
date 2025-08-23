# AI Quiz Suite

A comprehensive multiplayer quiz application with authentication, room management, and real-time gameplay capabilities.

## 🚀 Features

### Authentication System
- **User Registration & Login**: Secure user authentication with Supabase
- **Guest Access**: Quick guest login with auto-generated usernames (Game{number})
- **Mobile Support**: Extended token expiration for mobile applications (7 days)
- **Profile Management**: Update username, full name, and avatar
- **Password Management**: Reset and update passwords
- **JWT Tokens**: Secure token-based authentication

### Room Management
- **Create Rooms**: Host multiplayer quiz sessions
- **Join Rooms**: Easy room joining with unique room IDs
- **Real-time Updates**: WebSocket integration for live room updates
- **Player Management**: Track players, host transfer, and room status
- **Game States**: Waiting, playing, and finished states

### Technical Features
- **Microservices Architecture**: Separate auth and room services
- **Docker Support**: Easy deployment with Docker Compose
- **API Documentation**: Auto-generated Swagger/OpenAPI docs
- **Health Checks**: Service monitoring and health endpoints
- **CORS Support**: Cross-origin resource sharing configuration

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │  Auth Service   │    │  Room Service   │
│   (Next.js)     │◄──►│   (FastAPI)     │◄──►│   (FastAPI)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │                        │
                              ▼                        ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Supabase      │    │   WebSocket     │
                       │   (Database)    │    │   Connections   │
                       └─────────────────┘    └─────────────────┘
```

## 📋 Prerequisites

- Python 3.11+
- Docker and Docker Compose
- Supabase account and project
- Node.js 18+ (for frontend development)

## 🛠️ Setup Instructions

### 1. Supabase Setup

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
    is_guest BOOLEAN DEFAULT FALSE,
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

### 2. Environment Configuration

Create a `.env` file in the root directory:

```bash
# Supabase Configuration
SUPABASE_URL=your_supabase_project_url
SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key

# JWT Configuration
JWT_SECRET=your_secure_jwt_secret_key_here
JWT_EXPIRATION_HOURS=168
JWT_EXPIRATION_HOURS_GUEST=24
```

### 3. Running with Docker Compose

```bash
# Build and start all services
docker-compose up --build

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### 4. Running Locally

#### Auth Service
```bash
cd services/auth
pip install -r requirements.txt
cp env.example .env
# Edit .env with your Supabase credentials
python main.py
```

#### Room Service
```bash
cd services/room-service
pip install -r requirements.txt
cp env.example .env
# Edit .env with your configuration
python main.py
```

## 🧪 Testing

### Auth Service Test Interface
Visit `http://localhost:8001` to access the comprehensive auth service test interface.

Features:
- User registration and login
- Guest access with auto-generated names
- Profile management
- Password reset and update
- Token refresh and logout
- Account deletion

### Room Service Test Interface
Visit `http://localhost:8000` to access the room service test interface.

Features:
- Create and join rooms
- Real-time WebSocket testing
- Room management operations
- Player status tracking
- Health checks

## 📚 API Documentation

### Auth Service Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register` | Register new user |
| POST | `/login` | User login |
| POST | `/guest` | Guest login |
| GET | `/profile` | Get user profile |
| PUT | `/profile` | Update user profile |
| POST | `/logout` | Logout user |
| POST | `/refresh` | Refresh token |
| POST | `/password/reset` | Request password reset |
| POST | `/password/update` | Update password |
| DELETE | `/account` | Delete account |
| GET | `/health` | Health check |

### Room Service Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/rooms` | Create room |
| GET | `/rooms` | List available rooms |
| GET | `/rooms/{room_id}` | Get room details |
| POST | `/rooms/{room_id}/join` | Join room |
| DELETE | `/rooms/{room_id}/leave` | Leave room |
| PUT | `/rooms/{room_id}/start` | Start game |
| GET | `/players/me/room` | Get my room info |
| GET | `/health` | Health check |
| WebSocket | `/ws/{room_id}` | Real-time updates |

## 🔐 Authentication Flow

1. **User Registration/Login**: Users authenticate through the auth service
2. **Token Generation**: JWT tokens are issued with appropriate expiration
3. **Service Communication**: Room service validates tokens with auth service
4. **Guest Access**: Temporary guest accounts with shorter token expiration
5. **Token Refresh**: Automatic token refresh for extended sessions

## 🎮 Room Management Flow

1. **Room Creation**: Authenticated users can create rooms
2. **Room Joining**: Users join rooms using unique room IDs
3. **Real-time Updates**: WebSocket connections provide live updates
4. **Game States**: Rooms transition between waiting, playing, and finished states
5. **Host Management**: Automatic host transfer when host leaves

## 🚀 Deployment

### Production Considerations

1. **Environment Variables**: Use secure environment variables in production
2. **HTTPS**: Enable HTTPS for all services
3. **CORS**: Configure proper CORS origins
4. **Rate Limiting**: Implement rate limiting for API endpoints
5. **Monitoring**: Set up health checks and monitoring
6. **Logging**: Configure proper logging and error tracking

### Docker Production Deployment

```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Deploy to production
docker-compose -f docker-compose.prod.yml up -d
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the GitHub repository
- Check the API documentation at `/docs` endpoints
- Review the test interfaces for examples

## 🔄 Roadmap

- [ ] Quiz content management system
- [ ] Real-time quiz gameplay
- [ ] Score tracking and leaderboards
- [ ] Mobile app development
- [ ] Advanced analytics
- [ ] Multi-language support
- [ ] Social features (friends, teams)
- [ ] Custom quiz creation tools 