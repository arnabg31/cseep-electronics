@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY="
where py >nul 2>nul && set "PY=py"
if defined PY goto found
for /d %%D in ("%LOCALAPPDATA%\Python\pythoncore-*") do if exist "%%D\python.exe" set "PY=%%D\python.exe"
if defined PY goto found
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%D\python.exe" set "PY=%%D\python.exe"
if defined PY goto found
python -c "import sys" >nul 2>nul && set "PY=python"
if defined PY goto found
echo.
echo Python পাওয়া যায়নি। https://www.python.org/downloads/ থেকে Python ইনস্টল করুন
echo এবং ইনস্টলের সময় "Add Python to PATH" টিক দিন। তারপর আবার চালান।
pause
exit /b 1
:found
echo.
echo ===== Pexels থেকে বিষয়ভিত্তিক রিয়েল ছবি ও ভিডিও নামানো হচ্ছে =====
echo (প্রথমবার pexels-key.txt ফাইলে আপনার ফ্রি Pexels API key লিখে রাখুন)
echo.
"%PY%" get_stock_media.py %*
echo.
pause
