"""Data models for Rebel Scum"""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional


@dataclass
class AppConfig:
    """Application configuration

    Attributes:
        backup_folder: Path to store backup ZIP files
        cdda_folder: Path to CDDA save directory
    """
    backup_folder: Path
    cdda_folder: Path

    def validate(self) -> tuple[bool, Optional[str]]:
        """Validate configuration paths

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.cdda_folder.exists():
            return False, f"CDDA folder does not exist: {self.cdda_folder}"

        if not self.cdda_folder.is_dir():
            return False, f"CDDA folder is not a directory: {self.cdda_folder}"

        # Backup folder can be created if it doesn't exist
        if not self.backup_folder.exists():
            try:
                self.backup_folder.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                return False, f"Cannot create backup folder: {e}"

        return True, None


@dataclass
class World:
    """Represents a CDDA world/save

    Attributes:
        name: World name (folder name)
        path: Full path to world folder
        last_modified: Last modification timestamp
        size_bytes: Total size in bytes (optional, computed lazily)
    """
    name: str
    path: Path
    last_modified: datetime
    size_bytes: Optional[int] = None

    @property
    def display_name(self) -> str:
        """Human-readable world name"""
        return self.name

    def __str__(self) -> str:
        return f"{self.name} (modified: {self.last_modified.strftime('%Y-%m-%d %H:%M')})"


@dataclass
class Backup:
    """Represents a backup ZIP file

    Attributes:
        filename: Backup filename (e.g., "(worldname) 2024-01-01-12-00-00.zip")
        path: Full path to backup ZIP
        world_name: Extracted world name
        timestamp: Backup creation timestamp
        size_bytes: File size in bytes
        custom_name: Optional custom name from filename
    """
    filename: str
    path: Path
    world_name: str
    timestamp: datetime
    size_bytes: int
    custom_name: Optional[str] = None

    @property
    def display_name(self) -> str:
        """Human-readable backup name"""
        time_str = self.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        if self.custom_name:
            return f"{time_str} - {self.custom_name}"
        return time_str

    def __str__(self) -> str:
        return f"{self.world_name}: {self.display_name}"
