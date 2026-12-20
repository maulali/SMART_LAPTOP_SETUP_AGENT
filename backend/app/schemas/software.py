from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SoftwareCreate(BaseModel):
    software_name: str = Field(min_length=2, max_length=100)
    winget_package_id: str = Field(min_length=2, max_length=200)
    version: str | None = Field(default=None, max_length=50)
    install_method: str = "winget"


class SoftwareResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    software_name: str
    winget_package_id: str
    version: str | None
    install_method: str
    is_active: bool
    created_at: datetime
