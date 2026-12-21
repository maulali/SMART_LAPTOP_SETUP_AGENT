from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SetupPackageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: int
    package_version: str
    package_file_reference: str
    status: str
    expires_at: datetime
    created_at: datetime


class SoftwareInPackageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    software_name: str
    winget_package_id: str
    version: str | None
    install_method: str

class SetupPackageCreateResponse(BaseModel):
    package: SetupPackageResponse
    package_token: str
    employee_id: int
    employee_name: str
    role: str
    software: list[SoftwareInPackageResponse]

class InstallerPackageDetailsResponse(BaseModel):
    package_id: int
    package_version: str
    employee_id: int
    emp_id: str
    employee_name: str
    role: str
    expires_at: datetime
    software: list[SoftwareInPackageResponse]
