from pydantic import BaseModel, EmailStr, Field


class AdminCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class AdminCreateResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    is_active: bool


class AdminListResponse(BaseModel):
    admins: list[AdminCreateResponse]
    total: int



class AdminUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    is_active: bool | None = None