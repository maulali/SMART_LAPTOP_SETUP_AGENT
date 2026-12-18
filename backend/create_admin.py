
from getpass import getpass

from app.database.session import SessionLocal
from app.models.admin import Admin
from app.security.password import hash_password


name = input("Admin name: ").strip()
email = input("Admin email: ").strip().lower()
password = getpass("Admin password: ")
confirm_password = getpass("Confirm password: ")

if not name or not email:
    raise ValueError("Name and email are required.")

if len(password) < 8:
    raise ValueError("Password must contain at least 8 characters.")

if password != confirm_password:
    raise ValueError("Passwords do not match.")

db = SessionLocal()

try:
    existing_admin = db.query(Admin).filter(
        Admin.email == email
    ).first()

    if existing_admin:
        print("Admin with this email already exists.")
    else:
        admin = Admin(
            name=name,
            email=email,
            password_hash=hash_password(password),
            is_active=True,
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

        print("Admin created successfully!")
        print("Admin ID:", admin.id)
        print("Admin Email:", admin.email)

except Exception:
    db.rollback()
    raise

finally:
    db.close()
