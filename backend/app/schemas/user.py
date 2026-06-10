import uuid

from pydantic import BaseModel, Field


class UserRegisterRequest(BaseModel):
    email: str | None = None
    phone: str | None = None
    password: str = Field(min_length=8, max_length=128)
    nickname: str = Field(min_length=2, max_length=20)


class UserLoginRequest(BaseModel):
    account: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str | None = None
    phone: str | None = None
    nickname: str
    avatar_url: str | None = None
    signature: str | None = None
    status: str

    model_config = {"from_attributes": True}


class UserUpdateRequest(BaseModel):
    nickname: str | None = Field(None, min_length=2, max_length=20)
    signature: str | None = Field(None, max_length=100)
