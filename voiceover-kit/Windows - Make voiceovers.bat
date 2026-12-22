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
echo Python পাওয়া গেছে: %PY%
echo মহিলা ও পুরুষ কণ্ঠ পালা করে ভয়েসওভার তৈরি শুরু হচ্ছে...
"%PY%" -m pip install --quiet --upgrade edge-tts
"%PY%" make_voiceovers.py %*
pause
