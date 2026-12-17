
import pytest

from tools.approval_manager import validate_approval_decision


def test_approval_granted():
    software = [{"software_id": "vscode", "name": "VS Code"}]

    result = validate_approval_decision("approve", software)

    assert result["status"] == "approved"
    assert result["approved"] is True
    assert len(result["approved_software"]) == 1


def test_approval_rejected():
    software = [{"software_id": "vscode", "name": "VS Code"}]

    result = validate_approval_decision("reject", software)

    assert result["status"] == "rejected"
    assert result["approved"] is False
    assert result["approved_software"] == []


def test_invalid_approval_decision():
    software = [{"software_id": "vscode", "name": "VS Code"}]

    result = validate_approval_decision("maybe", software)

    assert result["status"] == "invalid"
    assert result["approved"] is False
    assert result["approved_software"] == []


def test_empty_software_list():
    result = validate_approval_decision("approve", [])

    assert result["status"] == "not_required"
    assert result["approved_software"] == []


def test_invalid_software_list():
    result = validate_approval_decision("approve", "vscode")

    assert result["status"] == "invalid"
    assert result["approved_software"] == []
