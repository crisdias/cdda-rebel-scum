"""Unit tests for rebelscum.core.backup"""

import zipfile
from datetime import datetime
from pathlib import Path

import pytest

from rebelscum.core.backup import BackupManager
from rebelscum.core.models import AppConfig, Backup, World


@pytest.fixture
def test_config(tmp_path):
    """Create a test configuration with temporary directories"""
    backup_folder = tmp_path / "backups"
    cdda_folder = tmp_path / "cdda"

    backup_folder.mkdir()
    cdda_folder.mkdir()

    return AppConfig(backup_folder=backup_folder, cdda_folder=cdda_folder)


@pytest.fixture
def backup_manager(test_config):
    """Create a BackupManager instance with test config"""
    return BackupManager(test_config)


@pytest.fixture
def sample_world(test_config):
    """Create a sample world directory"""
    world_path = test_config.cdda_folder / "TestWorld"
    world_path.mkdir()

    # Create some test files
    (world_path / "file1.txt").write_text("content1")
    (world_path / "file2.txt").write_text("content2")

    subdir = world_path / "subdir"
    subdir.mkdir()
    (subdir / "file3.txt").write_text("content3")

    return World(
        name="TestWorld",
        path=world_path,
        last_modified=datetime.now()
    )


class TestBackupManagerInit:
    """Tests for BackupManager initialization"""

    def test_init_stores_config(self, test_config):
        """Test that initialization stores config"""
        manager = BackupManager(test_config)
        assert manager.config == test_config


class TestListWorlds:
    """Tests for BackupManager.list_worlds method"""

    def test_list_empty_directory(self, backup_manager):
        """Test listing worlds in empty directory"""
        worlds = backup_manager.list_worlds()
        assert worlds == []

    def test_list_single_world(self, backup_manager, test_config):
        """Test listing single world"""
        world_path = test_config.cdda_folder / "MyWorld"
        world_path.mkdir()

        worlds = backup_manager.list_worlds()

        assert len(worlds) == 1
        assert worlds[0].name == "MyWorld"
        assert worlds[0].path == world_path

    def test_list_multiple_worlds(self, backup_manager, test_config):
        """Test listing multiple worlds"""
        world1 = test_config.cdda_folder / "World1"
        world2 = test_config.cdda_folder / "World2"
        world3 = test_config.cdda_folder / "World3"

        world1.mkdir()
        world2.mkdir()
        world3.mkdir()

        worlds = backup_manager.list_worlds()

        assert len(worlds) == 3
        world_names = {w.name for w in worlds}
        assert world_names == {"World1", "World2", "World3"}

    def test_list_worlds_sorted_by_modified(self, backup_manager, test_config):
        """Test that worlds are sorted by modification time (newest first)"""
        import time

        world1 = test_config.cdda_folder / "OldWorld"
        world1.mkdir()
        time.sleep(0.01)

        world2 = test_config.cdda_folder / "NewWorld"
        world2.mkdir()

        worlds = backup_manager.list_worlds()

        assert len(worlds) == 2
        assert worlds[0].name == "NewWorld"  # Newest first
        assert worlds[1].name == "OldWorld"

    def test_list_worlds_ignores_files(self, backup_manager, test_config):
        """Test that files in CDDA folder are ignored"""
        world_dir = test_config.cdda_folder / "MyWorld"
        world_dir.mkdir()

        # Create a file (should be ignored)
        (test_config.cdda_folder / "somefile.txt").write_text("test")

        worlds = backup_manager.list_worlds()

        assert len(worlds) == 1
        assert worlds[0].name == "MyWorld"

    def test_list_worlds_invalid_folder(self, test_config):
        """Test listing worlds with invalid folder"""
        # Make cdda_folder point to non-existent path
        test_config.cdda_folder = Path("/nonexistent/path")
        manager = BackupManager(test_config)

        worlds = manager.list_worlds()
        assert worlds == []


