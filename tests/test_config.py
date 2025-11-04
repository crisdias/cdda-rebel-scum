"""Unit tests for rebelscum.core.config"""

from pathlib import Path

import pytest

from rebelscum.core.config import ConfigManager
from rebelscum.core.models import AppConfig


class TestConfigManager:
    """Tests for ConfigManager class"""

    def test_init_default_path(self):
        """Test initialization with default config path"""
        manager = ConfigManager()
        assert manager.config_path == ConfigManager.DEFAULT_CONFIG_FILE

    def test_init_custom_path(self, tmp_path):
        """Test initialization with custom config path"""
        custom_path = tmp_path / "custom_config.yml"
        manager = ConfigManager(custom_path)
        assert manager.config_path == custom_path

    def test_config_exists_false(self, tmp_path):
        """Test config_exists when config doesn't exist"""
        custom_path = tmp_path / "config.yml"
        manager = ConfigManager(custom_path)
        assert manager.config_exists is False

    def test_config_exists_true(self, tmp_path):
        """Test config_exists when config exists"""
        custom_path = tmp_path / "config.yml"
        custom_path.write_text("backupfolder: /tmp\ncddafolder: /tmp\n")
        manager = ConfigManager(custom_path)
        assert manager.config_exists is True

    def test_config_dir_property(self, tmp_path):
        """Test config_dir property"""
        custom_path = tmp_path / "subdir" / "config.yml"
        manager = ConfigManager(custom_path)
        assert manager.config_dir == tmp_path / "subdir"


class TestConfigLoad:
    """Tests for ConfigManager.load method"""

    def test_load_creates_default_config(self, tmp_path):
        """Test that load creates default config if none exists"""
        custom_path = tmp_path / "config.yml"
        manager = ConfigManager(custom_path)

        config = manager.load()

        assert config.backup_folder == ConfigManager.DEFAULT_BACKUP_FOLDER
        assert config.cdda_folder == ConfigManager.DEFAULT_CDDA_FOLDER
        assert custom_path.exists()

    def test_load_existing_config(self, tmp_path):
        """Test loading existing config file"""
        custom_path = tmp_path / "config.yml"
        backup_dir = tmp_path / "backups"
        cdda_dir = tmp_path / "cdda"

        # Create directories
        backup_dir.mkdir()
        cdda_dir.mkdir()

        # Write config
        custom_path.write_text(
            f"backupfolder: {backup_dir}\n"
            f"cddafolder: {cdda_dir}\n"
        )

        manager = ConfigManager(custom_path)
        config = manager.load()

        assert config.backup_folder == backup_dir
        assert config.cdda_folder == cdda_dir

    def test_load_empty_config_raises_error(self, tmp_path):
        """Test that loading empty config raises ValueError"""
        custom_path = tmp_path / "config.yml"
        custom_path.write_text("")

        manager = ConfigManager(custom_path)

        with pytest.raises(ValueError, match="Config file is empty"):
            manager.load()

    def test_load_invalid_yaml_raises_error(self, tmp_path):
        """Test that loading invalid YAML raises ValueError"""
        custom_path = tmp_path / "config.yml"
        custom_path.write_text("invalid: yaml: content: [[[")

        manager = ConfigManager(custom_path)

        with pytest.raises(ValueError, match="Failed to load config"):
            manager.load()


