"""ESI API client for EVE Online data."""

import time
from typing import Optional, Dict, List
import requests


class ESIClient:
    """Client for EVE Swagger Interface (ESI) API."""

    BASE_URL = "https://esi.evetech.net/latest"
    RATE_LIMIT_DELAY = 0.05  # 50ms per request

    def __init__(self):
        """Initialize ESI client."""
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "EVE-ShipRandomizer/1.0",
            "Accept": "application/json",
        })
        self.last_request_time = 0

    def _rate_limit(self) -> None:
        """Apply rate limiting."""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.RATE_LIMIT_DELAY:
            time.sleep(self.RATE_LIMIT_DELAY - elapsed)
        self.last_request_time = time.time()

    def _get(self, endpoint: str, retries: int = 1) -> Optional[Dict]:
        """Make a GET request to ESI.

        Args:
            endpoint: API endpoint (relative to BASE_URL)
            retries: Number of retries on 5xx errors

        Returns:
            JSON response or None on failure
        """
        url = f"{self.BASE_URL}{endpoint}"
        self._rate_limit()

        for attempt in range(retries + 1):
            try:
                response = self.session.get(url, timeout=10)
                if response.status_code == 200:
                    return response.json()
                elif response.status_code >= 500 and attempt < retries:
                    print(f"Server error {response.status_code}, retrying...")
                    time.sleep(1)
                else:
                    print(f"Error: {response.status_code} from {endpoint}")
                    return None
            except requests.RequestException as e:
                print(f"Request error: {e}")
                if attempt < retries:
                    time.sleep(1)
                else:
                    return None

        return None

    def get_universe_category(self, category_id: int) -> Optional[Dict]:
        """Get a universe category.

        Args:
            category_id: Category ID (6 = ships)

        Returns:
            Category data with group IDs
        """
        return self._get(f"/universe/categories/{category_id}")

    def get_universe_group(self, group_id: int) -> Optional[Dict]:
        """Get a universe group.

        Args:
            group_id: Group ID

        Returns:
            Group data with type IDs
        """
        return self._get(f"/universe/groups/{group_id}")

    def get_universe_type(self, type_id: int) -> Optional[Dict]:
        """Get a universe type (ship, module, etc).

        Args:
            type_id: Type ID

        Returns:
            Type data including dogma attributes
        """
        return self._get(f"/universe/types/{type_id}")

    def get_dogma_attributes(self) -> Optional[List[Dict]]:
        """Get list of all dogma attributes (for reference).

        Returns:
            List of attribute definitions
        """
        # Note: This endpoint is paginated, but for our purposes we just
        # pull the attribute data from individual type requests
        return self._get("/dogma/attributes")