class TestListBackups:
    """Tests for BackupManager.list_backups method"""

    def test_list_empty_backup_folder(self, backup_manager):
        """Test listing backups in empty folder"""
        backups = backup_manager.list_backups()
        assert backups == []

    def test_list_single_backup(self, backup_manager, test_config):
        """Test listing single backup"""
        backup_file = test_config.backup_folder / "(MyWorld) 2024-01-15-14-30-45.zip"
        backup_file.write_text("fake zip content")

        backups = backup_manager.list_backups()

        assert len(backups) == 1
        assert backups[0].world_name == "MyWorld"
        assert backups[0].filename == backup_file.name

    def test_list_multiple_backups(self, backup_manager, test_config):
        """Test listing multiple backups"""
        backup1 = test_config.backup_folder / "(World1) 2024-01-15-14-30-45.zip"
        backup2 = test_config.backup_folder / "(World2) 2024-01-16-10-20-30.zip"
        backup3 = test_config.backup_folder / "(World1) 2024-01-17-09-15-00.zip"

        backup1.write_text("fake zip")
        backup2.write_text("fake zip")
        backup3.write_text("fake zip")

        backups = backup_manager.list_backups()

        assert len(backups) == 3

    def test_list_backups_filtered_by_world(self, backup_manager, test_config):
        """Test filtering backups by world name"""
        backup1 = test_config.backup_folder / "(World1) 2024-01-15-14-30-45.zip"
        backup2 = test_config.backup_folder / "(World2) 2024-01-16-10-20-30.zip"
        backup3 = test_config.backup_folder / "(World1) 2024-01-17-09-15-00.zip"

        backup1.write_text("fake zip")
        backup2.write_text("fake zip")
        backup3.write_text("fake zip")

        backups = backup_manager.list_backups(world_name="World1")

        assert len(backups) == 2
        assert all(b.world_name == "World1" for b in backups)

    def test_list_backups_sorted_by_timestamp(self, backup_manager, test_config):
        """Test that backups are sorted by timestamp (newest first)"""
        backup1 = test_config.backup_folder / "(MyWorld) 2024-01-15-14-30-45.zip"
        backup2 = test_config.backup_folder / "(MyWorld) 2024-01-20-10-20-30.zip"
        backup3 = test_config.backup_folder / "(MyWorld) 2024-01-10-09-15-00.zip"

        backup1.write_text("fake zip")
        backup2.write_text("fake zip")
        backup3.write_text("fake zip")

        backups = backup_manager.list_backups()

        assert len(backups) == 3
        assert backups[0].timestamp > backups[1].timestamp
        assert backups[1].timestamp > backups[2].timestamp

    def test_list_backups_ignores_invalid_files(self, backup_manager, test_config):
        """Test that invalid backup files are ignored"""
        valid_backup = test_config.backup_folder / "(MyWorld) 2024-01-15-14-30-45.zip"
        invalid_backup = test_config.backup_folder / "invalid-backup.zip"
        text_file = test_config.backup_folder / "readme.txt"

        valid_backup.write_text("fake zip")
        invalid_backup.write_text("fake zip")
        text_file.write_text("some text")

        backups = backup_manager.list_backups()

        assert len(backups) == 1
        assert backups[0].world_name == "MyWorld"


class TestCreateBackup:
    """Tests for BackupManager.create_backup method"""

    def test_create_basic_backup(self, backup_manager, sample_world, test_config):
        """Test creating basic backup"""
        backup = backup_manager.create_backup(sample_world)

        assert backup.world_name == "TestWorld"
        assert backup.path.exists()
        assert backup.path.suffix == ".zip"
        assert "(TestWorld)" in backup.filename

        # Verify ZIP contents
        with zipfile.ZipFile(backup.path, 'r') as zf:
            files = zf.namelist()
            assert "file1.txt" in files
            assert "file2.txt" in files
            assert "subdir/file3.txt" in files

    def test_create_backup_with_custom_name(self, backup_manager, sample_world):
        """Test creating backup with custom name"""
        backup = backup_manager.create_backup(sample_world, custom_name="before-boss")

        assert backup.custom_name == "before-boss"
        assert "before-boss" in backup.filename

    def test_create_backup_nonexistent_world(self, backup_manager, test_config):
        """Test creating backup of non-existent world raises error"""
        fake_world = World(
            name="NonExistent",
            path=test_config.cdda_folder / "NonExistent",
            last_modified=datetime.now()
        )

        with pytest.raises(FileNotFoundError):
            backup_manager.create_backup(fake_world)

    def test_create_backup_progress_callback(self, backup_manager, sample_world):
        """Test that progress callback is called"""
        progress_calls = []

        def progress_callback(current, total, message):
            progress_calls.append((current, total, message))

        backup_manager.create_backup(sample_world, progress_callback=progress_callback)

        assert len(progress_calls) > 0
        assert "Scanning files" in progress_calls[0][2]

    def test_create_backup_sanitizes_custom_name(self, backup_manager, sample_world):
        """Test that custom name is sanitized for filesystem"""
        backup = backup_manager.create_backup(
            sample_world,
            custom_name="Test/Name*With<>Special:Chars"
        )

        assert "/" not in backup.filename
        assert "*" not in backup.filename
        assert "<" not in backup.filename
        assert ">" not in backup.filename
        assert ":" not in backup.filename


