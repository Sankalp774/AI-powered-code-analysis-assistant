# Setup Guide

This guide will help you set up and run the AI-Powered Code Refactoring Assistant.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git (optional, for cloning repositories)

## Step-by-Step Setup

### 1. Verify Python Installation

Open a terminal (PowerShell on Windows, Terminal on Mac/Linux) and run:

```bash
python --version
```

You should see Python 3.8 or higher. If not, install Python from [python.org](https://www.python.org/downloads/).

### 2. Install Dependencies

Navigate to the project directory and install all required packages:

```bash
cd "C:\Users\SANKALP SAHU\Code Refactor"
pip install -r requirements.txt
```

**Note:** This may take several minutes, especially when downloading CodeBERT (which is ~500MB).

### 3. (Optional) Set Up GitHub Token

If you want to analyze GitHub repositories, create a personal access token:

1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token"
3. Give it a name like "Code Refactor Assistant"
4. Select scope: `public_repo` (read-only access to public repositories)
5. Copy the token

Create a `.env` file in the project root:

```
GITHUB_TOKEN=your_token_here
```

**Security Note:** Never commit the `.env` file to version control. It's already in `.gitignore`.

### 4. Verify Installation

Run a simple test to make sure everything works:

```bash
python -c "from src.ast_parser import ASTParser; print('✓ AST Parser works')"
```

## Running the Application

### Analyze a Single File

```bash
python main.py analyze path/to/your/file.py
```

### Analyze a Directory

```bash
python main.py analyze path/to/your/directory/
```

### Analyze a GitHub Repository

```bash
python main.py github owner/repository-name
```

Example:
```bash
python main.py github microsoft/vscode
```

### Get Code Explanation

```bash
python main.py explain path/to/your/file.py
```

### Save Results to JSON

Add `--output` flag to save results:

```bash
python main.py analyze myfile.py --output results.json
```

## Running Tests

To verify everything works correctly, run the test suite:

```bash
pytest tests/ -v
```

This will run all unit tests and show you which ones pass or fail.

## Troubleshooting

### Issue: "TreeSitter not installed" or "tree-sitter-languages not installed"

**Solution:** Run `pip install tree-sitter-languages`

**Note:** We use `tree-sitter-languages` (single package) instead of separate `tree-sitter` and `tree-sitter-python` packages. This avoids conflicts and works better on Windows.

### Issue: "Transformers not available"

**Solution:** Run `pip install transformers torch`

### Issue: "GitHub API rate limit exceeded"

**Solutions:**
1. Wait for the rate limit to reset (usually 1 hour)
2. Create a GitHub token and add it to `.env` file
3. The token increases your rate limit from 60 to 5000 requests/hour

### Issue: CodeBERT download is slow

**Explanation:** CodeBERT is a large model (~500MB). The first time you run the application, it will download the model. This is a one-time download.

**Solution:** Be patient, or use a faster internet connection. The model is cached after the first download.

### Issue: "Permission denied" when loading files

**Solution:** Make sure you have read permissions for the files you're trying to analyze.

## Project Structure Explained

```
code-refactor-assistant/
├── src/                    # Source code modules
│   ├── file_loader.py      # Safely loads files (no execution)
│   ├── ast_parser.py       # TreeSitter AST parsing
│   ├── pattern_detector.py # Detects code smells
│   ├── embeddings.py       # CodeBERT similarity detection
│   ├── refactor_engine.py  # Generates refactoring suggestions
│   ├── github_analyzer.py  # GitHub API integration
│   └── orchestrator.py    # LangChain pipeline orchestration
├── tests/                  # Unit tests
├── main.py                 # CLI entry point
├── requirements.txt        # Python dependencies
└── README.md              # Project documentation
```

## Next Steps

1. Try analyzing a simple Python file to see how it works
2. Read the inline comments in the source code to understand each module
3. Experiment with different code patterns to see what gets detected
4. Check out the test files to see examples of how each module works

## Getting Help

- Check the README.md for more information
- Read the inline comments in the source code
- Review the test files for usage examples
- Check Python/package documentation if you encounter errors

Happy coding! 🚀


