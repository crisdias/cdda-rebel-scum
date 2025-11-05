# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Rebel Scum is a multiplatform savegame manager for Cataclysm: Dark Days Ahead (CDDA) and its forks written in Python 3. It allows users to backup and restore game saves by compressing world folders into timestamped ZIP files.

### Version 2.0 Migration (TUI)

**Current Status**: 🚧 Active development on branch `v2.0-tui`

The project is being migrated to use a Terminal User Interface (TUI) with Textual framework. **All migration progress is tracked in [TODO-2-0.md](TODO-2-0.md)**.

**Key Changes in v2.0**:
- Modern TUI with mouse and keyboard support using Textual
- Vintage/retro amber monochrome terminal aesthetic (#ff9900 on black)
- Fixed 80-column width interface with no margins
- Dynamic logo loading from [logo.py](logo.py) for easy customization
- Refactored architecture: separate core business logic from UI
- v1.0 CLI code preserved in [legacy/](legacy/) directory
- New structure: `rebelscum/core/` (logic) + `rebelscum/tui/` (interface)

**If resuming v2.0 development**: Check [TODO-2-0.md](TODO-2-0.md) for current phase and next steps.

## Development Commands

### Setup
```bash
# Create and activate virtual environment (located in .venv/)
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or .venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt
```

### Run the application

**v2.0 (TUI)**:
```bash
python rebelscum.py              # Run TUI application
python rebelscum.py --version    # Show version
python rebelscum.py --legacy     # Run v1.0 CLI

# Development mode with hot reload
textual run --dev rebelscum/cli.py
```

**v1.0 (Legacy CLI)**:
```bash
python legacy/rebelscum.py
```

### Build executable (Windows)
```bash
compile.bat
```
Or manually:
```bash
pyinstaller --onefile --clean --noconfirm --name rebelscum --paths .venv\Lib\site-packages --hidden-import ruamel.yaml --hidden-import textual rebelscum.py
```

## Architecture

### v2.0 Architecture (In Development)

**Package Structure**:
- `rebelscum/` - Main package
  - `rebelscum/core/` - Business logic (config, backup operations, utils)
  - `rebelscum/tui/` - Textual TUI (app, screens, widgets)
  - `rebelscum/cli.py` - Entry point with argument parsing
- `legacy/` - v1.0 CLI code (original implementation)

See [TODO-2-0.md](TODO-2-0.md) for detailed migration plan.

### v1.0 Architecture (Legacy)

All v1.0 code is in [legacy/](legacy/) directory:

- [legacy/rebelscum.py](legacy/rebelscum.py) - Main application entry point that:
  - Creates/loads config from `~/.rebelscum/config.yml`
  - Scans CDDA save folder for world directories
  - Prompts user for save or restore operation
  - Orchestrates backup/restore workflow

- [legacy/steps.py](legacy/steps.py) - User interaction and archive operations:
  - `prompt_option()` - Interactive menu selection
  - `get_operation()` - Save/Restore operation selection
  - `save_to_zip()` - Compress world folder to ZIP with progress bar
  - `restore_from_zip()` - Extract ZIP and replace existing world
  - `find_worlds_in_folder()` - Parse backup filenames to list available worlds
  - `find_backups_for_world()` - List all backups for a specific world

- [legacy/utils.py](legacy/utils.py) - Helper utilities:
  - `make_filesystem_safe()` - Sanitize user input for filenames
  - `extract_world_name()` - Parse world name from backup filename pattern `(worldname) YYYY-MM-DD-HH-MM-SS[-optional-name].zip`

- [legacy/logo.py](legacy/logo.py) - ASCII logo display

### Configuration
The application uses a YAML config file at `~/.rebelscum/config.yml`:
```yaml
backupfolder: /path/to/backups
cddafolder: /path/to/cdda/save
```
On first run, creates default Windows paths that must be edited for your system.

### Backup Naming Convention
Backups follow the pattern: `(worldname) YYYY-MM-DD-HH-MM-SS[-optional-name].zip`
- World name extracted via regex in [legacy/utils.py:26](legacy/utils.py#L26)
- Timestamp ensures chronological sorting
- Optional user-provided name appended after timestamp

### Key Dependencies

**v2.0**:
- `textual` - Modern TUI framework with mouse/keyboard support
- `ruamel.yaml` - YAML config file handling
- `zipfile` - Archive creation/extraction with `ZIP_DEFLATED` compression

**v1.0 (legacy)**:
- `ruamel.yaml` - YAML config file handling (must be explicitly included in PyInstaller builds)
- `tqdm` - Progress bars during ZIP operations
- `zipfile` - Archive creation/extraction with `ZIP_DEFLATED` compression

## Important Implementation Details

**v1.0 (Legacy)**:
- World folders are sorted by modification time (most recent first) in [legacy/rebelscum.py:35-37](legacy/rebelscum.py#L35-L37)
- Restore operation completely deletes existing world folder before extraction in [legacy/steps.py:60-64](legacy/steps.py#L60-L64)
- File counting happens before backup to show accurate progress in [legacy/steps.py:41-45](legacy/steps.py#L41-L45)
- Default option (pressing Enter) defaults to "Save" operation and selects first item in lists

**v2.0 (In Development)**:
- Pure amber monochrome color scheme (#ff9900 on #000000 black background)
- All UI elements use amber color consistently: Header, Footer, Menu items, Status bar, Logo
- Fixed 80-column width interface - no responsive design, no margins around logo
- Logo is dynamically imported from [logo.py](logo.py) via `get_logo_text()` function
- ASCII-only interface - no emojis, uses brackets like [OK], [!], [ERROR], [INFO] for status messages
- **Directory Browser Features**:
  - Full filesystem tree view starting from root ("My PC" on Windows with all drives, "/" on Unix)
  - Shows only directories (no files)
  - Optional hidden folder visibility via checkbox
  - Auto-expands tree to show initial/current directory path
  - Write permission validation before accepting selection
  - Rejects invalid selections like "My PC" virtual root
  - Implementation in [rebelscum/tui/screens.py:52-141](rebelscum/tui/screens.py#L52-L141) (FilteredDirectoryTree)
  - Write validation via `can_write_to_directory()` helper in [rebelscum/tui/screens.py:30-49](rebelscum/tui/screens.py#L30-L49)
- See [TODO-2-0.md](TODO-2-0.md) for migration progress and implementation plan
