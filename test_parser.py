"""
Quick test script to verify Tree-sitter setup
Run this to see the exact error if any
"""

import sys

print("=" * 60)
print("Tree-sitter Setup Test")
print("=" * 60)
print(f"Python version: {sys.version}")
print()

try:
    print("Step 1: Importing tree_sitter...")
    from tree_sitter import Parser, Language
    print("  [OK] tree_sitter imported")
except Exception as e:
    print(f"  [ERROR] Failed: {e}")
    sys.exit(1)

try:
    print("Step 2: Importing tree_sitter_python...")
    from tree_sitter_python import language as python_language
    print("  [OK] tree_sitter_python imported")
except Exception as e:
    print(f"  [ERROR] Failed: {e}")
    sys.exit(1)

try:
    print("Step 3: Getting language capsule...")
    lang_capsule = python_language()
    print(f"  [OK] Got capsule: {type(lang_capsule)}")
except Exception as e:
    print(f"  [ERROR] Failed: {e}")
    sys.exit(1)

try:
    print("Step 4: Converting to Language object...")
    python_lang = Language(lang_capsule)
    print(f"  [OK] Converted to Language: {type(python_lang)}")
except Exception as e:
    print(f"  [ERROR] Failed: {e}")
    print(f"  Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

try:
    print("Step 5: Creating Parser...")
    parser = Parser(python_lang)
    print("  [OK] Parser created")
except Exception as e:
    print(f"  [ERROR] Failed: {e}")
    print(f"  Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

try:
    print("Step 6: Testing parse...")
    code = "def hello(): pass"
    tree = parser.parse(bytes(code, 'utf8'))
    print(f"  [OK] Parsed successfully: {tree.root_node.type}")
except Exception as e:
    print(f"  [ERROR] Failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()
print("=" * 60)
print("[SUCCESS] All tests passed! Tree-sitter is working correctly.")
print("=" * 60)

