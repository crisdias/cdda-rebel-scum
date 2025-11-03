#!/usr/bin/env python3
"""
Rebel Scum v2.0 - TUI Entry Point

This is a compatibility wrapper that launches the new TUI application.
For the legacy v1.0 CLI, use: python rebelscum.py --legacy
Or run directly: python legacy/rebelscum.py
"""

import sys
from rebelscum.cli import main

if __name__ == "__main__":
    sys.exit(main())
