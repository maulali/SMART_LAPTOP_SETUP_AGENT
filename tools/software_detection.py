
import winreg
import shutil
import subprocess

from config.software_catalog import SOFTWARE_CATALOG


REGISTRY_PATHS = [
    (
        winreg.HKEY_LOCAL_MACHINE,
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
        winreg.KEY_WOW64_64KEY,
    ),
    (
        winreg.HKEY_LOCAL_MACHINE,
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
        winreg.KEY_WOW64_32KEY,
    ),
    (
        winreg.HKEY_CURRENT_USER,
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
        0,
    ),
]


# Additional command-based detection
COMMAND_DETECTION = {
    "python": {
        "commands": [
            ["py", "-3.11", "--version"],
            ["python", "--version"],
        ],
        "required_version": "3.11",
    },
    "git": {
        "commands": [
            ["git", "--version"],
        ],
    },
    "nodejs": {
        "commands": [
            ["node", "--version"],
        ],
    },
}


def run_detection_command(command: list) -> dict | None:
    """
    Execute a version command safely.
    """

    executable = shutil.which(command[0])

    if not executable:
        return None

    command = [executable] + command[1:]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
            encoding="utf-8",
            errors="replace",
        )

        if result.returncode != 0:
            return None

        output = result.stdout.strip() or result.stderr.strip()

        if not output:
            return None

        return {
            "version": output,
            "command": command[0],
        }

    except (subprocess.TimeoutExpired, OSError):
        return None


def get_installed_programs() -> list:
    """
    Read installed desktop applications from Windows Registry.
    """

    installed_programs = []

    for hive, registry_path, registry_view in REGISTRY_PATHS:

        try:
            access = winreg.KEY_READ | registry_view

            with winreg.OpenKey(
                hive,
                registry_path,
                0,
                access
            ) as registry_key:

                subkey_count = winreg.QueryInfoKey(registry_key)[0]

                for index in range(subkey_count):

                    try:
                        subkey_name = winreg.EnumKey(
                            registry_key,
                            index
                        )

                        with winreg.OpenKey(
                            registry_key,
                            subkey_name
                        ) as app_key:

                            try:
                                name = winreg.QueryValueEx(
                                    app_key,
                                    "DisplayName"
                                )[0]

                            except OSError:
                                continue

                            try:
                                version = winreg.QueryValueEx(
                                    app_key,
                                    "DisplayVersion"
                                )[0]

                            except OSError:
                                version = "Unknown"

                            installed_programs.append({
                                "name": str(name).strip(),
                                "version": str(version).strip(),
                            })

                    except OSError:
                        continue

        except OSError:
            continue

    return installed_programs


def detect_by_command(software_id: str) -> dict | None:
    """
    Detect selected software using executable commands.
    """

    detection_config = COMMAND_DETECTION.get(software_id)

    if not detection_config:
        return None

    for command in detection_config["commands"]:

        result = run_detection_command(command)

        if not result:
            continue

        version_output = result["version"]

        required_version = detection_config.get("required_version")

        if required_version:
            if required_version not in version_output:
                continue

        return {
            "installed": True,
            "version": version_output,
            "detected_name": software_id,
            "source": "Command Detection",
        }

    return None


def detect_installed_software() -> dict:
    """
    Detect software using Registry and command-based methods.
    """

    installed_programs = get_installed_programs()

    results = {}

    for software_id, details in SOFTWARE_CATALOG.items():

        detection_names = [
            name.casefold()
            for name in details["detection_names"]
        ]

        matched_program = None

        for program in installed_programs:

            installed_name = program["name"].casefold()

            if installed_name in detection_names:
                matched_program = program
                break

        if matched_program:

            results[software_id] = {
                "name": details["name"],
                "installed": True,
                "version": matched_program["version"],
                "detected_name": matched_program["name"],
                "source": "Windows Registry",
            }

        else:

            command_result = detect_by_command(software_id)

            if command_result:

                results[software_id] = {
                    "name": details["name"],
                    **command_result,
                }

            else:

                results[software_id] = {
                    "name": details["name"],
                    "installed": False,
                    "version": None,
                    "detected_name": None,
                    "source": None,
                }

    return results


def display_software_status() -> dict:
    """
    Display installed and missing software.
    """

    results = detect_installed_software()

    installed_count = 0
    missing_count = 0

    print("\n========== SOFTWARE DETECTION ==========")

    for software_id, details in results.items():

        if details["installed"]:

            installed_count += 1

            print(
                f"[INSTALLED] {details['name']} "
                f"| Version: {details['version']} "
                f"| Source: {details['source']}"
            )

        else:

            missing_count += 1

            print(f"[MISSING] {details['name']}")

    print("\n========== SUMMARY ==========")
    print(f"Total Software: {len(results)}")
    print(f"Installed: {installed_count}")
    print(f"Missing: {missing_count}")
    print("==============================")

    return results


if __name__ == "__main__":
    display_software_status()
