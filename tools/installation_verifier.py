
from config.software_catalog import SOFTWARE_CATALOG
from tools.software_detection import detect_installed_software


def verify_from_detection(
    software_id: str,
    detection_results: dict,
) -> dict:
    """
    Verify software using already collected detection results.
    """

    software = SOFTWARE_CATALOG.get(software_id)

    if not software:
        return {
            "software_id": software_id,
            "status": "not_found",
            "installed": False,
            "message": "Software does not exist in catalog.",
        }

    result = detection_results.get(software_id, {})

    if result.get("installed"):
        return {
            "software_id": software_id,
            "name": software["name"],
            "status": "installed",
            "installed": True,
            "version": result.get("version"),
            "detected_name": result.get("detected_name"),
            "source": result.get("source"),
            "message": "Software installation verified.",
        }

    return {
        "software_id": software_id,
        "name": software["name"],
        "status": "not_installed",
        "installed": False,
        "version": None,
        "detected_name": None,
        "source": None,
        "message": "Software was not detected.",
    }


def verify_software_installation(software_id: str) -> dict:
    """
    Detect installed software once and verify the requested software.
    """

    if software_id not in SOFTWARE_CATALOG:
        return verify_from_detection(software_id, {})

    detection_results = detect_installed_software()

    return verify_from_detection(
        software_id,
        detection_results,
    )


def verify_all_software() -> dict:
    """
    Detect all software once and verify every catalog entry.
    """

    detection_results = detect_installed_software()

    results = {}

    for software_id in SOFTWARE_CATALOG:
        results[software_id] = verify_from_detection(
            software_id,
            detection_results,
        )

    return results


def display_verification_report():
    print("\n========== INSTALLATION VERIFICATION REPORT ==========")

    results = verify_all_software()

    for software_id, result in results.items():
        status = "INSTALLED" if result["installed"] else "NOT INSTALLED"

        print(f"\nSoftware: {result.get('name', software_id)}")
        print(f"Status: {status}")
        print(f"Version: {result.get('version') or 'Not available'}")
        print(f"Source: {result.get('source') or 'Not detected'}")

    installed_count = sum(
        1 for result in results.values() if result["installed"]
    )

    total_count = len(results)

    print("\n========== SUMMARY ==========")
    print(f"Total software checked: {total_count}")
    print(f"Installed: {installed_count}")
    print(f"Not installed: {total_count - installed_count}")


if __name__ == "__main__":
    display_verification_report()
