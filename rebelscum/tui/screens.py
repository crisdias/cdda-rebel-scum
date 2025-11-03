"""TUI Screens for Rebel Scum"""

from pathlib import Path
from typing import Optional
from textual.app import ComposeResult
from textual.containers import Container, Vertical
from textual.screen import Screen
from textual.widgets import Button, Input, Label, ListView, ListItem, Static

from ..core.utils import get_directory_size


class ConfigScreen(Screen):
    """Configuration screen for editing paths"""

    CSS = """
    ConfigScreen {
        align: center middle;
        background: #000000;
    }

    #config-container {
        width: 80;
        height: auto;
        background: #000000;
        border: heavy #ff9900;
        padding: 1 2;
    }

    #config-title {
        width: 100%;
        text-align: center;
        color: #ff9900;
        text-style: bold;
        padding: 0 0 1 0;
    }

    .config-label {
        width: 100%;
        color: #ff9900;
        padding: 1 0 0 0;
    }

    .config-input {
        width: 100%;
        background: #000000;
        color: #ff9900;
        border: solid #ff9900;
        padding: 0 1;
    }

    .config-input:focus {
        border: double #ff9900;
    }

    #button-container {
        width: 100%;
        height: auto;
        layout: horizontal;
        padding: 1 0 0 0;
    }

    .config-button {
        width: 1fr;
        height: 3;
        background: #000000;
        color: #ff9900;
        border: solid #ff9900;
        margin: 0 1;
    }

    .config-button:hover, .config-button:focus {
        background: #ff9900;
        color: #000000;
        text-style: bold;
    }

    #status-message {
        width: 100%;
        text-align: center;
        color: #ff9900;
        padding: 1 0 0 0;
    }
    """

    BINDINGS = [
        ("escape", "cancel", "Cancel"),
        ("ctrl+s", "save", "Save"),
    ]

    def __init__(self, config_manager, current_config):
        super().__init__()
        self.config_manager = config_manager
        self.current_config = current_config

    def compose(self) -> ComposeResult:
        """Create config screen widgets"""
        with Container(id="config-container"):
            yield Static("═══ CONFIGURATION ═══", id="config-title")

            yield Label("CDDA Save Folder:", classes="config-label")
            yield Input(
                str(self.current_config.cdda_folder),
                placeholder="/path/to/cdda/save",
                id="input-cdda",
                classes="config-input"
            )

            yield Label("Backup Folder:", classes="config-label")
            yield Input(
                str(self.current_config.backup_folder),
                placeholder="/path/to/backups",
                id="input-backup",
                classes="config-input"
            )

            with Container(id="button-container"):
                yield Button("[S] Save", id="btn-save", classes="config-button")
                yield Button("[ESC] Cancel", id="btn-cancel", classes="config-button")

            yield Static("", id="status-message")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses"""
        if event.button.id == "btn-save":
            self.action_save()
        elif event.button.id == "btn-cancel":
            self.action_cancel()

    def action_save(self) -> None:
        """Save configuration"""
        cdda_input = self.query_one("#input-cdda", Input)
        backup_input = self.query_one("#input-backup", Input)

        # Update config
        self.current_config.cdda_folder = Path(cdda_input.value)
        self.current_config.backup_folder = Path(backup_input.value)

        # Validate
        is_valid, error = self.current_config.validate()
        if not is_valid:
            status = self.query_one("#status-message", Static)
            status.update(f"[!] Error: {error}")
            return

        # Save to file
        try:
            self.config_manager.save(self.current_config)
            self.dismiss(True)  # Return True to indicate success
        except Exception as e:
            status = self.query_one("#status-message", Static)
            status.update(f"[ERROR] Failed to save: {e}")

    def action_cancel(self) -> None:
        """Cancel and return to main menu"""
        self.dismiss(False)


class BackupScreen(Screen):
    """Backup screen for selecting and backing up worlds"""

    CSS = """
    BackupScreen {
        align: center middle;
        background: #000000;
    }

    #backup-container {
        width: 80;
        height: auto;
        background: #000000;
        border: heavy #ff9900;
        padding: 1 2;
    }

    #backup-title {
        width: 100%;
        text-align: center;
        color: #ff9900;
        text-style: bold;
        padding: 0 0 1 0;
    }

    #world-list {
        width: 100%;
        height: 15;
        background: #000000;
        border: solid #ff9900;
        padding: 0 1;
    }

    ListView > ListItem {
        background: #000000;
        color: #ff9900;
        padding: 0 1;
    }

    ListView > ListItem.--highlight {
        background: #ff9900;
        color: #000000;
        text-style: bold;
    }

    #backup-name-label {
        width: 100%;
        color: #ff9900;
        padding: 1 0 0 0;
    }

    #backup-name-input {
        width: 100%;
        background: #000000;
        color: #ff9900;
        border: solid #ff9900;
        padding: 0 1;
    }

    #backup-name-input:focus {
        border: double #ff9900;
    }

    #button-container {
        width: 100%;
        height: auto;
        layout: horizontal;
        padding: 1 0 0 0;
    }

    .backup-button {
        width: 1fr;
        height: 3;
        background: #000000;
        color: #ff9900;
        border: solid #ff9900;
        margin: 0 1;
    }

    .backup-button:hover, .backup-button:focus {
        background: #ff9900;
        color: #000000;
        text-style: bold;
    }

    #status-message {
        width: 100%;
        text-align: center;
        color: #ff9900;
        padding: 1 0 0 0;
    }
    """

    BINDINGS = [
        ("escape", "cancel", "Cancel"),
        ("enter", "backup", "Backup"),
    ]

    def __init__(self, backup_manager):
        super().__init__()
        self.backup_manager = backup_manager
        self.worlds = []

    def compose(self) -> ComposeResult:
        """Create backup screen widgets"""
        with Container(id="backup-container"):
            yield Static("═══ BACKUP WORLD ═══", id="backup-title")
            yield ListView(id="world-list")

            yield Label("Backup Name (optional):", id="backup-name-label")
            yield Input(
                placeholder="Leave empty for timestamp only",
                id="backup-name-input"
            )

            with Container(id="button-container"):
                yield Button("[Enter] Backup", id="btn-backup", classes="backup-button")
                yield Button("[ESC] Cancel", id="btn-cancel", classes="backup-button")

            yield Static("Use arrow keys to select world", id="status-message")

    def on_mount(self) -> None:
        """Load worlds when screen is mounted"""
        try:
            self.worlds = self.backup_manager.list_worlds()
            world_list = self.query_one("#world-list", ListView)

            if not self.worlds:
                world_list.append(ListItem(Label("[!] No worlds found")))
                status = self.query_one("#status-message", Static)
                status.update("[!] No worlds found in CDDA folder")
            else:
                for world in self.worlds:
                    # Format: "World Name (size, last modified)"
                    if world.size_bytes is None:
                        world.size_bytes = get_directory_size(world.path)
                    size_mb = world.size_bytes / (1024 * 1024) if world.size_bytes else 0
                    world_list.append(ListItem(
                        Label(f"{world.name} ({size_mb:.1f}MB)")
                    ))

        except Exception as e:
            status = self.query_one("#status-message", Static)
            status.update(f"[ERROR] {e}")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses"""
        if event.button.id == "btn-backup":
            self.action_backup()
        elif event.button.id == "btn-cancel":
            self.action_cancel()

    def action_backup(self) -> None:
        """Perform backup of selected world"""
        world_list = self.query_one("#world-list", ListView)
        selected_index = world_list.index

        if selected_index is None or not self.worlds:
            return

        selected_world = self.worlds[selected_index]
        name_input = self.query_one("#backup-name-input", Input)
        optional_name = name_input.value.strip() if name_input.value else None

        status = self.query_one("#status-message", Static)
        status.update(f"[INFO] Backing up {selected_world.name}...")

        try:
            backup_file = self.backup_manager.create_backup(
                selected_world,
                custom_name=optional_name
            )
            status.update(f"[OK] Backup created: {backup_file.filename}")
            # Wait a moment before dismissing
            self.set_timer(2.0, lambda: self.dismiss(True))

        except Exception as e:
            status.update(f"[ERROR] {e}")

    def action_cancel(self) -> None:
        """Cancel and return to main menu"""
        self.dismiss(False)


