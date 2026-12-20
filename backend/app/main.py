from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.employees import router as employees_router
from app.api.software import router as software_router
from app.api.role_software import router as role_software_router
from app.api.setup_packages import router as setup_packages_router
from app.api.progress import router as progress_router


app = FastAPI(
    title="Smart Laptop Setup Agent API",
    description="Backend API for employee laptop setup automation",
    version="1.0.0",
)


# Register API routers
app.include_router(auth_router, prefix="/api")
app.include_router(admin_router, prefix="/api")
app.include_router(employees_router, prefix="/api")
app.include_router(software_router)
app.include_router(role_software_router)
app.include_router(setup_packages_router, prefix="/api")
app.include_router(progress_router, prefix="/api")


@app.get("/")
def root():
    return {
        "message": "Smart Laptop Setup Agent API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }