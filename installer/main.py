
from getpass import getpass

from .api_client import InstallerAPIClient
from .software_installer import install_multiple_software_with_progress


def main():
    print("=" * 55)
    print("       SMART LAPTOP SETUP AGENT")
    print("=" * 55)

    package_token = getpass("\nEnter your setup package token: ").strip()

    if not package_token:
        print("\nError: Package token is required.")
        return

    api_client = InstallerAPIClient(package_token)

    print("\nConnecting to backend...")

    try:
        package_details = api_client.get_package_details()

    except RuntimeError as exc:
        print(f"\nBackend connection failed: {exc}")
        return

    employee_name = package_details["employee_name"]
    employee_id = package_details["emp_id"]
    role = package_details["role"]
    required_software = package_details["software"]

    print("\nPackage verified successfully.")
    print("-" * 55)
    print(f"Employee Name : {employee_name}")
    print(f"Employee ID   : {employee_id}")
    print(f"Role          : {role}")
    print(f"Package       : {package_details['package_version']}")
    print(f"Total Software: {len(required_software)}")
    print("-" * 55)

    if not required_software:
        print("\nNo software found in this setup package.")
        return

    print("\nStarting software installation...")
    print("Please do not close this window.\n")

    try:
        summary = install_multiple_software_with_progress(
            required_software=required_software,
            api_client=api_client,
        )

    except Exception as exc:
        print(f"\nInstallation workflow error: {exc}")
        return

    print("\n")
    print("=" * 55)
    print("          INSTALLATION SUMMARY")
    print("=" * 55)

    print(f"Total Software : {summary['total']}")
    print(f"Completed      : {summary['completed']}")
    print(f"Failed         : {summary['failed']}")
    print(f"Skipped        : {summary['skipped']}")

    print("\nSoftware-wise Results:")
    print("-" * 55)

    for item in summary["results"]:
        print(f"\nSoftware : {item['software_name']}")
        print(f"Status   : {item['status']}")
        print(f"Skipped  : {item['is_skipped']}")
        print(f"Attempts : {item.get('attempts', 0)}")
        print(f"Message  : {item['message']}")

    print("\n" + "=" * 55)
    print("       SETUP PROCESS FINISHED")
    print("=" * 55)


if __name__ == "__main__":
    main()
