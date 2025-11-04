"""TUI Screens for Rebel Scum"""

import os
import platform
import string
from pathlib import Path
from typing import Optional
from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen, ModalScreen
from textual.widgets import Button, Checkbox, DirectoryTree, Input, Label, ListView, ListItem, Static
from textual.widgets._tree import TreeNode

from ..core.utils import get_directory_size, is_valid_accessible_directory


def get_available_drives():
    """Get list of available drives on Windows, or root on Unix"""
    if platform.system() == "Windows":
        drives = []
        for letter in string.ascii_uppercase:
            drive = f"{letter}:\\"
            if os.path.exists(drive):
                drives.append(drive)
        return drives
    else:
        return ["/"]


def can_write_to_directory(path: Path) -> tuple[bool, str]:
    """Check if user has write permission to directory

    Returns:
        tuple: (success: bool, error_message: str)
    """
    if not path.exists():
        return False, "Directory does not exist"

    if not path.is_dir():
        return False, "Path is not a directory"

    # Try to create a temporary file to test write permission
    test_file = path / ".rebelscum_write_test"
    try:
        test_file.touch()
        test_file.unlink()
        return True, ""
    except (OSError, PermissionError) as e:
        return False, f"No write permission: {str(e)}"


class FilteredDirectoryTree(DirectoryTree):
    """DirectoryTree that shows only directories, with My PC root on Windows"""

    def __init__(self, *args, show_hidden: bool = False, initial_path: Optional[Path] = None, **kwargs):
        self.show_hidden = show_hidden
        self.is_windows = platform.system() == "Windows"
        self._initial_path = initial_path
        self._expansion_queue = []  # Queue of paths to expand
        self._expanding = False

        # On Windows, use a virtual "My PC" root
        if self.is_windows:
            root_path = "My PC"
        else:
            root_path = "/"

        super().__init__(root_path, *args, **kwargs)

        # Build expansion queue if we have an initial path
        if self._initial_path and self._initial_path.exists():
            # Build path from root to target
            current = self._initial_path
            while current.parent != current:
                self._expansion_queue.insert(0, str(current))
                current = current.parent
            if not self.is_windows:
                self._expansion_queue.insert(0, "/")

    def on_mount(self) -> None:
        """Expand tree to initial path after mounting"""
        super().on_mount()
        # Start expanding root
        if self.root and not self.root.is_expanded:
            self.root.expand()
            self._expanding = True

    def on_tree_node_expanded(self, event) -> None:
        """Handle node expansion - continue expanding path if in queue"""
        if not self._expanding or not self._expansion_queue:
            return

        # Get the expanded node's path
        if not hasattr(event.node.data, 'path'):
            return

        expanded_path = str(event.node.data.path)

        # Find next path in queue to expand
        for i, target_path in enumerate(self._expansion_queue):
            # Check if this expanded node contains the next target
            try:
                target_resolved = str(Path(target_path).resolve())
                expanded_resolved = str(Path(expanded_path).resolve())

                # If expanded path matches or is parent of target
                if target_resolved.startswith(expanded_resolved):
                    # Find the child node to expand next
                    for child in event.node.children:
                        if hasattr(child.data, 'path'):
                            child_path = str(Path(child.data.path).resolve())
                            if child_path == target_resolved:
                                # Found the next node to expand
                                if i == len(self._expansion_queue) - 1:
                                    # Last item - select it
                                    self.select_node(child)
                                    self.move_cursor(child)
                                    self._expanding = False
                                    self._expansion_queue = []
                                else:
                                    # Expand this child
                                    if not child.is_expanded:
                                        child.expand()
                                return
            except Exception:
                continue

    def load_directory(self, node: TreeNode) -> None:
        """Load directory contents - override to handle My PC virtual root"""
        # Handle virtual "My PC" root on Windows
        if self.is_windows and str(node.data.path) == "My PC":
            drives = get_available_drives()
            for drive in drives:
                node.add(drive, data={"path": drive})
            return

        # Normal directory loading
        super().load_directory(node)

    def filter_paths(self, paths):
        """Filter to show only directories, optionally hide hidden ones"""
        filtered = []
        for path in paths:
            path_obj = Path(path)
            # Only include directories
            if not path_obj.is_dir():
                continue
            # Filter hidden directories if needed
            if not self.show_hidden and path_obj.name.startswith('.'):
                continue
            filtered.append(path)
        return filtered

    def render_label(self, node, base_style, style):
        """Render directory labels"""
        if node._label is None:
            # Handle virtual "My PC" root
            if self.is_windows and str(node.data.path) == "My PC":
                node._label = "My PC"
            else:
                path = Path(str(node.data.path))
                # Show drive letters nicely on Windows
                if self.is_windows and len(str(path)) <= 3:  # e.g., "C:\"
                    node._label = str(path)
                else:
                    node._label = path.name or str(path)

        return super().render_label(node, base_style, style)


