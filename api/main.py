from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
)
import os
from dotenv import load_dotenv

load_dotenv()
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from pydantic import BaseModel

from api.redis_client import PyRedisClient

from api.auth import (
    hash_password,
    verify_password,
    create_access_token,
    verify_token,
)


# =========================================================
# FASTAPI APP
# =========================================================

app = FastAPI(
    title="PyRedisX Management API"
)


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://pyredisx.vercel.app",
        "https://pyredisx-oudlhnsbp-manohar20.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# PYREDISX CLIENT
# =========================================================

redis_client = PyRedisClient()


# =========================================================
# AUTHENTICATION
# =========================================================

security = HTTPBearer()


def require_auth(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    payload = verify_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    return payload


# =========================================================
# REQUEST MODELS
# =========================================================

class KeyValueRequest(BaseModel):
    key: str
    value: str


class CommandRequest(BaseModel):
    command: str
    args: list[str] = []


class LoginRequest(BaseModel):
    username: str
    password: str


# =========================================================
# TEMPORARY ADMIN USER
# =========================================================

ADMIN_USERNAME = os.getenv(
    "ADMIN_USERNAME",
    "admin"
)

ADMIN_PASSWORD = os.getenv(
    "ADMIN_PASSWORD",
    "pyredisx123"
)

ADMIN_PASSWORD_HASH = hash_password(
    ADMIN_PASSWORD
)

# =========================================================
# ALLOWED REDIS COMMANDS
# =========================================================

ALLOWED_COMMANDS = {
    "SET",
    "GET",
    "DEL",
    "INCR",
    "LPUSH",
    "RPUSH",
    "LPOP",
    "RPOP",
    "SADD",
    "SISMEMBER",
    "EXPIRE",
}


# =========================================================
# PUBLIC ENDPOINTS
# =========================================================

@app.post("/login")
def login(data: LoginRequest):

    if data.username != ADMIN_USERNAME:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if not verify_password(
        data.password,
        ADMIN_PASSWORD_HASH
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    token = create_access_token(
        data.username
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@app.get("/health")
def health():
    try:
        redis_client.execute(["INFO"])

        return {
            "status": "online"
        }

    except Exception:
        return {
            "status": "offline"
        }


# =========================================================
# PROTECTED KEY ENDPOINTS
# =========================================================

@app.get("/keys/{key}")
def get_key(
    key: str,
    user=Depends(require_auth)
):

    value = redis_client.execute(
        ["GET", key]
    )

    return {
        "key": key,
        "value": value
    }


@app.post("/keys")
def set_key(
    data: KeyValueRequest,
    user=Depends(require_auth)
):

    result = redis_client.execute(
        ["SET", data.key, data.value]
    )

    return {
        "message": result,
        "key": data.key,
        "value": data.value
    }


@app.delete("/keys/{key}")
def delete_key(
    key: str,
    user=Depends(require_auth)
):

    result = redis_client.execute(
        ["DEL", key]
    )

    return {
        "key": key,
        "deleted": bool(result)
    }


# =========================================================
# PROTECTED METRICS
# =========================================================

@app.get("/metrics")
def get_metrics(
    user=Depends(require_auth)
):

    info = redis_client.execute(
        ["INFO"]
    )

    metrics = {}

    for line in info.split("\n"):
        key, value = line.split(":")
        metrics[key] = int(value)

    return metrics


# =========================================================
# PROTECTED GENERIC COMMAND ENDPOINT
# =========================================================

@app.post("/command")
def execute_command(
    data: CommandRequest,
    user=Depends(require_auth)
):

    command = data.command.upper()

    if command not in ALLOWED_COMMANDS:
        return {
            "success": False,
            "error": "Command not supported"
        }

    command_parts = [
        command,
        *data.args
    ]

    result = redis_client.execute(
        command_parts
    )

    return {
        "success": True,
        "command": command,
        "result": result
    }