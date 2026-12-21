
import winreg


UNINSTALL_PATHS = [
    (
        winreg.HKEY_LOCAL_MACHINE,
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
    ),
    (
        winreg.HKEY_LOCAL_MACHINE,
        r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
    ),
    (
        winreg.HKEY_CURRENT_USER,
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
    ),
]


SOFTWARE_MATCH_RULES = {
    "Visual Studio Code": {
        "prefixes": ["microsoft visual studio code"],
    },
    "Python 3.11": {
        "prefixes": ["python 3.11."],
    },
    "Git": {
        "exact": ["git"],
    },
    "Google Chrome": {
        "exact": ["google chrome"],
    },
    "Node.js": {
        "exact": ["node.js"],
    },
    "Node.js LTS": {
        "exact": ["node.js"],
    },
    "GitHub CLI": {
        "exact": ["github cli"],
    },
    "Notepad++": {
        "prefixes": ["notepad++"],
    },
    "Postman": {
        "prefixes": ["postman x64"],
    },
    "MySQL Workbench": {
        "prefixes": ["mysql workbench"],
    },
    "SQL Server Management Studio": {
        "prefixes": ["sql server management studio"],
    },
    "PyCharm": {
        "prefixes": ["pycharm"],
    },
}


def get_installed_software():
    installed = {}

    for hive, path in UNINSTALL_PATHS:
        try:
            with winreg.OpenKey(hive, path) as registry_key:
                total = winreg.QueryInfoKey(registry_key)[0]

                for index in range(total):
                    try:
                        subkey_name = winreg.EnumKey(
                            registry_key, index
                        )

                        with winreg.OpenKey(
                            registry_key, subkey_name
                        ) as app_key:

                            try:
                                name, _ = winreg.QueryValueEx(
                                    app_key, "DisplayName"
                                )
                            except OSError:
                                continue

                            try:
                                version, _ = winreg.QueryValueEx(
                                    app_key, "DisplayVersion"
                                )
                            except OSError:
                                version = None

                            if name:
                                key = name.strip().lower()

                                installed[key] = {
                                    "name": name.strip(),
                                    "version": version,
                                }

                    except OSError:
                        continue

        except OSError:
            continue

    return installed


def is_software_installed(software_name: str):
    installed = get_installed_software()
    rules = SOFTWARE_MATCH_RULES.get(software_name)

    if not rules:
        return False

    for app in installed.values():
        installed_name = app["name"].strip().lower()

        if installed_name in rules.get("exact", []):
            return True

        if any(
            installed_name.startswith(prefix)
            for prefix in rules.get("prefixes", [])
        ):
            return True

    return False


def get_missing_software(required_software: list):
    missing = []

    for software in required_software:
        if not is_software_installed(software["software_name"]):
            missing.append(software)

    return missing
