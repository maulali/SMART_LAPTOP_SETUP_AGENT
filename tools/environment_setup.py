
import os
import shutil
import subprocess
import sys


REQUIRED_COMMANDS = {
    "python": ["python", "--version"],
    "pip": ["python", "-m", "pip", "--version"],
    "git": ["git", "--version"],
    "node": ["node", "--version"],
    "npm": ["npm", "--version"],
}


def check_command(command: list) -> dict:
    """
    Check whether a command is available and working.
    """

    executable = command[0]

    command_path = shutil.which(executable)

    if not command_path:
        return {
            "available": False,
            "version": None,
            "path": None,
            "error": "Command not found in PATH",
        }

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
            encoding="utf-8",
            errors="replace",
        )

        output = (result.stdout or result.stderr).strip()

        if result.returncode != 0:
            return {
                "available": False,
                "version": None,
                "path": command_path,
                "error": output or "Command execution failed",
            }

        return {
            "available": True,
            "version": output,
            "path": command_path,
            "error": None,
        }

    except subprocess.TimeoutExpired:
        return {
            "available": False,
            "version": None,
            "path": command_path,
            "error": "Command timed out",
        }

    except Exception as error:
        return {
            "available": False,
            "version": None,
            "path": command_path,
            "error": str(error),
        }


def check_virtual_environment_support() -> dict:
    """
    Check whether Python can create virtual environments.
    """

    try:
        import venv

        return {
            "available": True,
            "module": venv.__name__,
            "error": None,
        }

    except ImportError as error:
        return {
            "available": False,
            "module": None,
            "error": str(error),
        }


def check_environment() -> dict:
    """
    Check Python Developer environment readiness.
    """

    results = {}

    print("\n========== ENVIRONMENT CHECK ==========")

    for name, command in REQUIRED_COMMANDS.items():

        result = check_command(command)

        results[name] = result

        if result["available"]:
            print(
                f"[AVAILABLE] {name}: "
                f"{result['version']}"
            )

        else:
            print(
                f"[MISSING] {name}: "
                f"{result['error']}"
            )

    # Python executable currently running this agent
    results["current_python"] = {
        "available": True,
        "version": sys.version.split()[0],
        "path": sys.executable,
    }

    # Virtual environment support
    venv_result = check_virtual_environment_support()

    results["venv_support"] = venv_result

    if venv_result["available"]:
        print("[AVAILABLE] Python virtual environment support")
    else:
        print("[MISSING] Python virtual environment support")

    # PATH information
    results["path_configured"] = bool(os.environ.get("PATH"))

    print("\n========== ENVIRONMENT SUMMARY ==========")

    available_count = sum(
        1 for name in REQUIRED_COMMANDS
        if results[name]["available"]
    )

    print(f"Available commands: {available_count}")
    print(f"Total commands: {len(REQUIRED_COMMANDS)}")
    print(
        "Virtual Environment Support:",
        venv_result["available"]
    )

    print("=========================================")

    return results


if __name__ == "__main__":
    check_environment()
