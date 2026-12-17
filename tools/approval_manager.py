
def validate_approval_decision(decision: str, software_list: list) -> dict:
    """Validate an installation approval decision."""

    if not isinstance(software_list, list):
        return {
            "approved": False,
            "status": "invalid",
            "approved_software": [],
            "message": "Invalid software list.",
        }

    if not software_list:
        return {
            "approved": False,
            "status": "not_required",
            "approved_software": [],
            "message": "No software requires installation.",
        }

    if decision == "approve":
        return {
            "approved": True,
            "status": "approved",
            "approved_software": software_list.copy(),
            "message": "User approved installation.",
        }

    if decision == "reject":
        return {
            "approved": False,
            "status": "rejected",
            "approved_software": [],
            "message": "User rejected installation.",
        }

    return {
        "approved": False,
        "status": "invalid",
        "approved_software": [],
        "message": "Invalid approval decision.",
    }


def request_installation_approval(software_list: list) -> dict:
    """Request approval through terminal for local testing."""

    if not software_list:
        return validate_approval_decision("reject", software_list)

    print("\n========== INSTALLATION APPROVAL ==========")
    print("The following software requires installation:\n")

    for index, software in enumerate(software_list, start=1):
        print(f"{index}. {software['name']}")

    print("\n1. Approve all software")
    print("2. Reject installation")

    choice = input("\nEnter your choice (1/2): ").strip()

    if choice == "1":
        decision = "approve"
    elif choice == "2":
        decision = "reject"
    else:
        decision = "invalid"

    return validate_approval_decision(decision, software_list)


if __name__ == "__main__":
    test_software = [
        {"software_id": "python", "name": "Python 3.11"},
        {"software_id": "vscode", "name": "Visual Studio Code"},
    ]

    print("\n========== APPROVE TEST ==========")
    print(validate_approval_decision("approve", test_software))

    print("\n========== REJECT TEST ==========")
    print(validate_approval_decision("reject", test_software))

    print("\n========== INVALID TEST ==========")
    print(validate_approval_decision("maybe", test_software))

    print("\n========== EMPTY LIST TEST ==========")
    print(validate_approval_decision("approve", []))
