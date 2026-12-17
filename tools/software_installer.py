
import shutil
import subprocess

from config.software_catalog import SOFTWARE_CATALOG
from config.settings import INSTALLATION_SETTINGS
from tools.validation import validate_installation_approval


def run_command(command: list, timeout: int = 60) -> dict:
    """Execute a Windows command safely."""

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            encoding="utf-8",
            errors="replace",
        )

        return {
            "success": result.returncode == 0,
            "return_code": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "error": None,
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "return_code": None,
            "stdout": "",
            "stderr": "",
            "error": f"Command timed out after {timeout} seconds",
        }

    except FileNotFoundError:
        return {
            "success": False,
            "return_code": None,
            "stdout": "",
            "stderr": "",
            "error": "Command or executable not found",
        }

    except Exception as error:
        return {
            "success": False,
            "return_code": None,
            "stdout": "",
            "stderr": "",
            "error": str(error),
        }


def verify_winget_package(package_id: str) -> dict:
    """Verify whether the requested package exists in Winget."""

    winget_path = shutil.which("winget")

    if not winget_path:
        return {
            "valid": False,
            "message": "Winget is not available on this computer",
        }

    command = [
        winget_path,
        "show",
        "--id", package_id,
        "--exact",
        "--accept-source-agreements",
    ]

    result = run_command(command, timeout=60)

    if not result["success"]:
        return {
            "valid": False,
            "message": (
                result["error"]
                or result["stderr"]
                or "Winget package verification failed"
            ),
        }

    return {
        "valid": True,
        "message": "Winget package verified",
    }


def install_software(
    software_id: str,
    approved: bool = False,
) -> dict:
    """Install software using Winget with approval and retry support."""

    software = SOFTWARE_CATALOG.get(software_id)

    if not software:
        return {
            "status": "not_found",
            "software_id": software_id,
            "message": "Software does not exist in catalog",
        }

    approval = validate_installation_approval(approved)

    if not approval["approved"]:
        return {
            "status": "approval_required",
            "software_id": software_id,
            "message": approval["message"],
        }

    if software["install_method"] != "winget":
        return {
            "status": "manual_required",
            "software_id": software_id,
            "message": "This software requires manual installation",
        }

    package_id = software.get("winget_id")

    if not package_id:
        return {
            "status": "invalid_configuration",
            "software_id": software_id,
            "message": "Winget package ID is missing",
        }

    winget_path = shutil.which("winget")

    if not winget_path:
        return {
            "status": "winget_missing",
            "software_id": software_id,
            "message": "Winget is not available",
        }

    print(f"\n========== INSTALLING {software['name']} ==========")

    # Step 1: Verify package once.
    print("Checking Winget package...")

    package_check = verify_winget_package(package_id)

    if not package_check["valid"]:
        return {
            "status": "package_verification_failed",
            "software_id": software_id,
            "message": package_check["message"],
            "attempts": 0,
            "attempt_history": [],
        }

    # Step 2: Prepare installation command.
    command = [
        winget_path,
        "install",
        "--id", package_id,
        "--exact",
        "--silent",
        "--accept-package-agreements",
        "--accept-source-agreements",
        "--disable-interactivity",
    ]

    timeout = INSTALLATION_SETTINGS["installation_timeout"]
    max_attempts = INSTALLATION_SETTINGS["max_installation_attempts"]

    attempt_history = []

    # Step 3: Execute installation with retry.
    for attempt in range(1, max_attempts + 1):

        print(
            f"Installation attempt {attempt}/{max_attempts}"
        )

        result = run_command(command, timeout=timeout)

        if result["success"]:

            attempt_history.append({
                "attempt": attempt,
                "status": "success",
                "return_code": result["return_code"],
                "message": "Installation command completed",
            })

            print(
                f"{software['name']} installation command completed."
            )

            return {
                "status": "installation_command_completed",
                "software_id": software_id,
                "name": software["name"],
                "package_id": package_id,
                "attempts": attempt,
                "attempt_history": attempt_history,
                "message": "Winget installation command completed",
                "return_code": result["return_code"],
            }

        error_message = (
            result["error"]
            or result["stderr"]
            or "Winget installation failed"
        )

        attempt_history.append({
            "attempt": attempt,
            "status": "failed",
            "return_code": result["return_code"],
            "message": error_message,
        })

        print(f"Attempt {attempt} failed: {error_message}")

    # Step 4: All attempts failed.
    return {
        "status": "installation_failed",
        "software_id": software_id,
        "name": software["name"],
        "package_id": package_id,
        "attempts": max_attempts,
        "attempt_history": attempt_history,
        "message": (
            "Installation failed after maximum attempts. "
            f"Last error: {attempt_history[-1]['message']}"
        ),
        "return_code": attempt_history[-1]["return_code"],
    }


if __name__ == "__main__":

    print("\n========== INSTALLER SAFETY TEST ==========")

    result = install_software("unknown_software", approved=True)
    print(result)

    result = install_software("python", approved=False)
    print(result)

    print("\n========== SAFETY TEST COMPLETED ==========")
