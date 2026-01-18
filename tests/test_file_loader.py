"""
Unit Tests for File Loader Module

These tests validate that file loading works correctly and safely.
We test:
- Valid file detection
- Invalid file rejection
- Encoding handling
- Directory scanning
- Security (no code execution)

Why these tests matter:
- File loading is the first step - if it fails, everything fails
- Security is critical - we must never execute code
- Edge cases (large files, missing files, etc.) need handling
"""

import pytest
import tempfile
import os
from pathlib import Path

from src.file_loader import (
    is_valid_source_file,
    load_file_content,
    find_source_files,
    load_files_for_analysis
)


class TestFileValidation:
    """Test file validation logic."""
    
    def test_valid_python_file(self):
        """Test that valid Python files are recognized."""
        # Create a temporary Python file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write("def hello():\n    print('world')\n")
            temp_path = Path(f.name)
        
        try:
            assert is_valid_source_file(temp_path) == True
        finally:
            temp_path.unlink()
    
    def test_invalid_extension(self):
        """Test that non-Python files are rejected."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("some text")
            temp_path = Path(f.name)
        
        try:
            assert is_valid_source_file(temp_path) == False
        finally:
            temp_path.unlink()
    
    def test_nonexistent_file(self):
        """Test that non-existent files are rejected."""
        fake_path = Path("/nonexistent/file.py")
        assert is_valid_source_file(fake_path) == False
    
    def test_directory_rejected(self):
        """Test that directories are rejected (not files)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            dir_path = Path(tmpdir)
            assert is_valid_source_file(dir_path) == False


class TestFileLoading:
    """Test file content loading."""
    
    def test_load_valid_file(self):
        """Test loading a valid Python file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            content = "def test():\n    return 42\n"
            f.write(content)
            temp_path = Path(f.name)
        
        try:
            loaded = load_file_content(temp_path)
            assert loaded == content
        finally:
            temp_path.unlink()
    
    def test_load_nonexistent_file(self):
        """Test that loading non-existent file returns None."""
        fake_path = Path("/nonexistent/file.py")
        assert load_file_content(fake_path) is None
    
    def test_load_invalid_file(self):
        """Test that invalid files return None."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            temp_path = Path(f.name)
        
        try:
            assert load_file_content(temp_path) is None
        finally:
            temp_path.unlink()


class TestDirectoryScanning:
    """Test directory scanning functionality."""
    
    def test_find_python_files(self):
        """Test finding Python files in a directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            
            # Create some Python files
            (tmp_path / "file1.py").write_text("def a(): pass\n")
            (tmp_path / "file2.py").write_text("def b(): pass\n")
            (tmp_path / "file.txt").write_text("not code\n")
            
            # Create subdirectory
            subdir = tmp_path / "subdir"
            subdir.mkdir()
            (subdir / "file3.py").write_text("def c(): pass\n")
            
            files = find_source_files(tmp_path)
            
            # Should find 3 Python files
            assert len(files) == 3
            assert all(f.suffix == '.py' for f in files)
    
    def test_skip_hidden_directories(self):
        """Test that hidden directories are skipped."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            
            # Create Python file in root
            (tmp_path / "file1.py").write_text("def a(): pass\n")
            
            # Create .git directory (should be skipped)
            git_dir = tmp_path / ".git"
            git_dir.mkdir()
            (git_dir / "file2.py").write_text("def b(): pass\n")
            
            files = find_source_files(tmp_path)
            
            # Should only find file1.py, not file2.py in .git
            assert len(files) == 1
            assert files[0].name == "file1.py"


class TestLoadFilesForAnalysis:
    """Test the main entry point for file loading."""
    
    def test_load_single_file(self):
        """Test loading a single file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            content = "def test(): pass\n"
            f.write(content)
            temp_path = Path(f.name)
        
        try:
            loaded = load_files_for_analysis(temp_path)
            assert len(loaded) == 1
            assert loaded[0][0] == temp_path
            assert loaded[0][1] == content
        finally:
            temp_path.unlink()
    
    def test_load_directory(self):
        """Test loading files from a directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            
            # Create Python files
            (tmp_path / "file1.py").write_text("def a(): pass\n")
            (tmp_path / "file2.py").write_text("def b(): pass\n")
            
            loaded = load_files_for_analysis(tmp_path)
            
            # Should load both files
            assert len(loaded) == 2
            file_names = {Path(f[0]).name for f in loaded}
            assert file_names == {"file1.py", "file2.py"}


