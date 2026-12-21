
import requests

from .config import API_BASE_URL, API_TIMEOUT


class InstallerAPIClient:

    def __init__(self, package_token: str):
        self.package_token = package_token

        self.headers = {
            "Authorization": f"Bearer {package_token}",
            "Content-Type": "application/json",
        }

    def get_package_details(self):
        url = f"{API_BASE_URL}/api/setup-packages/current"

        try:
            response = requests.get(
                url,
                headers=self.headers,
                timeout=API_TIMEOUT,
            )

            response.raise_for_status()
            return response.json()

        except requests.RequestException as exc:
            raise RuntimeError(
                f"Backend package details fetch failed: {exc}"
            ) from exc

    def update_progress(
        self,
        software_id: int,
        status: str,
        is_skipped: bool = False,
        error_message: str | None = None,
    ):
        url = f"{API_BASE_URL}/api/progress/update"

        payload = {
            "software_id": software_id,
            "status": status,
            "is_skipped": is_skipped,
            "error_message": error_message,
        }

        try:
            response = requests.post(
                url,
                json=payload,
                headers=self.headers,
                timeout=API_TIMEOUT,
            )

            response.raise_for_status()
            return response.json()

        except requests.RequestException as exc:
            raise RuntimeError(
                f"Backend progress update failed: {exc}"
            ) from exc
