
from pydantic import BaseModel, Field
from datetime import datetime


class ProgressUpdateRequest(BaseModel):
    software_id: int = Field(gt=0)
    status: str
    is_skipped: bool = False
    error_message: str | None = Field(default=None, max_length=1000)


class ProgressUpdateResponse(BaseModel):
    id: int
    employee_id: int
    software_id: int
    is_skipped: bool
    status: str
    retry_count: int
    error_message: str | None
    started_at: datetime | None
    last_attempt_at: datetime | None
    completed_at: datetime | None
