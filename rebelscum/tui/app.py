"""Main TUI application for Rebel Scum"""

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Static

from ..core.backup import BackupManager
from ..core.config import ConfigManager


class RebelScumApp(App):
    """Rebel Scum TUI Application"""

    CSS = """
    Screen {
        align: center middle;
    }

    #logo {
        width: 100%;
        height: auto;
        content-align: center middle;
        text-align: center;
        padding: 1;
    }

    #menu-container {
        width: 60;
        height: auto;
        background: $panel;
        border: thick $primary;
        padding: 2;
    }

    .menu-button {
        width: 100%;
        margin: 1;
    }

    #status-bar {
        dock: bottom;
        height: 3;
        background: $panel;
        content-align: center middle;
        padding: 1;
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

        with Container():
            # ASCII Logo
            yield Static(self._get_logo(), id="logo")

            # Main menu
            with Vertical(id="menu-container"):
                yield Button("📦 Backup World", variant="primary", classes="menu-button", id="btn-backup")
                yield Button("♻️  Restore World", variant="success", classes="menu-button", id="btn-restore")
                yield Button("⚙️  Configuration", variant="default", classes="menu-button", id="btn-config")
                yield Button("❌ Exit", variant="error", classes="menu-button", id="btn-exit")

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
                self._update_status(f"⚠️  Config error: {error}")
            else:
                self._update_status("✓ Ready")

        except Exception as e:
            self._update_status(f"❌ Failed to load config: {e}")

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
        self._update_status("📦 Backup feature - Coming soon!")
        # TODO: Push backup screen

    def action_restore(self) -> None:
        """Show restore screen"""
        self._update_status("♻️  Restore feature - Coming soon!")
        # TODO: Push restore screen

    def action_config(self) -> None:
        """Show config screen"""
        self._update_status("⚙️  Config feature - Coming soon!")
        # TODO: Push config screen

    def _update_status(self, message: str) -> None:
        """Update status bar message"""
        status_bar = self.query_one("#status-bar", Static)
        status_bar.update(message)

    def _get_logo(self) -> str:
        """Get ASCII logo"""
        return """
   ██╗ ██╗    ██████╗ ███████╗██████╗ ███████╗██╗         ███████╗ ██████╗██╗   ██╗███╗   ███╗        ██╗ ██╗
  ██╔╝██╔╝    ██╔══██╗██╔════╝██╔══██╗██╔════╝██║         ██╔════╝██╔════╝██║   ██║████╗ ████║       ██╔╝██╔╝
 ██╔╝██╔╝     ██████╔╝█████╗  ██████╔╝█████╗  ██║         ███████╗██║     ██║   ██║██╔████╔██║      ██╔╝██╔╝
██╔╝██╔╝      ██╔══██╗██╔══╝  ██╔══██╗██╔══╝  ██║         ╚════██║██║     ██║   ██║██║╚██╔╝██║     ██╔╝██╔╝
╚═╝ ╚═╝       ██║  ██║███████╗██████╔╝███████╗███████╗    ███████║╚██████╗╚██████╔╝██║ ╚═╝ ██║    ██╔╝██╔╝
              ╚═╝  ╚═╝╚══════╝╚═════╝ ╚══════╝╚══════╝    ╚══════╝ ╚═════╝ ╚═════╝ ╚═╝     ╚═╝    ╚═╝ ╚═╝

                              *** The CDDA Save Scum Manager v2.0 ***
        """
