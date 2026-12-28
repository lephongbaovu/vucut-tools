# Dựng khung thô (máy dò tia flycam) trên máy anh Vũ — chạy bằng python của Blender: DUNG_NEN.bat
# Đầu vào nen\in (đóng gói bởi VUCUT_PC=… vc.py build), nen\khung.txt, nen\khoa.json → ra nen\kq\*.jpg + *d.png, gom goi_XXXX.zip (300 khung) để Claude lấy về.
import json, os, subprocess, sys, time, zipfile
G = os.path.dirname(os.path.abspath(__file__)); _o = os.path.join(G, 'nen_o.txt'); N = os.path.join(G, open(_o).read().strip()) if os.path.exists(_o) else os.path.join(G, 'nen'); KQ = os.path.join(N, 'kq'); os.makedirs(KQ, exist_ok=True)
import glob, shutil
_m = {}
for f in sorted(glob.glob(os.path.join(N, 'in_*.zip.*')) + glob.glob(os.path.join(N, 'va_*.zip.*'))): _m.setdefault(f.rsplit('.', 1)[0], []).append(f)   # ghép các mảnh 24 MB
for z, fs in _m.items():
    with open(z + '.tmp', 'wb') as o: [shutil.copyfileobj(open(f, 'rb'), o) for f in fs]
    os.replace(z + '.tmp', z); [os.remove(f) for f in fs]
zs = sorted(glob.glob(os.path.join(N, 'in_*.zip')))
if zs:   # gói đầu vào mới → giải nén, xoá kết quả của gói cũ
    shutil.rmtree(os.path.join(N, 'in'), ignore_errors=True); shutil.rmtree(KQ, ignore_errors=True); os.makedirs(KQ)
    [os.remove(f) for f in glob.glob(os.path.join(N, 'goi_*.zip')) + glob.glob(os.path.join(N, 'da_goi.json'))]
    for z in zs: zipfile.ZipFile(z).extractall(os.path.join(N, 'in')); os.remove(z)
va = glob.glob(os.path.join(N, 'va_*.zip'))
if va:   # gói vá: chỉ thay vài file dữ liệu, dựng lại các khung trong khung.txt
    shutil.rmtree(KQ, ignore_errors=True); os.makedirs(KQ); [os.remove(f) for f in glob.glob(os.path.join(N, 'goi_*.zip')) + glob.glob(os.path.join(N, 'da_goi.json'))]
    for z in va: zipfile.ZipFile(z).extractall(os.path.join(N, 'in')); os.remove(z)
J = json.load(open(os.path.join(N, 'khoa.json'))); ks = [int(x) for x in open(os.path.join(N, 'khung.txt')).read().split()]
log = open(os.path.join(N, 'nhatky_nen.txt'), 'a', encoding='utf-8'); ra = lambda *x: (print(*x, flush=True), log.write(' '.join(map(str, x)) + '\n'), log.flush())
try:
    import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # không cho máy ngủ khi đang dựng
except Exception: pass
dg = os.path.join(N, 'da_goi.json'); DG = set(json.load(open(dg))) if os.path.exists(dg) else set()
xong = lambda i: os.path.exists(os.path.join(KQ, f'{i:04d}d.png'))
def goi(ds):
    ds = sorted(i for i in ds if i not in DG and xong(i))
    if not ds: return
    if len(ds) > 130: [goi(ds[x:x + 120]) for x in range(0, len(ds), 120)]; return
    z = os.path.join(N, f'goi_{ds[0]:04d}.zip'); t = z + '.tmp'
    with zipfile.ZipFile(t, 'w', zipfile.ZIP_STORED) as f:
        for i in ds: f.write(os.path.join(KQ, f'{i:04d}.jpg'), f'{i:04d}.jpg'); f.write(os.path.join(KQ, f'{i:04d}d.png'), f'{i:04d}d.png')
    os.replace(t, z); DG.update(ds); json.dump(sorted(DG), open(dg, 'w')); ra('GOI', os.path.basename(z), len(ds))
import threading, queue
def chinh():   # chinh.txt = "tiến_trình luồng", đổi được khi đang chạy
    try: a, b = open(os.path.join(N, 'chinh.txt')).read().split(); return int(a), int(b)
    except Exception: return 1, 16
def khong_ham(p):   # Windows 11 tự hãm tiến trình chạy nền (EcoQoS) → chậm 4–5 lần; tắt hãm cho riêng tiến trình dựng
    try:
        import ctypes; k = ctypes.windll.kernel32; h = ctypes.c_void_p(int(p._handle)) if p else ctypes.c_void_p(k.GetCurrentProcess())
        a = (ctypes.c_uint32 * 3)(1, 1, 0); r = k.SetProcessInformation(h, 4, ctypes.byref(a), 12); ra('TAT HAM', r)
    except Exception as e: ra('khong tat duoc ham', e)
SRC = os.path.abspath(__file__); MT = os.path.getmtime(SRC)   # file này đổi → tự nạp bản mới
HET = os.path.join(N, 'HET.txt'); con = [i for i in ks if not xong(i)]; ra('BAT DAU', len(ks), 'khung, con', len(con), 'luong', os.cpu_count())
goi([i for i in ks if xong(i)]); cho = []
while con and not os.path.exists(HET):
    cd = chinh(); q = queue.Queue(); PS = []; t0 = time.time(); n = 0; het = 0; ra('CHAY', *cd, 'con', len(con), time.strftime('%H:%M:%S'))
    for k in range(cd[0]):
        p = subprocess.Popen([next(f for f in (os.path.join(N, 'flycam.exe'), os.path.join(G, 'flycam.exe')) if os.path.exists(f)), os.path.join(N, 'in'), str(J['W']), str(J['mau'])], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=dict(os.environ, FC_RA=KQ, FC_LUONG=str(cd[1])), text=True); PS.append(p); khong_ham(p)
        def dut(p=p, d='\n'.join(map(str, con[k::cd[0]])) + '\n'):
            try: p.stdin.write(d); p.stdin.close()
            except Exception: pass
        threading.Thread(target=dut, daemon=True).start()
        threading.Thread(target=lambda p=p: ([q.put(l) for l in p.stdout], q.put(None)), daemon=True).start()
    while het < cd[0]:
        l = q.get()
        if l is None: het += 1; continue
        if l.startswith('KHUNG'):
            n += 1; cho.append(int(l.split()[1]))
            if n % 20 == 0: ra('KHUNG', l.split()[1], f'{(time.time() - t0) / n:.2f} s/khung', n, time.strftime('%H:%M:%S'))
            if os.path.exists(HET) or chinh() != cd or os.path.getmtime(SRC) != MT: [p.kill() for p in PS]
            if len(cho) >= 120: goi(cho); cho = []
    ra('THOAT', [p.wait() for p in PS]); con = [i for i in con if not xong(i)]
    if os.path.getmtime(SRC) != MT: goi(cho); log.close(); sys.exit(subprocess.call([sys.executable, SRC]))
goi(cho); goi(ks)
ok = all(xong(i) for i in ks); open(os.path.join(N, 'XONG.txt' if ok else 'DUNG_GIUA.txt'), 'w').write(str(len(ks))); ra('XONG' if ok else 'DUNG')
