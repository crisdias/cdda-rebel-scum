"""Main TUI application for Rebel Scum"""

import sys
from pathlib import Path
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Static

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

    #menu-separator {
        width: 100%;
        text-align: center;
        color: #ff9900;
        height: 1;
        padding: 0;
        margin: 0;
    }

    .menu-item {
        width: 100%;
        height: 1;
        background: #000000;
        color: #ff9900;
        border: none;
        text-align: left;
        padding: 0 2;
        margin: 0;
    }

    .menu-item:hover {
        background: #ff9900;
        color: #000000;
        text-style: bold;
    }

    .menu-item:focus {
        background: #ff9900;
        color: #000000;
        text-style: bold;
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
        ("b", "backup", "Backup"),
        ("r", "restore", "Restore"),
        ("c", "config", "Config"),
    ]

    TITLE = "Rebel Scum - CDDA Save Manager v2.0"

    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.config = None
        self.backup_manager = None

    def compose(self) -> ComposeResult:
        """Create child widgets for the app"""
        yield Header()

        with Container(id="main-container"):
            # ASCII Logo
            yield Static(self._get_logo(), id="logo")

            # Main menu
            with Vertical(id="menu-container"):
                yield Static("═══ MAIN MENU ═══", id="menu-title")
                yield Button("[B] Backup World", classes="menu-item", id="btn-backup")
                yield Button("[R] Restore World", classes="menu-item", id="btn-restore")
                yield Button("[C] Configuration", classes="menu-item", id="btn-config")
                yield Static("─────────────────────", id="menu-separator")
                yield Button("[Q] Exit", classes="menu-item", id="btn-exit")

        # Status bar
        yield Static("Ready", id="status-bar")
        yield Footer()

    def on_mount(self) -> None:
        """Called when app is mounted"""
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

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press events"""
        button_id = event.button.id

        if button_id == "btn-backup":
            self.action_backup()
        elif button_id == "btn-restore":
            self.action_restore()
        elif button_id == "btn-config":
            self.action_config()
        elif button_id == "btn-exit":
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

    def _update_status(self, message: str) -> None:
        """Update status bar message"""
        status_bar = self.query_one("#status-bar", Static)
        status_bar.update(message)

    def _get_logo(self) -> str:
        """Get ASCII logo from logo.py file (80 columns fixed width)"""
        return get_logo_text()
