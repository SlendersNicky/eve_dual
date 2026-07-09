"""Settings management for EVE Ship Randomizer."""

import json
import os
from pathlib import Path
from src.constants import DEFAULT_SETTINGS


class Settings:
    """Manages application settings with JSON persistence."""

    def __init__(self, settings_file: str = "settings.json"):
        """Initialize settings manager.

        Args:
            settings_file: Path to settings JSON file
        """
        self.settings_file = Path(settings_file)
        self.data = {}
        self.load()

    def load(self) -> None:
        """Load settings from file or create with defaults."""
        if self.settings_file.exists():
            try:
                with open(self.settings_file, "r") as f:
                    self.data = json.load(f)
            except (json.JSONDecodeError, IOError):
                print(f"Warning: Could not load settings from {self.settings_file}, using defaults")
                self.data = DEFAULT_SETTINGS.copy()
        else:
            self.data = DEFAULT_SETTINGS.copy()
            self.save()

    def save(self) -> None:
        """Save settings to file."""
        try:
            with open(self.settings_file, "w") as f:
                json.dump(self.data, f, indent=2)
        except IOError as e:
            print(f"Error: Could not save settings to {self.settings_file}: {e}")

    def get(self, key: str, default=None):
        """Get a setting value.

        Args:
            key: Setting key
            default: Default value if key not found

        Returns:
            Setting value or default
        """
        return self.data.get(key, default)

    def set(self, key: str, value) -> None:
        """Set a setting value.

        Args:
            key: Setting key
            value: New value
        """
        self.data[key] = value
        self.save()

    def get_all(self) -> dict:
        """Get all settings as a dictionary."""
        return self.data.copy()
