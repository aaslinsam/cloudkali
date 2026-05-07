from fastapi import FastAPI, HTTPException, Depends, status

from fastapi.middleware.cors import CORSMiddleware

from fastapi.security import OAuth2PasswordBearer, HTTPBearer, HTTPAuthorizationCredentials

from pydantic import BaseModel

from typing import Dict, Optional, List

from datetime import datetime, timedelta

import docker

import random

import uuid

import os

import time

from dotenv import load_dotenv

from jose import JWTError, jwt

from passlib.context import CryptContext



# Load environment variables

load_dotenv()



# Configuration

SECRET_KEY = os.getenv("JWT_SECRET", "cloudkali-secret-key")

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 30

MAX_SESSIONS = int(os.getenv("MAX_SESSIONS", "10"))

SESSION_TIMEOUT_HOURS = int(os.getenv("SESSION_TIMEOUT_HOURS", "2"))

SERVER_START_TIME = time.time()



# OAuth2 scheme

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

security = HTTPBearer()



# FastAPI app

app = FastAPI(title="Cloud OS API", version="1.0.0")



# CORS middleware

app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],

)



# Password hashing

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")



# Docker client (lazy initialization)
docker_client = None

def get_docker_client():
    global docker_client
    if docker_client is None:
        try:
            docker_host = os.getenv("DOCKER_HOST")
            if docker_host:
                docker_client = docker.DockerClient(base_url=docker_host)
            else:
                docker_client = docker.from_env()
        except Exception as e:
            print(f"Warning: Could not connect to Docker daemon: {e}")
            docker_client = None
    return docker_client



# In-memory storage

sessions: Dict[str, Dict] = {}

users_db = {

    "admin": {"username": "admin", "password": "admin123"},

    "student": {"username": "student", "password": "student123"}

}



# Models

class LoginRequest(BaseModel):

    username: str

    password: str



class Token(BaseModel):

    access_token: str

    token_type: str



class SessionCreate(BaseModel):

    pass



class SessionResponse(BaseModel):

    session_id: str

    novnc_url: str



class SessionInfo(BaseModel):

    session_id: str

    user: str

    port: int

    container_id: str

    start_time: datetime

    status: str



# Helper functions

def verify_password(plain_password: str, hashed_password: str) -> bool:

    return pwd_context.verify(plain_password, hashed_password)



def get_password_hash(password: str) -> str:

    return pwd_context.hash(password)



def authenticate_user(username: str, password: str) -> Optional[Dict]:

    user = users_db.get(username)

    if not user:

        return None

    if user["password"] != password:  # Plain text comparison for hardcoded users

        return None

    return user



def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):

    to_encode = data.copy()

    if expires_delta:

        expire = datetime.utcnow() + expires_delta

    else:

        expire = datetime.utcnow() + timedelta(minutes=15)

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt



def cleanup_expired_sessions():
    """Remove sessions that have expired"""
    current_time = datetime.utcnow()
    expired_sessions = []
    
    for session_id, session in sessions.items():
        session_age = current_time - session["start_time"]
        if session_age > timedelta(hours=SESSION_TIMEOUT_HOURS):
            expired_sessions.append(session_id)
    
    for session_id in expired_sessions:
        try:
            # Try to stop and remove container
            container = get_docker_client().containers.get(sessions[session_id]["container_id"])
            container.stop()
            container.remove()
        except:
            pass  # Container might already be stopped/removed
        finally:
            # Remove from sessions
            del sessions[session_id]



def get_available_port():
    """Find an available port in the range 7000-8000"""
    used_ports = set()
    for session in sessions.values():
        used_ports.add(session["port"])
    
    available_ports = [port for port in range(7000, 8001) if port not in used_ports]
    
    if not available_ports:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No available ports for new sessions. All ports 7000-8000 are in use."
        )
    
    return random.choice(available_ports)



def check_docker_status():
    """Check if Docker daemon is running"""
    try:
        get_docker_client().ping()
        return True, "Docker daemon is running"
    except Exception as e:
        return False, str(e)



async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):

    credentials_exception = HTTPException(

        status_code=status.HTTP_401_UNAUTHORIZED,

        detail="Could not validate credentials",

        headers={"WWW-Authenticate": "Bearer"},

    )

    try:

        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=["HS256"])

        username: str = payload.get("sub")

        if username is None:

            raise credentials_exception

    except JWTError:

        raise credentials_exception

    

    user = users_db.get(username)

    if user is None:

        raise credentials_exception

    return user



