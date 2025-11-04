"""Main TUI application for Rebel Scum"""

import sys
from pathlib import Path
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Footer, Header, Label, ListView, ListItem, Static
from textual.message import Message

from ..core.backup import BackupManager
from ..core.config import ConfigManager
from .screens import BackupScreen, ConfigScreen, RestoreScreen

# Import logo from root logo.py file
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
try:
    from logo import get_logo_text
except ImportError:
    # Fallback if logo.py doesn't exist or doesn't have get_logo_text
    def get_logo_text():
        return "REBEL SCUM v2.0"


class RebelScumApp(App):
    """Rebel Scum TUI Application"""

    # Vintage/retro color scheme (Amber monochrome terminal)
    # Single amber color on black for authentic retro terminal feel
    AMBER = "#ff9900"
    BLACK = "#000000"

    CSS = """
    * {
        color: #ff9900;
    }

    Screen {
        align: center middle;
        background: #000000;
    }

    #main-container {
        width: 80;
        height: 100%;
        align: center middle;
    }

    #logo {
        width: 80;
        height: auto;
        text-align: left;
        padding: 0;
        margin: 0;
        color: #ff9900;
    }

    #menu-container {
        width: 80;
        height: auto;
        background: #000000;
        border: heavy #ff9900;
        padding: 1 2;
    }

    #menu-title {
        width: 100%;
        text-align: center;
        color: #ff9900;
        text-style: bold;
        padding: 0 0 1 0;
    }

    #menu-list {
        width: 100%;
        height: auto;
        background: #000000;
        border: none;
        padding: 0;
    }



    /* Separator item - dimmed and not highlighted */
    #menu-list > ListItem.separator {
        color: #ff9900;
        opacity: 0.5;
    }

    #menu-list > ListItem.separator.--highlight {
        background: #000000;
        color: #ff9900;
        text-style: none;
        opacity: 0.5;
    }

    #status-bar {
        dock: bottom;
        height: 1;
        background: #000000;
        color: #ff9900;
        content-align: center middle;
        padding: 0 1;
        text-align: center;
        text-style: bold;
    }

    Header {
        background: #000000;
        color: #ff9900;
    }

    Footer {
        background: #000000;
        color: #ff9900;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit", priority=True),
        Binding("b", "backup", "Backup"),
        Binding("r", "restore", "Restore"),
        Binding("c", "config", "Config"),
        Binding("enter", "select_menu", "Select", show=False),
        Binding("space", "select_menu", "Select", show=False),
    ]

    TITLE = "Rebel Scum - CDDA Save Manager v2.0"

    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.config = None
        self.backup_manager = None
        self.original_labels = {}

    def compose(self) -> ComposeResult:
        """Create child widgets for the app"""
        yield Header()

        with Container(id="main-container"):
            # ASCII Logo
            yield Static(self._get_logo(), id="logo")

            # Main menu
            with Vertical(id="menu-container"):
                yield Static("═══ MAIN MENU ═══", id="menu-title")
                # Menu list with arrow key navigation (populated in on_mount)
                yield ListView(id="menu-list")

        # Status bar
        yield Static("Ready", id="status-bar")
        yield Footer()

    def on_mount(self) -> None:
        """Called when app is mounted."""
        # Populate menu list
        menu_list = self.query_one("#menu-list", ListView)
        
        items = [
            "[B] Backup World",
            "[R] Restore World",
            "[C] Configuration",
            "─────────────────────",
            "[Q] Exit"
        ]
        for i, text in enumerate(items):
            list_item = ListItem(Label(text), id=f"item_{i}")
            if text == "─────────────────────":
                list_item.add_class("separator")
                list_item.disabled = True # Disable separator
            menu_list.append(list_item)
            self.original_labels[f"item_{i}"] = text

        # Select the first item
        menu_list.index = 0

        # Load configuration
        try:
            self.config = self.config_manager.load()
            self.backup_manager = BackupManager(self.config)

            # Validate config
            is_valid, error = self.config.validate()
            if not is_valid:
                self._update_status(f"[!] Config error: {error}")
            else:
                self._update_status("[OK] Ready")

        except Exception as e:
            self._update_status(f"[ERROR] Failed to load config: {e}")

    def on_list_view_highlighted(self, event: ListView.Highlighted) -> None:
        """Called when a list item is highlighted."""
        def style_highlight():
            # Reset style of all items
            for item in self.query(ListItem):
                if item.id is None:
                    continue

                if item.has_class("separator"):
                    continue

                label = item.query_one(Label)
                # Prepend two spaces for unselected items
                label.update("  " + self.original_labels[item.id])
                item.styles.background = self.BLACK
                item.styles.color = self.AMBER
                label.styles.background = self.BLACK
                label.styles.color = self.AMBER

            # Style the highlighted item
            if event.item and not event.item.has_class("separator"):
                if event.item.id is None:
                    return
                label = event.item.query_one(Label)
                # Prepend arrow and apply bold style using markup
                label.update("[bold]▶ " + self.original_labels[event.item.id] + "[/bold]")
                event.item.styles.background = self.BLACK # Keep background black
                event.item.styles.color = self.AMBER # Keep text amber
                label.styles.background = self.BLACK # Keep background black
                label.styles.color = self.AMBER # Keep text amber

        self.call_later(style_highlight)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        """Called when a list item is selected (Enter pressed on ListView)."""
        # Only handle menu-list selections
        if event.list_view.id == "menu-list":
            self.action_select_menu()

    def action_select_menu(self) -> None:
        """Handle menu selection with Enter/Space"""
        menu_list = self.query_one("#menu-list", ListView)
        selected_index = menu_list.index

        if selected_index is None:
            return

        # Get the selected item by index
        selected_item = None
        for i, item in enumerate(menu_list.children):
            if i == selected_index:
                selected_item = item
                break

        if selected_item is None or selected_item.has_class("separator"):
            return

        # Map item IDs to actions
        item_id = selected_item.id
        if item_id == "item_0":  # Backup World
            self.action_backup()
        elif item_id == "item_1":  # Restore World
            self.action_restore()
        elif item_id == "item_2":  # Configuration
            self.action_config()
        elif item_id == "item_4":  # Exit
            self.action_quit()

    def action_backup(self) -> None:
        """Show backup screen"""
        if not self.backup_manager:
            self._update_status("[!] Config not loaded")
            return

        def handle_backup_result(success: bool) -> None:
            if success:
                self._update_status("[OK] Backup completed")
            else:
                self._update_status("[INFO] Backup cancelled")

        self.push_screen(BackupScreen(self.backup_manager), handle_backup_result)

    def action_restore(self) -> None:
        """Show restore screen"""
        if not self.backup_manager:
            self._update_status("[!] Config not loaded")
            return

        def handle_restore_result(success: bool) -> None:
            if success:
                self._update_status("[OK] Restore completed")
            else:
                self._update_status("[INFO] Restore cancelled")

        self.push_screen(RestoreScreen(self.backup_manager), handle_restore_result)

    def action_config(self) -> None:
        """Show config screen"""
        if not self.config:
            self._update_status("[!] Config not loaded")
            return

        def handle_config_result(success: bool) -> None:
            if success:
                # Reload config after saving
                self.config = self.config_manager.load()
                self.backup_manager = BackupManager(self.config)
                self._update_status("[OK] Configuration saved")
            else:
                self._update_status("[INFO] Configuration cancelled")

        self.push_screen(ConfigScreen(self.config_manager, self.config), handle_config_result)

    def action_quit(self) -> None:
        """Quit the application"""
        self.exit()

    def _update_status(self, message: str) -> None:
        """Update status bar message"""
        status_bar = self.query_one("#status-bar", Static)
        status_bar.update(message)

    def _get_logo(self) -> str:
        """Get ASCII logo from logo.py file (80 columns fixed width)"""
        return get_logo_text()
