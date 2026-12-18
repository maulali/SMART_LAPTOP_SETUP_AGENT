
from agent.graph import (
    route_after_system_validation,
    route_after_detection,
    route_after_planning,
    route_after_approval,
)


def test_system_validation_ready():
    state = {"workflow_status": "system_ready"}
    assert route_after_system_validation(state) == "ready"


def test_system_validation_not_ready():
    state = {"workflow_status": "system_not_ready"}
    assert route_after_system_validation(state) == "not_ready"


def test_detection_success():
    state = {"workflow_status": "system_ready"}
    assert route_after_detection(state) == "success"


def test_detection_failure():
    state = {"workflow_status": "failed"}
    assert route_after_detection(state) == "error"


def test_planning_success():
    state = {"workflow_status": "system_ready"}
    assert route_after_planning(state) == "success"


def test_planning_failure():
    state = {"workflow_status": "failed"}
    assert route_after_planning(state) == "error"


def test_approval_approved():
    state = {"approval_status": "approved"}
    assert route_after_approval(state) == "approved"


def test_approval_rejected():
    state = {"approval_status": "rejected"}
    assert route_after_approval(state) == "rejected"


def test_approval_not_required():
    state = {"approval_status": "not_required"}
    assert route_after_approval(state) == "not_required"


def test_approval_error():
    state = {"approval_status": "error"}
    assert route_after_approval(state) == "error"
