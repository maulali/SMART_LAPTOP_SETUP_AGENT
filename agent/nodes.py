
from agent.state import LaptopSetupState
from tools.system_info import get_system_info
from tools.software_detection import detect_installed_software
from tools.installation_planner import create_installation_plan
from tools.approval_manager import request_installation_approval
from tools.software_installer import install_software
#from tools.installation_verifier import verify_software_installation
from tools.installation_verifier import verify_from_detection
from tools.validation import validate_system
#from tools.software_detection import detect_installed_software


def system_info_node(state: LaptopSetupState) -> dict:
    """
    Collect laptop information and update LangGraph state.
    """

    print("\n========== SYSTEM INFORMATION NODE ==========")

    try:
        system_info = get_system_info()

        print("Laptop information collected successfully.")

        return {
            "system_info": system_info,
            "messages": state.get("messages", []) + [
                "Laptop system information collected."
            ],
        }

    except Exception as error:
        error_message = f"System information collection failed: {error}"

        return {
            "errors": state.get("errors", []) + [error_message],
            "workflow_status": "failed",
        }



def system_validation_node(state: LaptopSetupState) -> dict:
    """
    Validate laptop readiness before software detection.
    """

    print("\n========== SYSTEM VALIDATION NODE ==========")

    try:
        system_info = state.get("system_info", {})

        if not system_info:
            raise ValueError("System information is missing.")

        validation_result = validate_system(system_info)

        for name, result in validation_result["checks"].items():
            status = "PASS" if result["passed"] else "FAIL"
            print(f"[{status}] {name}: {result['message']}")

        if not validation_result["ready"]:
            return {
                "system_validation": validation_result,
                "workflow_status": "system_not_ready",
                "current_step": "system_validation",
                "errors": state.get("errors", []) + [
                    "Laptop failed system readiness validation."
                ],
                "messages": state.get("messages", []) + [
                    "System validation failed. Installation workflow stopped."
                ],
            }

        return {
            "system_validation": validation_result,
            "workflow_status": "system_ready",
            "current_step": "system_validation",
            "messages": state.get("messages", []) + [
                "Laptop passed system readiness validation."
            ],
        }

    except Exception as error:
        error_message = f"System validation failed: {error}"

        return {
            "system_validation": {
                "ready": False,
                "checks": {},
                "warnings": [],
            },
            "workflow_status": "failed",
            "current_step": "system_validation",
            "errors": state.get("errors", []) + [error_message],
        }




def software_detection_node(state: LaptopSetupState) -> dict:
    """
    Detect installed software and update LangGraph state.
    """

    print("\n========== SOFTWARE DETECTION NODE ==========")

    try:
        installed_software = detect_installed_software()

        print("Software detection completed successfully.")

        return {
            "installed_software": installed_software,
            "messages": state.get("messages", []) + [
                "Installed software detection completed."
            ],
        }

    except Exception as error:
        error_message = f"Software detection failed: {error}"

        return {
            "errors": state.get("errors", []) + [error_message],
            "workflow_status": "failed",
        }


def installation_planning_node(state: LaptopSetupState) -> dict:
    """
    Create a role-specific software installation plan.
    """

    print("\n========== INSTALLATION PLANNING NODE ==========")

    try:
        selected_role = state.get("selected_role")

        if not selected_role:
            raise ValueError("Developer role has not been selected.")

        # Reuse detection results if already available.
        detection_results = state.get("installed_software")

        if detection_results is None:
            detection_results = detect_installed_software()

        installation_plan = create_installation_plan(
            selected_role=selected_role,
            detection_results=detection_results,
        )

        print(f"Selected Role: {selected_role}")
        print(
            f"Already installed: "
            f"{len(installation_plan['already_installed'])}"
        )
        print(
            f"Need to install: "
            f"{installation_plan['installation_required']}"
        )

        return {
            "installed_software": detection_results,
            "installation_plan": installation_plan,
            "current_step": "installation_planning",
            "messages": state.get("messages", []) + [
                "Role-specific software installation plan created."
            ],
        }

    except Exception as error:
        error_message = f"Installation planning failed: {error}"

        return {
            "errors": state.get("errors", []) + [error_message],
            "workflow_status": "failed",
            "current_step": "installation_planning",
        }



def installation_approval_node(state: LaptopSetupState) -> dict:
    """
    Request and validate user approval for the installation plan.
    """

    print("\n========== INSTALLATION APPROVAL NODE ==========")

    try:
        plan = state.get("installation_plan", {})

        if not plan:
            raise ValueError("Installation plan is missing.")

        # Do not proceed if software detection or planning had errors.
        if plan.get("verification_errors"):
            raise ValueError(
                "Installation plan contains software validation errors."
            )

        software_to_install = plan.get("to_install", [])

        approval_result = request_installation_approval(
            software_to_install
        )

        return {
            "approval_status": approval_result["status"],
            "approved_software": approval_result["approved_software"],
            "messages": state.get("messages", []) + [
                approval_result["message"]
            ],
        }

    except Exception as error:
        error_message = f"Installation approval failed: {error}"

        return {
            "approval_status": "error",
            "approved_software": [],
            "errors": state.get("errors", []) + [error_message],
        }





