@echo off
setlocal
chcp 936 >nul
set "PATCH=%~dp0"
set "GAME="

rem 1) 命令行参数：install.bat "D:/.../Classic"
if not "%~1"=="" if exist "%~1\STARTUP.MIX" set "GAME=%~1"
rem 2) 本脚本放在 Classic 目录里
if not defined GAME if exist "%PATCH%STARTUP.MIX" set "GAME=%PATCH%"
rem 3) 本脚本放在游戏根目录的 patch\ 里
if not defined GAME if exist "%PATCH%..\Classic\STARTUP.MIX" set "GAME=%PATCH%..\Classic"
rem 4) Steam 默认库
if not defined GAME if exist "C:/Program Files (x86)/Steam/steamapps/common/Blade Runner Enhanced Edition/Classic/STARTUP.MIX" set "GAME=C:/Program Files (x86)\Steam\steamapps\common\Blade Runner Enhanced Edition\Classic"
if not defined GAME if exist "G:/SteamLibrary/steamapps/common/Blade Runner Enhanced Edition/Classic/STARTUP.MIX" set "GAME=G:/SteamLibrary/steamapps/common/Blade Runner Enhanced Edition\Classic"

if not defined GAME (
  echo 找不到游戏目录。
  echo 请把游戏的 Classic 文件夹拖到本文件上再执行，例如：
  echo     install.bat "D:/Steam/steamapps/common/Blade Runner Enhanced Edition/Classic"
  pause
  exit /b 1
)

echo 目标目录：%GAME%
if not exist "%GAME%\SUBTITLES.MIX.bak" (
  copy /Y "%GAME%\SUBTITLES.MIX" "%GAME%\SUBTITLES.MIX.bak" >nul
  echo 已备份原始字幕包 -^> SUBTITLES.MIX.bak
) else (
  echo 已存在 SUBTITLES.MIX.bak，跳过备份
)

copy /Y "%PATCH%SUBTITLES_CN.MIX" "%GAME%\SUBTITLES.MIX" >nul && echo 已安装中文字幕包
copy /Y "%PATCH%BRCN.TTF" "%GAME%\BRCN.TTF" >nul && echo 已安装中文字体
echo.
echo 完成。启动方式：Classic\ScummVM\scummvm.exe --config=scummvm-bladerunner.ini bladerunner-rc
pause