class TestConfigSave:
    """Tests for ConfigManager.save method"""

    def test_save_creates_directory(self, tmp_path):
        """Test that save creates config directory if needed"""
        custom_path = tmp_path / "subdir" / "config.yml"
        manager = ConfigManager(custom_path)

        backup_dir = tmp_path / "backups"
        cdda_dir = tmp_path / "cdda"
        config = AppConfig(backup_folder=backup_dir, cdda_folder=cdda_dir)

        manager.save(config)

        assert custom_path.parent.exists()
        assert custom_path.exists()

    def test_save_writes_correct_data(self, tmp_path):
        """Test that save writes correct data to file"""
        custom_path = tmp_path / "config.yml"
        manager = ConfigManager(custom_path)

        backup_dir = tmp_path / "backups"
        cdda_dir = tmp_path / "cdda"
        config = AppConfig(backup_folder=backup_dir, cdda_folder=cdda_dir)

        manager.save(config)

        # Read back and verify
        content = custom_path.read_text()
        assert str(backup_dir) in content
        assert str(cdda_dir) in content

    def test_save_overwrites_existing(self, tmp_path):
        """Test that save overwrites existing config"""
        custom_path = tmp_path / "config.yml"
        custom_path.write_text("old: data\n")

        manager = ConfigManager(custom_path)

        backup_dir = tmp_path / "backups"
        cdda_dir = tmp_path / "cdda"
        config = AppConfig(backup_folder=backup_dir, cdda_folder=cdda_dir)

        manager.save(config)

        content = custom_path.read_text()
        assert "old: data" not in content
        assert str(backup_dir) in content


class TestConfigUpdatePaths:
    """Tests for ConfigManager.update_paths method"""

    def test_update_backup_folder(self, tmp_path):
        """Test updating only backup folder"""
        custom_path = tmp_path / "config.yml"
        manager = ConfigManager(custom_path)

        # Create initial config
        old_backup = tmp_path / "old_backup"
        old_cdda = tmp_path / "cdda"
        old_backup.mkdir()
        old_cdda.mkdir()

        manager.save(AppConfig(backup_folder=old_backup, cdda_folder=old_cdda))

        # Update backup folder
        new_backup = tmp_path / "new_backup"
        new_backup.mkdir()

        updated_config = manager.update_paths(backup_folder=new_backup)

        assert updated_config.backup_folder == new_backup
        assert updated_config.cdda_folder == old_cdda

    def test_update_cdda_folder(self, tmp_path):
        """Test updating only CDDA folder"""
        custom_path = tmp_path / "config.yml"
        manager = ConfigManager(custom_path)

        # Create initial config
        old_backup = tmp_path / "backup"
        old_cdda = tmp_path / "old_cdda"
        old_backup.mkdir()
        old_cdda.mkdir()

        manager.save(AppConfig(backup_folder=old_backup, cdda_folder=old_cdda))

        # Update CDDA folder
        new_cdda = tmp_path / "new_cdda"
        new_cdda.mkdir()

        updated_config = manager.update_paths(cdda_folder=new_cdda)

        assert updated_config.backup_folder == old_backup
        assert updated_config.cdda_folder == new_cdda

    def test_update_both_paths(self, tmp_path):
        """Test updating both paths"""
        custom_path = tmp_path / "config.yml"
        manager = ConfigManager(custom_path)

        # Create initial config
        old_backup = tmp_path / "old_backup"
        old_cdda = tmp_path / "old_cdda"
        old_backup.mkdir()
        old_cdda.mkdir()

        manager.save(AppConfig(backup_folder=old_backup, cdda_folder=old_cdda))

        # Update both
        new_backup = tmp_path / "new_backup"
        new_cdda = tmp_path / "new_cdda"
        new_backup.mkdir()
        new_cdda.mkdir()

        updated_config = manager.update_paths(
            backup_folder=new_backup,
            cdda_folder=new_cdda
        )

        assert updated_config.backup_folder == new_backup
        assert updated_config.cdda_folder == new_cdda

    def test_update_invalid_path_raises_error(self, tmp_path):
        """Test that updating with invalid path raises ValueError"""
        custom_path = tmp_path / "config.yml"
        manager = ConfigManager(custom_path)

        # Create initial config
        old_backup = tmp_path / "backup"
        old_cdda = tmp_path / "cdda"
        old_backup.mkdir()
        old_cdda.mkdir()

        manager.save(AppConfig(backup_folder=old_backup, cdda_folder=old_cdda))

        # Try to update with non-existent CDDA folder
        nonexistent = tmp_path / "nonexistent"

        with pytest.raises(ValueError, match="does not exist"):
            manager.update_paths(cdda_folder=nonexistent)
