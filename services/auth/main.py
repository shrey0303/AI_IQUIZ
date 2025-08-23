from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
import os
from dotenv import load_dotenv
from supabase import create_client, Client
from datetime import datetime, timedelta
import jwt
from passlib.context import CryptContext

# Load environment variables
load_dotenv()

app = FastAPI(title="Auth Service", description="Authentication service using Supabase")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Supabase client
supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_ANON_KEY")

if not supabase_url or not supabase_key:
    raise ValueError("SUPABASE_URL and SUPABASE_ANON_KEY must be set in environment variables")

supabase: Client = create_client(supabase_url, supabase_key)

# Security
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "168"))  # 7 days for mobile
JWT_EXPIRATION_HOURS_GUEST = int(os.getenv("JWT_EXPIRATION_HOURS_GUEST", "24"))  # 1 day for guests

# Data models
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    username: str
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class GuestLogin(BaseModel):
    guest_name: Optional[str] = None

class UserProfile(BaseModel):
    id: str
    email: str
    username: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

class UserUpdate(BaseModel):
    username: Optional[str] = None
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    user: UserProfile

class PasswordReset(BaseModel):
    email: EmailStr

class PasswordUpdate(BaseModel):
    current_password: str
    new_password: str

# Helper functions
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None, is_guest: bool = False):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expiration_hours = JWT_EXPIRATION_HOURS_GUEST if is_guest else JWT_EXPIRATION_HOURS
        expire = datetime.utcnow() + timedelta(hours=expiration_hours)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user from Supabase
    try:
        response = supabase.table("users").select("*").eq("id", user_id).execute()
        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return response.data[0]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

# Auth endpoints
@app.post("/register", response_model=TokenResponse)
async def register(user_data: UserRegister):
    """Register a new user"""
    try:
        # Check if user already exists
        existing_user = supabase.table("users").select("*").eq("email", user_data.email).execute()
        if existing_user.data:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        existing_username = supabase.table("users").select("*").eq("username", user_data.username).execute()
        if existing_username.data:
            raise HTTPException(status_code=400, detail="Username already taken")
        
        # Create user in Supabase Auth
        auth_response = supabase.auth.sign_up({
            "email": user_data.email,
            "password": user_data.password
        })
        
        if auth_response.user is None:
            raise HTTPException(status_code=400, detail="Failed to create user")
        
        user_id = auth_response.user.id
        
        # Create user profile in database
        user_profile = {
            "id": user_id,
            "email": user_data.email,
            "username": user_data.username,
            "full_name": user_data.full_name,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        supabase.table("users").insert(user_profile).execute()
        
        # Create access token
        access_token = create_access_token(data={"sub": user_id}, is_guest=False)
        
        # Get the created user profile
        user_response = supabase.table("users").select("*").eq("id", user_id).execute()
        user = user_response.data[0]
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=JWT_EXPIRATION_HOURS * 3600,
            user=UserProfile(**user)
        )
        
    except Exception as e:
        if "Email already registered" in str(e) or "Username already taken" in str(e):
            raise
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@app.post("/login", response_model=TokenResponse)
async def login(user_data: UserLogin):
    """Login user"""
    try:
        # Authenticate with Supabase
        auth_response = supabase.auth.sign_in_with_password({
            "email": user_data.email,
            "password": user_data.password
        })
        
        if auth_response.user is None:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        user_id = auth_response.user.id
        
        # Get user profile
        user_response = supabase.table("users").select("*").eq("id", user_id).execute()
        if not user_response.data:
            raise HTTPException(status_code=404, detail="User profile not found")
        
        user = user_response.data[0]
        
        # Create access token
        access_token = create_access_token(data={"sub": user_id}, is_guest=False)
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=JWT_EXPIRATION_HOURS * 3600,
            user=UserProfile(**user)
        )
        
    except Exception as e:
        if "Invalid credentials" in str(e) or "User profile not found" in str(e):
            raise
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")

@app.post("/guest", response_model=TokenResponse)
async def guest_login(guest_data: GuestLogin):
    """Login as guest user"""
    try:
        import random
        
        # Generate unique guest ID
        guest_id = f"guest_{str(uuid.uuid4())[:8]}"
        
        # Generate guest name if not provided
        if not guest_data.guest_name:
            guest_number = random.randint(1000, 9999)
            guest_name = f"Game{guest_number}"
        else:
            guest_name = guest_data.guest_name
        
        # Create guest user profile
        guest_profile = {
            "id": guest_id,
            "email": f"{guest_id}@guest.local",
            "username": guest_name,
            "full_name": f"Guest {guest_name}",
            "is_guest": True,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # Store guest profile in database (you might want to use a separate table for guests)
        try:
            supabase.table("users").insert(guest_profile).execute()
        except:
            # If guest already exists, just use the existing one
            pass
        
        # Create access token for guest
        access_token = create_access_token(data={"sub": guest_id}, is_guest=True)
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=JWT_EXPIRATION_HOURS_GUEST * 3600,
            user=UserProfile(**guest_profile)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Guest login failed: {str(e)}")

@app.get("/profile", response_model=UserProfile)
async def get_profile(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Get current user profile"""
    return UserProfile(**current_user)

@app.put("/profile", response_model=UserProfile)
async def update_profile(
    user_update: UserUpdate,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Update user profile"""
    try:
        # Check if username is already taken (if being updated)
        if user_update.username and user_update.username != current_user["username"]:
            existing_username = supabase.table("users").select("*").eq("username", user_update.username).execute()
            if existing_username.data:
                raise HTTPException(status_code=400, detail="Username already taken")
        
        # Prepare update data
        update_data = user_update.dict(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow().isoformat()
        
        # Update user profile
        response = supabase.table("users").update(update_data).eq("id", current_user["id"]).execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="User not found")
        
        return UserProfile(**response.data[0])
        
    except Exception as e:
        if "Username already taken" in str(e):
            raise
        raise HTTPException(status_code=500, detail=f"Profile update failed: {str(e)}")

@app.post("/logout")
async def logout(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Logout user (client should discard token)"""
    try:
        # Sign out from Supabase
        supabase.auth.sign_out()
        return {"message": "Logged out successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Logout failed: {str(e)}")

@app.post("/refresh")
async def refresh_token(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Refresh access token"""
    try:
        # Create new access token
        is_guest = current_user.get("is_guest", False)
        access_token = create_access_token(data={"sub": current_user["id"]}, is_guest=is_guest)
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": (JWT_EXPIRATION_HOURS_GUEST if is_guest else JWT_EXPIRATION_HOURS) * 3600
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Token refresh failed: {str(e)}")

@app.post("/password/reset")
async def request_password_reset(reset_data: PasswordReset):
    """Request password reset"""
    try:
        # Use Supabase password reset
        supabase.auth.reset_password_email(reset_data.email)
        return {"message": "Password reset email sent"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Password reset failed: {str(e)}")

@app.post("/password/update")
async def update_password(
    password_data: PasswordUpdate,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Update user password"""
    try:
        # Update password in Supabase
        supabase.auth.update_user({"password": password_data.new_password})
        return {"message": "Password updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Password update failed: {str(e)}")

@app.delete("/account")
async def delete_account(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Delete user account"""
    try:
        # Delete user profile from database
        supabase.table("users").delete().eq("id", current_user["id"]).execute()
        
        # Delete user from Supabase Auth
        supabase.auth.admin.delete_user(current_user["id"])
        
        return {"message": "Account deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Account deletion failed: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "auth"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001) 