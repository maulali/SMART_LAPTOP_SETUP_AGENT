
from agent.state import LaptopSetupState

from tools.mock_software_detection import (
    detect_installed_software_from_file,
)

from tools.installation_planner import create_installation_plan
from tools.approval_manager import validate_approval_decision
from tools.mock_software_installer import mock_install_with_retry
from tools.mock_installation_verifier import mock_verify_installation


def mock_detection_node(state: LaptopSetupState) -> dict:
    print("\n========== MOCK DETECTION ==========")

    try:
        detection_results = detect_installed_software_from_file()

    except (FileNotFoundError, ValueError, OSError) as error:
        message = f"Mock detection failed: {error}"

        print(message)

        return {
            "installed_software": {},
            "detection_status": "detection_failed",
            "workflow_status": "detection_failed",
            "current_step": "mock_detection",
            "errors": state.get("errors", []) + [message],
            "messages": state.get("messages", []) + [message],
        }

    # Test scenario: simulate all software already installed.
    if state.get("mock_all_software_installed", False):
        for result in detection_results.values():
            result["installed"] = True
            result["detected_name"] = result["name"]
            result["source"] = "mock_test_override"

    # Test scenario: simulate incomplete detection data.
    if state.get("mock_incomplete_detection", False):
        first_software_id = next(iter(detection_results))
        detection_results.pop(first_software_id)

    installed_count = sum(
        1 for item in detection_results.values()
        if item["installed"]
    )

    print(f"Installed: {installed_count}")
    print(f"Missing: {len(detection_results) - installed_count}")

    return {
        "installed_software": detection_results,
        "detection_status": "detection_completed",
        "workflow_status": "detection_completed",
        "current_step": "mock_detection",
        "messages": state.get("messages", []) + [
            "Mock software detection completed."
        ],
    }


def mock_planning_node(state: LaptopSetupState) -> dict:
    print("\n========== MOCK PLANNING ==========")

    try:
        plan = create_installation_plan(
            selected_role=state["selected_role"],
            detection_results=state["installed_software"],
        )

    except (ValueError, KeyError) as error:
        message = str(error)

        print(f"Planning failed: {message}")

        return {
            "installation_plan": {
                "selected_role": state.get("selected_role"),
                "total_required": 0,
                "already_installed": [],
                "to_install": [],
                "verification_errors": [{
                    "software_id": "planning",
                    "message": message,
                }],
                "installation_required": 0,
            },
            "workflow_status": "planning_failed",
            "current_step": "mock_planning",
            "errors": state.get("errors", []) + [
                f"Mock planning failed: {message}"
            ],
            "messages": state.get("messages", []) + [
                f"Mock planning failed: {message}"
            ],
        }

    print(f"Already installed: {len(plan['already_installed'])}")
    print(f"To install: {len(plan['to_install'])}")

    if plan["verification_errors"]:
        message = "Mock planning failed due to detection errors."

        print(message)

        return {
            "installation_plan": plan,
            "workflow_status": "planning_failed",
            "current_step": "mock_planning",
            "errors": state.get("errors", []) + [message],
            "messages": state.get("messages", []) + [message],
        }

    return {
        "installation_plan": plan,
        "workflow_status": "planning_completed",
        "current_step": "mock_planning",
        "messages": state.get("messages", []) + [
            "Mock installation plan created."
        ],
    }


def mock_approval_node(state: LaptopSetupState) -> dict:
    print("\n========== MOCK APPROVAL ==========")

    plan = state["installation_plan"]

    decision = state.get("mock_approval_decision", "approve")

    approval = validate_approval_decision(
        decision,
        plan["to_install"],
    )

    print(approval["message"])

    if approval["status"] == "approved":
        workflow_status = "approval_granted"

    elif approval["status"] == "rejected":
        workflow_status = "approval_rejected"

    elif approval["status"] == "not_required":
        workflow_status = "installation_not_required"

    else:
        workflow_status = "approval_invalid"

    return {
        "approval_status": approval["status"],
        "approved_software": approval["approved_software"],
        "workflow_status": workflow_status,
        "messages": state.get("messages", []) + [
            approval["message"]
        ],
    }


