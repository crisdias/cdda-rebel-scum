"""Backup operations for Rebel Scum"""

import os
import shutil
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

from .models import AppConfig, Backup, World
from .utils import (
    extract_backup_timestamp,
    extract_custom_name,
    extract_world_name,
    get_directory_size,
    is_valid_accessible_directory,
    make_filesystem_safe,
)


class BackupManager:
    """Manages backup and restore operations for CDDA worlds"""

    def __init__(self, config: AppConfig):
        """Initialize backup manager

        Args:
            config: Application configuration
        """
        self.config = config

    def list_worlds(self) -> list[World]:
        """List all worlds in CDDA save folder

        Returns:
            List of World objects sorted by last modified (newest first)
        """
        if not is_valid_accessible_directory(self.config.cdda_folder):
            return []

        worlds = []
        try:
            for entry in self.config.cdda_folder.iterdir():
                if entry.is_dir():
                    stat = entry.stat()
                    world = World(
                        name=entry.name,
                        path=entry,
                        last_modified=datetime.fromtimestamp(stat.st_mtime)
                    )
                    worlds.append(world)
        except (OSError, PermissionError):
            return []

        # Sort by modification time, newest first
        worlds.sort(key=lambda w: w.last_modified, reverse=True)
        return worlds

    def list_backups(self, world_name: Optional[str] = None) -> list[Backup]:
        """List all backups, optionally filtered by world

        Args:
            world_name: If provided, only return backups for this world

        Returns:
            List of Backup objects sorted by timestamp (newest first)
        """
        if not is_valid_accessible_directory(self.config.backup_folder):
            return []

        backups = []
        try:
            for entry in self.config.backup_folder.iterdir():
                if entry.is_file() and entry.suffix == '.zip':
                    backup = self._parse_backup_file(entry)
                    if backup:
                        if world_name is None or backup.world_name == world_name:
                            backups.append(backup)
        except (OSError, PermissionError):
            return []

        # Sort by timestamp, newest first
        backups.sort(key=lambda b: b.timestamp, reverse=True)
        return backups

    def create_backup(
        self,
        world: World,
        custom_name: Optional[str] = None,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> Backup:
        """Create a backup of a world

        Args:
            world: World to backup
            custom_name: Optional custom name for the backup
            progress_callback: Optional callback(current, total, message) for progress updates

        Returns:
            Created Backup object

        Raises:
            FileNotFoundError: If world path doesn't exist
            IOError: If backup creation fails
        """
        if not world.path.exists():
            raise FileNotFoundError(f"World path does not exist: {world.path}")

        # Generate backup filename
        timestamp = datetime.now()
        timestamp_str = timestamp.strftime("%Y-%m-%d-%H-%M-%S")

        custom_suffix = ""
        if custom_name:
            safe_name = make_filesystem_safe(custom_name)
            custom_suffix = f"-{safe_name}"

        filename = f"({world.name}) {timestamp_str}{custom_suffix}.zip"
        backup_path = self.config.backup_folder / filename

        # Ensure backup folder exists
        self.config.backup_folder.mkdir(parents=True, exist_ok=True)

        # Count total files for progress
        file_list = []
        if progress_callback:
            progress_callback(0, 0, "Scanning files...")

        for root, dirs, files in os.walk(world.path):
            for file in files:
                file_list.append((root, file))

        total_files = len(file_list)

        if progress_callback:
            progress_callback(0, total_files, f"Backing up {total_files} files...")

        # Create ZIP
        try:
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                for idx, (root, file) in enumerate(file_list):
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, world.path)

                    try:
                        zf.write(file_path, arcname)
                    except (OSError, PermissionError) as e:
                        # Skip files that can't be read, but continue
                        if progress_callback:
                            progress_callback(idx + 1, total_files, f"Warning: Skipped {file}: {e}")
                        continue

                    if progress_callback and (idx + 1) % 10 == 0:  # Update every 10 files
                        progress_callback(idx + 1, total_files, f"Added {arcname}")

            if progress_callback:
                progress_callback(total_files, total_files, "Backup complete!")

            # Create and return Backup object
            return Backup(
                filename=filename,
                path=backup_path,
                world_name=world.name,
                timestamp=timestamp,
                size_bytes=backup_path.stat().st_size,
                custom_name=custom_name
            )

        except Exception as e:
            # Clean up partial backup on failure
            if backup_path.exists():
                backup_path.unlink()
            raise IOError(f"Failed to create backup: {e}")

    def restore_backup(
        self,
        backup: Backup,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> None:
        """Restore a backup to CDDA save folder

        WARNING: This completely deletes the existing world folder!

        Args:
            backup: Backup to restore
            progress_callback: Optional callback(current, total, message) for progress updates

        Raises:
            FileNotFoundError: If backup file doesn't exist
            IOError: If restore fails
        """
        if not backup.path.exists():
            raise FileNotFoundError(f"Backup file does not exist: {backup.path}")

        target_path = self.config.cdda_folder / backup.world_name

        # Delete existing world folder if it exists
        if target_path.exists():
            if progress_callback:
                progress_callback(0, 0, "Deleting existing world...")

            try:
                shutil.rmtree(target_path)
            except Exception as e:
                raise IOError(f"Failed to delete existing world: {e}")

        # Ensure target directory exists
        target_path.mkdir(parents=True, exist_ok=True)

        # Extract backup
        try:
            with zipfile.ZipFile(backup.path, 'r') as zf:
                file_list = zf.namelist()
                total_files = len(file_list)

                if progress_callback:
                    progress_callback(0, total_files, f"Extracting {total_files} files...")

                for idx, file in enumerate(file_list):
                    zf.extract(file, target_path)

                    if progress_callback and (idx + 1) % 10 == 0:  # Update every 10 files
                        progress_callback(idx + 1, total_files, f"Extracted {file}")

                if progress_callback:
                    progress_callback(total_files, total_files, "Restore complete!")

        except Exception as e:
            raise IOError(f"Failed to restore backup: {e}")

    def delete_backup(self, backup: Backup) -> None:
        """Delete a backup file

        Args:
            backup: Backup to delete

        Raises:
            FileNotFoundError: If backup file doesn't exist
            IOError: If deletion fails
        """
        if not backup.path.exists():
            raise FileNotFoundError(f"Backup file does not exist: {backup.path}")

        try:
            backup.path.unlink()
        except Exception as e:
            raise IOError(f"Failed to delete backup: {e}")

    def get_world_by_name(self, name: str) -> Optional[World]:
        """Get a world by name

        Args:
            name: World name

        Returns:
            World object if found, None otherwise
        """
        worlds = self.list_worlds()
        for world in worlds:
            if world.name == name:
                return world
        return None

    def _parse_backup_file(self, path: Path) -> Optional[Backup]:
        """Parse a backup file and create Backup object

        Args:
            path: Path to backup ZIP file

        Returns:
            Backup object if valid, None otherwise
        """
        filename = path.name
        world_name = extract_world_name(filename)

        if not world_name:
            return None

        timestamp = extract_backup_timestamp(filename)
        if not timestamp:
            return None

        custom_name = extract_custom_name(filename)

        try:
            size_bytes = path.stat().st_size
        except OSError:
            return None

        return Backup(
            filename=filename,
            path=path,
            world_name=world_name,
            timestamp=timestamp,
            size_bytes=size_bytes,
            custom_name=custom_name
        )
