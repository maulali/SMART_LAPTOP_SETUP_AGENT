
import os
import platform
import ctypes
import psutil
import sys
import socket


def is_admin() -> bool:
    """
    Check whether the current process has administrator privileges.
    """

    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def get_system_info() -> dict:
    """
    Collect laptop hardware and operating system information.
    """

    # CPU information
    cpu_info = {
        "processor": platform.processor(),
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True),
        "cpu_usage_percent": psutil.cpu_percent(interval=1),
    }

    # RAM information
    memory = psutil.virtual_memory()

    ram_info = {
        "total_gb": round(memory.total / (1024 ** 3), 2),
        "available_gb": round(memory.available / (1024 ** 3), 2),
        "used_percent": memory.percent,
    }

    # Disk information
    system_drive = os.environ.get("SystemDrive", "C:")

    try:
        disk = psutil.disk_usage(system_drive + "\\")

        disk_info = {
            "drive": system_drive,
            "total_gb": round(disk.total / (1024 ** 3), 2),
            "free_gb": round(disk.free / (1024 ** 3), 2),
            "used_percent": disk.percent,
        }

    except Exception as error:
        disk_info = {
            "drive": system_drive,
            "error": str(error),
        }

    # Operating system information
    os_info = {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "architecture": platform.machine(),
    }

    # Complete system information
    system_info = {
        "computer_name": socket.gethostname(),
        "operating_system": os_info,
        "cpu": cpu_info,
        "ram": ram_info,
        "disk": disk_info,
        "python_version": sys.version.split()[0],
        "is_admin": is_admin(),
    }

    return system_info


def display_system_info() -> dict:
    """
    Display collected system information in terminal.
    """

    info = get_system_info()

    print("\n========== LAPTOP SYSTEM INFORMATION ==========")

    print(f"\nComputer Name: {info['computer_name']}")

    print("\n--- Operating System ---")
    for key, value in info["operating_system"].items():
        print(f"{key}: {value}")

    print("\n--- CPU ---")
    for key, value in info["cpu"].items():
        print(f"{key}: {value}")

    print("\n--- RAM ---")
    for key, value in info["ram"].items():
        print(f"{key}: {value}")

    print("\n--- Disk ---")
    for key, value in info["disk"].items():
        print(f"{key}: {value}")

    print(f"\nPython Version: {info['python_version']}")
    print(f"Administrator: {info['is_admin']}")

    print("\n===============================================")

    return info


if __name__ == "__main__":
    display_system_info()
