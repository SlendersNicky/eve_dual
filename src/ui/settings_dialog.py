"""Settings dialog for EVE Ship Randomizer."""

import tkinter as tk
from tkinter import ttk
from typing import List, Callable
from src.settings import Settings
from src.constants import SHIP_CLASS_LABELS, DEFAULT_SHIP_CLASSES


class SettingsDialog(tk.Toplevel):
    """Modal dialog for application settings."""

    def __init__(self, parent, settings: Settings, on_save_callback: Callable = None):
        """Initialize settings dialog.

        Args:
            parent: Parent window
            settings: Settings instance
            on_save_callback: Callback function after settings saved
        """
        super().__init__(parent)
        self.title("Settings")
        self.geometry("700x900")
        self.settings = settings
        self.on_save_callback = on_save_callback

        self.class_vars = {}
        self.race_vars = {}
        self.purpose_vars = {}

        self._create_widgets()
        self._load_current_settings()

        # Make modal
        self.transient(parent)
        self.grab_set()

    def _create_widgets(self) -> None:
        """Create UI components."""
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Create notebook (tabs)
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)

        # Defaults tab
        defaults_frame = ttk.Frame(notebook)
        notebook.add(defaults_frame, text="Defaults")
        self._create_defaults_tab(defaults_frame)

        # Image settings tab
        image_frame = ttk.Frame(notebook)
        notebook.add(image_frame, text="Images")
        self._create_image_tab(image_frame)

        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)

        ttk.Button(button_frame, text="Save", command=self._save).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def _create_defaults_tab(self, parent: ttk.Frame) -> None:
        """Create default selections tab.

        Args:
            parent: Parent frame
        """
        # Ship classes (with scrolling)
        class_frame = ttk.LabelFrame(parent, text="Default Ship Classes", padding=5)
        class_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        class_scrollbar = ttk.Scrollbar(class_frame)
        class_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.class_canvas = tk.Canvas(class_frame, height=150, highlightthickness=0)
        self.class_scrollable_frame = ttk.Frame(self.class_canvas)
        self.class_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.class_canvas.configure(scrollregion=self.class_canvas.bbox("all"))
        )
        self.class_canvas.create_window((0, 0), window=self.class_scrollable_frame, anchor=tk.NW)
        self.class_canvas.configure(yscrollcommand=class_scrollbar.set)
        class_scrollbar.config(command=self.class_canvas.yview)
        
        # Bind mouse wheel to class canvas
        self.class_canvas.bind_all("<MouseWheel>", lambda e: self._on_mousewheel(e, self.class_canvas))
        self.class_canvas.bind_all("<Button-4>", lambda e: self._on_mousewheel(e, self.class_canvas))
        self.class_canvas.bind_all("<Button-5>", lambda e: self._on_mousewheel(e, self.class_canvas))
        
        self.class_canvas.pack(fill=tk.BOTH, expand=True)

        for class_name in sorted(SHIP_CLASS_LABELS.keys()):
            var = tk.BooleanVar()
            self.class_vars[class_name] = var
            ttk.Checkbutton(self.class_scrollable_frame, text=class_name, variable=var).pack(anchor=tk.W, padx=5, pady=2)

        # Races (populated later from database)
        race_frame = ttk.LabelFrame(parent, text="Default Races", padding=5)
        race_frame.pack(fill=tk.BOTH, padx=10, pady=10)

        scrollbar = ttk.Scrollbar(race_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.race_canvas = tk.Canvas(race_frame, height=100)
        self.race_scrollable_frame = ttk.Frame(self.race_canvas)
        self.race_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.race_canvas.configure(scrollregion=self.race_canvas.bbox("all"))
        )
        self.race_canvas.create_window((0, 0), window=self.race_scrollable_frame, anchor=tk.NW)
        self.race_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.race_canvas.yview)
        self.race_canvas.pack(fill=tk.BOTH, expand=True)

        # Purposes (populated later from database)
        purpose_frame = ttk.LabelFrame(parent, text="Default Purposes", padding=5)
        purpose_frame.pack(fill=tk.BOTH, padx=10, pady=10)

        scrollbar = ttk.Scrollbar(purpose_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.purpose_canvas = tk.Canvas(purpose_frame, height=100)
        self.purpose_scrollable_frame = ttk.Frame(self.purpose_canvas)
        self.purpose_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.purpose_canvas.configure(scrollregion=self.purpose_canvas.bbox("all"))
        )
        self.purpose_canvas.create_window((0, 0), window=self.purpose_scrollable_frame, anchor=tk.NW)
        self.purpose_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.purpose_canvas.yview)
        self.purpose_canvas.pack(fill=tk.BOTH, expand=True)

    def _create_image_tab(self, parent: ttk.Frame) -> None:
        """Create image settings tab.

        Args:
            parent: Parent frame
        """
        # Cache toggle
        cache_frame = ttk.LabelFrame(parent, text="Image Caching", padding=10)
        cache_frame.pack(fill=tk.X, padx=10, pady=10)

        self.cache_var = tk.BooleanVar()
        ttk.Checkbutton(
            cache_frame,
            text="Cache images locally",
            variable=self.cache_var
        ).pack(anchor=tk.W)

        # Image size
        size_frame = ttk.LabelFrame(parent, text="Image Size", padding=10)
        size_frame.pack(fill=tk.X, padx=10, pady=10)

        self.size_var = tk.StringVar(value="256")
        for size in ["128", "256", "512"]:
            ttk.Radiobutton(
                size_frame,
                text=f"{size}x{size}",
                variable=self.size_var,
                value=size
            ).pack(anchor=tk.W, padx=20)

        # Image server
        server_frame = ttk.LabelFrame(parent, text="Image Server", padding=10)
        server_frame.pack(fill=tk.X, padx=10, pady=10)

        self.server_var = tk.StringVar(value="esi")
        ttk.Radiobutton(
            server_frame,
            text="Official ESI Server",
            variable=self.server_var,
            value="esi"
        ).pack(anchor=tk.W, padx=20)

        ttk.Radiobutton(
            server_frame,
            text="EVE PC Mirror (Backup)",
            variable=self.server_var,
            value="evepc"
        ).pack(anchor=tk.W, padx=20)

    def populate_database_options(self, races: List[str], purposes: List[str]) -> None:
        """Populate race and purpose options from database.

        Args:
            races: List of available races
            purposes: List of available purposes
        """
        # Clear and populate races
        for widget in self.race_scrollable_frame.winfo_children():
            widget.destroy()
        self.race_vars.clear()

        for race in sorted(races):
            var = tk.BooleanVar()
            self.race_vars[race] = var
            ttk.Checkbutton(self.race_scrollable_frame, text=race, variable=var).pack(anchor=tk.W, padx=5, pady=2)

        # Clear and populate purposes
        for widget in self.purpose_scrollable_frame.winfo_children():
            widget.destroy()
        self.purpose_vars.clear()

        for purpose in sorted(purposes):
            var = tk.BooleanVar()
            self.purpose_vars[purpose] = var
            ttk.Checkbutton(self.purpose_scrollable_frame, text=purpose, variable=var).pack(anchor=tk.W, padx=5, pady=2)

    def _load_current_settings(self) -> None:
        """Load current settings into UI."""
        default_classes = self.settings.get("default_ship_classes", DEFAULT_SHIP_CLASSES)
        default_races = self.settings.get("default_races", [])
        default_purposes = self.settings.get("default_purposes", [])
        cache_images = self.settings.get("cache_images", True)
        image_size = str(self.settings.get("image_size", 256))
        image_server = self.settings.get("image_server", "esi")

        # Set class selections
        for class_name, var in self.class_vars.items():
            var.set(class_name in default_classes)

        # Set race selections (will be populated via populate_database_options)
        for race, var in self.race_vars.items():
            var.set(race in default_races)

        # Set purpose selections (will be populated via populate_database_options)
        for purpose, var in self.purpose_vars.items():
            var.set(purpose in default_purposes)

        # Set image settings
        self.cache_var.set(cache_images)
        self.size_var.set(image_size)
        self.server_var.set(image_server)

    def _save(self) -> None:
        """Save settings and close dialog."""
        self.settings.set("default_ship_classes", [name for name, var in self.class_vars.items() if var.get()])
        self.settings.set("default_races", [name for name, var in self.race_vars.items() if var.get()])
        self.settings.set("default_purposes", [name for name, var in self.purpose_vars.items() if var.get()])
        self.settings.set("cache_images", self.cache_var.get())
        self.settings.set("image_size", int(self.size_var.get()))
        self.settings.set("image_server", self.server_var.get())

        if self.on_save_callback:
            self.on_save_callback()

        self.destroy()

    def _on_mousewheel(self, event, canvas) -> None:
        """Handle mouse wheel scrolling.

        Args:
            event: Tkinter event
            canvas: Canvas widget to scroll
        """
        # Windows and Linux have different mouse wheel event values
        if event.num == 5 or event.delta < 0:
            delta = 3
        elif event.num == 4 or event.delta > 0:
            delta = -3
        else:
            return
        canvas.yview_scroll(delta, "units")
