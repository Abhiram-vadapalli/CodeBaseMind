
import os
from pathlib import Path
from dotenv import load_dotenv

# Find the root project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from root .env
load_dotenv(BASE_DIR / ".env")

APP_NAME = os.getenv("APP_NAME", "CodebaseMind")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# Groq configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

# Storage configuration
DATA_DIR = BASE_DIR / os.getenv(
    "DATA_DIR", "data/repositories"
)

STORAGE_DIR = BASE_DIR / os.getenv(
    "STORAGE_DIR", "storage"
)

# Create storage directories if they don't exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
STORAGE_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# PostgreSQL Configuration
# ==========================================

DATABASE_URL = os.getenv("DATABASE_URL", "").strip() or None

DB_HOST = os.getenv("DB_HOST", "localhost")

DB_PORT = int(os.getenv("DB_PORT", "5432"))

DB_NAME = os.getenv("DB_NAME", "codebasemind_db")

DB_USER = os.getenv("DB_USER", "codebasemind_user")

DB_PASSWORD = os.getenv("DB_PASSWORD")

if not DATABASE_URL and not DB_PASSWORD:
    raise RuntimeError(
        "Configure DATABASE_URL or DB_PASSWORD."
    )

# ==========================================
# Authentication Configuration
# ==========================================

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not JWT_SECRET_KEY or len(JWT_SECRET_KEY) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY must contain at least 32 characters."
    )

JWT_ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15")
)

REFRESH_TOKEN_EXPIRE_DAYS = int(
    os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")
)

EMAIL_VERIFICATION_EXPIRE_HOURS = int(
    os.getenv("EMAIL_VERIFICATION_EXPIRE_HOURS", "24")
)

PASSWORD_RESET_EXPIRE_MINUTES = int(
    os.getenv("PASSWORD_RESET_EXPIRE_MINUTES", "30")
)

FRONTEND_URL = os.getenv(
    "FRONTEND_URL", "http://localhost:5173"
)

BACKEND_URL = os.getenv(
    "BACKEND_URL", "http://localhost:8000"
)

# SMTP Configuration

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SMTP_FROM_EMAIL = os.getenv("SMTP_FROM_EMAIL")

# GitHub OAuth Configuration

GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")

GITHUB_REDIRECT_URI = os.getenv(
    "GITHUB_REDIRECT_URI",
    f"{BACKEND_URL}/auth/github/callback"
)