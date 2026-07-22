"""Filter panel component for EVE Ship Randomizer."""

import tkinter as tk
from tkinter import ttk
from typing import List

# Preferred order for ship classes (T1, T2, Navy, T3, Specialists)
CLASS_ORDER = [
    "T1 Frigate", "T1 Destroyer", "T1 Cruiser", "T1 Battlecruiser", "T1 Battleship",
    "T2 Frigate", "T2 Destroyer", "T2 Cruiser", "T2 Battlecruiser", "T2 Battleship",
    "Navy Frigate", "Navy Destroyer", "Navy Cruiser", "Navy Battlecruiser", "Navy Battleship",
    "T3 Cruiser", "T3 Destroyer",
    "Assault Frigate", "Interceptor", "Covert Ops", "Recon", "Heavy Assault Cruiser",
    "Heavy Interdiction Cruiser", "Logistics", "Strategic Cruiser", "Attack Battlecruiser",
    "Marauder", "Black Ops", "Stealth Bomber", "Combat Recon Ship", "Tactical Destroyer",
    "Command Ship", "Command Destroyer", "Electronic Attack Ship", "Logistics Frigate",
    "Corvette", "Hauler", "Capsule", "Shuttle", "Interdictor", "Mining Barge", "Exhumer",
    "Deep Space Transport", "Freighter", "Jump Freighter", "Blockade Runner",
    "Industrial Command Ship", "Prototype Exploration Ship", "Expedition Frigate",
    "Expedition Command Ship", "Titan", "Dreadnought", "Lancer Dreadnought", "Carrier",
    "Supercarrier", "Force Auxiliary", "Capital Industrial Ship", "Command Carrier",
    "Flag Cruiser", "Citizen Ships",
]


