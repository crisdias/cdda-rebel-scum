"""Unit tests for rebelscum.core.utils"""

import platform
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import pytest

from rebelscum.core.utils import (
    extract_backup_timestamp,
    extract_custom_name,
    extract_world_name,
    format_file_size,
    format_timestamp,
    is_valid_accessible_directory,
    make_filesystem_safe,
)


class TestMakeFilesystemSafe:
    """Tests for make_filesystem_safe function"""

    def test_alphanumeric_unchanged(self):
        """Test that alphanumeric characters are unchanged"""
        assert make_filesystem_safe("MyWorld123") == "MyWorld123"

    def test_spaces_replaced(self):
        """Test that spaces are replaced with hyphens"""
        assert make_filesystem_safe("My World") == "My-World"

    def test_special_chars_replaced(self):
        """Test that special characters are replaced"""
        assert make_filesystem_safe("World/Name*Test") == "World-Name-Test"

    def test_dots_preserved(self):
        """Test that dots are preserved"""
        assert make_filesystem_safe("world.name.test") == "world.name.test"

    def test_hyphens_preserved(self):
        """Test that hyphens are preserved"""
        assert make_filesystem_safe("world-name-test") == "world-name-test"

    def test_multiple_special_chars(self):
        """Test multiple consecutive special characters"""
        assert make_filesystem_safe("My***World!!!") == "My-World-"


class TestExtractWorldName:
    """Tests for extract_world_name function"""

    def test_basic_format(self):
        """Test basic backup filename format"""
        filename = "(MyWorld) 2024-01-15-14-30-45.zip"
        assert extract_world_name(filename) == "MyWorld"

    def test_with_custom_name(self):
        """Test with optional custom name"""
        filename = "(TestWorld) 2024-01-15-14-30-45-before-boss.zip"
        assert extract_world_name(filename) == "TestWorld"

    def test_world_with_spaces(self):
        """Test world name with spaces"""
        filename = "(My Awesome World) 2024-01-15-14-30-45.zip"
        assert extract_world_name(filename) == "My Awesome World"

    def test_invalid_format(self):
        """Test invalid filename format"""
        filename = "not-a-backup.zip"
        assert extract_world_name(filename) is None

    def test_missing_timestamp(self):
        """Test filename without timestamp"""
        filename = "(MyWorld).zip"
        assert extract_world_name(filename) is None


class TestExtractBackupTimestamp:
    """Tests for extract_backup_timestamp function"""

    def test_basic_timestamp(self):
        """Test basic timestamp extraction"""
        filename = "(MyWorld) 2024-01-15-14-30-45.zip"
        result = extract_backup_timestamp(filename)
        assert result == datetime(2024, 1, 15, 14, 30, 45)

    def test_with_custom_name(self):
        """Test timestamp extraction with custom name"""
        filename = "(TestWorld) 2024-12-25-23-59-59-christmas-save.zip"
        result = extract_backup_timestamp(filename)
        assert result == datetime(2024, 12, 25, 23, 59, 59)

    def test_invalid_format(self):
        """Test invalid filename"""
        filename = "not-a-backup.zip"
        assert extract_backup_timestamp(filename) is None

    def test_malformed_timestamp(self):
        """Test malformed timestamp"""
        filename = "(MyWorld) 2024-13-45-99-99-99.zip"
        assert extract_backup_timestamp(filename) is None


class TestExtractCustomName:
    """Tests for extract_custom_name function"""

    def test_with_custom_name(self):
        """Test extracting custom name"""
        filename = "(MyWorld) 2024-01-15-14-30-45-before-boss.zip"
        assert extract_custom_name(filename) == "before-boss"

    def test_without_custom_name(self):
        """Test filename without custom name"""
        filename = "(MyWorld) 2024-01-15-14-30-45.zip"
        assert extract_custom_name(filename) is None

    def test_custom_name_with_hyphens(self):
        """Test custom name with multiple hyphens"""
        filename = "(TestWorld) 2024-01-15-14-30-45-pre-boss-fight-backup.zip"
        assert extract_custom_name(filename) == "pre-boss-fight-backup"

    def test_without_zip_extension(self):
        """Test without .zip extension"""
        filename = "(MyWorld) 2024-01-15-14-30-45-test"
        assert extract_custom_name(filename) == "test"


