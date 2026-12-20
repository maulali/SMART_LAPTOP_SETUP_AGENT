from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RoleSoftwareMappingCreate(BaseModel):
    role: str = Field(min_length=2, max_length=50)
    software_id: int = Field(gt=0)
    is_required: bool = True


class RoleSoftwareMappingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    software_id: int
    is_required: bool
    created_at: datetime