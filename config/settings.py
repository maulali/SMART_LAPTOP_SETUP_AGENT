
# Application settings

APP_NAME = "Smart Laptop Setup Agent"

APP_VERSION = "1.0.0"


# Developer roles

DEVELOPER_ROLES = {
    "python_developer": {
        "name": "Python Developer",
        "enabled": True,
    },
    "java_developer": {
        "name": "Java Developer",
        "enabled": False,
    },
    "rpa_developer": {
        "name": "RPA Developer",
        "enabled": False,
    },
}


# Current active role

ACTIVE_ROLE = "python_developer"


# Installation settings

INSTALLATION_SETTINGS = {
    "approval_required": True,
    "installation_timeout": 1800,
    "verify_after_installation": True,
    "continue_on_error": True,
    "max_installation_attempts": 3,
}


# Safety settings

SAFETY_SETTINGS = {
    "allow_unapproved_installation": False,
    "allow_uninstall": False,
    "allow_system_restart": False,
    "check_disk_space": True,
    "check_admin_privileges": True,
}


# Report settings

REPORT_SETTINGS = {
    "generate_report": True,
    "report_format": "json",
}