def software_installation_node(state: LaptopSetupState) -> dict:
    """
    Install only software approved by the user
    and present in the current installation plan.
    """

    print("\n========== SOFTWARE INSTALLATION NODE ==========")

    approval_status = state.get("approval_status")

    # 1. Check user approval
    if approval_status != "approved":
        print("Installation blocked: User approval not received.")

        return {
            "installation_results": [],
            "workflow_status": "installation_blocked",
            "messages": state.get("messages", []) + [
                "Installation blocked because approval was not granted."
            ],
        }

    # 2. Get approved and planned software
    approved_software = state.get("approved_software", [])
    plan = state.get("installation_plan", {})
    planned_software = plan.get("to_install", [])

    if not isinstance(approved_software, list):
        approved_software = []

    if not isinstance(planned_software, list):
        planned_software = []

    # 3. Validate approval against installation plan
    planned_ids = {
        item.get("software_id")
        for item in planned_software
        if isinstance(item, dict)
    }

    approved_ids = [
        item.get("software_id")
        for item in approved_software
        if isinstance(item, dict)
    ]

    if (
        not approved_software
        or len(approved_ids) != len(approved_software)
        or not all(approved_ids)
        or len(approved_ids) != len(set(approved_ids))
        or set(approved_ids) != planned_ids
    ):
        print("Installation blocked: Approval does not match the plan.")

        return {
            "installation_results": [],
            "workflow_status": "installation_blocked",
            "messages": state.get("messages", []) + [
                "Installation blocked: approved software does not match the plan."
            ],
        }

    # 4. Stop if the plan has validation errors
    if plan.get("verification_errors"):
        return {
            "installation_results": [],
            "workflow_status": "installation_blocked",
            "messages": state.get("messages", []) + [
                "Installation blocked because the plan contains validation errors."
            ],
        }

    # 5. Start installation
    installation_results = []

    for software in approved_software:

        software_id = software["software_id"]

        print(f"\nProcessing: {software.get('name', software_id)}")

        try:
            result = install_software(
                software_id=software_id,
                approved=True,
            )

        except Exception as error:
            result = {
                "software_id": software_id,
                "status": "installation_failed",
                "message": str(error),
            }

        installation_results.append(result)

        print(result)

    # 6. Calculate installation summary
    failed_count = sum(
        1
        for result in installation_results
        if result.get("status") != "installation_command_completed"
    )

    workflow_status = (
        "installation_completed"
        if failed_count == 0
        else "installation_completed_with_errors"
    )

    # 7. Return updated workflow state
    return {
        "installation_results": installation_results,
        "workflow_status": workflow_status,
        "current_step": "software_installation",
        "messages": state.get("messages", []) + [
            "Software installation process executed."
        ],
    }



def installation_verification_node(state: LaptopSetupState) -> dict:
    """
    Verify only successfully installed approved software.
    """

    print("\n========== INSTALLATION VERIFICATION NODE ==========")

    if state.get("approval_status") != "approved":
        return {
            "verification_results": [],
            "messages": state.get("messages", []) + [
                "Verification skipped because installation was not approved."
            ],
        }

    approved_software = state.get("approved_software", [])
    installation_results = state.get("installation_results", [])

    # Match installation results by software ID.
    installation_map = {
        result.get("software_id"): result
        for result in installation_results
        if isinstance(result, dict)
    }

    # Collect software whose installation command completed.
    successfully_installed_ids = {
        software_id
        for software_id, result in installation_map.items()
        if result.get("status") == "installation_command_completed"
    }

    verification_results = []

    # Run detection only once.
    detection_results = {}

    if successfully_installed_ids:
        try:
            detection_results = detect_installed_software()
        except Exception as error:
            detection_error = str(error)
        else:
            detection_error = None
    else:
        detection_error = None

    for software in approved_software:

        software_id = software["software_id"]

        print(f"\nVerifying: {software.get('name', software_id)}")

        installation_result = installation_map.get(software_id)

        # Installation did not complete.
        if not installation_result or (
            installation_result.get("status")
            != "installation_command_completed"
        ):
            result = {
                "software_id": software_id,
                "status": "installation_failed",
                "installed": False,
                "message": (
                    installation_result.get("message", "Installation result missing.")
                    if installation_result
                    else "Installation result not found."
                ),
            }

        # Detection itself failed.
        elif detection_error:
            result = {
                "software_id": software_id,
                "status": "verification_failed",
                "installed": False,
                "message": f"Software detection failed: {detection_error}",
            }

        # Verify from the single detection scan.
        else:
            try:
                result = verify_from_detection(
                    software_id,
                    detection_results,
                )
            except Exception as error:
                result = {
                    "software_id": software_id,
                    "status": "verification_failed",
                    "installed": False,
                    "message": str(error),
                }

        verification_results.append(result)

        status = "INSTALLED" if result["installed"] else result["status"].upper()

        print(f"Result: {status}")
        print(result["message"])

    verified_count = sum(
        1 for result in verification_results
        if result.get("installed")
    )

    installation_failed_count = sum(
        1 for result in verification_results
        if result.get("status") == "installation_failed"
    )

    verification_failed_count = sum(
        1 for result in verification_results
        if result.get("status") == "verification_failed"
        or result.get("status") == "not_installed"
    )

    print("\n========== VERIFICATION SUMMARY ==========")
    print(f"Approved software: {len(approved_software)}")
    print(f"Successfully verified: {verified_count}")
    print(f"Installation failures: {installation_failed_count}")
    print(f"Verification failures: {verification_failed_count}")

    return {
        "verification_results": verification_results,
        "current_step": "installation_verification",
        "messages": state.get("messages", []) + [
            "Post-installation verification completed."
        ],
    }




