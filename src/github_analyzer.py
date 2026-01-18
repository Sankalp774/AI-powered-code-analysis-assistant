"""
GitHub Repository Analyzer

This module integrates with the GitHub API to analyze repositories.
It safely downloads code from GitHub, analyzes it, and provides insights
without storing the code permanently.

Security features:
- Rate limiting: Respects GitHub API limits
- No permanent storage: Code is analyzed in memory only
- Token-based auth: Uses GitHub tokens for authenticated requests
- Error handling: Gracefully handles API errors

Why this exists:
- Analyze entire repositories at once
- Compare code across projects
- Learn from open-source codebases
- No need to clone repositories locally
"""

import logging
import os
import time
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import tempfile
import shutil

# GitHub API integration
try:
    from github import Github
    from github.GithubException import RateLimitExceededException, GithubException
    GITHUB_AVAILABLE = True
except ImportError:
    GITHUB_AVAILABLE = False
    Github = None

logger = logging.getLogger(__name__)


class GitHubAnalyzer:
    """
    Analyzes GitHub repositories using the GitHub API.
    
    This class handles authentication, rate limiting, and safely
    downloading code for analysis. It never stores code permanently.
    """
    
    def __init__(self, token: Optional[str] = None):
        """
        Initialize GitHub API client.
        
        Args:
            token: GitHub personal access token (optional but recommended)
            
        Why tokens matter:
        - Without token: 60 requests/hour (very limited)
        - With token: 5000 requests/hour (much better)
        - Tokens are read-only for public repos (safe)
        """
        if not GITHUB_AVAILABLE:
            raise ImportError(
                "PyGithub not installed. Run: pip install PyGithub"
            )
        
        # Get token from parameter or environment variable
        self.token = token or os.getenv('GITHUB_TOKEN')
        
        if self.token:
            self.github = Github(self.token)
            logger.info("GitHub client initialized with authentication")
        else:
            # Can work without token, but with severe rate limits
            self.github = Github()
            logger.warning("GitHub client initialized without token (rate limits apply)")
        
        # Rate limiting state
        self.last_request_time = 0
        self.min_request_interval = 0.1  # 100ms between requests (be nice to API)
        self.request_count = 0
    
    def analyze_repository(self, repo_path: str) -> Dict:
        """
        Analyze an entire GitHub repository.
        
        Args:
            repo_path: Repository path in format "owner/repo"
                      Example: "microsoft/vscode"
        
        Returns:
            Dictionary with analysis results and file information
            
        What happens:
        1. Connect to GitHub API
        2. Get repository information
        3. Download Python files (in memory)
        4. Return file contents for analysis
        5. Never store code on disk
        """
        try:
            # Parse repository path
            parts = repo_path.split('/')
            if len(parts) != 2:
                raise ValueError(f"Invalid repository path: {repo_path}. Use format 'owner/repo'")
            
            owner, repo_name = parts
            
            # Rate limiting: wait if needed
            self._wait_for_rate_limit()
            
            # Get repository
            logger.info(f"Fetching repository: {owner}/{repo_name}")
            repo = self.github.get_repo(f"{owner}/{repo_name}")
            
            # Get repository metadata
            repo_info = {
                'name': repo.name,
                'full_name': repo.full_name,
                'description': repo.description,
                'language': repo.language,
                'stars': repo.stargazers_count,
                'forks': repo.forks_count,
                'default_branch': repo.default_branch
            }
            
            logger.info(f"Repository: {repo_info['full_name']} ({repo_info['language']})")
            
            # Get all Python files
            logger.info("Searching for Python files...")
            python_files = self._get_python_files(repo, repo.default_branch)
            
            logger.info(f"Found {len(python_files)} Python files")
            
            # Download file contents (in memory only)
            file_contents = []
            for file_path, file_url in python_files[:50]:  # Limit to 50 files for demo
                content = self._download_file_content(repo, file_path)
                if content:
                    file_contents.append({
                        'path': file_path,
                        'content': content,
                        'size': len(content)
                    })
                    self._wait_for_rate_limit()  # Be nice to API
            
            return {
                'repository': repo_info,
                'files': file_contents,
                'total_files': len(python_files),
                'analyzed_files': len(file_contents)
            }
            
        except RateLimitExceededException:
            logger.error("GitHub API rate limit exceeded. Please wait or use a token.")
            raise
        except GithubException as e:
            logger.error(f"GitHub API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Error analyzing repository: {e}")
            raise
    
    def _get_python_files(self, repo, branch: str) -> List[Tuple[str, str]]:
        """
        Get all Python files in the repository.
        
        This recursively searches the repository tree for .py files.
        We use the GitHub API's contents endpoint.
        """
        python_files = []
        
        try:
            # Get the repository tree (all files)
            tree = repo.get_git_tree(branch, recursive=True)
            
            # Filter for Python files
            for item in tree.tree:
                if item.type == 'blob' and item.path.endswith('.py'):
                    # Skip common non-source directories
                    if any(skip in item.path for skip in ['test/', '__pycache__', '.git']):
                        continue
                    python_files.append((item.path, item.url))
            
        except Exception as e:
            logger.error(f"Error getting repository tree: {e}")
            # Fallback: try using contents API (slower but more reliable)
            python_files = self._get_python_files_fallback(repo, '')
        
        return python_files
    
    def _get_python_files_fallback(self, repo, path: str) -> List[Tuple[str, str]]:
        """
        Fallback method to get Python files using contents API.
        
        This is slower but more reliable if tree API fails.
        """
        python_files = []
        
        try:
            contents = repo.get_contents(path)
            
            if isinstance(contents, list):
                # Directory
                for item in contents:
                    if item.type == 'file' and item.path.endswith('.py'):
                        python_files.append((item.path, item.url))
                    elif item.type == 'dir':
                        # Recursively search subdirectories
                        python_files.extend(self._get_python_files_fallback(repo, item.path))
                        self._wait_for_rate_limit()
            else:
                # Single file
                if contents.path.endswith('.py'):
                    python_files.append((contents.path, contents.url))
                    
        except Exception as e:
            logger.debug(f"Could not get contents for {path}: {e}")
        
        return python_files
    
    def _download_file_content(self, repo, file_path: str) -> Optional[str]:
        """
        Download file content from GitHub.
        
        This gets the raw file content without storing it on disk.
        Content is returned as a string for analysis.
        """
        try:
            self._wait_for_rate_limit()
            file = repo.get_contents(file_path)
            
            # Decode content (GitHub API returns base64-encoded content)
            if file.encoding == 'base64':
                import base64
                content = base64.b64decode(file.content).decode('utf-8', errors='replace')
            else:
                content = file.content
            
            # Limit file size (safety check)
            if len(content) > 10 * 1024 * 1024:  # 10MB
                logger.warning(f"File too large, skipping: {file_path}")
                return None
            
            return content
            
        except Exception as e:
            logger.error(f"Error downloading file {file_path}: {e}")
            return None
    
    def _wait_for_rate_limit(self):
        """
        Implement rate limiting to respect GitHub API limits.
        
        This ensures we don't make requests too quickly and
        get rate-limited by GitHub.
        """
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
        self.request_count += 1
        
        # Log every 10 requests
        if self.request_count % 10 == 0:
            logger.debug(f"Made {self.request_count} GitHub API requests")
    
    def get_rate_limit_status(self) -> Dict:
        """
        Check current GitHub API rate limit status.
        
        Returns information about remaining API requests.
        This helps avoid hitting rate limits unexpectedly.
        """
        try:
            rate_limit = self.github.get_rate_limit()
            return {
                'core': {
                    'limit': rate_limit.core.limit,
                    'remaining': rate_limit.core.remaining,
                    'reset_at': rate_limit.core.reset
                },
                'search': {
                    'limit': rate_limit.search.limit,
                    'remaining': rate_limit.search.remaining,
                    'reset_at': rate_limit.search.reset
                }
            }
        except Exception as e:
            logger.error(f"Error getting rate limit status: {e}")
            return {}


