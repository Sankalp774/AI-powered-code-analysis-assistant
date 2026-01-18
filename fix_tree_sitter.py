"""
Quick fix script for Tree-sitter issues
Run this to automatically fix common problems
"""

import subprocess
import sys

def run_command(cmd, description):
    """Run a command and show output"""
    print(f"\n{description}...")
    print(f"Running: {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            print(f"[OK] {description} completed")
            if result.stdout:
                print(result.stdout)
        else:
            print(f"[WARNING] {description} had issues:")
            print(result.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"[ERROR] {description} failed: {e}")
        return False

print("=" * 70)
print("Tree-sitter Auto-Fix Script")
print("=" * 70)
print()

# Step 1: Uninstall all tree-sitter packages
print("Step 1: Cleaning up existing installations...")
run_command(f"{sys.executable} -m pip uninstall tree-sitter tree-sitter-python tree-sitter-languages -y", 
           "Uninstalling conflicting packages")

# Step 2: Clear Python cache
print("\nStep 2: Clearing Python cache...")
import pathlib
cache_dirs = list(pathlib.Path('.').rglob('__pycache__'))
pyc_files = list(pathlib.Path('.').rglob('*.pyc'))
if cache_dirs or pyc_files:
    for d in cache_dirs:
        try:
            import shutil
            shutil.rmtree(d)
        except:
            pass
    for f in pyc_files:
        try:
            f.unlink()
        except:
            pass
    print(f"[OK] Cleared {len(cache_dirs)} cache directories and {len(pyc_files)} .pyc files")
else:
    print("[OK] No cache to clear")

# Step 3: Install correct versions
print("\nStep 3: Installing correct versions...")
run_command(f"{sys.executable} -m pip install tree-sitter>=0.21.0 tree-sitter-python", 
           "Installing tree-sitter packages")

# Step 4: Verify installation
print("\nStep 4: Verifying installation...")
try:
    from tree_sitter import Parser, Language
    from tree_sitter_python import language as python_language
    
    lang_capsule = python_language()
    python_lang = Language(lang_capsule)
    parser = Parser(python_lang)
    
    # Test parse
    tree = parser.parse(b"def test(): pass")
    
    print("[SUCCESS] Tree-sitter is working correctly!")
    print(f"  Parser created: {type(parser)}")
    print(f"  Language: {type(python_lang)}")
    print(f"  Test parse successful: {tree.root_node.type}")
    
except Exception as e:
    print(f"[ERROR] Verification failed: {e}")
    import traceback
    traceback.print_exc()
    print("\nPlease run: python diagnose.py")
    print("And share the output for further troubleshooting.")
    sys.exit(1)

print("\n" + "=" * 70)
print("Fix complete! Try running: python main.py analyze example_code.py")
print("=" * 70)

