"""
Safe File Loading Module

This module handles reading source code files without any risk of execution.
It validates file types, handles encoding, and ensures we only process
text-based source files. This is the first line of defense - we never
execute user code, only read it for static analysis.

Why this exists:
- Security: We need to read files safely without executing them
- Encoding: Source files can have different encodings (UTF-8, ASCII, etc.)
- Validation: We should only process valid source code files
- Error Handling: Gracefully handle missing files, permissions, etc.
"""

import os
import logging
from pathlib import Path
from typing import List, Optional, Tuple

# Configure logging - this helps us debug issues without cluttering output
logger = logging.getLogger(__name__)

# Allowed file extensions for Python source code
# We only process .py files to keep things simple and safe
ALLOWED_EXTENSIONS = {'.py'}

# Maximum file size (10MB) - prevents loading huge files that could crash the system
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB in bytes


def is_valid_source_file(file_path: Path) -> bool:
    """
    Check if a file is a valid Python source file.
    
    Args:
        file_path: Path to the file to check
        
    Returns:
        True if the file is a valid Python source file, False otherwise
        
    Why this function:
    - Prevents processing binary files, images, or other non-code files
    - Ensures we only analyze Python code (can be extended later)
    """
    # Check if file exists
    if not file_path.exists():
        logger.warning(f"File does not exist: {file_path}")
        return False
    
    # Check if it's a file (not a directory)
    if not file_path.is_file():
        logger.warning(f"Path is not a file: {file_path}")
        return False
    
    # Check file extension
    if file_path.suffix not in ALLOWED_EXTENSIONS:
        logger.debug(f"Skipping non-Python file: {file_path}")
        return False
    
    # Check file size
    try:
        file_size = file_path.stat().st_size
        if file_size > MAX_FILE_SIZE:
            logger.warning(f"File too large ({file_size} bytes): {file_path}")
            return False
    except OSError as e:
        logger.error(f"Cannot read file size for {file_path}: {e}")
        return False
    
    return True


def load_file_content(file_path: Path) -> Optional[str]:
    """
    Safely load the content of a source file.
    
    This function reads a file's content as text, handling different
    encodings gracefully. It never executes the code - just reads it.
    
    Args:
        file_path: Path to the file to load
        
    Returns:
        File content as string, or None if loading failed
        
    Security Note:
    - We use 'r' mode (read-only) - cannot modify files
    - We handle encoding errors gracefully
    - We never eval() or exec() the content
    """
    if not is_valid_source_file(file_path):
        return None
    
    try:
        # Try UTF-8 first (most common encoding)
        # If that fails, try with error handling
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
        
        logger.info(f"Successfully loaded file: {file_path} ({len(content)} characters)")
        return content
        
    except PermissionError:
        logger.error(f"Permission denied reading file: {file_path}")
        return None
    except Exception as e:
        logger.error(f"Error loading file {file_path}: {e}")
        return None


def find_source_files(directory: Path) -> List[Path]:
    """
    Recursively find all Python source files in a directory.
    
    This walks through a directory tree and collects all .py files.
    It skips hidden directories (like .git, __pycache__) for efficiency.
    
    Args:
        directory: Root directory to search
        
    Returns:
        List of paths to Python source files
        
    Why recursive:
    - Real projects have code in subdirectories
    - We want to analyze entire codebases, not just top-level files
    """
    source_files = []
    
    if not directory.exists():
        logger.error(f"Directory does not exist: {directory}")
        return source_files
    
    if not directory.is_dir():
        logger.error(f"Path is not a directory: {directory}")
        return source_files
    
    # Walk through directory tree
    # We skip common non-source directories to speed things up
    skip_dirs = {'.git', '__pycache__', '.pytest_cache', 'venv', 'env', 'node_modules'}
    
    try:
        for root, dirs, files in os.walk(directory):
            # Remove skip directories from dirs list to prevent walking into them
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            
            for file in files:
                file_path = Path(root) / file
                if is_valid_source_file(file_path):
                    source_files.append(file_path)
        
        logger.info(f"Found {len(source_files)} source files in {directory}")
        return source_files
        
    except Exception as e:
        logger.error(f"Error scanning directory {directory}: {e}")
        return source_files


def load_files_for_analysis(path: Path) -> List[Tuple[Path, str]]:
    """
    Main entry point: Load one or more files for analysis.
    
    This function handles both single files and directories.
    Returns a list of (file_path, content) tuples.
    
    Args:
        path: File or directory path to analyze
        
    Returns:
        List of tuples: (file_path, file_content)
        
    Why tuples:
    - We need both the path (for reporting) and content (for analysis)
    - Tuples are lightweight and immutable (safe)
    """
    loaded_files = []
    
    if path.is_file():
        # Single file case
        content = load_file_content(path)
        if content:
            loaded_files.append((path, content))
    elif path.is_dir():
        # Directory case - find all source files
        source_files = find_source_files(path)
        for file_path in source_files:
            content = load_file_content(file_path)
            if content:
                loaded_files.append((file_path, content))
    else:
        logger.error(f"Path is neither a file nor directory: {path}")
    
    return loaded_files


