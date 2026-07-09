"""Fallback data source using EVE's Static Data Export (SDE)."""

import requests
import zipfile
import io
import yaml
from pathlib import Path
from typing import Optional, Dict


class SDE:
    """Handles Static Data Export (SDE) data fetching and parsing."""

    SDE_URL = "https://eve-static-data-export.s3-eu-west-1.amazonaws.com/tranquility/sde.zip"
    SDE_CACHE = Path("database/sde_types.yaml")

    @classmethod
    def get_race_data(cls) -> Optional[Dict[int, int]]:
        """Get race_id mapping for all types.

        Returns:
            Dict mapping type_id → race_id, or None if unavailable
        """
        # Try cached version first
        if cls.SDE_CACHE.exists():
            return cls._parse_cached_sde()

        # Try to download and cache
        print("Downloading EVE Static Data Export for race information...")
        type_data = cls._download_and_parse_sde()
        if type_data:
            cls._cache_sde(type_data)
            return {tid: data.get("raceID") for tid, data in type_data.items() if data.get("raceID")}

        return None

    @classmethod
    def _parse_cached_sde(cls) -> Optional[Dict[int, int]]:
        """Parse cached SDE types.yaml file.

        Returns:
            Dict mapping type_id → race_id
        """
        try:
            with open(cls.SDE_CACHE, 'r', encoding='utf-8') as f:
                types_data = yaml.safe_load(f)
                return {int(tid): data.get("raceID") for tid, data in types_data.items() if data.get("raceID")}
        except Exception as e:
            print(f"Error parsing cached SDE: {e}")
            return None

    @classmethod
    def _download_and_parse_sde(cls) -> Optional[Dict]:
        """Download and parse SDE types from S3.

        Returns:
            Dict of type data with raceID
        """
        try:
            print("Fetching SDE from S3...")
            response = requests.get(cls.SDE_URL, timeout=60)
            if response.status_code != 200:
                print(f"Failed to download SDE: {response.status_code}")
                return None

            print("Extracting types.yaml from archive...")
            with zipfile.ZipFile(io.BytesIO(response.content)) as zip_ref:
                # Find types.yaml in the archive
                types_file = None
                for name in zip_ref.namelist():
                    if name.endswith("types.yaml"):
                        types_file = name
                        break

                if not types_file:
                    print("types.yaml not found in SDE archive")
                    return None

                with zip_ref.open(types_file) as f:
                    types_data = yaml.safe_load(f)
                    return types_data

        except Exception as e:
            print(f"Error downloading SDE: {e}")
            return None

    @classmethod
    def _cache_sde(cls, types_data: Dict) -> None:
        """Cache SDE types data locally.

        Args:
            types_data: Type data from SDE
        """
        try:
            cls.SDE_CACHE.parent.mkdir(parents=True, exist_ok=True)
            with open(cls.SDE_CACHE, 'w', encoding='utf-8') as f:
                yaml.dump(types_data, f)
            print(f"SDE cached to {cls.SDE_CACHE}")
        except Exception as e:
            print(f"Error caching SDE: {e}")

    # Race ID to name mapping (from EVE)
    RACE_NAMES = {
        1: "Caldari",
        2: "Minmatar",
        4: "Amarr",
        8: "Gallente",
    }

    @classmethod
    def get_race_name(cls, race_id: Optional[int]) -> str:
        """Get race name from race ID.

        Args:
            race_id: Race ID from ESI or SDE

        Returns:
            Race name or "Unknown"
        """
        return cls.RACE_NAMES.get(race_id, "Unknown")
