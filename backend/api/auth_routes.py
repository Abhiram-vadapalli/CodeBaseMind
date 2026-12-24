from fastapi import (
    APIRouter,
    Depends,
    Request,
    HTTPException
)

from fastapi.responses import RedirectResponse

from sqlalchemy.orm import Session

from backend.database.connection import get_db

from backend.schemas.auth_schemas import (
    SignupRequest,
    LoginRequest,
    VerifyEmailRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    RefreshTokenRequest,
    UserResponse,
    TokenResponse,
    MessageResponse
)

from backend.services.auth_service import (
    signup_user,
    login_user,
    verify_user_email,
    resend_verification,
    forgot_password,
    reset_password,
    refresh_user_session,
    logout_user
)

from backend.security.dependencies import (
    get_current_user,
    get_current_auth
)

from backend.services.github_oauth_service import (
    oauth,
    authenticate_github_user
)

from backend.config import (
    GITHUB_CLIENT_ID,
    GITHUB_CLIENT_SECRET,
    GITHUB_REDIRECT_URI,
    FRONTEND_URL,
    REFRESH_TOKEN_EXPIRE_DAYS
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/signup",
    response_model=MessageResponse,
    status_code=201,
    responses={
        400: {
            "description": "Invalid signup details"
        },
        409: {
            "description": "Email already registered",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "This email is already registered."
                    }
                }
            }
        },
        503: {
            "description": "Verification email delivery failed"
        }
    }
)
def signup(
    data: SignupRequest,
    db: Session = Depends(get_db)
):

    return signup_user(
        db,
        data.name,
        str(data.email),
        data.password
    )


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):

    return login_user(
        db,
        str(data.email),
        data.password
    )


@router.post(
    "/verify-email",
    response_model=MessageResponse
)
def verify_email(
    data: VerifyEmailRequest,
    db: Session = Depends(get_db)
):

    return verify_user_email(
        db,
        data.token
    )


@router.post(
    "/resend-verification",
    response_model=MessageResponse
)
def resend_email(
    data: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):

    return resend_verification(
        db,
        str(data.email)
    )


@router.post(
    "/forgot-password",
    response_model=MessageResponse
)
def request_password_reset(
    data: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):

    return forgot_password(
        db,
        str(data.email)
    )


@router.post(
    "/reset-password",
    response_model=MessageResponse
)
def change_password(
    data: ResetPasswordRequest,
    db: Session = Depends(get_db)
):

    return reset_password(
        db,
        data.token,
        data.new_password
    )


@router.post(
    "/refresh",
    response_model=TokenResponse
)
def refresh(
    data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):

    return refresh_user_session(
        db,
        data.refresh_token
    )


@router.get(
    "/me",
    response_model=UserResponse
)
def current_user(
    user=Depends(get_current_user)
):

    return user


@router.post(
    "/logout",
    response_model=MessageResponse
)
def logout(
    auth: dict = Depends(get_current_auth),
    db: Session = Depends(get_db)
):

    return logout_user(
        db,
        auth["session"].id,
        auth["user"].id
    )


@router.get("/github")
async def github_login(
    request: Request
):

    if not GITHUB_CLIENT_ID or not GITHUB_CLIENT_SECRET:

        raise HTTPException(
            status_code=503,
            detail="GitHub OAuth is not configured"
        )

    return await oauth.github.authorize_redirect(
        request,
        GITHUB_REDIRECT_URI
    )


@router.get("/github/callback")
async def github_callback(
    request: Request,
    db: Session = Depends(get_db)
):

    try:

        token = await oauth.github.authorize_access_token(
            request
        )

        result = await authenticate_github_user(
            db,
            token["access_token"]
        )

    except HTTPException:

        raise

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="GitHub authentication failed"
        )

    response = RedirectResponse(
        url=f"{FRONTEND_URL}/oauth/callback"
    )

    response.set_cookie(
        key="oauth_refresh_token",
        value=result["refresh_token"],
        httponly=True,
        secure=FRONTEND_URL.startswith("https://"),
        samesite="lax",
        max_age=60,
        path="/auth/github/exchange"
    )

    return response


@router.post(
    "/github/exchange",
    response_model=TokenResponse
)
def github_exchange(
    request: Request,
    response: __import__("fastapi").Response,
    db: Session = Depends(get_db)
):

    origin = request.headers.get("origin")

    if origin != FRONTEND_URL:

        raise HTTPException(
            status_code=403,
            detail="Invalid request origin"
        )

    token = request.cookies.get(
        "oauth_refresh_token"
    )

    if not token:

        raise HTTPException(
            status_code=401,
            detail="OAuth session expired"
        )

    result = refresh_user_session(
        db,
        token
    )

    response.delete_cookie(
        "oauth_refresh_token",
        path="/auth/github/exchange"
    )

    return result