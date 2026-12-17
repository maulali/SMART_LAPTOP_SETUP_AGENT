
from unittest.mock import patch, Mock

from tools.software_installer import install_software


def test_unknown_software_is_rejected():
    result = install_software(
        "unknown_software",
        approved=True,
    )

    assert result["status"] == "not_found"


def test_installation_requires_approval():
    result = install_software(
        "python",
        approved=False,
    )

    assert result["status"] == "approval_required"


@patch("tools.software_installer.shutil.which")
def test_winget_missing(mock_which):
    mock_which.return_value = None

    result = install_software(
        "python",
        approved=True,
    )

    assert result["status"] == "winget_missing"


@patch("tools.software_installer.run_command")
@patch("tools.software_installer.shutil.which")
def test_package_verification_failure(
    mock_which,
    mock_run,
):
    mock_which.return_value = "C:\\Windows\\winget.exe"

    mock_run.return_value = {
        "success": False,
        "return_code": 1,
        "stdout": "",
        "stderr": "Package not found",
        "error": None,
    }

    result = install_software(
        "python",
        approved=True,
    )

    assert result["status"] == "package_verification_failed"
    mock_run.assert_called_once()






@patch("tools.software_installer.run_command")
@patch("tools.software_installer.shutil.which")
def test_successful_silent_installation(
    mock_which,
    mock_run,
):
    mock_which.return_value = "C:\\Windows\\winget.exe"

    mock_run.side_effect = [
        {
            "success": True,
            "return_code": 0,
            "stdout": "Package found",
            "stderr": "",
            "error": None,
        },
        {
            "success": True,
            "return_code": 0,
            "stdout": "Installation completed",
            "stderr": "",
            "error": None,
        },
    ]

    result = install_software(
        "vscode",
        approved=True,
    )

    assert result["status"] == "installation_command_completed"

    assert mock_run.call_count == 2

    installation_command = mock_run.call_args_list[1].args[0]

    assert "--silent" in installation_command
    assert "--accept-package-agreements" in installation_command
    assert "--accept-source-agreements" in installation_command
    assert "--disable-interactivity" in installation_command






@patch("tools.software_installer.run_command")
@patch("tools.software_installer.shutil.which")
def test_installation_command_failure(
    mock_which,
    mock_run,
):
    mock_which.return_value = "C:\\Windows\\winget.exe"

    package_success = {
        "success": True,
        "return_code": 0,
        "stdout": "Package found",
        "stderr": "",
        "error": None,
    }

    installation_failure = {
        "success": False,
        "return_code": 1,
        "stdout": "",
        "stderr": "Installation failed",
        "error": None,
    }

    mock_run.side_effect = [
        package_success,
        installation_failure,
        installation_failure,
        installation_failure,
    ]

    result = install_software("vscode", approved=True)

    assert result["status"] == "installation_failed"
    assert result["attempts"] == 3
    assert result["return_code"] == 1
    assert mock_run.call_count == 4



@patch("tools.software_installer.run_command")
@patch("tools.software_installer.shutil.which")
def test_installation_timeout(
    mock_which,
    mock_run,
):
    mock_which.return_value = "C:\\Windows\\winget.exe"

    package_success = {
        "success": True,
        "return_code": 0,
        "stdout": "Package found",
        "stderr": "",
        "error": None,
    }

    timeout_result = {
        "success": False,
        "return_code": None,
        "stdout": "",
        "stderr": "",
        "error": "Command timed out after 1800 seconds",
    }

    mock_run.side_effect = [
        package_success,
        timeout_result,
        timeout_result,
        timeout_result,
    ]

    result = install_software("vscode", approved=True)

    assert result["status"] == "installation_failed"
    assert result["attempts"] == 3
    assert "timed out" in result["message"]
    assert mock_run.call_count == 4





@patch("tools.software_installer.run_command")
@patch("tools.software_installer.shutil.which")
def test_retry_success_on_second_attempt(
    mock_which,
    mock_run,
):
    mock_which.return_value = "C:\\Windows\\winget.exe"

    mock_run.side_effect = [
        {
            "success": True,
            "return_code": 0,
            "stdout": "Package found",
            "stderr": "",
            "error": None,
        },
        {
            "success": False,
            "return_code": 1,
            "stdout": "",
            "stderr": "Temporary failure",
            "error": None,
        },
        {
            "success": True,
            "return_code": 0,
            "stdout": "Installation completed",
            "stderr": "",
            "error": None,
        },
    ]

    result = install_software("vscode", approved=True)

    assert result["status"] == "installation_command_completed"
    assert result["attempts"] == 2
    assert len(result["attempt_history"]) == 2
    assert mock_run.call_count == 3


@patch("tools.software_installer.run_command")
@patch("tools.software_installer.shutil.which")
def test_retry_success_on_third_attempt(
    mock_which,
    mock_run,
):
    mock_which.return_value = "C:\\Windows\\winget.exe"

    mock_run.side_effect = [
        {
            "success": True,
            "return_code": 0,
            "stdout": "Package found",
            "stderr": "",
            "error": None,
        },
        {
            "success": False,
            "return_code": 1,
            "stdout": "",
            "stderr": "First failure",
            "error": None,
        },
        {
            "success": False,
            "return_code": 1,
            "stdout": "",
            "stderr": "Second failure",
            "error": None,
        },
        {
            "success": True,
            "return_code": 0,
            "stdout": "Installation completed",
            "stderr": "",
            "error": None,
        },
    ]

    result = install_software("vscode", approved=True)

    assert result["status"] == "installation_command_completed"
    assert result["attempts"] == 3
    assert len(result["attempt_history"]) == 3
    assert mock_run.call_count == 4


@patch("tools.software_installer.run_command")
@patch("tools.software_installer.shutil.which")
def test_installation_fails_after_three_attempts(
    mock_which,
    mock_run,
):
    mock_which.return_value = "C:\\Windows\\winget.exe"

    package_success = {
        "success": True,
        "return_code": 0,
        "stdout": "Package found",
        "stderr": "",
        "error": None,
    }

    installation_failure = {
        "success": False,
        "return_code": 1,
        "stdout": "",
        "stderr": "Installation failed",
        "error": None,
    }

    mock_run.side_effect = [
        package_success,
        installation_failure,
        installation_failure,
        installation_failure,
    ]

    result = install_software("vscode", approved=True)

    assert result["status"] == "installation_failed"
    assert result["attempts"] == 3
    assert len(result["attempt_history"]) == 3
    assert mock_run.call_count == 4
