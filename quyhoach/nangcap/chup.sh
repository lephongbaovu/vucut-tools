# chup.sh <cảnh> <giây> [env...] : 1 khung thử
cd /root/qh2; T=$1; t=$2; rm -rf ra/$T; /root/bl/bin/python phimqh.py $T that 720 ${SP:-16} $t 2>&1 | grep -E "KH |Error|error|line" 
i=$(/root/bl/bin/python -c "
import json;J=json.load(open('/root/qh2/ra/$T/nhan.json'));print(int(round(($t-J['t0'])*30)))")
rm -f /tmp/tst/h/*; /root/bl/bin/python hauqh.py xem $T $i 2>&1 | tail -3; /root/bl/bin/python -c "
import cv2,glob; cv2.imwrite('/tmp/n/$3.jpg',cv2.resize(cv2.imread(glob.glob('/tmp/tst/h/*.webp')[0]),(720,1280),interpolation=cv2.INTER_AREA),[1,92])"
