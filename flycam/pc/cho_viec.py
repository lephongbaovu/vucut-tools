# Chờ và chạy việc dựng phim cho vucut (chỉ 2 loại việc: Blender dựng khung, máy dò tia dựng nền). DUNG_PHIM.bat gọi. Tự tắt khi có viec\HET.txt hoặc 3 giờ không có việc mới.
import json, os, subprocess, sys, time, glob, zipfile, shutil
G = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(G, 'phim'); V = os.path.join(P, 'viec'); os.makedirs(V, exist_ok=True)
try:
    import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
except Exception: pass
log = open(os.path.join(P, 'nhatky.txt'), 'a', encoding='utf-8')
def ra(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); log.write(s + '\n'); log.flush()
def mo_goi(j, d):   # ghép các mảnh ≤ 24 MB → zip → giải nén
    os.makedirs(d, exist_ok=True); t = os.path.join(d, '_goi.zip')
    with open(t, 'wb') as f:
        for m in j['manh']: f.write(open(os.path.join(V, m), 'rb').read())
    zipfile.ZipFile(t).extractall(d); os.remove(t); [os.remove(os.path.join(V, m)) for m in j['manh']]
def chay(f):
    j = json.load(open(f, encoding='utf-8')); d = os.path.join(P, j['canh']); n = os.path.splitext(os.path.basename(f))[0]; ra('VIEC', n, j['loai'], j['canh'])
    if j.get('manh'):
        while not all(os.path.exists(os.path.join(V, m)) for m in j['manh']): time.sleep(2)
        time.sleep(2); mo_goi(j, d)
    nk = open(os.path.join(P, n + '.log'), 'w', encoding='utf-8')
    if j['loai'] == 'blender': c = [os.path.join(G, 'blender', 'blender.exe'), '-b', os.path.join(d, 'canh.blend'), '--python', os.path.join(d, 'chay_phim.py'), '--', os.path.join(P, j['ra']), *map(str, j['tham'])]; r = subprocess.run(c, stdout=nk, stderr=subprocess.STDOUT).returncode
    elif j['loai'] == 'nen': e = dict(os.environ, NEN_TIEN_TRINH='2'); r = subprocess.run([sys.executable, os.path.join(G, 'dung_nen.py')], stdout=nk, stderr=subprocess.STDOUT, env=e).returncode
    else: r = 'loai la'
    ra('XONG', n, r); open(os.path.join(P, n + '.xong'), 'w').write(str(r))
ra('SAN SANG'); cuoi = time.time(); da = set(os.path.basename(x)[:-5] for x in glob.glob(os.path.join(P, '*.xong'))); dang = {}
import threading
while time.time() - cuoi < 3 * 3600 and not os.path.exists(os.path.join(V, 'HET.txt')):
    for f in sorted(glob.glob(os.path.join(V, '*.json'))):
        n = os.path.splitext(os.path.basename(f))[0]
        if n in da: continue
        try: loai = json.load(open(f, encoding='utf-8'))['loai']
        except Exception: continue
        if loai in dang and dang[loai].is_alive(): continue   # card và CPU mỗi bên 1 việc
        da.add(n); dang[loai] = threading.Thread(target=chay, args=(f,)); dang[loai].start(); cuoi = time.time()
    if any(t.is_alive() for t in dang.values()): cuoi = time.time()
    time.sleep(3)
ra('TAT')
