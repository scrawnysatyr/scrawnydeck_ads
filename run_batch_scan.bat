@echo off
set PYTHON_PATH=C:\Users\com-02-0170\AppData\Roaming\uv\python\cpython-3.12.12-windows-x86_64-none\python.exe

echo ========================================================
echo  Running ScrawnyFilter - Batch Scan (url.txt)
echo ========================================================
echo.
"%PYTHON_PATH%" batch_scan.py
pause
