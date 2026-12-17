
from config.software_catalog import SOFTWARE_CATALOG, ROLE_SOFTWARE
from config.settings import DEVELOPER_ROLES
from tools.software_detection import detect_installed_software


def create_installation_plan(
    selected_role: str,
    detection_results: dict,
) -> dict:
    """
    Create an installation plan for the selected developer role.

    Uses existing detection results instead of scanning software again.
    """

    if selected_role not in DEVELOPER_ROLES:
        raise ValueError(f"Unknown developer role: {selected_role}")

    if not DEVELOPER_ROLES[selected_role].get("enabled", False):
        raise ValueError(f"Developer role is currently disabled: {selected_role}")

    required_software_ids = ROLE_SOFTWARE.get(selected_role)

    if not required_software_ids:
        raise ValueError(f"No software mapping found for role: {selected_role}")

    already_installed = []
    to_install = []
    verification_errors = []

    for software_id in required_software_ids:

        software = SOFTWARE_CATALOG.get(software_id)

        if not software:
            verification_errors.append({
                "software_id": software_id,
                "message": "Software ID not found in software catalog.",
            })
            continue

        result = detection_results.get(software_id)

        if not isinstance(result, dict) or not isinstance(
            result.get("installed"), bool
        ):
            verification_errors.append({
                "software_id": software_id,
                "message": "Missing or invalid software detection result.",
            })
            continue

        if result["installed"]:
            already_installed.append({
                "software_id": software_id,
                "name": software["name"],
                "version": result.get("version"),
                "source": result.get("source"),
            })

        else:
            to_install.append({
                "software_id": software_id,
                "name": software["name"],
                "winget_id": software.get("winget_id"),
                "install_method": software.get("install_method"),
            })

    return {
        "selected_role": selected_role,
        "total_required": len(required_software_ids),
        "already_installed": already_installed,
        "to_install": to_install,
        "verification_errors": verification_errors,
        "installation_required": len(to_install),
    }


def display_installation_plan(
    selected_role: str = "python_developer",
) -> dict:
    """
    Detect software once and display the role-specific plan.
    """

    detection_results = detect_installed_software()

    plan = create_installation_plan(
        selected_role=selected_role,
        detection_results=detection_results,
    )

    print("\n========== SOFTWARE INSTALLATION PLAN ==========")

    print(f"Selected Role: {plan['selected_role']}")
    print(f"Total required software: {plan['total_required']}")
    print(f"Already installed: {len(plan['already_installed'])}")
    print(f"Need to install: {plan['installation_required']}")

    print("\n========== ALREADY INSTALLED ==========")

    for software in plan["already_installed"]:
        print(
            f"[OK] {software['name']} "
            f"| Version: {software['version'] or 'Unknown'}"
        )

    print("\n========== SOFTWARE TO INSTALL ==========")

    for software in plan["to_install"]:
        print(f"[MISSING] {software['name']}")

    if plan["verification_errors"]:
        print("\n========== DETECTION ERRORS ==========")

        for error in plan["verification_errors"]:
            print(
                f"[ERROR] {error['software_id']}: "
                f"{error['message']}"
            )

    return plan


if __name__ == "__main__":
    display_installation_plan()
