cd /root/qh; S=/root/vucut/buondon/s3d
for s in A B G H I1 I2 I3 I4; do /root/bl/bin/python hauqh.py $s $S/qh_$s 2 $1; done
while ! grep -q XONG2 het.log; do sleep 5; done
for s in D C; do /root/bl/bin/python hauqh.py $s $S/qh_$s 2 $1; done; echo xong$1 >> /tmp/hk2.log
