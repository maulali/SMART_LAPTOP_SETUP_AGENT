
def mock_verify_installation(
    software_id: str,
    installation_result: dict,
) -> dict:
    """
    Simulate software installation verification.
    Does not inspect the actual laptop.
    """

    if not isinstance(installation_result, dict):
        return {
            "software_id": software_id,
            "verified": False,
            "status": "verification_failed",
            "message": "Invalid installation result.",
        }

    if installation_result.get("software_id") != software_id:
        return {
            "software_id": software_id,
            "verified": False,
            "status": "verification_failed",
            "message": "Software ID mismatch.",
        }

    # Installation failure is not a verification failure.
    if installation_result.get("status") == "installation_failed":
        return {
            "software_id": software_id,
            "verified": False,
            "status": "installation_failed",
            "message": "Installation failed. Verification was not performed.",
        }

    if installation_result.get("status") != "installation_command_completed":
        return {
            "software_id": software_id,
            "verified": False,
            "status": "verification_failed",
            "message": "Installation did not complete successfully.",
        }

    return {
        "software_id": software_id,
        "verified": True,
        "status": "completed",
        "message": "Mock verification successful.",
    }
