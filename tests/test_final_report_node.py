
from agent.nodes import real_final_report_node


def test_successful_final_report():
    state = {
        "selected_role": "python_developer",
        "workflow_status": "installation_completed",
        "approval_status": "approved",
        "installation_plan": {
            "already_installed": [
                {"software_id": "python", "name": "Python"}
            ],
            "to_install": [
                {"software_id": "vscode", "name": "VS Code"},
                {"software_id": "git", "name": "Git"},
            ],
        },
        "approved_software": [
            {"software_id": "vscode", "name": "VS Code"},
            {"software_id": "git", "name": "Git"},
        ],
        "installation_results": [
            {
                "software_id": "vscode",
                "status": "installation_command_completed",
                "attempts": 1,
            },
            {
                "software_id": "git",
                "status": "installation_command_completed",
                "attempts": 2,
            },
        ],
        "verification_results": [
            {
                "software_id": "vscode",
                "status": "installed",
                "installed": True,
            },
            {
                "software_id": "git",
                "status": "installed",
                "installed": True,
            },
        ],
        "errors": [],
        "messages": [],
    }

    result = real_final_report_node(state)
    report = result["final_report"]

    assert report["selected_role"] == "python_developer"
    assert report["already_installed"] == 1
    assert report["installation_required"] == 2
    assert report["installed_successfully"] == 2
    assert report["installation_failed"] == 0
    assert report["verification_failed"] == 0
    assert report["total_attempts"] == 3
    assert report["retries_performed"] == 1
    assert report["workflow_status"] == "completed"
    assert result["report_status"] == "generated"


def test_installation_failure_report():
    state = {
        "selected_role": "python_developer",
        "workflow_status": "installation_completed_with_errors",
        "approval_status": "approved",
        "installation_plan": {
            "already_installed": [],
            "to_install": [
                {"software_id": "vscode", "name": "VS Code"}
            ],
        },
        "approved_software": [
            {"software_id": "vscode", "name": "VS Code"}
        ],
        "installation_results": [
            {
                "software_id": "vscode",
                "status": "installation_failed",
                "attempts": 3,
                "message": "Installation failed after retries.",
            }
        ],
        "verification_results": [
            {
                "software_id": "vscode",
                "status": "installation_failed",
                "installed": False,
                "message": "Installation failed.",
            }
        ],
        "errors": [],
        "messages": [],
    }

    result = real_final_report_node(state)
    report = result["final_report"]

    assert report["installation_failed"] == 1
    assert report["installed_successfully"] == 0
    assert report["total_attempts"] == 3
    assert report["retries_performed"] == 2
    assert report["workflow_status"] == "completed_with_errors"


def test_verification_failure_report():
    state = {
        "approval_status": "approved",
        "workflow_status": "installation_completed",
        "installation_plan": {
            "already_installed": [],
            "to_install": [
                {"software_id": "git", "name": "Git"}
            ],
        },
        "approved_software": [
            {"software_id": "git", "name": "Git"}
        ],
        "installation_results": [
            {
                "software_id": "git",
                "status": "installation_command_completed",
                "attempts": 1,
            }
        ],
        "verification_results": [
            {
                "software_id": "git",
                "status": "verification_failed",
                "installed": False,
                "message": "Detection failed.",
            }
        ],
        "errors": [],
        "messages": [],
    }

    result = real_final_report_node(state)
    report = result["final_report"]

    assert report["installation_failed"] == 0
    assert report["verification_failed"] == 1
    assert report["workflow_status"] == "completed_with_errors"


def test_system_not_ready_report():
    state = {
        "selected_role": "python_developer",
        "workflow_status": "system_not_ready",
        "errors": ["Laptop failed system readiness validation."],
        "messages": [],
    }

    result = real_final_report_node(state)
    report = result["final_report"]

    assert report["workflow_status"] == "system_not_ready"
    assert report["errors"] == [
        "Laptop failed system readiness validation."
    ]
    assert result["report_status"] == "generated"


def test_approval_rejected_report():
    state = {
        "selected_role": "python_developer",
        "workflow_status": "system_ready",
        "approval_status": "rejected",
        "installation_plan": {
            "already_installed": [],
            "to_install": [
                {"software_id": "vscode", "name": "VS Code"}
            ],
        },
        "approved_software": [],
        "errors": [],
        "messages": [],
    }

    result = real_final_report_node(state)
    report = result["final_report"]

    assert report["workflow_status"] == "approval_rejected"
    assert report["approved_count"] == 0
    assert report["installed_successfully"] == 0
    assert result["report_status"] == "generated"
