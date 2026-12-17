
import sys
from pathlib import Path

# Add backend folder to Python import path
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.database.connection import engine
from sqlalchemy import text


def test_database_connection():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))

        assert result.scalar() == 1

    print("PostgreSQL connection successful!")
