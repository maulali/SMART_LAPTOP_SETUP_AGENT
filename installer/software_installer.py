from .software_detector import is_software_installed
import subprocess
from .config import MAX_RETRIES
from .api_client import InstallerAPIClient


def is_winget_available():
    try:
        result = subprocess.run(
            ["winget", "--version"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )

        return result.returncode == 0

    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False

def get_winget_version():
    if not is_winget_available():
        return None

    result = subprocess.run(
        ["winget", "--version"],
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )

    return result.stdout.strip()


def install_if_missing(
    software: dict,
    api_client=None,
):
    software_name = software["software_name"]
    package_id = software["winget_package_id"]

    if is_software_installed(software_name):
        return {
            "success": True,
            "is_skipped": True,
            "status": "completed",
            "message": "Software is already installed",
            "attempts": 0,
        }

    result = install_software(
        package_id,
        software_id=software["id"],
        api_client=api_client,
    )

    return {
        **result,
        "is_skipped": False,
        "status": "completed" if result["success"] else "failed",
    }


def install_software(
    winget_package_id: str,
    software_id: int | None = None,
    api_client=None,
):
    if not is_winget_available():
        return {
            "success": False,
            "message": "Winget is not available",
            "attempts": 0,
        }

    command = [
        "winget",
        "install",
        "--id",
        winget_package_id,
        "--exact",
        "--silent",
        "--accept-package-agreements",
        "--accept-source-agreements",
        "--disable-interactivity",
    ]

    for attempt in range(1, MAX_RETRIES + 2):

        # Notify backend when a retry starts.
        if attempt > 1 and api_client is not None:
            api_client.update_progress(
                software_id=software_id,
                status="started",
            )

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=1800,
                check=False,
            )

            if result.returncode == 0:
                return {
                    "success": True,
                    "message": "Installation completed",
                    "attempts": attempt,
                }

            error_message = (
                result.stderr.strip()
                or result.stdout.strip()
                or "Installation failed"
            )

        except subprocess.TimeoutExpired:
            error_message = "Installation timed out"

        except OSError as exc:
            error_message = str(exc)

        # Report every failed attempt to backend.
        if api_client is not None:
            api_client.update_progress(
                software_id=software_id,
                status="failed",
                error_message=error_message,
            )

        if attempt == MAX_RETRIES + 1:
            return {
                "success": False,
                "message": error_message,
                "attempts": attempt,
            }

def install_multiple_software(required_software: list):
    results = []

    for software in required_software:
        result = install_if_missing(software)

        results.append({
            "software_name": software["software_name"],
            "software_id": software["id"],
            "success": result["success"],
            "is_skipped": result["is_skipped"],
            "status": result["status"],
            "message": result["message"],
            "attempts": result.get("attempts", 0),
        })

    return {
        "total": len(results),
        "completed": sum(1 for item in results if item["status"] == "completed"),
        "failed": sum(1 for item in results if item["status"] == "failed"),
        "skipped": sum(1 for item in results if item["is_skipped"]),
        "results": results,
    }


def install_software_with_progress(software: dict, api_client):
    software_id = software["id"]

    # Initial installation start
    api_client.update_progress(
        software_id=software_id,
        status="started",
    )

    # Install or skip software
    result = install_if_missing(
        software,
        api_client=api_client,
    )

    # Report completion, or failure when no attempt was made
    if result["success"]:
        api_client.update_progress(
            software_id=software_id,
            status="completed",
            is_skipped=result["is_skipped"],
        )

    elif result.get("attempts", 0) == 0:
        api_client.update_progress(
            software_id=software_id,
            status="failed",
            error_message=result.get("message"),
        )

    return {
        "software_id": software_id,
        "software_name": software["software_name"],
        **result,
    }


def install_multiple_software_with_progress(
    required_software: list,
    api_client,
):
    results = []

    for software in required_software:
        result = install_software_with_progress(
            software,
            api_client,
        )

        results.append(result)

    return {
        "total": len(results),
        "completed": sum(
            1 for item in results
            if item["status"] == "completed"
        ),
        "failed": sum(
            1 for item in results
            if item["status"] == "failed"
        ),
        "skipped": sum(
            1 for item in results
            if item["is_skipped"]
        ),
        "results": results,
    }
