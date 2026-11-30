@echo off
setlocal
chcp 936 >nul
set "GAME="

if not "%~1"=="" if exist "%~1\STARTUP.MIX" set "GAME=%~1"
if not defined GAME if exist "%~dp0STARTUP.MIX" set "GAME=%~dp0"
if not defined GAME if exist "%~dp0..\Classic\STARTUP.MIX" set "GAME=%~dp0..\Classic"
if not defined GAME if exist "C:/Program Files (x86)/Steam/steamapps/common/Blade Runner Enhanced Edition/Classic/STARTUP.MIX" set "GAME=C:/Program Files (x86)\Steam\steamapps\common\Blade Runner Enhanced Edition\Classic"
if not defined GAME if exist "G:/SteamLibrary/steamapps/common/Blade Runner Enhanced Edition/Classic/STARTUP.MIX" set "GAME=G:/SteamLibrary/steamapps/common/Blade Runner Enhanced Edition\Classic"

if not defined GAME (
  echo 找不到游戏目录，请把 Classic 文件夹拖到本文件上再执行。
  pause
  exit /b 1
)

echo 目标目录：%GAME%
if exist "%GAME%\SUBTITLES.MIX.bak" (
  copy /Y "%GAME%\SUBTITLES.MIX.bak" "%GAME%\SUBTITLES.MIX" >nul
  echo 已恢复原始 SUBTITLES.MIX
) else (
  echo 没有找到 SUBTITLES.MIX.bak，字幕包未改动
)
if exist "%GAME%\BRCN.TTF" (
  del /Q "%GAME%\BRCN.TTF"
  echo 已删除 BRCN.TTF
)
echo.
echo 卸载完成。
pause
