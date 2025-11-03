"""Command-line interface entry point for Rebel Scum"""

import argparse
import sys
from pathlib import Path

from . import __version__
from .tui.app import RebelScumApp


def main() -> int:
    """Main entry point for Rebel Scum

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    parser = argparse.ArgumentParser(
        prog="rebelscum",
        description="Rebel Scum - A savegame manager for Cataclysm: Dark Days Ahead",
        epilog="For more information, visit: https://github.com/your-repo/rebel-scum"
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"Rebel Scum v{__version__}"
    )

    parser.add_argument(
        "--config",
        type=Path,
        metavar="PATH",
        help="Use alternate config file (default: ~/.rebelscum/config.yml)"
    )

    parser.add_argument(
        "--legacy",
        action="store_true",
        help="Run legacy v1.0 CLI interface"
    )

    args = parser.parse_args()

    # Legacy mode - run v1.0 CLI
    if args.legacy:
        try:
            # Add legacy directory to path
            legacy_dir = Path(__file__).parent.parent / "legacy"
            sys.path.insert(0, str(legacy_dir))

            # Import and run legacy main
            import rebelscum as legacy_main
            return 0

        except Exception as e:
            print(f"Error running legacy mode: {e}", file=sys.stderr)
            return 1

    # Run TUI application
    try:
        app = RebelScumApp()

        # Use custom config if provided
        if args.config:
            from .core.config import ConfigManager
            app.config_manager = ConfigManager(args.config)

        app.run()
        return 0

    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        return 130

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