def real_final_report_node(state: LaptopSetupState) -> dict:
    """
    Generate the final report for the real laptop setup workflow.
    Does not execute any installation or detection commands.
    """

    print("\n========== FINAL REPORT NODE ==========")

    plan = state.get("installation_plan", {})
    installation_results = state.get("installation_results", [])
    verification_results = state.get("verification_results", [])

    already_installed = plan.get("already_installed", [])
    planned_software = plan.get("to_install", [])
    approved_software = state.get("approved_software", [])

    # Count successfully verified software.
    installed_successfully = [
        item for item in verification_results
        if item.get("status") == "installed"
        and item.get("installed") is True
    ]

    # Find installation failures.
    installation_failed = [
        item for item in installation_results
        if item.get("status") != "installation_command_completed"
    ]

    # Find verification failures.
    verification_failed = [
        item for item in verification_results
        if item.get("status") in (
            "verification_failed",
            "not_installed",
        )
    ]

    # Calculate total attempts and retries.
    total_attempts = sum(
        item.get("attempts", 0)
        for item in installation_results
    )

    retries_performed = sum(
        max(item.get("attempts", 0) - 1, 0)
        for item in installation_results
    )

    # Collect failed software details.
    failed_software = []

    for item in installation_failed + verification_failed:
        failed_software.append({
            "software_id": item.get("software_id"),
            "status": item.get("status"),
            "message": item.get("message"),
        })

    # Determine final workflow status.
    previous_status = state.get("workflow_status", "unknown")
    approval_status = state.get("approval_status")

    if previous_status in ("system_not_ready", "failed"):
        final_status = previous_status

    elif approval_status == "rejected":
        final_status = "approval_rejected"

    elif approval_status == "error":
        final_status = "failed"

    elif approval_status == "not_required":
        final_status = "completed_no_installation_required"

    elif approval_status == "approved":
        if installation_failed or verification_failed:
            final_status = "completed_with_errors"
        elif not installation_results:
            final_status = "installation_blocked"
        else:
            final_status = "completed"

    else:
        final_status = previous_status

    # Avoid duplicate error messages.
    errors = list(dict.fromkeys(state.get("errors", [])))

    final_report = {
        "selected_role": state.get("selected_role"),

        "already_installed": len(already_installed),
        "skipped_count": len(already_installed),
        "skipped_software": [
            item.get("name", item.get("software_id"))
            for item in already_installed
        ],

        "installation_required": len(planned_software),
        "approved_count": len(approved_software),

        "installed_successfully": len(installed_successfully),
        "installed_software": [
            item.get("name", item.get("software_id"))
            for item in installed_successfully
        ],

        "installation_failed": len(installation_failed),
        "installation_failure_details": installation_failed,

        "verification_failed": len(verification_failed),
        "verification_failure_details": verification_failed,

        "total_attempts": total_attempts,
        "retries_performed": retries_performed,

        "failed_software": failed_software,
        "errors": errors,
        "workflow_status": final_status,
    }

    print("\n========== FINAL WORKFLOW SUMMARY ==========")
    print(f"Role: {final_report['selected_role']}")
    print(f"Already installed: {final_report['already_installed']}")
    print(f"Installation required: {final_report['installation_required']}")
    print(f"Successfully verified: {final_report['installed_successfully']}")
    print(f"Installation failures: {final_report['installation_failed']}")
    print(f"Verification failures: {final_report['verification_failed']}")
    print(f"Total attempts: {final_report['total_attempts']}")
    print(f"Retries performed: {final_report['retries_performed']}")
    print(f"Final status: {final_status}")

    return {
        "final_report": final_report,
        "report_status": "generated",
        "workflow_status": final_status,
        "current_step": "final_report",
        "messages": state.get("messages", []) + [
            "Final laptop setup report generated."
        ],
    }

