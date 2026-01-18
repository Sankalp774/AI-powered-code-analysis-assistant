# Tree-sitter API Migration Fix

## Problem Summary

The project had **mixed Tree-sitter APIs** causing `TypeError: __init__() takes exactly 1 argument (2 given)`:

- ❌ `tree-sitter` + `tree-sitter-python` (old approach)
- ❌ `tree_sitter_languages` (new approach)
- ❌ Both installed simultaneously = **conflict**

## Solution Applied

✅ **Single, consistent API**: `tree-sitter-languages` only
- Removed conflicting packages from `requirements.txt`
- Refactored `ast_parser.py` to use `tree-sitter-languages` exclusively
- Restored all original functionality (functions, classes, complexity, etc.)

## Steps to Fix Your Environment

### 1. Uninstall Conflicting Packages

```bash
pip uninstall tree-sitter tree-sitter-python -y
```

### 2. Install the Correct Package

```bash
pip install tree-sitter-languages==1.8.0
```

Or reinstall all dependencies:

```bash
pip install -r requirements.txt
```

### 3. Verify Installation

Test that it works:

```bash
python -c "from tree_sitter_languages import get_parser; p = get_parser('python'); print('✓ Success!')"
```

### 4. Test the Full Pipeline

```bash
python main.py analyze example_code.py
```

## What Changed

### `requirements.txt`
- ❌ Removed: `tree-sitter==0.20.1`
- ❌ Removed: `tree-sitter-python==0.20.4`
- ✅ Added: `tree-sitter-languages==1.8.0`
- ✅ Cleaned up duplicate entries

### `src/ast_parser.py`
- ✅ Single import: `from tree_sitter_languages import get_parser`
- ✅ Simple initialization: `self.parser = get_parser("python")`
- ✅ Restored all extraction methods (functions, classes, complexity)
- ✅ Better error handling with clear messages

## Why `tree-sitter-languages`?

1. **Single package** - no conflicts
2. **Pre-compiled grammars** - no build step needed
3. **Windows-friendly** - works reliably on Windows + Python 3.11
4. **Maintained** - actively developed, handles all complexity internally
5. **Simple API** - `get_parser("python")` returns ready-to-use parser

## Verification Checklist

- [ ] Conflicting packages uninstalled
- [ ] `tree-sitter-languages` installed
- [ ] `python -c "from tree_sitter_languages import get_parser"` works
- [ ] `python main.py analyze example_code.py` runs without errors
- [ ] Tests pass: `pytest tests/ -v`

## If You Still See Errors

### Error: "tree-sitter-languages not installed"
```bash
pip install tree-sitter-languages
```

### Error: "Module not found"
Make sure you're in the project directory and using the correct Python interpreter:
```bash
python --version  # Should be 3.11
which python      # Check you're using the right Python
```

### Error: "ImportError" or "TypeError"
1. Completely uninstall all tree-sitter packages:
   ```bash
   pip uninstall tree-sitter tree-sitter-python tree-sitter-languages -y
   ```
2. Reinstall only tree-sitter-languages:
   ```bash
   pip install tree-sitter-languages==1.8.0
   ```
3. Clear Python cache:
   ```bash
   python -Bc "import pathlib; [p.unlink() for p in pathlib.Path('.').rglob('*.pyc')]"
   ```

## Technical Details

### Old (Conflicting) Approach
```python
from tree_sitter import Parser
from tree_sitter_python import language
parser = Parser()
parser.set_language(language())  # ❌ Conflicts with tree-sitter-languages
```

### New (Fixed) Approach
```python
from tree_sitter_languages import get_parser
parser = get_parser("python")  # ✅ Single, clean API
```

The `get_parser()` function returns a **fully configured Parser instance** - no need to set language separately. This eliminates all the API mismatches.

## Success Indicators

When everything is working, you should see:

```
✓ TreeSitter parser initialized for Python (via tree-sitter-languages)
✓ Extracted X functions from AST
✓ Extracted Y classes from AST
✓ Analysis complete!
```

No more `TypeError` or `__init__()` argument errors! 🎉

