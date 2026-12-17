

from typing import TypedDict, List, Dict, Any


class LaptopSetupState(TypedDict, total=False):
    # User selection
    selected_role: str

    mock_approval_decision: str
    # Mock testing controls
    mock_incomplete_detection: bool
    mock_all_software_installed: bool
    detection_status: str

    # Laptop information and validation
    system_info: Dict[str, Any]
    system_validation: Dict[str, Any]

    # Software detection and planning
    installed_software: Dict[str, Any]
    installation_plan: Dict[str, Any]

    # User approval
    approval_status: str
    approved_software: List[Dict[str, Any]]

    # Installation execution
    installation_results: List[Dict[str, Any]]
    installation_progress: List[Dict[str, Any]]

    # Post-installation verification
    verification_results: List[Dict[str, Any]]

    # Final report
    final_report: Dict[str, Any]
    report_status: str

    # Workflow tracking
    workflow_status: str
    current_step: str

    # Error and message tracking
    errors: List[str]
    messages: List[str]
