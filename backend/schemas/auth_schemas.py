
from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict
)


class SignupRequest(BaseModel):

    name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )


class LoginRequest(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=128
    )


class VerifyEmailRequest(BaseModel):

    token: str = Field(
        min_length=1,
        max_length=512
    )


class ForgotPasswordRequest(BaseModel):

    email: EmailStr


class ResetPasswordRequest(BaseModel):

    token: str = Field(
        min_length=1,
        max_length=512
    )

    new_password: str = Field(
        min_length=8,
        max_length=128
    )


class RefreshTokenRequest(BaseModel):

    refresh_token: str = Field(
        min_length=1,
        max_length=512
    )


class UserResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: str
    name: str
    email: EmailStr
    avatar_url: str | None = None
    email_verified: bool
    is_active: bool


class TokenResponse(BaseModel):

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class MessageResponse(BaseModel):

    message: str
