
from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.employees import router as employees_router


app = FastAPI(
    title="Smart Laptop Setup Agent API",
    description="Backend API for employee laptop setup automation",
    version="1.0.0",
)


# Register API routers
app.include_router(auth_router, prefix="/api")
app.include_router(admin_router, prefix="/api")
app.include_router(employees_router, prefix="/api")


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
