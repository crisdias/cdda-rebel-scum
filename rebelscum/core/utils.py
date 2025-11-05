"""Utility functions for Rebel Scum"""

import platform
import re
from datetime import datetime
from pathlib import Path
from typing import Optional


def make_filesystem_safe(name: str) -> str:
    """Sanitize a string to be safe for use in filenames

    Args:
        name: String to sanitize

    Returns:
        Sanitized string with only word characters, dots, and hyphens
    """
    return re.sub(r'[^\w.-]+', '-', name)


def extract_world_name(filename: str) -> Optional[str]:
    """Extract world name from backup filename

    Expected format: (worldname) YYYY-MM-DD-HH-MM-SS[-optional-name].zip

    Args:
        filename: Backup filename to parse

    Returns:
        World name if found, None otherwise
    """
    pattern = r"^\((.*?)\) \d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}"
    match = re.match(pattern, filename)
    return match.group(1) if match else None


def extract_backup_timestamp(filename: str) -> Optional[datetime]:
    """Extract timestamp from backup filename

    Expected format: (worldname) YYYY-MM-DD-HH-MM-SS[-optional-name].zip

    Args:
        filename: Backup filename to parse

    Returns:
        datetime object if found, None otherwise
    """
    pattern = r"\(.*?\) (\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2})"
    match = re.search(pattern, filename)
    if match:
        try:
            return datetime.strptime(match.group(1), "%Y-%m-%d-%H-%M-%S")
        except ValueError:
            return None
    return None


def extract_custom_name(filename: str) -> Optional[str]:
    """Extract optional custom name from backup filename

    Expected format: (worldname) YYYY-MM-DD-HH-MM-SS[-optional-name].zip

    Args:
        filename: Backup filename to parse

    Returns:
        Custom name if found, None otherwise
    """
    # Remove .zip extension first
    name_without_ext = filename.rsplit('.zip', 1)[0] if filename.endswith('.zip') else filename

    # Pattern to match everything after the timestamp
    pattern = r"\(.*?\) \d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}-(.+)$"
    match = re.search(pattern, name_without_ext)
    return match.group(1) if match else None


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format

    Args:
        size_bytes: Size in bytes

    Returns:
        Formatted string (e.g., "1.5 MB", "234 KB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"


def format_timestamp(dt: datetime, relative: bool = False) -> str:
    """Format datetime for display

    Args:
        dt: datetime object to format
        relative: If True, show relative time (e.g., "2 hours ago")

    Returns:
        Formatted string
    """
    if relative:
        now = datetime.now()
        diff = now - dt

        if diff.days > 0:
            if diff.days == 1:
                return "1 day ago"
            elif diff.days < 7:
                return f"{diff.days} days ago"
            elif diff.days < 30:
                weeks = diff.days // 7
                return f"{weeks} week{'s' if weeks > 1 else ''} ago"
            elif diff.days < 365:
                months = diff.days // 30
                return f"{months} month{'s' if months > 1 else ''} ago"
            else:
                years = diff.days // 365
                return f"{years} year{'s' if years > 1 else ''} ago"

        hours = diff.seconds // 3600
        if hours > 0:
            return f"{hours} hour{'s' if hours > 1 else ''} ago"

        minutes = diff.seconds // 60
        if minutes > 0:
            return f"{minutes} minute{'s' if minutes > 1 else ''} ago"

        return "just now"

    return dt.strftime("%Y-%m-%d %H:%M:%S")


def is_valid_accessible_directory(path: Path) -> bool:
    """Check if a path is a valid, accessible directory.

    This function is platform-aware and will reject Windows drive paths
    (C:/, D:/, etc.) on non-Windows systems to prevent creation of
    spurious relative directories.

    Args:
        path: Path to check

    Returns:
        True if path is valid and accessible, False otherwise
    """
    # Check for Windows drive letter patterns (C:/, D:/, etc.)
    # on non-Windows systems
    if platform.system() != 'Windows':
        path_str = str(path)
        # Match Windows drive letter pattern: X:/ or X:\
        if re.match(r'^[A-Za-z]:[/\\]', path_str):
            return False

    try:
        # Check if path exists AND is accessible (can list directory)
        if not path.exists() or not path.is_dir():
            return False

        # Verify the resolved path is not relative (catching weird edge cases)
        resolved = path.resolve()
        # On Linux, Windows paths get resolved to weird relative paths
        # Check if it got resolved to current directory + the path
        if platform.system() != 'Windows' and ':' in str(resolved):
            return False

        # Try to access the directory to verify it's readable
        list(path.iterdir())
        return True
    except (OSError, PermissionError):
        return False


def get_directory_size(path: Path) -> int:
    """Calculate total size of a directory and all its contents

    Args:
        path: Path to directory

    Returns:
        Total size in bytes
    """
    total = 0
    try:
        for entry in path.rglob('*'):
            if entry.is_file():
                total += entry.stat().st_size
    except (OSError, PermissionError):
        pass
    return total
