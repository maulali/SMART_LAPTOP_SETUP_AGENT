
from sqlalchemy import select

from app.database.session import SessionLocal
from app.models.software import Software


SOFTWARE_LIST = [
    {
        "software_name": "Visual Studio Code",
        "winget_package_id": "Microsoft.VisualStudioCode",
    },
    {
        "software_name": "Python 3.11",
        "winget_package_id": "Python.Python.3.11",
    },
    {
        "software_name": "Git",
        "winget_package_id": "Git.Git",
    },
    {
        "software_name": "Google Chrome",
        "winget_package_id": "Google.Chrome",
    },
    {
        "software_name": "Node.js LTS",
        "winget_package_id": "OpenJS.NodeJS.LTS",
    },
    {
        "software_name": "GitHub CLI",
        "winget_package_id": "GitHub.cli",
    },
    {
        "software_name": "Notepad++",
        "winget_package_id": "Notepad++.Notepad++",
    },
    {
        "software_name": "Postman",
        "winget_package_id": "Postman.Postman",
    },
    {
        "software_name": "MySQL Workbench",
        "winget_package_id": "Oracle.MySQLWorkbench",
    },
    {
        "software_name": "SQL Server Management Studio",
        "winget_package_id": "Microsoft.SQLServerManagementStudio",
    },
    {
        "software_name": "PyCharm Community",
        "winget_package_id": "JetBrains.PyCharm.Community",
    },
]


def seed_software():
    db = SessionLocal()

    try:
        added = 0
        skipped = 0

        for item in SOFTWARE_LIST:
            existing = db.scalar(
                select(Software).where(
                    Software.software_name == item["software_name"]
                )
            )

            if existing:
                print(f"SKIPPED: {item['software_name']} already exists")
                skipped += 1
                continue

            software = Software(
                software_name=item["software_name"],
                winget_package_id=item["winget_package_id"],
                install_method="winget",
                is_active=True,
            )

            db.add(software)
            added += 1

        db.commit()

        print("\nSoftware seeding completed.")
        print(f"Added: {added}")
        print(f"Skipped: {skipped}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_software()