# Routes

@app.get("/health")

async def health_check():
    """Enhanced health check endpoint"""
    # Clean up expired sessions first
    cleanup_expired_sessions()
    
    # Check Docker status
    docker_running, docker_status = check_docker_status()
    
    # Calculate server uptime
    uptime_seconds = int(time.time() - SERVER_START_TIME)
    uptime_hours = uptime_seconds // 3600
    uptime_minutes = (uptime_seconds % 3600) // 60
    
    return {
        "status": "ok" if docker_running else "degraded",
        "timestamp": datetime.utcnow(),
        "uptime": {
            "seconds": uptime_seconds,
            "hours": uptime_hours,
            "minutes": uptime_minutes
        },
        "sessions": {
            "active": len(sessions),
            "max_allowed": MAX_SESSIONS
        },
        "docker": {
            "running": docker_running,
            "status": docker_status
        }
    }



@app.post("/auth/login", response_model=Token)

async def login(login_data: LoginRequest):

    user = authenticate_user(login_data.username, login_data.password)

    if not user:

        raise HTTPException(

            status_code=status.HTTP_401_UNAUTHORIZED,

            detail="Incorrect username or password",

            headers={"WWW-Authenticate": "Bearer"},

        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    access_token = create_access_token(

        data={"sub": user["username"]}, expires_delta=access_token_expires

    )

    return {"access_token": access_token, "token_type": "bearer"}



class SessionCreateRequest(BaseModel):
    os_type: str = "kali"

@app.post("/sessions", response_model=SessionResponse)

async def create_session(session_request: SessionCreateRequest):
    # Check Docker status first
    client = get_docker_client()
    if client is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Docker daemon is not available. Please ensure Docker is running and the socket is mounted."
        )
    
    # Check session limit
    if len(sessions) >= MAX_SESSIONS:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Maximum number of sessions ({MAX_SESSIONS}) reached. Please stop an existing session first."
        )
    
    # Clean up expired sessions
    cleanup_expired_sessions()
    
    try:
        # Get available port
        port = get_available_port()
        
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        # Determine image based on OS type
        image_name = "cloudkali/kali-desktop" if session_request.os_type == "kali" else "ubuntu:22.04"
        
        # Start Docker container
        container = get_docker_client().containers.run(
            image_name,
            detach=True,
            ports={'6080/tcp': port},
            name=f"cloudos-session-{session_id[:8]}"
        )
        
        # Store session info
        session_info = {
            "session_id": session_id,
            "user": "guest",
            "port": port,
            "container_id": container.id,
            "start_time": datetime.utcnow(),
            "status": "running"
        }
        sessions[session_id] = session_info
        
        return {
            "session_id": session_id,
            "novnc_url": f"http://localhost:{port}/vnc.html"
        }
        
    except docker.errors.ImageNotFound:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Docker image '{image_name}' not found. Please ensure the image is built."
        )
    except docker.errors.APIError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Docker API error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create session: {str(e)}"
        )



@app.get("/sessions/{session_id}", response_model=SessionInfo)

async def get_session(session_id: str):

    if session_id not in sessions:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND,

            detail="Session not found"

        )

    

    session = sessions[session_id]

    

    # Check container status

    try:

        container = get_docker_client().containers.get(session["container_id"])

        session["status"] = container.status.lower()

    except:

        session["status"] = "stopped"

    

    return SessionInfo(**session)



@app.delete("/sessions/{session_id}")

async def delete_session(session_id: str):

    if session_id not in sessions:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND,

            detail="Session not found"

        )

    

    session = sessions[session_id]

    

    try:

        # Stop and remove container

        container = get_docker_client().containers.get(session["container_id"])

        container.stop()

        container.remove()

    except:

        pass  # Container might already be stopped/removed

    

    # Remove from sessions

    del sessions[session_id]

    

    return {"message": "Session deleted successfully"}



@app.get("/sessions")

async def list_sessions():

    user_sessions = []

    for session_id, session in sessions.items():

        # Check container status

        try:

            container = get_docker_client().containers.get(session["container_id"])

            session["status"] = container.status.lower()

        except:

            session["status"] = "stopped"

        user_sessions.append(session)

    

    return {"sessions": user_sessions}



if __name__ == "__main__":

    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)