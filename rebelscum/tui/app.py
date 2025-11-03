"""Main TUI application for Rebel Scum"""

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Static

from ..core.backup import BackupManager
from ..core.config import ConfigManager


class RebelScumApp(App):
    """Rebel Scum TUI Application"""

    # Vintage/retro color scheme (CDDA-inspired)
    # Using shades of green on black for that terminal feel
    COLORS = {
        "primary": "#00ff00",      # Bright green
        "secondary": "#00cc00",    # Medium green
        "accent": "#009900",       # Dark green
        "warning": "#ffff00",      # Yellow
        "error": "#ff0000",        # Red
        "background": "#000000",   # Black
        "surface": "#0a0a0a",      # Almost black
        "text": "#00cc00",         # Green text
    }

    CSS = """
    Screen {
        align: center middle;
        background: $surface;
    }

    #main-container {
        width: 100%;
        height: 100%;
        align: center middle;
    }

    #logo {
        width: auto;
        height: auto;
        content-align: center middle;
        text-align: center;
        padding: 0 1;
        margin-bottom: 1;
        color: $text;
    }

    #menu-container {
        width: auto;
        min-width: 50;
        max-width: 70;
        height: auto;
        background: $surface;
        border: heavy $accent;
        padding: 1 2;
    }

    #menu-title {
        width: 100%;
        text-align: center;
        color: #00ff00;
        text-style: bold;
        padding: 0 0 1 0;
    }

    #menu-separator {
        width: 100%;
        text-align: center;
        color: #00cc00;
        height: 1;
        padding: 0;
        margin: 0;
    }

    .menu-item {
        width: 100%;
        height: 1;
        background: #0a0a0a;
        color: #00cc00;
        border: none;
        text-align: left;
        padding: 0 2;
        margin: 0;
    }

    .menu-item:hover {
        background: #00ff00;
        color: #000000;
        text-style: bold;
    }

    .menu-item:focus {
        background: #00ff00;
        color: #000000;
        text-style: bold;
    }

    #status-bar {
        dock: bottom;
        height: 1;
        background: #009900;
        color: #00ff00;
        content-align: center middle;
        padding: 0 1;
        text-align: center;
        text-style: bold;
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
        # Update logo based on terminal size
        self._update_logo_size()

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

    def on_resize(self) -> None:
        """Called when terminal is resized"""
        self._update_logo_size()

    def _update_logo_size(self) -> None:
        """Update logo based on terminal width"""
        try:
            logo_widget = self.query_one("#logo", Static)
            terminal_width = self.size.width

            # Choose logo size based on terminal width
            if terminal_width >= 120:
                logo_widget.update(self._get_logo_large())
            elif terminal_width >= 80:
                logo_widget.update(self._get_logo_medium())
            else:
                logo_widget.update(self._get_logo_small())
        except:
            pass  # Widget might not exist yet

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
        """Get default logo (medium size)"""
        return self._get_logo_medium()

    def _get_logo_large(self) -> str:
        """Get full ASCII logo for wide terminals (120+ cols)"""
        return """
╔═══════════════════════════════════════════════════════════════════════════════╗
║                                                                               ║
║   ██████╗ ███████╗██████╗ ███████╗██╗          ███████╗ ██████╗██╗   ██╗███╗ ║
║   ██╔══██╗██╔════╝██╔══██╗██╔════╝██║          ██╔════╝██╔════╝██║   ██║████║ ║
║   ██████╔╝█████╗  ██████╔╝█████╗  ██║          ███████╗██║     ██║   ██║██╔█║ ║
║   ██╔══██╗██╔══╝  ██╔══██╗██╔══╝  ██║          ╚════██║██║     ██║   ██║██║╚║ ║
║   ██║  ██║███████╗██████╔╝███████╗███████╗     ███████║╚██████╗╚██████╔╝██║ ║ ║
║   ╚═╝  ╚═╝╚══════╝╚═════╝ ╚══════╝╚══════╝     ╚══════╝ ╚═════╝ ╚═════╝ ╚═╝ ╚ ║
║                                                                               ║
║                    The CDDA Save Scum Manager - Version 2.0                  ║
║                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
        """

    def _get_logo_medium(self) -> str:
        """Get medium ASCII logo for standard terminals (80+ cols)"""
        return """
╔═══════════════════════════════════════════════════════╗
║                                                       ║
║          R E B E L   S C U M   v2.0                   ║
║                                                       ║
║          CDDA Save Scum Manager                       ║
║                                                       ║
╚═══════════════════════════════════════════════════════╝
        """

    def _get_logo_small(self) -> str:
        """Get compact logo for narrow terminals (<80 cols)"""
        return """
╔═══════════════════════════╗
║   REBEL SCUM v2.0         ║
║   CDDA Save Manager       ║
╚═══════════════════════════╝
        """
