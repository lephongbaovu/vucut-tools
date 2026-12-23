@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Dung nen ban do - vucut
if not exist blender\5.3\python\bin\python.exe (
  echo Khong thay Blender trong thu muc nay.
  pause
  exit /b
)
del /q nen\XONG.txt nen\DUNG_GIUA.txt 2>nul
echo Dang dung nen ban do ve tinh bang CPU may anh. De may chay, dung tat cua so nay.
blender\5.3\python\bin\python.exe dung_nen.py
echo XONG. Anh nhan Claude la da xong nhe.
pause
