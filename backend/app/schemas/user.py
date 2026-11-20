"""User-related request/response schemas."""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, condecimal, model_validator


class ApiKeyCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    group_mode: Literal["unified", "special"] = "unified"
    group_model_series: Optional[str] = Field(None, max_length=32)
    group_id: Optional[int] = Field(None, gt=0)
    daily_limit_usd: Optional[condecimal(gt=0, le=1000000000, decimal_places=6)] = None

    @model_validator(mode="after")
    def validate_group_binding(self):
        if self.group_mode == "unified" and (self.group_model_series is not None or self.group_id is not None):
            raise ValueError("unified 模式不能指定模型系列或分组")
        if self.group_mode == "special" and (not self.group_model_series or self.group_id is None):
            raise ValueError("special 模式必须同时指定模型系列和分组")
        return self


class ApiKeyDailyLimitUpdate(BaseModel):
    daily_limit_usd: Optional[condecimal(gt=0, le=1000000000, decimal_places=6)] = Field(...)


class ApiKeyGroupBindingUpdate(BaseModel):
    group_mode: Literal["unified", "special"] = "unified"
    group_model_series: Optional[str] = Field(None, max_length=32)
    group_id: Optional[int] = Field(None, gt=0)

    @model_validator(mode="after")
    def validate_group_binding(self):
        if self.group_mode == "unified" and (self.group_model_series is not None or self.group_id is not None):
            raise ValueError("unified 模式不能指定模型系列或分组")
        if self.group_mode == "special" and (not self.group_model_series or self.group_id is None):
            raise ValueError("special 模式必须同时指定模型系列和分组")
        return self


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

class LoginRequest(BaseModel):
    """Login credentials."""

    username: str = Field(..., min_length=1, max_length=64)
    password: str = Field(..., min_length=6, max_length=128)


class UserInfoBrief(BaseModel):
    """Compact user info returned after login."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    role: str
    agent_id: Optional[int] = None
    avatar: Optional[str] = None


class LoginResponse(BaseModel):
    """Login result with JWT token and user info."""

    token: str
    user: UserInfoBrief


class RegisterRequest(BaseModel):
    """New user registration payload."""

    username: str = Field(..., min_length=3, max_length=64)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    email_code: Optional[str] = Field(None, min_length=4, max_length=12)
    invite_code: Optional[str] = Field(None, max_length=32)


class EmailCodeRequest(BaseModel):
    """Send email verification code payload."""

    email: EmailStr
    purpose: str = Field("register", pattern=r"^(register|password_reset)$")
    username: Optional[str] = Field(None, min_length=1, max_length=64)


class ForgotPasswordRequest(BaseModel):
    """Identity-based password reset request."""

    username: str = Field(..., min_length=1, max_length=64)
    email: EmailStr
    email_code: str = Field(..., min_length=6, max_length=6, pattern=r"^[0-9]{6}$")
    new_password: str = Field(..., min_length=6, max_length=128)


class ForgotPasswordVerifyRequest(BaseModel):
    """Identity verification request before password reset."""

    username: str = Field(..., min_length=1, max_length=64)
    email: EmailStr


# ---------------------------------------------------------------------------
# User detail / admin
# ---------------------------------------------------------------------------

class UserInfo(BaseModel):
    """Full user info (admin view)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    role: str
    agent_id: Optional[int] = None
    status: int
    avatar: Optional[str] = None
    last_login_at: Optional[datetime] = None
    created_at: datetime


class UserUpdate(BaseModel):
    """Fields that can be updated on a user profile."""

    email: Optional[EmailStr] = None
    avatar: Optional[str] = Field(None, max_length=512)
    status: Optional[int] = Field(None, ge=0, le=1)
    role: Optional[str] = Field(None, pattern=r"^(admin|agent|user)$")


class PasswordChange(BaseModel):
    """Password change request."""

    old_password: str = Field(..., min_length=6, max_length=128)
    new_password: str = Field(..., min_length=6, max_length=128)


class UserListResponse(BaseModel):
    """Paginated list of users (admin)."""

    code: int = 200
    message: str = "success"
    data: Optional[List[UserInfo]] = None
    total: int = 0
    page: int = 1
    page_size: int = 20


# ---------------------------------------------------------------------------
# Balance
# ---------------------------------------------------------------------------

class BalanceRechargeRequest(BaseModel):
    """Admin recharge request."""

    user_id: int
    amount: Decimal = Field(..., gt=0)
    reason: Optional[str] = Field(None, max_length=255)


class BalanceDeductRequest(BaseModel):
    """Admin deduct request."""

    user_id: int
    amount: Decimal = Field(..., gt=0)
    reason: Optional[str] = Field(None, max_length=255)


class ImageCreditRechargeRequest(BaseModel):
    """Admin image credit recharge request."""

    user_id: int
    amount: Decimal = Field(..., gt=0)
    reason: Optional[str] = Field(None, max_length=255)


class ImageCreditDeductRequest(BaseModel):
    """Admin image credit deduct request."""

    user_id: int
    amount: Decimal = Field(..., gt=0)
    reason: Optional[str] = Field(None, max_length=255)
