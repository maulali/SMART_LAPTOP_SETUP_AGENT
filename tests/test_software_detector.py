
import pytest

from installer import software_detector as detector


@pytest.fixture
def mock_installed_software(monkeypatch):
    def set_installed(names):
        data = {
            name.strip().lower(): {
                "name": name,
                "version": None,
            }
            for name in names
        }
        monkeypatch.setattr(
            detector,
            "get_installed_software",
            lambda: data,
        )

    return set_installed


@pytest.mark.parametrize(
    "installed_name",
    [
        "Python 3.11.0 (64-bit)",
        "Python 3.11.5 (64-bit)",
        "Python 3.11.9 (64-bit)",
    ],
)
def test_detect_python_311_versions(
    mock_installed_software,
    installed_name,
):
    mock_installed_software([installed_name])

    assert detector.is_software_installed("Python 3.11") is True


def test_detect_nodejs_lts(mock_installed_software):
    mock_installed_software(["Node.js"])

    assert detector.is_software_installed("Node.js") is True


@pytest.mark.parametrize(
    "software_name, installed_name",
    [
        ("Git", "Git"),
        ("Google Chrome", "Google Chrome"),
        ("Visual Studio Code", "Microsoft Visual Studio Code"),
    ],
)
def test_detect_common_software(
    mock_installed_software,
    software_name,
    installed_name,
):
    mock_installed_software([installed_name])

    assert detector.is_software_installed(software_name) is True


def test_unknown_software_returns_false(mock_installed_software):
    mock_installed_software(["Some Unknown Application"])

    assert detector.is_software_installed("Unknown Software") is False


def test_missing_software_returns_false(mock_installed_software):
    mock_installed_software([])

    assert detector.is_software_installed("Git") is False
