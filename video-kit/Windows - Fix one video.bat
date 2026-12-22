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
"%PY%" -m pip install --quiet --upgrade edge-tts imageio-ffmpeg pillow
echo.
echo ===== একটি নির্দিষ্ট ভিডিও নতুন করে তৈরি =====
echo ভিডিওর নাম লিখুন, যেমন video_c2_3.mp4  (একাধিক হলে কমা দিয়ে)
set "FN="
set /p "FN=ভিডিওর নাম: "
if "%FN%"=="" goto end
echo.
echo কণ্ঠ বাছুন:  1 = নিয়ম অনুযায়ী (পালা করে)   2 = মহিলা   3 = পুরুষ
set "VC=1"
set /p "VC=নম্বর লিখে Enter চাপুন (শুধু Enter চাপলে 1): "
set "VOPT=--voice alternate"
if "%VC%"=="2" set "VOPT=--voice female"
if "%VC%"=="3" set "VOPT=--voice male"
"%PY%" make_videos.py --file "%FN%" %VOPT%
:end
pause
