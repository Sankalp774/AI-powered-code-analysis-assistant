"""
Main CLI Interface for Code Refactoring Assistant

This is the entry point for the application. It provides a command-line
interface for analyzing code files, directories, and GitHub repositories.

Usage:
    python main.py analyze <file_or_directory>
    python main.py github <owner/repo>
    python main.py explain <file>

The CLI handles:
- Command parsing
- Logging setup
- Output formatting
- Error handling
- User-friendly messages
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import Optional
import json

# Color output for better readability
try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    COLORS_AVAILABLE = True
except ImportError:
    COLORS_AVAILABLE = False
    # Create dummy color classes
    class Fore:
        RED = GREEN = YELLOW = BLUE = CYAN = RESET = ""
    class Style:
        BRIGHT = RESET_ALL = ""

# Import our modules
from src.orchestrator import AnalysisOrchestrator
from src.github_analyzer import GitHubAnalyzer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


def print_header(text: str):
    """Print a formatted header."""
    if COLORS_AVAILABLE:
        print(f"\n{Fore.CYAN}{Style.BRIGHT}{'=' * 60}")
        print(f"{text.center(60)}")
        print(f"{'=' * 60}{Style.RESET_ALL}\n")
    else:
        print(f"\n{'=' * 60}")
        print(f"{text.center(60)}")
        print(f"{'=' * 60}\n")


def print_success(text: str):
    """Print success message."""
    if COLORS_AVAILABLE:
        print(f"{Fore.GREEN}[OK] {text}{Style.RESET_ALL}")
    else:
        print(f"[OK] {text}")


def print_error(text: str):
    """Print error message."""
    if COLORS_AVAILABLE:
        print(f"{Fore.RED}[ERROR] {text}{Style.RESET_ALL}")
    else:
        print(f"[ERROR] {text}")


def print_warning(text: str):
    """Print warning message."""
    if COLORS_AVAILABLE:
        print(f"{Fore.YELLOW}[WARNING] {text}{Style.RESET_ALL}")
    else:
        print(f"[WARNING] {text}")


def print_issue(issue: dict, index: int):
    """Print a formatted issue."""
    severity_colors = {
        'high': Fore.RED,
        'medium': Fore.YELLOW,
        'low': Fore.BLUE
    }
    
    color = severity_colors.get(issue.get('severity', 'medium'), '')
    reset = Style.RESET_ALL if COLORS_AVAILABLE else ""
    
    print(f"\n{color}[{issue.get('severity', 'unknown').upper()}]{reset} {issue.get('type', 'unknown')}")
    print(f"  Location: {issue.get('location', 'unknown')}")
    print(f"  Message: {issue.get('message', 'No message')}")
    if issue.get('confidence'):
        print(f"  Confidence: {issue.get('confidence', 0):.0%}")


def print_suggestion(suggestion: dict, index: int):
    """Print a formatted refactoring suggestion."""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}Suggestion {index + 1}: {suggestion.get('title', 'Untitled')}{Style.RESET_ALL}")
    print(f"  Confidence: {suggestion.get('confidence', 0):.0%}")
    print(f"  Location: {suggestion.get('location', 'unknown')}")
    print(f"\n  Explanation:")
    print(f"  {suggestion.get('explanation', 'No explanation')}")
    print(f"\n  Reasoning:")
    print(f"  {suggestion.get('reasoning', 'No reasoning')}")
    
    if suggestion.get('diff'):
        print(f"\n  Diff:")
        # Print diff with indentation
        for line in suggestion['diff'].split('\n')[:20]:  # Limit to 20 lines
            if line.startswith('+'):
                print(f"  {Fore.GREEN}{line}{Style.RESET_ALL}")
            elif line.startswith('-'):
                print(f"  {Fore.RED}{line}{Style.RESET_ALL}")
            else:
                print(f"  {line}")
        if suggestion['diff'].count('\n') > 20:
            print(f"  ... (truncated)")
    
    if suggestion.get('steps'):
        print(f"\n  Steps to apply:")
        for step in suggestion['steps']:
            print(f"    {step}")


def analyze_file_or_directory(path: str, output_json: Optional[str] = None):
    """
    Analyze a file or directory.
    
    Args:
        path: Path to file or directory
        output_json: Optional path to save JSON output
    """
    file_path = Path(path)
    
    if not file_path.exists():
        print_error(f"Path does not exist: {path}")
        sys.exit(1)
    
    print_header("Code Analysis")
    print(f"Analyzing: {path}\n")
    
    try:
        orchestrator = AnalysisOrchestrator()
        
        if file_path.is_file():
            results = orchestrator.analyze_file(file_path)
        else:
            results = orchestrator.analyze_directory(file_path)
        
        if 'error' in results:
            print_error(results['error'])
            sys.exit(1)
        
        # Print summary
        summary = results.get('summary', {})
        print_success(f"Analysis complete!")
        print(f"\nSummary:")
        print(f"  Functions: {summary.get('functions', 0)}")
        print(f"  Classes: {summary.get('classes', 0)}")
        print(f"  Issues found: {summary.get('issues_found', summary.get('total_issues', 0))}")
        print(f"  Suggestions: {summary.get('suggestions_generated', summary.get('total_suggestions', 0))}")
        
        # Print issues
        issues = results.get('issues', [])
        if issues:
            print_header("Issues Detected")
            for i, issue in enumerate(issues, 1):
                print_issue(issue, i)
        
        # Print suggestions
        suggestions = results.get('suggestions', [])
        if suggestions:
            print_header("Refactoring Suggestions")
            for i, suggestion in enumerate(suggestions):
                print_suggestion(suggestion, i)
        else:
            print_success("No refactoring suggestions (code looks good!)")
        
        # Save JSON output if requested
        if output_json:
            with open(output_json, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            print_success(f"Results saved to: {output_json}")
        
    except Exception as e:
        logger.exception("Error during analysis")
        print_error(f"Analysis failed: {e}")
        sys.exit(1)


def analyze_github_repo(repo_path: str, output_json: Optional[str] = None):
    """
    Analyze a GitHub repository.
    
    Args:
        repo_path: Repository path in format "owner/repo"
        output_json: Optional path to save JSON output
    """
    print_header("GitHub Repository Analysis")
    print(f"Repository: {repo_path}\n")
    
    try:
        # Initialize GitHub analyzer
        github_analyzer = GitHubAnalyzer()
        
        # Check rate limits
        rate_limit = github_analyzer.get_rate_limit_status()
        if rate_limit:
            remaining = rate_limit.get('core', {}).get('remaining', 'unknown')
            print(f"GitHub API rate limit: {remaining} requests remaining\n")
        
        # Download and analyze repository
        print("Downloading repository data...")
        repo_data = github_analyzer.analyze_repository(repo_path)
        
        print_success(f"Downloaded {repo_data['analyzed_files']} files")
        
        # Analyze files
        orchestrator = AnalysisOrchestrator()
        results = orchestrator.analyze_github_repo(repo_data)
        
        # Print summary
        summary = results.get('summary', {})
        repo_info = results.get('repository', {})
        
        print_header("Analysis Results")
        print(f"Repository: {repo_info.get('full_name', repo_path)}")
        print(f"Language: {repo_info.get('language', 'unknown')}")
        print(f"Files analyzed: {summary.get('files_analyzed', 0)}")
        print(f"Total issues: {summary.get('total_issues', 0)}")
        print(f"Total suggestions: {summary.get('total_suggestions', 0)}")
        
        # Save JSON output if requested
        if output_json:
            with open(output_json, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            print_success(f"Results saved to: {output_json}")
        
    except Exception as e:
        logger.exception("Error during GitHub analysis")
        print_error(f"GitHub analysis failed: {e}")
        sys.exit(1)


def explain_code(file_path: str):
    """
    Generate a plain-English explanation of code.
    
    Args:
        file_path: Path to Python file
    """
    path = Path(file_path)
    
    if not path.exists():
        print_error(f"File does not exist: {file_path}")
        sys.exit(1)
    
    print_header("Code Explanation")
    print(f"File: {file_path}\n")
    
    try:
        from src.file_loader import load_file_content
        from src.orchestrator import AnalysisOrchestrator
        
        content = load_file_content(path)
        if not content:
            print_error("Could not load file content")
            sys.exit(1)
        
        orchestrator = AnalysisOrchestrator()
        explanation = orchestrator.get_explanation(content)
        
        print("Explanation:")
        print(f"  {explanation}\n")
        
    except Exception as e:
        logger.exception("Error generating explanation")
        print_error(f"Explanation failed: {e}")
        sys.exit(1)


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="AI-Powered Code Refactoring and Optimization Assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py analyze myfile.py
  python main.py analyze src/
  python main.py analyze myfile.py --output results.json
  python main.py github microsoft/vscode
  python main.py explain myfile.py
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze a file or directory')
    analyze_parser.add_argument('path', help='Path to file or directory')
    analyze_parser.add_argument('--output', '-o', help='Save results to JSON file')
    
    # GitHub command
    github_parser = subparsers.add_parser('github', help='Analyze a GitHub repository')
    github_parser.add_argument('repo', help='Repository path (owner/repo)')
    github_parser.add_argument('--output', '-o', help='Save results to JSON file')
    
    # Explain command
    explain_parser = subparsers.add_parser('explain', help='Explain code in plain English')
    explain_parser.add_argument('file', help='Path to Python file')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute command
    if args.command == 'analyze':
        analyze_file_or_directory(args.path, args.output)
    elif args.command == 'github':
        analyze_github_repo(args.repo, args.output)
    elif args.command == 'explain':
        explain_code(args.file)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()


