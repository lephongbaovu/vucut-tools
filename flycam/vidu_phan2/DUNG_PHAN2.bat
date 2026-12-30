@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Dung phim Phan 2 - vucut
echo Dang dung phim Phan 2: 9 khu do thi. De may chay, dung tat cua so nay.
blender\5.3\python\bin\python.exe ghep.py
del /q phan2\P2_XONG.txt nen5duan\XONG.txt nen5duan\DUNG_GIUA.txt 2>nul
blender\blender.exe -b phan2\phan2.blend --python phan2\chay2.py -- "%~dp0phan2\exr" 72 /420
del /q phan2\P2_XONG.txt 2>nul
blender\5.3\python\bin\python.exe dung_5duan.py
set N=0
:lai
blender\blender.exe -b phan2\phan2.blend --python phan2\chay2.py -- "%~dp0phan2\exr" 72
set /a N+=1
if not exist phan2\P2_XONG.txt if %N% lss 8 goto lai
echo XONG. Anh nhan Claude la da xong nhe.
pause
