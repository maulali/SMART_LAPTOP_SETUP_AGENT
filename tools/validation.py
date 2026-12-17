
from config.settings import INSTALLATION_SETTINGS, SAFETY_SETTINGS


MINIMUM_FREE_DISK_GB = 5
MINIMUM_AVAILABLE_RAM_GB = 1


def validate_system(system_info: dict) -> dict:
    """
    Validate laptop readiness before installation.
    """

    checks = {}
    warnings = []

    # 1. Operating system check
    os_name = system_info.get(
        "operating_system", {}
    ).get("system")

    checks["windows"] = {
        "passed": os_name == "Windows",
        "message": (
            "Windows operating system detected"
            if os_name == "Windows"
            else "This agent currently supports Windows only"
        ),
    }

    # 2. Disk space check
    free_disk = system_info.get(
        "disk", {}
    ).get("free_gb")

    if not SAFETY_SETTINGS["check_disk_space"]:
        checks["disk_space"] = {
            "passed": True,
            "message": "Disk space check disabled",
        }
    else:
        disk_passed = (
            isinstance(free_disk, (int, float))
            and not isinstance(free_disk, bool)
            and free_disk >= MINIMUM_FREE_DISK_GB
        )

        checks["disk_space"] = {
            "passed": disk_passed,
            "message": (
                f"{free_disk} GB free"
                if free_disk is not None
                else "Disk information unavailable"
            ),
        }

    # 3. Available RAM check
    available_ram = system_info.get(
        "ram", {}
    ).get("available_gb")

    ram_passed = (
        isinstance(available_ram, (int, float))
        and not isinstance(available_ram, bool)
        and available_ram >= MINIMUM_AVAILABLE_RAM_GB
    )

    checks["ram"] = {
        "passed": ram_passed,
        "message": (
            f"{available_ram} GB RAM available"
            if available_ram is not None
            else "RAM information unavailable"
        ),
    }

    # 4. Administrator check - warning only
    if SAFETY_SETTINGS["check_admin_privileges"]:
        admin = system_info.get("is_admin", False)

        if admin:
            admin_message = "Administrator privileges available"
        else:
            admin_message = (
                "Administrator privileges unavailable. "
                "Some software may require elevated permissions."
            )
            warnings.append(admin_message)

        checks["administrator"] = {
            "passed": True,
            "message": admin_message,
        }

    else:
        checks["administrator"] = {
            "passed": True,
            "message": "Administrator check disabled",
        }

    # Only mandatory readiness checks determine readiness.
    mandatory_checks = [
        "windows",
        "disk_space",
        "ram",
    ]

    ready = all(
        checks[name]["passed"]
        for name in mandatory_checks
    )

    return {
        "ready": ready,
        "checks": checks,
        "warnings": warnings,
    }


def validate_software(software_id: str, catalog: dict) -> dict:
    """
    Validate software installation configuration.
    """

    software = catalog.get(software_id)

    if not software:
        return {
            "valid": False,
            "message": f"Software not found: {software_id}",
        }

    required_fields = [
        "name",
        "category",
        "install_method",
        "detection_names",
    ]

    missing_fields = [
        field
        for field in required_fields
        if field not in software
    ]

    if missing_fields:
        return {
            "valid": False,
            "message": f"Missing fields: {missing_fields}",
        }

    for field in ("name", "category"):
        if not isinstance(software[field], str) or not software[field].strip():
            return {
                "valid": False,
                "message": f"Invalid or empty field: {field}",
            }

    detection_names = software["detection_names"]

    if (
        not isinstance(detection_names, list)
        or not detection_names
        or not all(
            isinstance(name, str) and name.strip()
            for name in detection_names
        )
    ):
        return {
            "valid": False,
            "message": "Invalid detection_names configuration",
        }

    method = software["install_method"]

    if method == "winget":
        winget_id = software.get("winget_id")

        if not isinstance(winget_id, str) or not winget_id.strip():
            return {
                "valid": False,
                "message": "Winget package ID is missing",
            }

    elif method != "manual":
        return {
            "valid": False,
            "message": f"Unsupported installation method: {method}",
        }

    return {
        "valid": True,
        "message": f"{software['name']} configuration is valid",
    }


def validate_installation_approval(approved: bool) -> dict:
    """
    Prevent installation without explicit approval.
    """

    if INSTALLATION_SETTINGS["approval_required"] and approved is not True:
        return {
            "approved": False,
            "message": "Installation requires user approval",
        }

    return {
        "approved": True,
        "message": "Installation approval confirmed",
    }


if __name__ == "__main__":
    from tools.system_info import get_system_info
    from config.software_catalog import SOFTWARE_CATALOG

    print("\n========== SYSTEM VALIDATION ==========")

    system_result = validate_system(get_system_info())

    for name, result in system_result["checks"].items():
        status = "PASS" if result["passed"] else "FAIL"
        print(f"[{status}] {name}: {result['message']}")

    for warning in system_result["warnings"]:
        print(f"[WARNING] {warning}")

    print("\nSystem Ready:", system_result["ready"])

    print("\n========== SOFTWARE VALIDATION ==========")

    for software_id in SOFTWARE_CATALOG:
        result = validate_software(
            software_id,
            SOFTWARE_CATALOG,
        )

        status = "PASS" if result["valid"] else "FAIL"
        print(f"[{status}] {result['message']}")

    print("\n========== APPROVAL VALIDATION ==========")

    approval_result = validate_installation_approval(False)
    print(approval_result["message"])
