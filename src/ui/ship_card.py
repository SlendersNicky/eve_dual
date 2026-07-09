"""Ship card display component for EVE Ship Randomizer."""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
from PIL import Image, ImageTk


class ShipCard(ttk.Frame):
    """Display card for a single ship."""

    def __init__(self, parent, player_label: str, on_randomize_callback=None, **kwargs):
        """Initialize ship card.

        Args:
            parent: Parent widget
            player_label: Label for this player (e.g., "Player 1")
            on_randomize_callback: Callback function when Randomize button pressed
        """
        super().__init__(parent, **kwargs)
        self.player_label = player_label
        self.on_randomize_callback = on_randomize_callback
        self.current_ship = None
        self.photo = None

        self._create_widgets()

    def _create_widgets(self) -> None:
        """Create UI components."""
        # Header with label and randomize button
        header_frame = ttk.Frame(self)
        header_frame.pack(fill=tk.X, padx=5, pady=5)

        label = ttk.Label(header_frame, text=self.player_label, font=("TkDefaultFont", 12, "bold"))
        label.pack(side=tk.LEFT)

        randomize_btn = ttk.Button(
            header_frame,
            text="Randomize",
            command=self._on_randomize_click,
        )
        randomize_btn.pack(side=tk.RIGHT)

        # Image display (256x256)
        self.image_label = tk.Label(self, bg="grey30", width=32, height=20)
        self.image_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Ship info section
        info_frame = ttk.Frame(self)
        info_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Ship name
        self.name_label = ttk.Label(info_frame, text="---", font=("TkDefaultFont", 14, "bold"))
        self.name_label.pack(anchor=tk.W)

        # Race and class info
        self.class_label = ttk.Label(info_frame, text="", font=("TkDefaultFont", 10))
        self.class_label.pack(anchor=tk.W)

        # Slot layout
        self.slots_label = ttk.Label(info_frame, text="Slots: ---", font=("TkDefaultFont", 9))
        self.slots_label.pack(anchor=tk.W, pady=2)

        # Drone info
        self.drones_label = ttk.Label(info_frame, text="Drones: ---", font=("TkDefaultFont", 9))
        self.drones_label.pack(anchor=tk.W, pady=2)

        # Combined bonuses + description
        info_text_frame = ttk.LabelFrame(info_frame, text="Bonuses & Description", padding=5)
        info_text_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        scrollbar = ttk.Scrollbar(info_text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.info_text = tk.Text(
            info_text_frame,
            height=6,
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            state=tk.DISABLED,
        )
        self.info_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.info_text.yview)
        self.info_text.tag_configure("bold", font=("TkDefaultFont", 9, "bold"))
        self.info_text.tag_configure("separator", foreground="grey")

    def display(self, ship: dict, image_path: Path = None) -> None:
        """Display ship information.

        Args:
            ship: Ship data dictionary
            image_path: Path to ship image file
        """
        self.current_ship = ship

        # Update name
        self.name_label.config(text=ship.get("name", "Unknown"))

        # Update class and race
        race_name = ship.get("race_name", "Unknown")
        ship_class = ship.get("ship_class", "Unknown")
        purpose = ship.get("purpose", "Unknown")
        self.class_label.config(text=f"{race_name} | {ship_class} | {purpose}")

        # Update slot layout
        high = ship.get("high_slots", 0)
        mid = ship.get("mid_slots", 0)
        low = ship.get("low_slots", 0)
        rig = ship.get("rig_slots", 0)
        self.slots_label.config(text=f"Slots: HI: {high}  MED: {mid}  LOW: {low}  RIGS: {rig}")

        # Update drone info
        if ship.get("has_drones"):
            bandwidth = ship.get("drone_bandwidth", 0)
            capacity = ship.get("drone_capacity", 0)
            self.drones_label.config(text=f"Drones: Yes (BW: {bandwidth} | Bay: {capacity} m³)")
        else:
            self.drones_label.config(text="Drones: No")

        # Combined bonuses + description
        bonuses = ship.get("bonuses", "").strip()
        description = ship.get("description", "No description available")
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        if bonuses:
            self.info_text.insert(tk.END, bonuses + "\n", "")
            self.info_text.insert(tk.END, "\n" + "─" * 40 + "\n\n", "separator")
        self.info_text.insert(tk.END, description)
        self.info_text.config(state=tk.DISABLED)

        # Update image
        self._display_image(image_path)

    def clear(self) -> None:
        """Clear ship information and show default image."""
        self.current_ship = None
        self.name_label.config(text="---")
        self.class_label.config(text="")
        self.slots_label.config(text="Slots: ---")
        self.drones_label.config(text="Drones: ---")
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        self.info_text.config(state=tk.DISABLED)

        # Show default image
        default_path = Path("assets/default.png")
        self._display_image(default_path if default_path.exists() else None)

    def _display_image(self, image_path: Path = None) -> None:
        """Display image in label.

        Args:
            image_path: Path to image file or None for placeholder
        """
        try:
            if image_path and image_path.exists():
                img = Image.open(image_path)
                img = img.resize((256, 256), Image.Resampling.LANCZOS)
                self.photo = ImageTk.PhotoImage(img)
                self.image_label.config(image=self.photo, bg="grey30")
            else:
                # Show grey placeholder if no image
                self.image_label.config(image="", bg="grey30", text="No Image")
        except Exception as e:
            print(f"Error loading image: {e}")
            self.image_label.config(image="", bg="grey30", text="Image Error")

    def _on_randomize_click(self) -> None:
        """Handle randomize button click."""
        if self.on_randomize_callback:
            self.on_randomize_callback()
