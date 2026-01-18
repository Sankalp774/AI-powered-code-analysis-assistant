@echo off
REM Install tree-sitter-python in the virtual environment
echo Installing tree-sitter-python in venv...
call venv\Scripts\activate.bat
python -m pip install tree-sitter-python
echo.
echo Done! Now try: python main.py analyze example_code.py
pause

