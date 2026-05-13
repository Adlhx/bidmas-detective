@echo off
title BIDMAS Detective - Code Breaker
color 0A
echo.
echo  ============================================
echo    BIDMAS Detective: Code Breaker
echo  ============================================
echo.
echo  Step 1: Installing Flask...
pip install flask -q
echo  Flask ready!
echo.
echo  Step 2: Starting the server...
echo.
echo  ============================================
echo    Open your browser and go to:
echo    http://127.0.0.1:5000
echo  ============================================
echo.
echo  Press CTRL+C to stop the server.
echo.
python app.py
pause
