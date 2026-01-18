"""
Comprehensive diagnostic script to identify Tree-sitter issues
Run this and share the output if you're still having problems
"""

import sys
import os

print("=" * 70)
print("Tree-sitter Diagnostic Tool")
print("=" * 70)
print()

# 1. Python version
print("1. Python Environment:")
print(f"   Version: {sys.version}")
print(f"   Executable: {sys.executable}")
print(f"   Platform: {sys.platform}")
print()

# 2. Check installed packages
print("2. Installed Packages:")
try:
    import subprocess
    result = subprocess.run([sys.executable, "-m", "pip", "list"], 
                          capture_output=True, text=True, timeout=10)
    tree_packages = [line for line in result.stdout.split('\n') 
                     if 'tree' in line.lower()]
    if tree_packages:
        for pkg in tree_packages:
            print(f"   {pkg}")
    else:
        print("   [WARNING] No tree-sitter packages found!")
except Exception as e:
    print(f"   [ERROR] Could not check packages: {e}")
print()

# 3. Test imports
print("3. Testing Imports:")
try:
    from tree_sitter import Parser, Language
    print("   [OK] tree_sitter imported")
    print(f"      Parser type: {type(Parser)}")
    print(f"      Language type: {type(Language)}")
except Exception as e:
    print(f"   [ERROR] Failed to import tree_sitter: {e}")
    print(f"      Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

try:
    from tree_sitter_python import language as python_language
    print("   [OK] tree_sitter_python imported")
    print(f"      language type: {type(python_language)}")
except Exception as e:
    print(f"   [ERROR] Failed to import tree_sitter_python: {e}")
    print(f"      Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# 4. Test language capsule
print("4. Testing Language Capsule:")
try:
    lang_capsule = python_language()
    print(f"   [OK] Got capsule: {type(lang_capsule)}")
    print(f"      Capsule value: {lang_capsule}")
except Exception as e:
    print(f"   [ERROR] Failed to get language capsule: {e}")
    print(f"      Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# 5. Test Language conversion
print("5. Testing Language Conversion:")
try:
    python_lang = Language(lang_capsule)
    print(f"   [OK] Converted to Language: {type(python_lang)}")
except Exception as e:
    print(f"   [ERROR] Failed to convert to Language: {e}")
    print(f"      Error type: {type(e).__name__}")
    print(f"      This is the critical step - if this fails, check versions!")
    import traceback
    traceback.print_exc()
    print()
    print("   TROUBLESHOOTING:")
    print("   1. Try: pip uninstall tree-sitter tree-sitter-python -y")
    print("   2. Then: pip install tree-sitter>=0.21.0 tree-sitter-python")
    print("   3. Restart Python/terminal")
    sys.exit(1)
print()

# 6. Test Parser creation
print("6. Testing Parser Creation:")
try:
    # Try new API first
    try:
        parser = Parser(python_lang)
        print("   [OK] Parser created with new API: Parser(language)")
    except TypeError:
        # Try old API
        parser = Parser()
        parser.set_language(python_lang)
        print("   [OK] Parser created with old API: Parser().set_language()")
except Exception as e:
    print(f"   [ERROR] Failed to create parser: {e}")
    print(f"      Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# 7. Test parsing
print("7. Testing Code Parsing:")
try:
    test_code = "def hello(): pass"
    tree = parser.parse(bytes(test_code, 'utf8'))
    print(f"   [OK] Parsed successfully!")
    print(f"      Root node type: {tree.root_node.type}")
    print(f"      Has errors: {tree.root_node.has_error}")
except Exception as e:
    print(f"   [ERROR] Failed to parse: {e}")
    print(f"      Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# 8. Test ASTParser class
print("8. Testing ASTParser Class:")
try:
    from src.ast_parser import ASTParser
    ast_parser = ASTParser()
    print("   [OK] ASTParser initialized successfully!")
except Exception as e:
    print(f"   [ERROR] Failed to initialize ASTParser: {e}")
    print(f"      Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    print()
    print("   This is where your error likely occurs!")
    print("   Check src/ast_parser.py line 57-67")
    sys.exit(1)
print()

print("=" * 70)
print("[SUCCESS] All diagnostics passed!")
print("=" * 70)
print()
print("If you're still seeing errors, please:")
print("1. Run this script: python diagnose.py")
print("2. Copy the FULL output (especially any [ERROR] sections)")
print("3. Share it so we can identify the exact issue")

