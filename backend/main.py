from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware

from starlette.middleware.sessions import SessionMiddleware

from backend.config import (
    APP_NAME,
    APP_VERSION,
    JWT_SECRET_KEY,
    FRONTEND_URL,
    BACKEND_URL
)

from backend.api.repository_routes import (
    router as repository_router
)

from backend.api.memory_routes import (
    router as memory_router
)

from backend.api.onboarding_routes import (
    router as onboarding_router
)

from backend.api.auth_routes import (
    router as auth_router
)

from fastapi import Depends

from backend.security.repository_access import (
    require_repository_access
)


app = FastAPI(
    title=APP_NAME,
    description="AI-powered Repository Intelligence Platform",
    version=APP_VERSION
)


# CORS configuration

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Required for GitHub OAuth state validation

app.add_middleware(
    SessionMiddleware,
    secret_key=JWT_SECRET_KEY,
    session_cookie="codebasemind_oauth",
    max_age=600,
    same_site="lax",
    https_only=BACKEND_URL.startswith("https://")
)


@app.get("/")
def home():

    return {
        "message": "Welcome to CodebaseMind",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": APP_NAME
    }


# Existing API routers

app.include_router(
    repository_router,
    dependencies=[
        Depends(require_repository_access)
    ]
)

app.include_router(
    memory_router,
    dependencies=[
        Depends(require_repository_access)
    ]
)

app.include_router(
    onboarding_router,
    dependencies=[
        Depends(require_repository_access)
    ]
)


# Authentication router

app.include_router(auth_router)