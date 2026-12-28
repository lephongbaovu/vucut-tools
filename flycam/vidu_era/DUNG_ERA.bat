@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Dung Era City 3D - vucut
del /q era\ERA_XONG.txt nen5duan\XONG.txt nen5duan\DUNG_GIUA.txt 2>nul
echo Dang dung lai vai giay Era City. De may chay, dung tat cua so nay.
blender\5.3\python\bin\python.exe dung_5duan.py
set N=0
:lai
blender\blender.exe -b era\era.blend --python era\chay_era.py -- "%~dp0era\exr2" 96 4051-4182
set /a N+=1
if not exist era\ERA_XONG.txt if %N% lss 6 goto lai
echo XONG.
