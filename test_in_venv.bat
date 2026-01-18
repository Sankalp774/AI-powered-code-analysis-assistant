@echo off
echo ========================================
echo Testing Tree-sitter in Virtual Environment
echo ========================================
echo.

REM Activate venv
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Testing imports...
python -c "from tree_sitter_languages import get_parser; print('[OK] tree-sitter-languages imported')" 2>nul
if errorlevel 1 (
    echo [ERROR] tree-sitter-languages not found in venv
    echo Installing tree-sitter-languages...
    pip install tree-sitter-languages
)

echo.
echo Testing ASTParser...
python -c "from src.ast_parser import ASTParser; p = ASTParser(); print('[OK] ASTParser initialized!')"
if errorlevel 1 (
    echo [ERROR] ASTParser failed
    pause
    exit /b 1
)

echo.
echo Testing full analysis...
python main.py analyze example_code.py

echo.
echo ========================================
echo Test complete!
echo ========================================
pause

