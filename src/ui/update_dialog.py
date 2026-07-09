"""Update database dialog for EVE Ship Randomizer."""

import tkinter as tk
from tkinter import ttk
from threading import Thread
from typing import Callable, Optional
from src.updater import Updater
from src.database import Database


class UpdateDialog(tk.Toplevel):
    """Modal dialog for database updates."""

    def __init__(self, parent, db: Database, updater: Optional[Updater] = None):
        """Initialize update dialog.

        Args:
            parent: Parent window
            db: Database instance
            updater: Updater instance (creates new one if not provided)
        """
        super().__init__(parent)
        self.title("Updating Database...")
        self.geometry("500x200")
        self.resizable(False, False)
        self.db = db
        self.updater = updater or Updater(db)
        self.cancel_event = None
        self.thread = None

        self._create_widgets()
        self._run_update()

        # Make modal
        self.transient(parent)
        self.grab_set()

    def _create_widgets(self) -> None:
        """Create UI components."""
        # Title label
        ttk.Label(self, text="Fetching ship data from EVE API...", font=("TkDefaultFont", 12)).pack(pady=10)

        # Progress bar (indeterminate)
        self.progress = ttk.Progressbar(self, mode="indeterminate")
        self.progress.pack(fill=tk.X, padx=20, pady=10)
        self.progress.start()

        # Status label
        self.status_label = ttk.Label(self, text="Starting update...", wraplength=450)
        self.status_label.pack(pady=10)

        # Cancel button
        button_frame = ttk.Frame(self)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="Cancel", command=self._cancel).pack()

    def _run_update(self) -> None:
        """Run database update in background thread."""
        from threading import Event
        self.cancel_event = Event()
        self.thread = Thread(target=self._update_thread, daemon=True)
        self.thread.start()

    def _update_thread(self) -> None:
        """Background update thread."""
        def progress_callback(message: str) -> None:
            self.after(0, lambda: self.status_label.config(text=message))

        success = self.updater.run(progress_callback, self.cancel_event)

        if success:
            self.after(0, self._on_success)
        else:
            self.after(0, self._on_error)

    def _on_success(self) -> None:
        """Handle successful update."""
        self.progress.stop()
        ship_count = self.db.get_ship_count()
        self.status_label.config(text=f"Success! {ship_count} ships imported.")

        # Close dialog after 2 seconds
        self.after(2000, self.destroy)

    def _on_error(self) -> None:
        """Handle update error."""
        self.progress.stop()
        self.status_label.config(text="Update failed. Check network connection and try again.")

    def _cancel(self) -> None:
        """Cancel the update."""
        if self.cancel_event:
            self.cancel_event.set()
        self.destroy()
