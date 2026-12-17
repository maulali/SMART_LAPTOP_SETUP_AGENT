
from unittest.mock import patch

from agent.nodes import installation_verification_node


def test_successful_installation_is_verified():

    state = {
        "approval_status": "approved",
        "approved_software": [
            {"software_id": "vscode", "name": "Visual Studio Code"}
        ],
        "installation_results": [
            {
                "software_id": "vscode",
                "status": "installation_command_completed",
                "attempts": 1,
            }
        ],
        "messages": [],
    }

    detection_results = {
        "vscode": {
            "installed": True,
            "version": "1.90",
            "detected_name": "Visual Studio Code",
            "source": "registry",
        }
    }

    with patch(
        "agent.nodes.detect_installed_software",
        return_value=detection_results,
    ) as mock_detection:

        result = installation_verification_node(state)

    assert len(result["verification_results"]) == 1
    assert result["verification_results"][0]["status"] == "installed"
    assert result["verification_results"][0]["installed"] is True

    # Detection should run only once.
    mock_detection.assert_called_once()


def test_failed_installation_is_not_verified():

    state = {
        "approval_status": "approved",
        "approved_software": [
            {"software_id": "pycharm", "name": "PyCharm"}
        ],
        "installation_results": [
            {
                "software_id": "pycharm",
                "status": "installation_failed",
                "attempts": 3,
                "message": "Failed after three attempts.",
            }
        ],
        "messages": [],
    }

    with patch(
        "agent.nodes.detect_installed_software"
    ) as mock_detection:

        result = installation_verification_node(state)

    verification = result["verification_results"][0]

    assert verification["status"] == "installation_failed"
    assert verification["installed"] is False

    # No successful installation means no detection scan.
    mock_detection.assert_not_called()


def test_detection_failure_returns_verification_failed():

    state = {
        "approval_status": "approved",
        "approved_software": [
            {"software_id": "vscode", "name": "Visual Studio Code"}
        ],
        "installation_results": [
            {
                "software_id": "vscode",
                "status": "installation_command_completed",
            }
        ],
        "messages": [],
    }

    with patch(
        "agent.nodes.detect_installed_software",
        side_effect=RuntimeError("Detection error"),
    ):

        result = installation_verification_node(state)

    verification = result["verification_results"][0]

    assert verification["status"] == "verification_failed"
    assert verification["installed"] is False


def test_verification_skipped_without_approval():

    state = {
        "approval_status": "rejected",
        "approved_software": [],
        "installation_results": [],
        "messages": [],
    }

    with patch(
        "agent.nodes.detect_installed_software"
    ) as mock_detection:

        result = installation_verification_node(state)

    assert result["verification_results"] == []
    mock_detection.assert_not_called()


def test_multiple_software_use_single_detection_scan():

    state = {
        "approval_status": "approved",
        "approved_software": [
            {"software_id": "vscode", "name": "Visual Studio Code"},
            {"software_id": "git", "name": "Git"},
        ],
        "installation_results": [
            {
                "software_id": "vscode",
                "status": "installation_command_completed",
            },
            {
                "software_id": "git",
                "status": "installation_command_completed",
            },
        ],
        "messages": [],
    }

    detection_results = {
        "vscode": {"installed": True, "version": "1.90"},
        "git": {"installed": True, "version": "2.55"},
    }

    with patch(
        "agent.nodes.detect_installed_software",
        return_value=detection_results,
    ) as mock_detection:

        result = installation_verification_node(state)

    assert len(result["verification_results"]) == 2
    assert all(
        item["installed"]
        for item in result["verification_results"]
    )

    mock_detection.assert_called_once()
