# Development Guide - Rebel Scum v2.0

This app is multi-platform: Linux, Mac and Windows.

## Setup Development Environment

```bash
# Clone and enter project
cd cdda-rebel-scum

# Checkout v2.0 branch
git checkout v2.0-tui

# Create/activate virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

## Running the Application

### TUI Mode (v2.0)
```bash
# Run with default config
python rebelscum.py

# Run with custom config
python rebelscum.py --config /path/to/config.yml

# Show version
python rebelscum.py --version
```

### Development Mode (with hot reload)
```bash
# Install textual dev tools
pip install textual-dev

# Run with dev console
textual console  # In one terminal
textual run --dev rebelscum/cli.py  # In another terminal
```

### Legacy Mode (v1.0 CLI)
```bash
# Run legacy CLI interface
python rebelscum.py --legacy

# Or run directly
python legacy/rebelscum.py
```

## Project Structure

```
cdda-rebel-scum/
├── rebelscum/              # Main package (v2.0)
│   ├── __init__.py
│   ├── cli.py             # CLI entry point
│   ├── core/              # Business logic
│   │   ├── backup.py      # Backup/restore operations
│   │   ├── config.py      # Configuration management
│   │   ├── models.py      # Data classes
│   │   └── utils.py       # Utility functions
│   └── tui/               # Terminal UI
│       ├── app.py         # Main TUI app
│       ├── screens.py     # TUI screens (TODO)
│       └── widgets.py     # Custom widgets (TODO)
├── legacy/                # v1.0 code
│   ├── rebelscum.py
│   ├── steps.py
│   ├── utils.py
│   └── logo.py
├── rebelscum.py           # Entry point wrapper
├── requirements.txt       # Dependencies
├── TODO-2-0.md           # Migration checklist
└── CLAUDE.md             # AI assistant guide
```

## Testing

### Manual Testing
```bash
# Test core functionality
python -m pytest tests/  # When tests are created

# Test TUI interactively
python rebelscum.py
```

### What to Test
- [ ] Config creation/loading (~/.rebelscum/config.yml)
- [ ] World listing from CDDA folder
- [ ] Backup creation with progress
- [ ] Backup listing
- [ ] Restore with confirmation
- [ ] Config editing via TUI
- [ ] Legacy mode compatibility

## Development Workflow

1. **Check current status**: See [TODO-2-0.md](TODO-2-0.md) for migration progress
2. **Make changes**: Edit files in `rebelscum/` package
3. **Test locally**: Run with `python rebelscum.py`
4. **Commit**: Use descriptive commits
5. **Update TODO**: Mark completed tasks in TODO-2-0.md

## Common Tasks

### Add a New TUI Screen
1. Create screen class in `rebelscum/tui/screens.py`
2. Import in `rebelscum/tui/app.py`
3. Add navigation action in app
4. Update TODO-2-0.md

### Add a New Core Feature
1. Add method to appropriate manager (`BackupManager`, `ConfigManager`)
2. Add tests (when test suite exists)
3. Expose in TUI if needed
4. Update TODO-2-0.md

### Debug TUI Layout
```bash
# Use textual console for live inspection
textual console
textual run --dev rebelscum/cli.py

# In the console, you can inspect widgets, CSS, etc.
```

## Style Guide

- **Type hints**: Use for all function signatures
- **Docstrings**: Google style for classes and public methods
- **Imports**: Group stdlib, third-party, local (separated by blank lines)
- **Line length**: Max 100 chars
- **Naming**:
  - Classes: `PascalCase`
  - Functions/methods: `snake_case`
  - Constants: `UPPER_SNAKE_CASE`

## Useful Textual Resources

- [Textual Documentation](https://textual.textualize.io/)
- [Textual Examples](https://github.com/Textualize/textual/tree/main/examples)
- [Textual Discord](https://discord.gg/Enf6Z3qhVr)

## Troubleshooting

### "Module not found" errors
```bash
# Make sure you're in venv
source .venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### TUI not displaying correctly
```bash
# Check terminal compatibility
echo $TERM

# Try different terminal (kitty, alacritty, Windows Terminal recommended)
```

### Config errors
```bash
# Delete and recreate config
rm -rf ~/.rebelscum
python rebelscum.py  # Will create default config
```

## Next Steps

See [TODO-2-0.md](TODO-2-0.md) Phase 3 for TUI implementation tasks:
- Backup screen with world selection
- Restore screen with backup browser
- Config editing screen
- Progress indicators
- Confirmation dialogs
