
import requests
import pytest

from installer.api_client import InstallerAPIClient


@pytest.fixture
def client():
    return InstallerAPIClient(package_token="test-token")


def test_get_package_details_success(client, monkeypatch):
    expected_data = {
        "package_id": 1,
        "package_version": "1.0",
        "employee_id": 10,
        "emp_id": "EMP001",
        "employee_name": "Test Employee",
        "role": "Python Developer",
        "expires_at": "2026-12-28T10:00:00",
        "software": [],
    }

    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return expected_data

    def mock_get(url, headers, timeout):
        assert url.endswith("/api/setup-packages/current")
        assert headers["Authorization"] == "Bearer test-token"
        return MockResponse()

    monkeypatch.setattr(
        "installer.api_client.requests.get",
        mock_get,
    )

    result = client.get_package_details()

    assert result == expected_data


def test_get_package_details_failure(client, monkeypatch):
    def mock_get(url, headers, timeout):
        raise requests.Timeout("Request timed out")

    monkeypatch.setattr(
        "installer.api_client.requests.get",
        mock_get,
    )

    with pytest.raises(RuntimeError, match="Backend package details fetch failed"):
        client.get_package_details()


def test_update_progress_success(client, monkeypatch):
    expected_data = {"message": "Progress updated"}

    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return expected_data

    def mock_post(url, json, headers, timeout):
        assert url.endswith("/api/progress/update")
        assert json["software_id"] == 1
        assert json["status"] == "completed"
        assert headers["Authorization"] == "Bearer test-token"
        return MockResponse()

    monkeypatch.setattr(
        "installer.api_client.requests.post",
        mock_post,
    )

    result = client.update_progress(
        software_id=1,
        status="completed",
    )

    assert result == expected_data


def test_update_progress_failure(client, monkeypatch):
    def mock_post(url, json, headers, timeout):
        raise requests.ConnectionError("Backend unavailable")

    monkeypatch.setattr(
        "installer.api_client.requests.post",
        mock_post,
    )

    with pytest.raises(RuntimeError, match="Backend progress update failed"):
        client.update_progress(
            software_id=1,
            status="started",
        )
