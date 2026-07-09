"""Database updater - fetches ship data from SDE + ESI."""

import csv
import yaml
from pathlib import Path
from threading import Event
from typing import Callable, Optional, Dict
from datetime import datetime
from src.esi_client import ESIClient
from src.database import Database
from src.sde import SDE
from src.constants import (
    EXCLUDED_GROUP_IDS,
    SHIP_CLASS_LABELS,
    RACES,
    GROUP_PURPOSE_MAP,
    DOGMA_ATTR_IDS,
)


class Updater:
    """Handles fetching EVE ship data from ESI and updating the database."""

    def __init__(self, db: Database, esi: Optional[ESIClient] = None):
        """Initialize updater.

        Args:
            db: Database instance
            esi: ESI client instance (creates new one if not provided)
        """
        self.db = db
        self.esi = esi or ESIClient()
        self._csv_lookup = self._load_csv_lookup()

    def _load_csv_lookup(self) -> Dict[str, dict]:
        """Load Ships.csv into a name-keyed lookup dict."""
        csv_path = Path("database/Ships.csv")
        if not csv_path.exists():
            return {}
        lookup = {}
        with open(csv_path, newline='', encoding='utf-8') as f:
            for row in csv.DictReader(f):
                lookup[row['Name'].strip()] = row
        return lookup

    def run(self, progress_callback: Callable[[str], None] = None, cancel_event: Event = None) -> bool:
        """Run full database update using SDE as primary source + ESI for attributes.

        Args:
            progress_callback: Function called with progress messages
            cancel_event: threading.Event to signal cancellation

        Returns:
            True if successful, False if cancelled or error
        """
        if progress_callback is None:
            progress_callback = print

        if cancel_event is None:
            cancel_event = Event()

        try:
            progress_callback("Loading ship data from Static Data Export...")
            
            # Load SDE types directly
            sde_types = self._load_sde_types()
            if not sde_types:
                progress_callback("Error: Could not load SDE data")
                return False

            progress_callback(f"Found {len(sde_types)} total types in SDE, filtering for ships...")

            # Filter for ships only (published + known ship groups)
            ship_types = self._filter_ship_types(sde_types)
            progress_callback(f"Found {len(ship_types)} publishable ships")

            ship_count = 0
            self.db.clear_all()

            for i, (type_id, type_data) in enumerate(ship_types.items()):
                if cancel_event.is_set():
                    progress_callback("Cancelled by user")
                    return False

                if i % 50 == 0:
                    progress_callback(f"Processing ship {i+1}/{len(ship_types)}...")

                # Build record from SDE + fetch ESI attributes
                ship = self._build_ship_record_from_sde(type_id, type_data)
                if ship:
                    self.db.upsert_ship(ship)
                    ship_count += 1

            self.db.set_meta("last_updated", datetime.now().isoformat())
            progress_callback(f"Update complete: {ship_count} ships imported")
            return True

        except Exception as e:
            progress_callback(f"Error during update: {e}")
            return False

    def _load_sde_types(self) -> Optional[Dict]:
        """Load types.yaml from SDE cache or fetch new.

        Returns:
            Dictionary of type data or None
        """
        sde_cache = Path("database/sde_types.yaml")
        
        try:
            if sde_cache.exists():
                with open(sde_cache, 'r', encoding='utf-8') as f:
                    return yaml.safe_load(f)
            else:
                # Try to fetch SDE
                SDE.get_race_data()  # This downloads and caches SDE
                if sde_cache.exists():
                    with open(sde_cache, 'r', encoding='utf-8') as f:
                        return yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading SDE: {e}")
        
        return None

    def _filter_ship_types(self, all_types: Dict) -> Dict:
        """Filter types to only include publishable ships in our allowed groups.

        Args:
            all_types: All type data from SDE

        Returns:
            Filtered dictionary of ship types
        """
        ship_types = {}
        
        # Build set of valid ship group IDs
        valid_group_ids = set()
        for class_info in SHIP_CLASS_LABELS.values():
            valid_group_ids.update(class_info["group_ids"])
        
        for type_id, type_data in all_types.items():
            if not type_data.get("published", False):
                continue
            
            group_id = type_data.get("groupID")
            if group_id not in valid_group_ids:
                continue
            
            # Skip excluded groups
            if group_id in EXCLUDED_GROUP_IDS:
                continue
            
            ship_types[type_id] = type_data
        
        return ship_types

    def _build_ship_record_from_sde(self, type_id: int, sde_type_data: dict) -> Optional[dict]:
        """Build ship record from SDE data + fetch ESI attributes.

        Args:
            type_id: Ship type ID
            sde_type_data: Ship data from SDE types.yaml

        Returns:
            Ship record dictionary or None
        """
        # Extract name (SDE uses multilingual dicts, grab English)
        name_data = sde_type_data.get("name", {})
        if isinstance(name_data, dict):
            name = name_data.get("en", name_data.get("name", "Unknown"))
        else:
            name = str(name_data)

        # Extract description (also multilingual)
        desc_data = sde_type_data.get("description", {})
        if isinstance(desc_data, dict):
            description = desc_data.get("en", "")
        else:
            description = str(desc_data)

        group_id = sde_type_data.get("groupID")
        race_id = sde_type_data.get("raceID")
        meta_group_id = sde_type_data.get("metaGroupID", 1)

        # Get group name from group ID (need ESI for this)
        group_name = self._get_group_name(group_id) or "Unknown"

        # Determine ship class
        ship_class = self._determine_ship_class(group_id, group_name, meta_group_id)
        if not ship_class:
            return None

        # Look up faction and role from CSV (authoritative), fall back to SDE/constants
        csv_entry = self._csv_lookup.get(name)
        if csv_entry:
            race_name = csv_entry["Faction"]
            purpose = csv_entry["Role"]
        else:
            race_name = SDE.get_race_name(race_id)
            purpose = GROUP_PURPOSE_MAP.get(group_id, "Unknown")

        # Fetch dogma attributes from ESI (only thing SDE doesn't have)
        dogma_attrs = self._fetch_dogma_attributes(type_id) or []

        high_slots = self._get_dogma_value(dogma_attrs, DOGMA_ATTR_IDS["high_slots"])
        mid_slots = self._get_dogma_value(dogma_attrs, DOGMA_ATTR_IDS["mid_slots"])
        low_slots = self._get_dogma_value(dogma_attrs, DOGMA_ATTR_IDS["low_slots"])
        rig_slots = self._get_dogma_value(dogma_attrs, DOGMA_ATTR_IDS["rig_slots"])
        drone_bandwidth = self._get_dogma_value(dogma_attrs, DOGMA_ATTR_IDS["drone_bandwidth"], float_val=True)
        drone_capacity = self._get_dogma_value(dogma_attrs, DOGMA_ATTR_IDS["drone_capacity"], float_val=True)

        has_drones = 1 if drone_bandwidth > 0 else 0
        
        # Extract bonuses from SDE traits data
        bonuses = self._extract_bonuses_from_sde(sde_type_data)

        return {
            "type_id": type_id,
            "name": name,
            "group_id": group_id,
            "group_name": group_name,
            "race_id": race_id,
            "race_name": race_name,
            "meta_group_id": meta_group_id,
            "ship_class": ship_class,
            "purpose": purpose,
            "description": description,
            "bonuses": bonuses,
            "high_slots": high_slots,
            "mid_slots": mid_slots,
            "low_slots": low_slots,
            "rig_slots": rig_slots,
            "has_drones": has_drones,
            "drone_bandwidth": drone_bandwidth,
            "drone_capacity": drone_capacity,
            "is_capital": 0,
        }

    def _fetch_dogma_attributes(self, type_id: int) -> Optional[list]:
        """Fetch dogma attributes from ESI for a specific type.

        Args:
            type_id: Type ID

        Returns:
            List of dogma attributes or None
        """
        type_data = self.esi.get_universe_type(type_id)
        if type_data:
            return type_data.get("dogma_attributes", [])
        return None

    def _get_group_name(self, group_id: int) -> Optional[str]:
        """Get group name from group ID via ESI (cached).

        Args:
            group_id: Group ID

        Returns:
            Group name or None
        """
        if not hasattr(self, '_group_cache'):
            self._group_cache = {}
        
        if group_id not in self._group_cache:
            group_data = self.esi.get_universe_group(group_id)
            if group_data:
                self._group_cache[group_id] = group_data.get("name", "Unknown")
            else:
                self._group_cache[group_id] = "Unknown"
        
        return self._group_cache[group_id]

    def _determine_ship_class(self, group_id: int, group_name: str, meta_group_id: int) -> Optional[str]:
        """Determine ship class label from group and meta data.

        Args:
            group_id: Group ID
            group_name: Group name
            meta_group_id: Meta group ID

        Returns:
            Ship class label or None if not recognized
        """
        # First, try to match by group_id + meta_group_id from SHIP_CLASS_LABELS
        for class_label, class_info in SHIP_CLASS_LABELS.items():
            if (group_id in class_info["group_ids"] and
                meta_group_id in class_info["meta_groups"]):
                return class_label

        # Fallback: return class label based on group_id alone (for specialist ships)
        # This handles cases like Assault Frigate (324), Interceptor (831), etc.
        for class_label, class_info in SHIP_CLASS_LABELS.items():
            if group_id in class_info["group_ids"]:
                # Match found but meta_group doesn't match - just return the base class
                return class_label

        # Final fallback: return a friendly name based on group_name
        return None

    def _get_dogma_value(self, dogma_attrs: list, attr_id: int, float_val: bool = False) -> float:
        """Extract a dogma attribute value.

        Args:
            dogma_attrs: List of dogma attributes from type data
            attr_id: Attribute ID to find
            float_val: If True, return float; else int

        Returns:
            Attribute value or 0
        """
        for attr in dogma_attrs:
            if attr.get("attribute_id") == attr_id:
                value = attr.get("value", 0)
                return float(value) if float_val else int(value)
        return 0.0 if float_val else 0

    def _extract_bonuses_from_sde(self, sde_type_data: dict) -> str:
        """Extract ship bonuses from SDE traits data.

        Args:
            sde_type_data: Ship data from SDE

        Returns:
            String describing ship bonuses
        """
        import re

        def clean_text(text: str) -> str:
            """Strip EVE HTML tags like <a href=showinfo:123>Name</a>."""
            return re.sub(r'<[^>]+>', '', text).strip()

        traits = sde_type_data.get("traits", {})
        if not traits:
            return "No bonuses listed"

        per_level = []
        role = []

        # Skill-based bonuses (per level)
        for skill_id, bonus_list in traits.get("types", {}).items():
            for bonus in bonus_list:
                text = bonus.get("bonusText", {}).get("en", "")
                val = bonus.get("bonus")
                unit_id = bonus.get("unitID")
                if text:
                    unit = "%" if unit_id == 105 else ""
                    per_level.append(f"{val}{unit} {clean_text(text)} per level")

        # Role bonuses (always apply)
        for bonus in traits.get("roleBonuses", []):
            text = bonus.get("bonusText", {}).get("en", "")
            val = bonus.get("bonus")
            unit_id = bonus.get("unitID")
            if text:
                unit = "%" if unit_id == 105 else ""
                role.append(f"Role: {val}{unit} {clean_text(text)}")

        parts = []
        if per_level:
            parts.append("\n".join(per_level))
        if role:
            parts.append("\n".join(role))

        return "\n\n".join(parts) if parts else "No bonuses listed"