def mock_installation_node(state: LaptopSetupState) -> dict:
    print("\n========== MOCK INSTALLATION WITH RETRY ==========")

    if state.get("approval_status") != "approved":
        return {
            "installation_results": [],
            "workflow_status": "installation_blocked",
        }

    # Testing only: simulate Postman failing twice, then succeeding.
    MOCK_FAILURE_SCENARIOS = {
        "postman": 2,
        "pycharm": 3,
    }

    results = []

    for software in state.get("approved_software", []):
        software_id = software["software_id"]

        result = mock_install_with_retry(
            software_id=software_id,
            approved=True,
            fail_attempts=MOCK_FAILURE_SCENARIOS.get(
                software_id, 0
            ),
        )

        results.append(result)
        print(result)

    return {
        "installation_results": results,
        "workflow_status": "mock_installation_completed",
        "current_step": "mock_installation",
    }



def mock_verification_node(state: LaptopSetupState) -> dict:
    """
    Verify mock installation results.

    Final report generation is handled separately
    by mock_final_report_node().
    """

    print("\n========== MOCK VERIFICATION ==========")

    installation_results = state.get("installation_results", [])
    verification_results = []

    for installation in installation_results:
        software_id = installation["software_id"]

        result = mock_verify_installation(
            software_id,
            installation,
        )

        verification_results.append(result)
        print(result)

    return {
        "verification_results": verification_results,
        "current_step": "mock_verification",
        "messages": state.get("messages", []) + [
            "Mock installation verification completed."
        ],
    }







def mock_final_report_node(state: LaptopSetupState) -> dict:
    """Generate a detailed report for every mock workflow outcome."""

    print("\n========== MOCK FINAL REPORT ==========")

    plan = state.get("installation_plan", {})
    installation_results = state.get("installation_results", [])
    verification_results = state.get("verification_results", [])

    already_installed_list = plan.get("already_installed", [])
    to_install_list = plan.get("to_install", [])

    skipped_software = [
        item["name"]
        for item in already_installed_list
    ]

    installed_successfully = sum(
        1 for result in verification_results
        if result.get("verified") is True
    )

    installation_failed = sum(
        1 for result in installation_results
        if result.get("status") == "installation_failed"
    )

    verification_failed = sum(
        1 for result in verification_results
        if result.get("status") == "verification_failed"
    )

    total_attempts = sum(
        result.get("attempts", 0)
        for result in installation_results
    )

    retries_performed = sum(
        max(result.get("attempts", 0) - 1, 0)
        for result in installation_results
    )

    installation_failure_details = [
        {
            "software_id": result["software_id"],
            "message": result.get("message", "Installation failed."),
            "attempts": result.get("attempts", 0),
        }
        for result in installation_results
        if result.get("status") == "installation_failed"
    ]

    verification_failure_details = [
        {
            "software_id": result["software_id"],
            "message": result.get("message", "Verification failed."),
        }
        for result in verification_results
        if result.get("status") == "verification_failed"
    ]

    failed_software = list(dict.fromkeys(
        [
            item["software_id"]
            for item in installation_failure_details
        ] + [
            item["software_id"]
            for item in verification_failure_details
        ]
    ))

    errors = list(state.get("errors", []))

    errors.extend(
        item["message"]
        for item in installation_failure_details
    )

    errors.extend(
        item["message"]
        for item in verification_failure_details
    )

    
    workflow_status = state.get("workflow_status", "unknown")

    # Update final status after installation and verification.
    if installation_results or verification_results:
        if installation_failed == 0 and verification_failed == 0:
            workflow_status = "completed"
        else:
            workflow_status = "completed_with_errors"


    final_report = {
        "selected_role": state.get("selected_role"),
        "already_installed": len(already_installed_list),
        "skipped_count": len(skipped_software),
        "skipped_software": skipped_software,
        "installation_required": len(to_install_list),
        "installed_successfully": installed_successfully,
        "installation_failed": installation_failed,
        "installation_failure_details": installation_failure_details,
        "verification_failed": verification_failed,
        "verification_failure_details": verification_failure_details,
        "total_attempts": total_attempts,
        "retries_performed": retries_performed,
        "failed_software": failed_software,
        "errors": list(dict.fromkeys(errors)),
        "workflow_status": workflow_status,
    }

    for key, value in final_report.items():
        print(f"{key}: {value}")


    return {
        "final_report": final_report,
        "report_status": "generated",
        "workflow_status": workflow_status,
        "current_step": "mock_completed",
        "messages": state.get("messages", []) + [
            "Mock final report generated."
        ],
    }

