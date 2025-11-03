"""Configuration management for Rebel Scum"""

import os
from pathlib import Path
from typing import Optional

import ruamel.yaml

from .models import AppConfig


class ConfigManager:
    """Manages application configuration

    Configuration is stored in YAML format at ~/.rebelscum/config.yml
    """

    DEFAULT_CONFIG_DIR = Path.home() / ".rebelscum"
    DEFAULT_CONFIG_FILE = DEFAULT_CONFIG_DIR / "config.yml"

    # Default paths (Windows-style, user should edit)
    DEFAULT_BACKUP_FOLDER = Path("G:/Meu Drive/_game_backups/cddawin-rebelscum")
    DEFAULT_CDDA_FOLDER = Path("C:/games/CDDA/cddaxp/save")

    def __init__(self, config_path: Optional[Path] = None):
        """Initialize configuration manager

        Args:
            config_path: Optional custom path to config file.
                        If None, uses default (~/.rebelscum/config.yml)
        """
        self.config_path = config_path or self.DEFAULT_CONFIG_FILE
        self.yaml = ruamel.yaml.YAML()
        self.yaml.default_flow_style = False

    def load(self) -> AppConfig:
        """Load configuration from file

        If config file doesn't exist, creates it with default values.

        Returns:
            AppConfig object

        Raises:
            ValueError: If config file is invalid
        """
        if not self.config_path.exists():
            return self._create_default_config()

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                data = self.yaml.load(f)

            if not data:
                raise ValueError("Config file is empty")

            backup_folder = Path(data.get('backupfolder', self.DEFAULT_BACKUP_FOLDER))
            cdda_folder = Path(data.get('cddafolder', self.DEFAULT_CDDA_FOLDER))

            return AppConfig(
                backup_folder=backup_folder,
                cdda_folder=cdda_folder
            )

        except Exception as e:
            raise ValueError(f"Failed to load config from {self.config_path}: {e}")

    def save(self, config: AppConfig) -> None:
        """Save configuration to file

        Args:
            config: AppConfig object to save

        Raises:
            IOError: If file cannot be written
        """
        # Ensure config directory exists
        self.config_path.parent.mkdir(parents=True, exist_ok=True)

        data = {
            'backupfolder': str(config.backup_folder),
            'cddafolder': str(config.cdda_folder)
        }

        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                self.yaml.dump(data, f)
        except Exception as e:
            raise IOError(f"Failed to save config to {self.config_path}: {e}")

    def _create_default_config(self) -> AppConfig:
        """Create default configuration file

        Returns:
            AppConfig with default values
        """
        config = AppConfig(
            backup_folder=self.DEFAULT_BACKUP_FOLDER,
            cdda_folder=self.DEFAULT_CDDA_FOLDER
        )

        # Save default config
        self.save(config)

        return config

    def update_paths(self, backup_folder: Optional[Path] = None,
                     cdda_folder: Optional[Path] = None) -> AppConfig:
        """Update configuration paths

        Args:
            backup_folder: New backup folder path (optional)
            cdda_folder: New CDDA folder path (optional)

        Returns:
            Updated AppConfig

        Raises:
            ValueError: If validation fails
        """
        current_config = self.load()

        new_config = AppConfig(
            backup_folder=backup_folder if backup_folder else current_config.backup_folder,
            cdda_folder=cdda_folder if cdda_folder else current_config.cdda_folder
        )

        # Validate before saving
        is_valid, error_msg = new_config.validate()
        if not is_valid:
            raise ValueError(error_msg)

        self.save(new_config)
        return new_config

    @property
    def config_exists(self) -> bool:
        """Check if config file exists"""
        return self.config_path.exists()

    @property
    def config_dir(self) -> Path:
        """Get config directory path"""
        return self.config_path.parent
