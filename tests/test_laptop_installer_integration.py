import subprocess
from unittest.mock import MagicMock, patch

from installer.software_installer import install_software_with_progress


SOFTWARE = {
    "id": 11,
    "software_name": "PyCharm",
    "winget_package_id": "JetBrains.PyCharm.Community",
}


def test_installation_success_after_retry():
    api_client = MagicMock()

    failure = subprocess.CompletedProcess(
        args=["winget"],
        returncode=1,
        stdout="",
        stderr="Temporary failure",
    )

    success = subprocess.CompletedProcess(
        args=["winget"],
        returncode=0,
        stdout="Installation successful",
        stderr="",
    )

    with patch(
        "installer.software_installer.is_software_installed",
        return_value=False,
    ), patch(
        "installer.software_installer.is_winget_available",
        return_value=True,
    ), patch(
        "installer.software_installer.subprocess.run",
        side_effect=[failure, success],
    ) as mock_run:

        result = install_software_with_progress(SOFTWARE, api_client)

    statuses = [
        call.kwargs["status"]
        for call in api_client.update_progress.call_args_list
    ]

    assert result["success"] is True
    assert result["status"] == "completed"
    assert result["attempts"] == 2
    assert mock_run.call_count == 2
    assert statuses == ["started", "failed", "started", "completed"]


def test_installation_failure_after_all_retries():
    api_client = MagicMock()

    failure = subprocess.CompletedProcess(
        args=["winget"],
        returncode=1,
        stdout="",
        stderr="Mock installation failure",
    )

    with patch(
        "installer.software_installer.is_software_installed",
        return_value=False,
    ), patch(
        "installer.software_installer.is_winget_available",
        return_value=True,
    ), patch(
        "installer.software_installer.subprocess.run",
        side_effect=[failure, failure, failure, failure],
    ) as mock_run:

        result = install_software_with_progress(SOFTWARE, api_client)

    statuses = [
        call.kwargs["status"]
        for call in api_client.update_progress.call_args_list
    ]

    assert result["success"] is False
    assert result["status"] == "failed"
    assert result["attempts"] == 4
    assert mock_run.call_count == 4
    assert statuses == [
        "started", "failed",
        "started", "failed",
        "started", "failed",
        "started", "failed",
    ]




def test_already_installed_software_is_skipped():
    api_client = MagicMock()

    with patch(
        "installer.software_installer.is_software_installed",
        return_value=True,
    ), patch(
        "installer.software_installer.subprocess.run",
    ) as mock_run:

        result = install_software_with_progress(SOFTWARE, api_client)

    assert result["success"] is True
    assert result["is_skipped"] is True
    assert result["status"] == "completed"
    assert result["attempts"] == 0

    mock_run.assert_not_called()

    assert api_client.update_progress.call_count == 2

    assert api_client.update_progress.call_args_list[0].kwargs == {
        "software_id": 11,
        "status": "started",
    }

    assert api_client.update_progress.call_args_list[1].kwargs == {
        "software_id": 11,
        "status": "completed",
        "is_skipped": True,
    }