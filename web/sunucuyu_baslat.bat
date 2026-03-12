@echo off
cd /d "%~dp0"
echo.
echo  Sunucu baslatiliyor...
echo  Tarayicida acin: http://localhost:8888
echo  Durdurmak icin bu pencereyi kapatin.
echo.
python -m http.server 8888
pause
