
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeCreateResponse,
    EmployeeResponse,
    EmployeeActivation
)
from app.security.auth import require_admin, require_employee
from app.services.employee_service import create_employee,activate_employee


router = APIRouter(
    prefix="/employees",
    tags=["Employees"],
)


@router.post(
    "/",
    response_model=EmployeeCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_employee_api(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    return create_employee(
        db=db,
        employee_data=employee_data,
    )


@router.get(
    "/me",
    response_model=EmployeeResponse,
)
def get_employee_profile(
    current_user: dict = Depends(require_employee),
):
    return current_user["user"]




@router.post("/activate")
def activate_employee_api(
    activation_data: EmployeeActivation,
    db: Session = Depends(get_db),
):
    return activate_employee(
        db=db,
        activation_token=activation_data.activation_token,
        password=activation_data.password,
    )
