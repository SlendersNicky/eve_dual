"""SQLite database management for EVE ships."""

import sqlite3
from pathlib import Path
from typing import List, Dict, Optional


from src.constants import EXCLUDED_SHIP_NAMES


class Database:
    """SQLite database manager for EVE ships."""

    def __init__(self, db_path: str = "database/ships.db"):
        """Initialize database connection and create tables if needed.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_tables()

    def _init_tables(self) -> None:
        """Create tables if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ships (
                type_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                group_id INTEGER,
                group_name TEXT,
                race_id INTEGER,
                race_name TEXT,
                meta_group_id INTEGER,
                ship_class TEXT,
                purpose TEXT,
                description TEXT,
                bonuses TEXT,
                high_slots INTEGER DEFAULT 0,
                mid_slots INTEGER DEFAULT 0,
                low_slots INTEGER DEFAULT 0,
                rig_slots INTEGER DEFAULT 0,
                has_drones INTEGER DEFAULT 0,
                drone_bandwidth REAL DEFAULT 0,
                drone_capacity REAL DEFAULT 0,
                is_capital INTEGER DEFAULT 0
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS meta (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)

        conn.commit()
        conn.close()

    def upsert_ship(self, ship: Dict) -> None:
        """Insert or update a ship record.

        Args:
            ship: Dictionary with ship data (must have type_id)
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO ships (
                type_id, name, group_id, group_name, race_id, race_name,
                meta_group_id, ship_class, purpose, description, bonuses,
                high_slots, mid_slots, low_slots, rig_slots,
                has_drones, drone_bandwidth, drone_capacity, is_capital
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ship.get("type_id"),
            ship.get("name"),
            ship.get("group_id"),
            ship.get("group_name"),
            ship.get("race_id"),
            ship.get("race_name"),
            ship.get("meta_group_id"),
            ship.get("ship_class"),
            ship.get("purpose"),
            ship.get("description"),
            ship.get("bonuses", ""),
            ship.get("high_slots", 0),
            ship.get("mid_slots", 0),
            ship.get("low_slots", 0),
            ship.get("rig_slots", 0),
            ship.get("has_drones", 0),
            ship.get("drone_bandwidth", 0),
            ship.get("drone_capacity", 0),
            ship.get("is_capital", 0),
        ))

        conn.commit()
        conn.close()

    def get_ships_filtered(
        self,
        ship_classes: List[str] = None,
        races: List[str] = None,
        purposes: List[str] = None,
    ) -> List[Dict]:
        """Get ships matching filters.

        Args:
            ship_classes: List of ship class names to filter by
            races: List of race names to filter by
            purposes: List of purposes to filter by

        Returns:
            List of matching ship dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = "SELECT * FROM ships WHERE 1=1"
        params = []

        # Always exclude specific ships
        if EXCLUDED_SHIP_NAMES:
            placeholders = ",".join(["?" for _ in EXCLUDED_SHIP_NAMES])
            query += f" AND name NOT IN ({placeholders})"
            params.extend(EXCLUDED_SHIP_NAMES)

        if ship_classes:
            placeholders = ",".join(["?" for _ in ship_classes])
            query += f" AND ship_class IN ({placeholders})"
            params.extend(ship_classes)

        if races:
            placeholders = ",".join(["?" for _ in races])
            query += f" AND race_name IN ({placeholders})"
            params.extend(races)

        if purposes:
            placeholders = ",".join(["?" for _ in purposes])
            query += f" AND purpose IN ({placeholders})"
            params.extend(purposes)

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_distinct_classes(self) -> List[str]:
        """Get all distinct ship classes in database.

        Returns:
            Sorted list of ship class names
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT ship_class FROM ships WHERE ship_class IS NOT NULL ORDER BY ship_class")
        results = cursor.fetchall()
        conn.close()
        return [row[0] for row in results]

    def get_distinct_races(self) -> List[str]:
        """Get all distinct races in database.

        Returns:
            Sorted list of race names
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT race_name FROM ships WHERE race_name IS NOT NULL AND race_name != 'Unknown' ORDER BY race_name")
        results = cursor.fetchall()
        conn.close()
        return [row[0] for row in results]

    def get_distinct_purposes(self) -> List[str]:
        """Get all distinct purposes in database.

        Returns:
            Sorted list of purpose names
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT purpose FROM ships WHERE purpose IS NOT NULL AND purpose != 'Unknown' ORDER BY purpose")
        results = cursor.fetchall()
        conn.close()
        return [row[0] for row in results]

    def get_ship_count(self) -> int:
        """Get total number of ships in database.

        Returns:
            Ship count
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM ships")
        count = cursor.fetchone()[0]
        conn.close()
        return count

    def clear_all(self) -> None:
        """Delete all ships from database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM ships")
        cursor.execute("DELETE FROM meta")
        conn.commit()
        conn.close()

    def get_meta(self, key: str) -> Optional[str]:
        """Get metadata value.

        Args:
            key: Metadata key

        Returns:
            Metadata value or None
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM meta WHERE key = ?", (key,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None

    def set_meta(self, key: str, value: str) -> None:
        """Set metadata value.

        Args:
            key: Metadata key
            value: Metadata value
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO meta (key, value) VALUES (?, ?)", (key, value))
        conn.commit()
        conn.close()
