@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Dung Blender 3D - vucut
if not exist blender\blender.exe (
  echo Khong thay blender\blender.exe trong thu muc nay. Hay chay CHAY_THU.bat truoc de tai Blender.
  pause
  exit /b
)
echo Dang dung cac canh 3D bang card do hoa. De may chay, dung tat cua so nay.
echo Khung hinh luu vao bl\khung_bl. Xong se hien chu XONG.
blender\blender.exe -b bl\canh.blend --python bl\chay_bl.py -- "%~dp0bl\khung_bl" > bl\nhatky_bl.txt 2>&1
echo XONG > bl\xong.txt
echo XONG. Anh nhan Claude la da xong nhe.
pause
