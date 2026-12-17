
def mock_install_software(
    software_id: str,
    approved: bool = False,
    simulate_failure: bool = False,
) -> dict:
    """
    Simulate software installation.
    Never installs software on the actual laptop.
    """

    if not approved:
        return {
            "software_id": software_id,
            "status": "installation_blocked",
            "message": "Installation approval not received.",
        }

    print(f"Mock installing: {software_id}")

    if simulate_failure:
        return {
            "software_id": software_id,
            "status": "installation_failed",
            "message": "Simulated installation failure.",
        }

    return {
        "software_id": software_id,
        "status": "installation_command_completed",
        "message": "Mock installation successful.",
    }




from config.settings import INSTALLATION_SETTINGS


def mock_install_with_retry(
    software_id: str,
    approved: bool = False,
    fail_attempts: int = 0,
) -> dict:
    """
    Simulate installation with retry support.
    Never installs software on the actual laptop.
    """

    if not approved:
        return {
            "software_id": software_id,
            "status": "installation_blocked",
            "attempts": 0,
            "message": "Installation approval not received.",
        }

    if not isinstance(fail_attempts, int) or isinstance(fail_attempts, bool):
        raise ValueError("fail_attempts must be an integer.")

    max_attempts = INSTALLATION_SETTINGS[
        "max_installation_attempts"
    ]

    if not 0 <= fail_attempts <= max_attempts:
        raise ValueError(
            f"fail_attempts must be between 0 and {max_attempts}."
        )

    attempt_history = []

    for attempt in range(1, max_attempts + 1):
        print(
            f"{software_id}: Attempt "
            f"{attempt}/{max_attempts}"
        )

        if attempt <= fail_attempts:
            result = {
                "attempt": attempt,
                "status": "installation_failed",
                "message": "Simulated installation failure.",
            }
        else:
            result = {
                "attempt": attempt,
                "status": "installation_command_completed",
                "message": "Mock installation successful.",
            }

        attempt_history.append(result)

        if result["status"] == "installation_command_completed":
            return {
                "software_id": software_id,
                "status": "installation_command_completed",
                "attempts": attempt,
                "attempt_history": attempt_history,
                "message": "Mock installation successful.",
            }

    return {
        "software_id": software_id,
        "status": "installation_failed",
        "attempts": max_attempts,
        "attempt_history": attempt_history,
        "message": "Installation failed after maximum attempts.",
    }



   