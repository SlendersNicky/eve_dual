"""Ship randomization logic and image management."""

import random
from pathlib import Path
from typing import Optional, Tuple, Dict, List
import requests
from urllib.parse import urljoin
from src.database import Database


class Randomizer:
    """Handles ship randomization and image fetching."""

    def __init__(self, image_cache_dir: str = "images"):
        """Initialize randomizer.

        Args:
            image_cache_dir: Directory for cached ship images
        """
        self.image_cache_dir = Path(image_cache_dir)
        self.image_cache_dir.mkdir(exist_ok=True)

    def pick_pair(
        self,
        db: Database,
        ship_classes: List[str],
        races: List[str],
        purposes: List[str],
    ) -> Optional[Tuple[Dict, Dict, str]]:
        """Pick a matching pair of ships in the same class.

        Args:
            db: Database instance
            ship_classes: List of allowed ship classes
            races: List of allowed races (empty = all)
            purposes: List of allowed purposes (empty = all)

        Returns:
            Tuple of (ship1_dict, ship2_dict, chosen_class) or None if no ships found
        """
        if not ship_classes:
            return None

        # Step 1: Get all distinct classes available with current filters
        all_ships = db.get_ships_filtered(
            ship_classes=ship_classes,
            races=races if races else None,
            purposes=purposes if purposes else None,
        )

        if not all_ships:
            return None

        # Get distinct classes from filtered results
        distinct_classes = list(set(ship["ship_class"] for ship in all_ships))
        if not distinct_classes:
            return None

        # Step 2: Pick one class at random
        chosen_class = random.choice(distinct_classes)

        # Step 3: Get all ships in this class with race/purpose filters
        ships_in_class = [s for s in all_ships if s["ship_class"] == chosen_class]
        if len(ships_in_class) < 1:
            return None

        # Pick two ships independently (may be the same ship)
        ship1 = random.choice(ships_in_class)
        ship2 = random.choice(ships_in_class)

        return (ship1, ship2, chosen_class)

    def pick_ship_from_class(
        self,
        db: Database,
        ship_class: str,
        races: List[str],
        purposes: List[str],
    ) -> Optional[Dict]:
        """Pick a random ship from a specific class.

        Args:
            db: Database instance
            ship_class: Ship class to pick from
            races: List of allowed races (empty = all)
            purposes: List of allowed purposes (empty = all)

        Returns:
            Ship dictionary or None if no ships found
        """
        ships = db.get_ships_filtered(
            ship_classes=[ship_class],
            races=races if races else None,
            purposes=purposes if purposes else None,
        )

        if not ships:
            return None

        return random.choice(ships)

    def get_ship_image(
        self,
        type_id: int,
        size: int = 256,
        server: str = "esi",
        cache_dir: Optional[Path] = None,
    ) -> Path:
        """Get ship image, downloading and caching if necessary.

        Args:
            type_id: EVE type ID
            size: Image size (256, 512, etc)
            server: Image server ("esi" or "evepc")
            cache_dir: Override default cache dir

        Returns:
            Path to image file (may be placeholder default.png if fetch fails)
        """
        if cache_dir is None:
            cache_dir = self.image_cache_dir
        else:
            cache_dir = Path(cache_dir)

        cache_dir.mkdir(exist_ok=True)

        # Check cache first
        cached_path = cache_dir / f"{type_id}.png"
        if cached_path.exists():
            return cached_path

        # Try to download
        urls = self._get_image_urls(type_id, size, server)
        for url in urls:
            if self._download_image(url, cached_path):
                return cached_path

        # Fallback to default image in assets folder
        default_path = Path("assets/default.png")
        if default_path.exists():
            return default_path

        # If no default exists, return the intended cache path anyway
        # (UI will handle missing files gracefully)
        return cached_path

    def _get_image_urls(self, type_id: int, size: int, server: str) -> List[str]:
        """Build a list of image URLs to try (in order of preference).

        Args:
            type_id: EVE type ID
            size: Image size
            server: Preferred server ("esi" or "evepc")

        Returns:
            List of URLs to try
        """
        urls = []

        if server == "esi":
            urls.append(f"https://images.evetech.net/types/{type_id}/render?size={size}")
            urls.append(f"https://image.evepc.163.com/Render/{type_id}_{size}.png")
        else:  # evepc
            urls.append(f"https://image.evepc.163.com/Render/{type_id}_{size}.png")
            urls.append(f"https://images.evetech.net/types/{type_id}/render?size={size}")

        return urls

    def _download_image(self, url: str, dest_path: Path) -> bool:
        """Download an image from URL.

        Args:
            url: Image URL
            dest_path: Path to save to

        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                dest_path.write_bytes(response.content)
                return True
        except requests.RequestException:
            pass

        return False
