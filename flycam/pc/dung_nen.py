# Dựng khung thô (máy dò tia flycam) trên máy anh Vũ — chạy bằng python của Blender: DUNG_NEN.bat
# Đầu vào nen\in (đóng gói bởi VUCUT_PC=… vc.py build), nen\khung.txt, nen\khoa.json → ra nen\kq\*.jpg + *d.png, gom goi_XXXX.zip (300 khung) để Claude lấy về.
import json, os, subprocess, sys, time, zipfile
G = os.path.dirname(os.path.abspath(__file__)); _o = os.path.join(G, 'nen_o.txt'); N = os.path.join(G, open(_o).read().strip()) if os.path.exists(_o) else os.path.join(G, 'nen'); KQ = os.path.join(N, 'kq'); os.makedirs(KQ, exist_ok=True)
import glob, shutil
zs = sorted(glob.glob(os.path.join(N, 'in_*.zip')))
if zs:   # gói đầu vào mới → giải nén, xoá kết quả của gói cũ
    shutil.rmtree(os.path.join(N, 'in'), ignore_errors=True); shutil.rmtree(KQ, ignore_errors=True); os.makedirs(KQ)
    [os.remove(f) for f in glob.glob(os.path.join(N, 'goi_*.zip')) + glob.glob(os.path.join(N, 'da_goi.json'))]
    for z in zs: zipfile.ZipFile(z).extractall(os.path.join(N, 'in')); os.remove(z)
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
    z = os.path.join(N, f'goi_{ds[0]:04d}.zip'); t = z + '.tmp'
    with zipfile.ZipFile(t, 'w', zipfile.ZIP_STORED) as f:
        for i in ds: f.write(os.path.join(KQ, f'{i:04d}.jpg'), f'{i:04d}.jpg'); f.write(os.path.join(KQ, f'{i:04d}d.png'), f'{i:04d}d.png')
    os.replace(t, z); DG.update(ds); json.dump(sorted(DG), open(dg, 'w')); ra('GOI', os.path.basename(z), len(ds))
con = [i for i in ks if not xong(i)]; ra('BAT DAU', len(ks), 'khung, con', len(con), 'luong', os.cpu_count())
NP = int(os.environ.get('NEN_TIEN_TRINH', '2')); nc = os.cpu_count() or 8   # nhiều tiến trình song song: máy dò tia không giãn hết 20 luồng trong 1 tiến trình
env = dict(os.environ, FC_RA=KQ, FC_LUONG=str(max(2, nc // NP)))
t0 = time.time(); n = 0; cho = [i for i in ks if xong(i) and i not in DG]
if con:
    import threading, queue; q = queue.Queue(); PS = []
    for k in range(NP):
        p = subprocess.Popen([os.path.join(N, 'flycam.exe') if os.path.exists(os.path.join(N, 'flycam.exe')) else os.path.join(G, 'flycam.exe'), os.path.join(N, 'in'), str(J['W']), str(J['mau'])], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env, text=True)
        p.stdin.write('\n'.join(map(str, con[k::NP])) + '\n'); p.stdin.close(); PS.append(p)
        threading.Thread(target=lambda p=p: ([q.put(l) for l in p.stdout], q.put(None)), daemon=True).start()
    het = 0
    while het < NP:
        l = q.get()
        if l is None: het += 1; continue
        if l.startswith('KHUNG'):
            n += 1; cho.append(int(l.split()[1]))
            if n % 30 == 0: ra('KHUNG', l.split()[1], f'{(time.time() - t0) / n:.2f} s/khung', f'{n}/{len(con)}')
            if len(cho) >= 150: goi(sorted(cho)); cho = []
    ra('MAY DUNG THOAT', [p.wait() for p in PS])
goi(cho); goi(ks)
ok = all(xong(i) for i in ks); open(os.path.join(N, 'XONG.txt' if ok else 'DUNG_GIUA.txt'), 'w').write(str(len(ks))); ra('XONG' if ok else 'CON THIEU', f'{time.time() - t0:.0f} s')
