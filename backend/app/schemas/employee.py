
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Data required to create an employee
class EmployeeCreate(BaseModel):
    emp_id: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(min_length=1, max_length=50)


# Data returned by the API
class EmployeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    emp_id: str
    name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime
