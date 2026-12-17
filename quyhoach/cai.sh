#!/bin/bash
# Cài máy dựng Blender cho phim quy hoạch (chạy 1 lần mỗi máy mới): bash ~/.vucut/repo/quyhoach/cai.sh
set -e; R=~/.vucut/repo
[ -x /root/bl/bin/python ] || uv venv -q -p 3.13 /root/bl
/root/bl/bin/python -c "import bpy,cv2,shapely,scipy,numba,OpenEXR,fontTools" 2>/dev/null || uv pip install -q -p /root/bl/bin/python bpy==5.3.1 numpy opencv-python-headless pillow shapely scipy openexr numba fonttools
mkdir -p /root/qh/ra /root/phim/ra /tmp/tst; cp $R/quyhoach/*.py $R/quyhoach/*.sh /root/qh/; cp $R/phim/{the,docu,phim,hau,lut}.py /root/phim/
[ -f /root/phim/lut.npy ] || (cd /root/phim && /root/bl/bin/python lut.py)
echo "✓ máy dựng sẵn sàng: /root/bl · /root/qh · /root/phim"
