@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Dung phim 3D - vucut
if not exist blender\5.3\python\bin\python.exe (
  echo Khong thay Blender trong thu muc nay.
  pause
  exit /b
)
echo Dang cho va dung phim 3D cho Claude. De cua so nay mo, dung tat may.
blender\5.3\python\bin\python.exe cho_viec.py
echo XONG.
pause