class RestoreScreen(Screen):
    """Restore screen for selecting and restoring backups"""

    CSS = """
    RestoreScreen {
        align: center middle;
        background: #000000;
    }

    #restore-container {
        width: 80;
        height: auto;
        background: #000000;
        border: heavy #ff9900;
        padding: 1 2;
    }

    #restore-title {
        width: 100%;
        text-align: center;
        color: #ff9900;
        text-style: bold;
        padding: 0 0 1 0;
    }

    #backup-list {
        width: 100%;
        height: 15;
        background: #000000;
        border: solid #ff9900;
        padding: 0 1;
    }

    ListView > ListItem {
        background: #000000;
        color: #ff9900;
        padding: 0 1;
    }

    ListView > ListItem.--highlight {
        background: #ff9900;
        color: #000000;
        text-style: bold;
    }

    #button-container {
        width: 100%;
        height: auto;
        layout: horizontal;
        padding: 1 0 0 0;
    }

    .restore-button {
        width: 1fr;
        height: 3;
        background: #000000;
        color: #ff9900;
        border: solid #ff9900;
        margin: 0 1;
    }

    .restore-button:hover, .restore-button:focus {
        background: #ff9900;
        color: #000000;
        text-style: bold;
    }

    #status-message {
        width: 100%;
        text-align: center;
        color: #ff9900;
        padding: 1 0 0 0;
    }
    """

    BINDINGS = [
        ("escape", "cancel", "Cancel"),
        ("enter", "restore", "Restore"),
        ("delete", "delete_backup", "Delete"),
    ]

    def __init__(self, backup_manager):
        super().__init__()
        self.backup_manager = backup_manager
        self.backups = []

    def compose(self) -> ComposeResult:
        """Create restore screen widgets"""
        with Container(id="restore-container"):
            yield Static("═══ RESTORE WORLD ═══", id="restore-title")
            yield ListView(id="backup-list")

            with Container(id="button-container"):
                yield Button("[Enter] Restore", id="btn-restore", classes="restore-button")
                yield Button("[Del] Delete", id="btn-delete", classes="restore-button")
                yield Button("[ESC] Cancel", id="btn-cancel", classes="restore-button")

            yield Static("Use arrow keys to select backup", id="status-message")

    def on_mount(self) -> None:
        """Load backups when screen is mounted"""
        try:
            self.backups = self.backup_manager.list_backups()
            backup_list = self.query_one("#backup-list", ListView)

            if not self.backups:
                backup_list.append(ListItem(Label("[!] No backups found")))
                status = self.query_one("#status-message", Static)
                status.update("[!] No backups found")
            else:
                for backup in self.backups:
                    # Format: "World Name - YYYY-MM-DD HH:MM:SS (size)"
                    size_mb = backup.size_bytes / (1024 * 1024) if backup.size_bytes else 0
                    timestamp = backup.timestamp.strftime("%Y-%m-%d %H:%M:%S")
                    display_name = f"{backup.world_name} - {timestamp}"
                    if backup.custom_name:
                        display_name += f" [{backup.custom_name}]"
                    display_name += f" ({size_mb:.1f}MB)"
                    backup_list.append(ListItem(Label(display_name)))

        except Exception as e:
            status = self.query_one("#status-message", Static)
            status.update(f"[ERROR] {e}")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses"""
        if event.button.id == "btn-restore":
            self.action_restore()
        elif event.button.id == "btn-delete":
            self.action_delete_backup()
        elif event.button.id == "btn-cancel":
            self.action_cancel()

    def action_restore(self) -> None:
        """Restore selected backup"""
        backup_list = self.query_one("#backup-list", ListView)
        selected_index = backup_list.index

        if selected_index is None or not self.backups:
            return

        selected_backup = self.backups[selected_index]
        status = self.query_one("#status-message", Static)
        status.update(f"[INFO] Restoring {selected_backup.world_name}...")

        try:
            self.backup_manager.restore_backup(selected_backup)
            status.update(f"[OK] Restored: {selected_backup.world_name}")
            # Wait a moment before dismissing
            self.set_timer(2.0, lambda: self.dismiss(True))

        except Exception as e:
            status.update(f"[ERROR] {e}")

    def action_delete_backup(self) -> None:
        """Delete selected backup"""
        backup_list = self.query_one("#backup-list", ListView)
        selected_index = backup_list.index

        if selected_index is None or not self.backups:
            return

        selected_backup = self.backups[selected_index]
        status = self.query_one("#status-message", Static)

        try:
            self.backup_manager.delete_backup(selected_backup)
            status.update(f"[OK] Deleted: {selected_backup.filename}")

            # Remove from list
            self.backups.pop(selected_index)
            backup_list.clear()

            # Refresh list
            if not self.backups:
                backup_list.append(ListItem(Label("[!] No backups found")))
            else:
                for backup in self.backups:
                    size_mb = backup.size_bytes / (1024 * 1024) if backup.size_bytes else 0
                    timestamp = backup.timestamp.strftime("%Y-%m-%d %H:%M:%S")
                    display_name = f"{backup.world_name} - {timestamp}"
                    if backup.custom_name:
                        display_name += f" [{backup.custom_name}]"
                    display_name += f" ({size_mb:.1f}MB)"
                    backup_list.append(ListItem(Label(display_name)))

        except Exception as e:
            status.update(f"[ERROR] {e}")

    def action_cancel(self) -> None:
        """Cancel and return to main menu"""
        self.dismiss(False)
