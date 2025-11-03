"""Main TUI application for Rebel Scum"""

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Static

from ..core.backup import BackupManager
from ..core.config import ConfigManager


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
        self._update_status("[INFO] Backup feature - Coming soon!")
        # TODO: Push backup screen

    def action_restore(self) -> None:
        """Show restore screen"""
        self._update_status("[INFO] Restore feature - Coming soon!")
        # TODO: Push restore screen

    def action_config(self) -> None:
        """Show config screen"""
        self._update_status("[INFO] Config feature - Coming soon!")
        # TODO: Push config screen

    def _update_status(self, message: str) -> None:
        """Update status bar message"""
        status_bar = self.query_one("#status-bar", Static)
        status_bar.update(message)

    def _get_logo(self) -> str:
        """Get ASCII logo (80 columns fixed width)"""
        return """██████╗ ███████╗██████╗ ███████╗██╗       ███████╗ ██████╗██╗   ██╗███╗   ███╗
██╔══██╗██╔════╝██╔══██╗██╔════╝██║       ██╔════╝██╔════╝██║   ██║████╗ ████║
██████╔╝█████╗  ██████╔╝█████╗  ██║       ███████╗██║     ██║   ██║██╔████╔██║
██╔══██╗██╔══╝  ██╔══██╗██╔══╝  ██║       ╚════██║██║     ██║   ██║██║╚██╔╝██║
██║  ██║███████╗██████╔╝███████╗███████╗  ███████║╚██████╗╚██████╔╝██║ ╚═╝ ██║
╚═╝  ╚═╝╚══════╝╚═════╝ ╚══════╝╚══════╝  ╚══════╝ ╚═════╝ ╚═════╝ ╚═╝     ╚═╝
                    *** The CDDA save scum manager 2.0 ***"""
