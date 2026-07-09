"""Main window for EVE Ship Randomizer."""

import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from src.settings import Settings
from src.database import Database
from src.randomizer import Randomizer
from src.updater import Updater
from src.constants import DEFAULT_SHIP_CLASSES
from src.ui.ship_card import ShipCard
from src.ui.filter_panel import FilterPanel
from src.ui.update_dialog import UpdateDialog
from src.ui.settings_dialog import SettingsDialog


class MainWindow(tk.Tk):
    """Main application window."""

    def __init__(self, settings: Settings, database: Database):
        """Initialize main window.

        Args:
            settings: Settings instance
            database: Database instance
        """
        super().__init__()
        self.title("EVE Ship Randomizer")
        self.geometry("1400x800")
        self._set_window_icon()

        self.settings = settings
        self.db = database
        self.randomizer = Randomizer()
        self.updater = Updater(self.db)

        self._current_class = None  # Track the current matched pair class

        self._create_menu()
        self._create_widgets()
        self._load_defaults()

        # Check if database is empty
        if self.db.get_ship_count() == 0:
            self.after(500, self._prompt_initial_update)

    def _set_window_icon(self) -> None:
        """Set window icon if icon file exists."""
        icon_path = Path("assets/icon.ico")
        if icon_path.exists():
            try:
                self.iconbitmap(str(icon_path))
            except Exception:
                pass  # Icon file may be invalid, just skip

    def _create_menu(self) -> None:
        """Create menu bar."""
        menubar = tk.Menu(self)
        self.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Reset", command=self._reset)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.quit)

        # Database menu
        db_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Database", menu=db_menu)
        db_menu.add_command(label="Update Database", command=self._open_update_dialog)
        db_menu.add_command(label="Clear Image Cache", command=self._clear_image_cache)
        db_menu.add_separator()
        db_menu.add_command(label="Settings", command=self._open_settings_dialog)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._show_about)

    def _create_widgets(self) -> None:
        """Create main UI components."""
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Left column: Filter panel
        self.filter_panel = FilterPanel(
            main_frame,
            on_randomize_both_callback=self._on_randomize_both,
        )
        self.filter_panel.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Vertical separator
        ttk.Separator(main_frame, orient=tk.VERTICAL).grid(row=0, column=1, sticky="ns", padx=5)

        # Right columns: Ship cards
        self.ship_card_1 = ShipCard(
            main_frame,
            "Player 1",
            on_randomize_callback=lambda: self._on_randomize_single(0),
        )
        self.ship_card_1.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)

        self.ship_card_2 = ShipCard(
            main_frame,
            "Player 2",
            on_randomize_callback=lambda: self._on_randomize_single(1),
        )
        self.ship_card_2.grid(row=0, column=3, sticky="nsew", padx=5, pady=5)

        # Configure grid weights
        main_frame.columnconfigure(0, weight=0, minsize=100)
        main_frame.columnconfigure(2, weight=1)
        main_frame.columnconfigure(3, weight=1)
        main_frame.rowconfigure(0, weight=1)

        # Initialize ship cards to default state
        self._reset()

    def _load_defaults(self) -> None:
        """Load default settings into filter panel."""
        default_classes = self.settings.get("default_ship_classes", DEFAULT_SHIP_CLASSES)
        default_races = self.settings.get("default_races", [])
        default_purposes = self.settings.get("default_purposes", [])

        # Populate filter panel with all available options
        available_classes = self.db.get_distinct_classes()
        available_races = self.db.get_distinct_races()
        available_purposes = self.db.get_distinct_purposes()

        if available_classes:
            self.filter_panel.populate_options("Ship Classes", available_classes)

        if available_races:
            self.filter_panel.populate_options("Races", available_races)

        if available_purposes:
            self.filter_panel.populate_options("Purposes", available_purposes)

        self.filter_panel.load_defaults(default_classes, default_races, default_purposes)

    def _reset(self) -> None:
        """Reset both ship cards to default state."""
        self._current_class = None
        self.ship_card_1.clear()
        self.ship_card_2.clear()

    def _on_randomize_both(self) -> None:
        """Handle Randomize Both button click."""
        classes = self.filter_panel.get_selected_classes()
        races = self.filter_panel.get_selected_races()
        purposes = self.filter_panel.get_selected_purposes()

        if not classes:
            messagebox.showwarning("No Selection", "Please select at least one ship class.")
            return

        result = self.randomizer.pick_pair(self.db, classes, races, purposes)
        if not result:
            messagebox.showinfo("No Ships", "No ships found matching your filters.")
            return

        ship1, ship2, chosen_class = result
        self._current_class = chosen_class

        # Fetch and display images
        image_size = self.settings.get("image_size", 256)
        image_server = self.settings.get("image_server", "esi")

        img_path1 = self.randomizer.get_ship_image(ship1["type_id"], image_size, image_server)
        img_path2 = self.randomizer.get_ship_image(ship2["type_id"], image_size, image_server)

        self.ship_card_1.display(ship1, img_path1)
        self.ship_card_2.display(ship2, img_path2)

    def _on_randomize_single(self, player_idx: int) -> None:
        """Handle individual Randomize button click.

        Args:
            player_idx: 0 for Player 1, 1 for Player 2
        """
        if not self._current_class:
            messagebox.showinfo("No Match", "Please click 'Randomize Both' first to establish a ship class.")
            return

        races = self.filter_panel.get_selected_races()
        purposes = self.filter_panel.get_selected_purposes()

        ship = self.randomizer.pick_ship_from_class(self.db, self._current_class, races, purposes)
        if not ship:
            messagebox.showinfo("No Ships", f"No ships found in {self._current_class} matching your filters.")
            return

        # Fetch and display image
        image_size = self.settings.get("image_size", 256)
        image_server = self.settings.get("image_server", "esi")
        img_path = self.randomizer.get_ship_image(ship["type_id"], image_size, image_server)

        if player_idx == 0:
            self.ship_card_1.display(ship, img_path)
        else:
            self.ship_card_2.display(ship, img_path)

    def _prompt_initial_update(self) -> None:
        """Prompt user to update database on first run."""
        response = messagebox.askyesno(
            "Database Empty",
            "The ship database is empty. Would you like to update it now?\n\nThis will take a few minutes.",
        )
        if response:
            self._open_update_dialog()

    def _open_update_dialog(self) -> None:
        """Open database update dialog."""
        dialog = UpdateDialog(self, self.db, self.updater)
        self.wait_window(dialog)

        # Reload filter options after update
        self._load_defaults()

    def _clear_image_cache(self) -> None:
        """Clear downloaded ship images."""
        import shutil
        cache_dir = Path("images")
        if cache_dir.exists():
            # Clear downloaded images (default.png is in assets/ and not affected)
            shutil.rmtree(cache_dir)
            cache_dir.mkdir(exist_ok=True)

        messagebox.showinfo("Cache Cleared", "Image cache cleared successfully.")

    def _open_settings_dialog(self) -> None:
        """Open settings dialog."""
        dialog = SettingsDialog(self, self.settings, on_save_callback=self._on_settings_saved)

        # Populate database options
        races = self.db.get_distinct_races()
        purposes = self.db.get_distinct_purposes()
        dialog.populate_database_options(races, purposes)

        self.wait_window(dialog)

    def _on_settings_saved(self) -> None:
        """Handle settings saved."""
        self._load_defaults()

    def _show_about(self) -> None:
        """Show about dialog."""
        messagebox.showinfo(
            "About",
            "EVE Ship Randomizer\n\n"
            "A tool for randomizing EVE Online ship matchups.\n\n"
            "Data from CCP EVE API"
        )
