
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.database.base import Base
from app import models


def test_all_models_registered():
    expected_tables = {
        "admin_users",
        "emp_details",
        "software_master",
        "role_software_mapping",
        "setup_packages",
        "progress_table",
    }

    actual_tables = set(Base.metadata.tables.keys())

    assert actual_tables == expected_tables


def test_foreign_keys():
    mapping_table = Base.metadata.tables["role_software_mapping"]
    package_table = Base.metadata.tables["setup_packages"]
    progress_table = Base.metadata.tables["progress_table"]

    assert "software_master.id" in {
        str(fk.column) for fk in mapping_table.foreign_keys
    }

    assert "emp_details.id" in {
        str(fk.column) for fk in package_table.foreign_keys
    }

    assert "emp_details.id" in {
        str(fk.column) for fk in progress_table.foreign_keys
    }

    assert "software_master.id" in {
        str(fk.column) for fk in progress_table.foreign_keys
    }
