# AI-Powered Code Refactoring and Optimization Assistant

A static code analysis tool that helps identify code smells, suggests refactorings, and provides optimization recommendations. Built with TreeSitter, CodeBERT, and LangChain.

## 🎯 Key Features

- **Static Analysis Only**: Never compiles or executes your code - completely safe
- **AST-Based Parsing**: Uses TreeSitter to understand code structure
- **Similarity Detection**: CodeBERT embeddings find duplicated logic
- **Anti-Pattern Detection**: Identifies long functions, nested conditionals, magic numbers, and more
- **Refactoring Suggestions**: Provides concrete improvements with before/after diffs
- **GitHub Integration**: Analyze entire repositories safely

## 📁 Project Structure

```
code-refactor-assistant/
├── src/                    # Main source code
│   ├── file_loader.py      # Safe file loading (no execution)
│   ├── ast_parser.py       # TreeSitter AST extraction
│   ├── pattern_detector.py # Anti-pattern detection
│   ├── embeddings.py       # CodeBERT similarity analysis
│   ├── refactor_engine.py  # Refactoring suggestions
│   ├── github_analyzer.py  # GitHub API integration
│   └── orchestrator.py    # LangChain orchestration
├── tests/                  # Unit tests
└── main.py                 # CLI entry point
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment (Optional - for GitHub integration)

Create a `.env` file:
```
GITHUB_TOKEN=your_token_here
```

### 3. Run the Assistant

```bash
# Analyze a single file
python main.py analyze path/to/file.py

# Analyze a directory
python main.py analyze path/to/directory/

# Analyze a GitHub repository
python main.py github owner/repo
```

## 🔒 Security

- **No Code Execution**: This tool only reads and analyzes code statically
- **No Permanent Storage**: User code is never saved to disk
- **Safe File Handling**: All file operations are read-only

## 📚 How It Works

1. **File Loading**: Safely reads source files without execution
2. **AST Parsing**: TreeSitter converts code into structured trees
3. **Pattern Detection**: Identifies code smells and anti-patterns
4. **Similarity Analysis**: CodeBERT finds duplicated code blocks
5. **Refactoring Suggestions**: Generates improvements with explanations
6. **Orchestration**: LangChain coordinates all stages

## 🧪 Testing

```bash
pytest tests/ -v
```

## 📝 License

MIT


