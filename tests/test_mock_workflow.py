
from agent.mock_graph import mock_graph
from tools import mock_software_detection


def test_mock_workflow_success_with_retry():
    result = mock_graph.invoke({"selected_role": "python_developer"})

    assert result["installed_software"]
    assert result["installation_plan"]["selected_role"] == "python_developer"
    assert result["approval_status"] == "approved"
    assert len(result["installation_results"]) == 6
    assert len(result["verification_results"]) == 6
    assert result["final_report"]["already_installed"] == 5
    assert result["final_report"]["installation_required"] == 6
    assert result["final_report"]["installed_successfully"] == 5
    assert result["workflow_status"] == "completed_with_errors"
    assert result["final_report"]["installation_failed"] == 1
    assert result["final_report"]["verification_failed"] == 0
    assert result["final_report"]["total_attempts"] == 10
    assert result["final_report"]["retries_performed"] == 4
    assert result["final_report"]["failed_software"] == ["pycharm"]
    assert result["final_report"]["skipped_count"] == 5

    assert result["final_report"]["skipped_software"] == [
        "Python 3.11",
        "Git",
        "Notepad++",
        "Google Chrome",
        "Node.js LTS",
    ]

    assert result["final_report"]["installation_failure_details"] == [
        {
            "software_id": "pycharm",
            "message": "Installation failed after maximum attempts.",
            "attempts": 3,
        }
    ]

    assert result["final_report"]["errors"] == ["Installation failed after maximum attempts."]


def test_mock_workflow_rejected_approval():
    result = mock_graph.invoke({
        "selected_role": "python_developer",
        "mock_approval_decision": "reject",
    })

    assert result["approval_status"] == "rejected"
    assert result["workflow_status"] == "approval_rejected"
    assert result.get("installation_results", []) == []
    assert result.get("verification_results", []) == []
    #assert result.get("final_report") is None
    assert result["final_report"]["workflow_status"] == "approval_rejected"
    assert result["report_status"] == "generated"


def test_mock_workflow_invalid_approval():
    result = mock_graph.invoke({
        "selected_role": "python_developer",
        "mock_approval_decision": "maybe",
    })

    assert result["approval_status"] == "invalid"
    assert result["workflow_status"] == "approval_invalid"
    assert result.get("installation_results", []) == []
    assert result["final_report"]["workflow_status"] == "approval_invalid"
    assert result["report_status"] == "generated"


def test_mock_workflow_unknown_role():
    result = mock_graph.invoke({
        "selected_role": "unknown_role",
    })

    assert result["workflow_status"] == "planning_failed"
    assert result.get("installation_results", []) == []
    assert result["final_report"]["workflow_status"] == "planning_failed"
    assert result["report_status"] == "generated"


def test_mock_workflow_incomplete_detection():
    result = mock_graph.invoke({
        "selected_role": "python_developer",
        "mock_incomplete_detection": True,
    })

    assert result["workflow_status"] == "planning_failed"
    assert result["installation_plan"]["verification_errors"]
    assert result.get("installation_results", []) == []
    assert result["final_report"]["workflow_status"] == "planning_failed"
    assert result["report_status"] == "generated"


def test_mock_workflow_no_installation_required():
    result = mock_graph.invoke({
        "selected_role": "python_developer",
        "mock_all_software_installed": True,
    })

    assert result["workflow_status"] == "installation_not_required"
    assert result["approval_status"] == "not_required"
    assert result.get("installation_results", []) == []
    assert result["final_report"]["workflow_status"] == "installation_not_required"
    assert result["final_report"]["already_installed"] == 11
    assert result["final_report"]["installation_required"] == 0
    assert result["report_status"] == "generated"
    assert result["final_report"]["skipped_count"] == 11
    assert len(result["final_report"]["skipped_software"]) == 11
    assert result["final_report"]["installation_failure_details"] == []
    assert result["final_report"]["errors"] == []


def test_mock_workflow_detection_file_missing(monkeypatch, tmp_path):
    missing_file = tmp_path / "missing_status.txt"

    monkeypatch.setattr(
        mock_software_detection,
        "STATUS_FILE",
        missing_file,
    )

    result = mock_graph.invoke({
        "selected_role": "python_developer",
    })

    assert result["detection_status"] == "detection_failed"
    assert result["workflow_status"] == "detection_failed"
    assert result["errors"]
    assert result.get("installation_plan") is None
    assert result.get("installation_results", []) == []
    assert result.get("approval_status") is None
    assert result["final_report"]["workflow_status"] == "detection_failed"
    assert result["report_status"] == "generated"
