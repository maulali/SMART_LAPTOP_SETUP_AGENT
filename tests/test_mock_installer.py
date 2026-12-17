
import pytest

from tools.mock_software_installer import mock_install_with_retry
from tools.mock_installation_verifier import mock_verify_installation


def test_installation_without_approval():
    result = mock_install_with_retry(
        "vscode",
        approved=False,
    )

    assert result["status"] == "installation_blocked"
    assert result["attempts"] == 0


def test_installation_success_first_attempt():
    result = mock_install_with_retry(
        "vscode",
        approved=True,
        fail_attempts=0,
    )

    assert result["status"] == "installation_command_completed"
    assert result["attempts"] == 1
    assert len(result["attempt_history"]) == 1


def test_installation_success_after_two_failures():
    result = mock_install_with_retry(
        "postman",
        approved=True,
        fail_attempts=2,
    )

    assert result["status"] == "installation_command_completed"
    assert result["attempts"] == 3
    assert len(result["attempt_history"]) == 3
    assert result["attempt_history"][0]["status"] == "installation_failed"
    assert result["attempt_history"][1]["status"] == "installation_failed"
    assert result["attempt_history"][2]["status"] == "installation_command_completed"


def test_installation_fails_after_max_attempts():
    result = mock_install_with_retry(
        "pycharm",
        approved=True,
        fail_attempts=3,
    )

    assert result["status"] == "installation_failed"
    assert result["attempts"] == 3
    assert len(result["attempt_history"]) == 3


def test_invalid_failure_attempts():
    with pytest.raises(ValueError):
        mock_install_with_retry(
            "vscode",
            approved=True,
            fail_attempts=4,
        )


def test_negative_failure_attempts():
    with pytest.raises(ValueError):
        mock_install_with_retry(
            "vscode",
            approved=True,
            fail_attempts=-1,
        )


@pytest.mark.parametrize("invalid_value", [1.5, True, "2", None])
def test_invalid_failure_attempt_types(invalid_value):
    with pytest.raises(ValueError):
        mock_install_with_retry(
            "vscode",
            approved=True,
            fail_attempts=invalid_value,
        )


def test_successful_installation_verification():
    installation_result = {
        "software_id": "vscode",
        "status": "installation_command_completed",
    }

    result = mock_verify_installation(
        "vscode",
        installation_result,
    )

    assert result["verified"] is True
    assert result["status"] == "completed"


def test_failed_installation_verification():
    installation_result = {
        "software_id": "pycharm",
        "status": "installation_failed",
    }

    result = mock_verify_installation(
        "pycharm",
        installation_result,
    )

    assert result["verified"] is False
    assert result["status"] == "installation_failed"
    assert "Verification was not performed" in result["message"]
