
import pytest

from tools.installation_planner import create_installation_plan
from config.software_catalog import SOFTWARE_CATALOG, ROLE_SOFTWARE


def create_valid_detection_results():
    return {
        software_id: {
            "name": software["name"],
            "installed": False,
            "version": None,
            "detected_name": None,
            "source": "mock_file",
        }
        for software_id, software in SOFTWARE_CATALOG.items()
    }


def test_valid_python_developer_plan():
    results = create_valid_detection_results()

    plan = create_installation_plan(
        "python_developer",
        results,
    )

    assert plan["selected_role"] == "python_developer"
    assert plan["total_required"] == len(
        ROLE_SOFTWARE["python_developer"]
    )
    assert plan["installation_required"] == len(
        ROLE_SOFTWARE["python_developer"]
    )
    assert len(plan["already_installed"]) == 0
    assert len(plan["verification_errors"]) == 0


def test_unknown_role():
    results = create_valid_detection_results()

    with pytest.raises(ValueError, match="Unknown developer role"):
        create_installation_plan("unknown_role", results)


def test_disabled_role():
    results = create_valid_detection_results()

    with pytest.raises(ValueError, match="currently disabled"):
        create_installation_plan("java_developer", results)


def test_missing_detection_result():
    results = create_valid_detection_results()
    results.pop("python")

    plan = create_installation_plan("python_developer", results)

    assert len(plan["verification_errors"]) == 1
    assert plan["verification_errors"][0]["software_id"] == "python"


def test_invalid_detection_result():
    results = create_valid_detection_results()
    results["python"]["installed"] = "yes"

    plan = create_installation_plan("python_developer", results)

    assert len(plan["verification_errors"]) == 1
    assert plan["verification_errors"][0]["software_id"] == "python"


def test_already_installed_software():
    results = create_valid_detection_results()
    results["python"]["installed"] = True

    plan = create_installation_plan("python_developer", results)

    assert len(plan["already_installed"]) == 1
    assert plan["already_installed"][0]["software_id"] == "python"
    assert plan["installation_required"] == (
        len(ROLE_SOFTWARE["python_developer"]) - 1
    )