class TestFormatFileSize:
    """Tests for format_file_size function"""

    def test_bytes(self):
        """Test bytes formatting"""
        assert format_file_size(512) == "512.0 B"

    def test_kilobytes(self):
        """Test kilobytes formatting"""
        assert format_file_size(1024) == "1.0 KB"
        assert format_file_size(2048) == "2.0 KB"

    def test_megabytes(self):
        """Test megabytes formatting"""
        assert format_file_size(1024 * 1024) == "1.0 MB"
        assert format_file_size(1024 * 1024 * 5) == "5.0 MB"

    def test_gigabytes(self):
        """Test gigabytes formatting"""
        assert format_file_size(1024 * 1024 * 1024) == "1.0 GB"

    def test_decimal_precision(self):
        """Test decimal precision"""
        assert format_file_size(1536) == "1.5 KB"
        assert format_file_size(1024 * 1024 * 2.5) == "2.5 MB"


class TestFormatTimestamp:
    """Tests for format_timestamp function"""

    def test_absolute_format(self):
        """Test absolute timestamp formatting"""
        dt = datetime(2024, 1, 15, 14, 30, 45)
        assert format_timestamp(dt) == "2024-01-15 14:30:45"

    def test_relative_just_now(self):
        """Test relative format for recent time"""
        dt = datetime.now() - timedelta(seconds=30)
        assert format_timestamp(dt, relative=True) == "just now"

    def test_relative_minutes(self):
        """Test relative format for minutes"""
        dt = datetime.now() - timedelta(minutes=5)
        assert format_timestamp(dt, relative=True) == "5 minutes ago"

    def test_relative_hours(self):
        """Test relative format for hours"""
        dt = datetime.now() - timedelta(hours=3)
        assert format_timestamp(dt, relative=True) == "3 hours ago"

    def test_relative_days(self):
        """Test relative format for days"""
        dt = datetime.now() - timedelta(days=2)
        assert format_timestamp(dt, relative=True) == "2 days ago"

    def test_relative_weeks(self):
        """Test relative format for weeks"""
        dt = datetime.now() - timedelta(days=14)
        assert format_timestamp(dt, relative=True) == "2 weeks ago"

    def test_relative_months(self):
        """Test relative format for months"""
        dt = datetime.now() - timedelta(days=60)
        assert format_timestamp(dt, relative=True) == "2 months ago"

    def test_relative_years(self):
        """Test relative format for years"""
        dt = datetime.now() - timedelta(days=730)
        assert format_timestamp(dt, relative=True) == "2 years ago"


class TestIsValidAccessibleDirectory:
    """Tests for is_valid_accessible_directory function"""

    def test_valid_directory(self, tmp_path):
        """Test with valid directory"""
        test_dir = tmp_path / "test"
        test_dir.mkdir()
        assert is_valid_accessible_directory(test_dir) is True

    def test_nonexistent_directory(self, tmp_path):
        """Test with non-existent directory"""
        test_dir = tmp_path / "nonexistent"
        assert is_valid_accessible_directory(test_dir) is False

    def test_file_not_directory(self, tmp_path):
        """Test with file instead of directory"""
        test_file = tmp_path / "test.txt"
        test_file.write_text("test")
        assert is_valid_accessible_directory(test_file) is False

    @pytest.mark.skipif(platform.system() == 'Windows', reason="Windows-specific test skipped on Windows")
    def test_windows_path_on_linux(self):
        """Test that Windows paths are rejected on Linux"""
        if platform.system() != 'Windows':
            assert is_valid_accessible_directory(Path("C:/test")) is False
            assert is_valid_accessible_directory(Path("D:/games")) is False

    def test_unreadable_directory(self, tmp_path):
        """Test with unreadable directory"""
        test_dir = tmp_path / "unreadable"
        test_dir.mkdir()

        # Make directory unreadable (Unix-like systems)
        if platform.system() != 'Windows':
            test_dir.chmod(0o000)
            try:
                assert is_valid_accessible_directory(test_dir) is False
            finally:
                # Restore permissions for cleanup
                test_dir.chmod(0o755)
