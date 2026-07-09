#!/usr/bin/env python3
"""
EVE Ship Randomizer - Main entry point.

Run with: python main.py [--update-db]
  --update-db: Run database update from command line (no GUI)
"""

import sys
import argparse
from src.settings import Settings
from src.database import Database
from src.esi_client import ESIClient
from src.updater import Updater
from src.ui.main_window import MainWindow


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(description="EVE Ship Randomizer")
    parser.add_argument(
        "--update-db",
        action="store_true",
        help="Update database from command line (no GUI)"
    )
    args = parser.parse_args()

    # Initialize core components
    settings = Settings("settings.json")
    database = Database("database/ships.db")

    if args.update_db:
        # Headless update mode
        print("EVE Ship Randomizer - Database Update")
        print("=" * 40)
        esi = ESIClient()
        updater = Updater(database, esi)

        def progress_print(message: str) -> None:
            print(message)

        success = updater.run(progress_print, None)
        sys.exit(0 if success else 1)
    else:
        # GUI mode
        app = MainWindow(settings, database)
        app.mainloop()


if __name__ == "__main__":
    main()