class DirectoryBrowserModal(ModalScreen):
    """Modal screen for browsing and selecting directories"""

    CSS = """
    DirectoryBrowserModal {
        align: center middle;
    }

    #browser-container {
        width: 76;
        height: 30;
        background: #000000;
        border: heavy #ff9900;
        padding: 1 2;
    }

    #browser-title {
        width: 100%;
        text-align: center;
        color: #ff9900;
        text-style: bold;
        padding: 0 0 1 0;
    }

    #dir-tree {
        width: 100%;
        height: 12;
        background: #000000;
        border: solid #ff9900;
        padding: 0 1;
    }

    FilteredDirectoryTree {
        background: #000000;
        color: #ff9900;
    }

    FilteredDirectoryTree > .directory-tree--folder {
        color: #ff9900;
    }

    FilteredDirectoryTree > .directory-tree--file {
        color: #ff9900;
        opacity: 0.5;
    }

    FilteredDirectoryTree > .directory-tree--cursor {
        background: #ff9900;
        color: #000000;
    }

    #current-path {
        width: 100%;
        color: #ff9900;
        padding: 0;
        text-align: center;
    }

    #checkbox-container {
        width: 100%;
        height: auto;
        padding: 1 0 0 0;
    }

    #show-hidden-checkbox {
        color: #ff9900;
        background: #000000;
    }

    Checkbox {
        color: #ff9900;
        background: #000000;
    }

    Checkbox:focus {
        color: #000000;
        background: #ff9900;
    }

    #browser-button-container {
        width: 100%;
        height: auto;
        layout: horizontal;
        padding: 0;
    }

    .browser-button {
        width: 1fr;
        height: 3;
        background: #000000;
        color: #ff9900;
        border: solid #ff9900;
        margin: 0 1;
    }

    .browser-button:hover, .browser-button:focus {
        background: #ff9900;
        color: #000000;
    }

    .browser-button-primary {
        text-style: bold;
    }
    """

    BINDINGS = [
        ("escape", "cancel", "Cancel"),
        ("o", "ok", "OK"),
    ]

    def __init__(self, initial_path: Optional[Path] = None):
        super().__init__()
        # If initial_path doesn't exist or is not accessible, fall back to home directory
        if initial_path and is_valid_accessible_directory(initial_path):
            self.initial_path = initial_path
        else:
            self.initial_path = Path.home()
        self.selected_path = self.initial_path

    def compose(self) -> ComposeResult:
        """Create directory browser widgets"""
        # Ensure the path exists and is accessible before creating the tree
        safe_path = self.initial_path if is_valid_accessible_directory(self.initial_path) else Path.home()

        with Container(id="browser-container"):
            yield Static("═══ SELECT DIRECTORY ═══", id="browser-title")
            yield FilteredDirectoryTree(
                id="dir-tree",
                show_hidden=False,
                initial_path=safe_path
            )
            yield Static(f"Current: {safe_path}", id="current-path")

            with Container(id="checkbox-container"):
                yield Checkbox("Show hidden folders", id="show-hidden-checkbox", value=False)

            with Container(id="browser-button-container"):
                yield Button("[O] OK", id="btn-ok", classes="browser-button browser-button-primary")
                yield Button("[ESC] Cancel", id="btn-cancel", classes="browser-button")

    def on_mount(self) -> None:
        """Focus the directory tree when mounted"""
        tree = self.query_one("#dir-tree", FilteredDirectoryTree)
        tree.focus()

    def on_directory_tree_directory_selected(self, event: DirectoryTree.DirectorySelected) -> None:
        """Update current path when directory is selected"""
        # Ignore "My PC" virtual root selection
        if str(event.path) == "My PC":
            current_path = self.query_one("#current-path", Static)
            current_path.update("Current: [Select a drive or folder]")
            return

        current_path_widget = self.query_one("#current-path", Static)
        current_path_widget.update(f"Current: {event.path}")
        self.selected_path = Path(event.path)

    async def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        """Handle checkbox state change - reload tree with new filter setting"""
        if event.checkbox.id == "show-hidden-checkbox":
            # Get current selected path before removing tree
            tree = self.query_one("#dir-tree", FilteredDirectoryTree)
            current_path = self.selected_path

            # Remove old tree and wait for it to be fully removed
            await tree.remove()

            # Create new tree with updated show_hidden setting
            new_tree = FilteredDirectoryTree(
                id="dir-tree",
                show_hidden=event.value,
                initial_path=current_path
            )

            # Insert new tree in the right position (after title, before current-path)
            container = self.query_one("#browser-container")
            title = self.query_one("#browser-title")
            await container.mount(new_tree, after=title)

            # Focus the new tree
            new_tree.focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses"""
        if event.button.id == "btn-ok":
            self.action_ok()
        elif event.button.id == "btn-cancel":
            self.action_cancel()

    def action_ok(self) -> None:
        """Confirm selection and dismiss - validate write permission first"""
        # Check if selected path is valid (not "My PC")
        if str(self.selected_path) == "My PC" or not self.selected_path.exists():
            current_path = self.query_one("#current-path", Static)
            current_path.update("[ERROR] Please select a valid directory")
            return

        # Validate write permission
        can_write, error_msg = can_write_to_directory(self.selected_path)
        if not can_write:
            current_path = self.query_one("#current-path", Static)
            current_path.update(f"[ERROR] {error_msg}")
            return

        # All validations passed
        self.dismiss(self.selected_path)

    def action_cancel(self) -> None:
        """Cancel and return None"""
        self.dismiss(None)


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

    .input-row {
        width: 100%;
        height: auto;
        layout: horizontal;
    }

    .config-input {
        width: 4fr;
        background: #000000;
        color: #ff9900;
        border: solid #ff9900;
        padding: 0 1;
    }

    .config-input:focus {
        border: double #ff9900;
    }

    .browse-button {
        width: 1fr;
        height: 3;
        background: #000000;
        color: #ff9900;
        border: solid #ff9900;
        margin-left: 1;
    }

    .browse-button:hover, .browse-button:focus {
        background: #ff9900;
        color: #000000;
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
            with Horizontal(classes="input-row"):
                yield Input(
                    str(self.current_config.cdda_folder),
                    placeholder="/path/to/cdda/save",
                    id="input-cdda",
                    classes="config-input"
                )
                yield Button("Browse...", id="btn-browse-cdda", classes="browse-button")

            yield Label("Backup Folder:", classes="config-label")
            with Horizontal(classes="input-row"):
                yield Input(
                    str(self.current_config.backup_folder),
                    placeholder="/path/to/backups",
                    id="input-backup",
                    classes="config-input"
                )
                yield Button("Browse...", id="btn-browse-backup", classes="browse-button")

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
        elif event.button.id == "btn-browse-cdda":
            self._browse_directory("cdda")
        elif event.button.id == "btn-browse-backup":
            self._browse_directory("backup")

    def _browse_directory(self, field_type: str) -> None:
        """Open directory browser for the specified field"""
        # Get current path from input
        if field_type == "cdda":
            input_widget = self.query_one("#input-cdda", Input)
        else:
            input_widget = self.query_one("#input-backup", Input)

        current_path = Path(input_widget.value) if input_widget.value else None

        # Validate path - if invalid or inaccessible, use home directory
        if not current_path or not is_valid_accessible_directory(current_path):
            current_path = Path.home()

        def handle_selection(selected_path: Optional[Path]) -> None:
            """Handle directory selection from browser"""
            if selected_path:
                input_widget.value = str(selected_path)
                input_widget.focus()

        self.app.push_screen(DirectoryBrowserModal(current_path), handle_selection)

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
            # Wait a moment before dismissing with success=True
            def dismiss_after_delay():
                self.dismiss(True)
            self.set_timer(2.0, dismiss_after_delay)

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
            # Wait a moment before dismissing with success=True
            def dismiss_after_delay():
                self.dismiss(True)
            self.set_timer(2.0, dismiss_after_delay)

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
