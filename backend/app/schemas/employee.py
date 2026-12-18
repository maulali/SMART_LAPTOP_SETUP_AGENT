
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Data required to create an employee
class EmployeeCreate(BaseModel):
    emp_id: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    role: str = Field(min_length=1, max_length=50)


# Data returned after employee creation
class EmployeeCreateResponse(BaseModel):
    id: int
    emp_id: str
    name: str
    email: EmailStr
    role: str
    is_active: bool
    activation_token: str
    activation_expires_at: datetime


# Employee profile response
class EmployeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    emp_id: str
    name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime




# Data required for employee account activation
class EmployeeActivation(BaseModel):
    activation_token: str = Field(min_length=1)
    password: str = Field(min_length=8, max_length=128)
