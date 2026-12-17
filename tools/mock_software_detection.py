
from pathlib import Path

from config.software_catalog import SOFTWARE_CATALOG


# Testing text file location
STATUS_FILE = (
    Path(__file__).resolve().parent.parent
    / "testing"
    / "software_status.txt"
)


def detect_installed_software_from_file() -> dict:
    """
    Read mock software installation status from a text file.
    This function does not access the actual laptop.
    """

    if not STATUS_FILE.exists():
        raise FileNotFoundError(
            f"Mock status file not found: {STATUS_FILE}"
        )

    mock_status = {}

    with open(STATUS_FILE, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            line = line.strip()

            if not line:
                continue

            if "=" not in line:
                raise ValueError(
                    f"Invalid format at line {line_number}: {line}"
                )

            software_id, status = line.split("=", 1)

            software_id = software_id.strip()
            status = status.strip().lower()

            if software_id not in SOFTWARE_CATALOG:
                raise ValueError(
                    f"Unknown software ID: {software_id}"
                )

            if software_id in mock_status:
                raise ValueError(
                    f"Duplicate software ID: {software_id}"
                )

            if status not in ["installed", "not_installed"]:
                raise ValueError(
                    f"Invalid status for {software_id}: {status}"
                )

            mock_status[software_id] = status

    # Ensure every catalog software has a status
    missing_ids = set(SOFTWARE_CATALOG) - set(mock_status)

    if missing_ids:
        raise ValueError(
            f"Missing software statuses: {sorted(missing_ids)}"
        )

    # Convert file data into the format used by installation planner
    detection_results = {}

    for software_id, software in SOFTWARE_CATALOG.items():

        is_installed = (
            mock_status[software_id] == "installed"
        )

        detection_results[software_id] = {
            "name": software["name"],
            "installed": is_installed,
            "version": None,
            "detected_name": (
                software["name"] if is_installed else None
            ),
            "source": "mock_file",
        }

    return detection_results


if __name__ == "__main__":

    results = detect_installed_software_from_file()

    installed_count = sum(
        1 for item in results.values()
        if item["installed"]
    )

    not_installed_count = len(results) - installed_count

    print("\n========== MOCK SOFTWARE DETECTION ==========")

    for software_id, result in results.items():

        status = (
            "INSTALLED"
            if result["installed"]
            else "NOT INSTALLED"
        )

        print(f"{result['name']}: {status}")

    print("\n========== SUMMARY ==========")
    print(f"Total software: {len(results)}")
    print(f"Installed: {installed_count}")
    print(f"Not installed: {not_installed_count}")