class FilterPanel(ttk.Frame):
    """Filter selection panel for ship randomization."""

    def __init__(self, parent, on_randomize_both_callback=None, **kwargs):
        """Initialize filter panel.

        Args:
            parent: Parent widget
            on_randomize_both_callback: Callback when "Randomize Both" is clicked
        """
        super().__init__(parent, **kwargs)
        self.on_randomize_both_callback = on_randomize_both_callback
        self.class_vars = {}
        self.race_vars = {}
        self.purpose_vars = {}
        
        # Initialize content frame references
        self.classes_content = None
        self.races_content = None
        self.purposes_content = None

        self._create_widgets()

    def _create_widgets(self) -> None:
        """Create UI components."""
        # Randomize Both button (prominent at top, compact width)
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=10)

        randomize_both_btn = ttk.Button(
            btn_frame,
            text="RANDOMIZE BOTH",
            command=self._on_randomize_both_click,
        )
        randomize_both_btn.pack(ipady=10)

        # Separator
        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=5, pady=5)

        # Main content frame with 2-column layout
        content_frame = ttk.Frame(self)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        content_frame.columnconfigure(0, weight=1)  # Ship Classes
        content_frame.columnconfigure(1, weight=1)  # Races & Purposes (equal width)
        content_frame.rowconfigure(0, weight=1)

        # LEFT COLUMN: Ship Classes (scrollable)
        classes_frame = ttk.LabelFrame(content_frame, text="Ship Classes", padding=5)
        classes_frame.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        classes_frame.rowconfigure(0, weight=1)
        classes_frame.columnconfigure(0, weight=1)

        canvas = tk.Canvas(classes_frame, highlightthickness=0, width=180)
        scrollbar = ttk.Scrollbar(classes_frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Bind mouse wheel to scrollable canvas
        canvas.bind_all("<MouseWheel>", lambda e: self._on_mousewheel(e, canvas))
        canvas.bind_all("<Button-4>", lambda e: self._on_mousewheel(e, canvas))
        canvas.bind_all("<Button-5>", lambda e: self._on_mousewheel(e, canvas))

        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.classes_content = scrollable_frame

        # Control buttons for Ship Classes
        classes_btn_frame = ttk.Frame(classes_frame)
        classes_btn_frame.grid(row=1, column=0, columnspan=2, sticky="w", padx=0, pady=5)

        ttk.Button(
            classes_btn_frame,
            text="All",
            command=lambda: self._select_all(self.class_vars),
            width=7,
        ).pack(side=tk.LEFT, padx=1)

        ttk.Button(
            classes_btn_frame,
            text="Clear",
            command=lambda: self._clear_all(self.class_vars),
            width=7,
        ).pack(side=tk.LEFT, padx=1)

        # RIGHT COLUMN: Races and Purposes stacked
        right_frame = ttk.Frame(content_frame)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=2, pady=2)
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)
        right_frame.rowconfigure(1, weight=1)

        # Races section
        races_frame = ttk.LabelFrame(right_frame, text="Races", padding=5)
        races_frame.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        races_frame.rowconfigure(0, weight=1)
        races_frame.columnconfigure(0, weight=1)

        self.races_content = ttk.Frame(races_frame)
        self.races_content.grid(row=0, column=0, sticky="nsew")

        races_btn_frame = ttk.Frame(races_frame)
        races_btn_frame.grid(row=1, column=0, sticky="w", padx=0, pady=5)

        ttk.Button(
            races_btn_frame,
            text="All",
            command=lambda: self._select_all(self.race_vars),
            width=7,
        ).pack(side=tk.LEFT, padx=1)

        ttk.Button(
            races_btn_frame,
            text="Clear",
            command=lambda: self._clear_all(self.race_vars),
            width=7,
        ).pack(side=tk.LEFT, padx=1)

        # Purposes section
        purposes_frame = ttk.LabelFrame(right_frame, text="Purposes", padding=5)
        purposes_frame.grid(row=1, column=0, sticky="nsew", padx=2, pady=2)
        purposes_frame.rowconfigure(0, weight=1)
        purposes_frame.columnconfigure(0, weight=1)

        self.purposes_content = ttk.Frame(purposes_frame)
        self.purposes_content.grid(row=0, column=0, sticky="nsew")

        purposes_btn_frame = ttk.Frame(purposes_frame)
        purposes_btn_frame.grid(row=1, column=0, sticky="w", padx=0, pady=5)

        ttk.Button(
            purposes_btn_frame,
            text="All",
            command=lambda: self._select_all(self.purpose_vars),
            width=7,
        ).pack(side=tk.LEFT, padx=1)

        ttk.Button(
            purposes_btn_frame,
            text="Clear",
            command=lambda: self._clear_all(self.purpose_vars),
            width=7,
        ).pack(side=tk.LEFT, padx=1)

    def populate_options(self, title: str, options: List[str]) -> None:
        """Populate filter options.

        Args:
            title: Section title (Ship Classes, Races, or Purposes)
            options: List of option strings
        """
        if title == "Ship Classes":
            var_dict = self.class_vars
            frame = self.classes_content
        elif title == "Races":
            var_dict = self.race_vars
            frame = self.races_content
        elif title == "Purposes":
            var_dict = self.purpose_vars
            frame = self.purposes_content
        else:
            return

        # Clear existing checkboxes
        var_dict.clear()
        for widget in frame.winfo_children():
            widget.destroy()

        # Sort options: ship classes by CLASS_ORDER, others alphabetically
        if title == "Ship Classes":
            # Use order from CLASS_ORDER, then add any unknown classes at the end
            ordered_options = [cls for cls in CLASS_ORDER if cls in options]
            unknown_options = sorted([cls for cls in options if cls not in CLASS_ORDER])
            sorted_options = ordered_options + unknown_options
        else:
            sorted_options = sorted(options)

        # Add checkboxes for each option
        for option in sorted_options:
            var = tk.BooleanVar()
            var_dict[option] = var
            ttk.Checkbutton(frame, text=option, variable=var).pack(anchor="w", padx=5, pady=2)

    def load_defaults(self, default_classes: List[str], default_races: List[str], default_purposes: List[str]) -> None:
        """Load default selections.

        Args:
            default_classes: List of ship classes to select by default
            default_races: List of races to select by default
            default_purposes: List of purposes to select by default
        """
        for class_name, var in self.class_vars.items():
            var.set(class_name in default_classes)

        for race_name, var in self.race_vars.items():
            var.set(race_name in default_races)

        for purpose_name, var in self.purpose_vars.items():
            var.set(purpose_name in default_purposes)

    def get_selected_classes(self) -> List[str]:
        """Get selected ship classes."""
        return [name for name, var in self.class_vars.items() if var.get()]

    def get_selected_races(self) -> List[str]:
        """Get selected races."""
        return [name for name, var in self.race_vars.items() if var.get()]

    def get_selected_purposes(self) -> List[str]:
        """Get selected purposes."""
        return [name for name, var in self.purpose_vars.items() if var.get()]

    def _select_all(self, var_dict: dict) -> None:
        """Select all options in a filter.

        Args:
            var_dict: Dictionary of BooleanVars
        """
        for var in var_dict.values():
            var.set(True)

    def _clear_all(self, var_dict: dict) -> None:
        """Clear all options in a filter.

        Args:
            var_dict: Dictionary of BooleanVars
        """
        for var in var_dict.values():
            var.set(False)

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

    def _on_randomize_both_click(self) -> None:
        """Handle Randomize Both button click."""
        if self.on_randomize_both_callback:
            self.on_randomize_both_callback()
