
import pytest

import tools.mock_software_detection as detector
from config.software_catalog import SOFTWARE_CATALOG


def write_status_file(tmp_path, content):
    status_file = tmp_path / "software_status.txt"
    status_file.write_text(content, encoding="utf-8")
    return status_file


def test_mock_detection_valid_status_file(tmp_path, monkeypatch):
    content = "\n".join([
        "python=installed",
        "vscode=not_installed",
        "git=installed",
        "github_cli=not_installed",
        "notepad++=installed",
        "chrome=installed",
        "postman=not_installed",
        "nodejs=installed",
        "mysql_workbench=not_installed",
        "ssms=not_installed",
        "pycharm=not_installed",
    ])

    status_file = write_status_file(tmp_path, content)
    monkeypatch.setattr(detector, "STATUS_FILE", status_file)

    results = detector.detect_installed_software_from_file()

    assert len(results) == 11
    assert sum(item["installed"] for item in results.values()) == 5
    assert sum(not item["installed"] for item in results.values()) == 6


def test_detection_output_structure(tmp_path, monkeypatch):
    content = "\n".join(
        f"{software_id}=installed"
        for software_id in SOFTWARE_CATALOG
    )

    status_file = write_status_file(tmp_path, content)
    monkeypatch.setattr(detector, "STATUS_FILE", status_file)

    results = detector.detect_installed_software_from_file()

    for software_id, result in results.items():
        assert result["name"] == SOFTWARE_CATALOG[software_id]["name"]
        assert result["installed"] is True
        assert result["version"] is None
        assert result["detected_name"] == result["name"]
        assert result["source"] == "mock_file"


def test_detection_file_not_found(tmp_path, monkeypatch):
    missing_file = tmp_path / "missing.txt"
    monkeypatch.setattr(detector, "STATUS_FILE", missing_file)

    with pytest.raises(FileNotFoundError):
        detector.detect_installed_software_from_file()


def test_detection_invalid_format(tmp_path, monkeypatch):
    status_file = write_status_file(tmp_path, "python-installed")
    monkeypatch.setattr(detector, "STATUS_FILE", status_file)

    with pytest.raises(ValueError, match="Invalid format"):
        detector.detect_installed_software_from_file()


def test_detection_unknown_software_id(tmp_path, monkeypatch):
    content = "\n".join(
        f"{software_id}=installed"
        for software_id in SOFTWARE_CATALOG
    )
    content += "\nunknown_software=installed"

    status_file = write_status_file(tmp_path, content)
    monkeypatch.setattr(detector, "STATUS_FILE", status_file)

    with pytest.raises(ValueError, match="Unknown software ID"):
        detector.detect_installed_software_from_file()


def test_detection_duplicate_software_id(tmp_path, monkeypatch):
    content = "\n".join(
        f"{software_id}=installed"
        for software_id in SOFTWARE_CATALOG
    )
    content += "\npython=installed"

    status_file = write_status_file(tmp_path, content)
    monkeypatch.setattr(detector, "STATUS_FILE", status_file)

    with pytest.raises(ValueError, match="Duplicate software ID"):
        detector.detect_installed_software_from_file()


def test_detection_invalid_status(tmp_path, monkeypatch):
    content = "\n".join(
        f"{software_id}=installed"
        for software_id in SOFTWARE_CATALOG
    )
    content = content.replace("python=installed", "python=unknown")

    status_file = write_status_file(tmp_path, content)
    monkeypatch.setattr(detector, "STATUS_FILE", status_file)

    with pytest.raises(ValueError, match="Invalid status"):
        detector.detect_installed_software_from_file()


def test_detection_missing_software_status(tmp_path, monkeypatch):
    software_ids = list(SOFTWARE_CATALOG.keys())
    content = "\n".join(
        f"{software_id}=installed"
        for software_id in software_ids[:-1]
    )

    status_file = write_status_file(tmp_path, content)
    monkeypatch.setattr(detector, "STATUS_FILE", status_file)

    with pytest.raises(ValueError, match="Missing software statuses"):
        detector.detect_installed_software_from_file()