class TestRestoreBackup:
    """Tests for BackupManager.restore_backup method"""

    def test_restore_backup(self, backup_manager, sample_world, test_config):
        """Test restoring a backup"""
        # Create backup
        backup = backup_manager.create_backup(sample_world)

        # Delete original world
        import shutil
        shutil.rmtree(sample_world.path)
        assert not sample_world.path.exists()

        # Restore
        backup_manager.restore_backup(backup)

        # Verify world is restored
        assert sample_world.path.exists()
        assert (sample_world.path / "file1.txt").exists()
        assert (sample_world.path / "file2.txt").exists()
        assert (sample_world.path / "subdir" / "file3.txt").exists()

    def test_restore_backup_replaces_existing(self, backup_manager, sample_world):
        """Test that restore replaces existing world"""
        # Create backup
        backup = backup_manager.create_backup(sample_world)

        # Modify world
        (sample_world.path / "new_file.txt").write_text("new content")

        # Restore
        backup_manager.restore_backup(backup)

        # Verify old state is restored (new file should be gone)
        assert not (sample_world.path / "new_file.txt").exists()
        assert (sample_world.path / "file1.txt").exists()

    def test_restore_nonexistent_backup(self, backup_manager, test_config):
        """Test restoring non-existent backup raises error"""
        fake_backup = Backup(
            filename="fake.zip",
            path=test_config.backup_folder / "nonexistent.zip",
            world_name="TestWorld",
            timestamp=datetime.now(),
            size_bytes=0
        )

        with pytest.raises(FileNotFoundError):
            backup_manager.restore_backup(fake_backup)

    def test_restore_progress_callback(self, backup_manager, sample_world):
        """Test that progress callback is called during restore"""
        backup = backup_manager.create_backup(sample_world)

        progress_calls = []

        def progress_callback(current, total, message):
            progress_calls.append((current, total, message))

        backup_manager.restore_backup(backup, progress_callback=progress_callback)

        assert len(progress_calls) > 0
        assert any("Extracting" in call[2] for call in progress_calls)


class TestDeleteBackup:
    """Tests for BackupManager.delete_backup method"""

    def test_delete_backup(self, backup_manager, sample_world):
        """Test deleting a backup"""
        backup = backup_manager.create_backup(sample_world)

        assert backup.path.exists()

        backup_manager.delete_backup(backup)

        assert not backup.path.exists()

    def test_delete_nonexistent_backup(self, backup_manager, test_config):
        """Test deleting non-existent backup raises error"""
        fake_backup = Backup(
            filename="fake.zip",
            path=test_config.backup_folder / "nonexistent.zip",
            world_name="TestWorld",
            timestamp=datetime.now(),
            size_bytes=0
        )

        with pytest.raises(FileNotFoundError):
            backup_manager.delete_backup(fake_backup)


class TestGetWorldByName:
    """Tests for BackupManager.get_world_by_name method"""

    def test_get_existing_world(self, backup_manager, test_config):
        """Test getting an existing world by name"""
        world_path = test_config.cdda_folder / "MyWorld"
        world_path.mkdir()

        world = backup_manager.get_world_by_name("MyWorld")

        assert world is not None
        assert world.name == "MyWorld"
        assert world.path == world_path

    def test_get_nonexistent_world(self, backup_manager):
        """Test getting non-existent world returns None"""
        world = backup_manager.get_world_by_name("NonExistent")
        assert world is None

    def test_get_world_from_multiple(self, backup_manager, test_config):
        """Test getting specific world from multiple worlds"""
        (test_config.cdda_folder / "World1").mkdir()
        (test_config.cdda_folder / "World2").mkdir()
        (test_config.cdda_folder / "World3").mkdir()

        world = backup_manager.get_world_by_name("World2")

        assert world is not None
        assert world.name == "World2"
