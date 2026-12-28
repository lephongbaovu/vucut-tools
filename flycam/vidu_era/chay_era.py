# blender -b era.blend --python chay_era.py -- <ra> <mẫu> <khung a-b | i,j | /n> [%cỡ]
import bpy, json, math, os, sys, time, glob, zipfile, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]; RA = a[0]; SPP = int(a[1]); CHI = a[2] if len(a) > 2 else ''; PT = int(a[3]) if len(a) > 3 else 100; os.makedirs(RA, exist_ok=True); H_ = os.path.dirname(os.path.abspath(bpy.data.filepath)); S = bpy.context.scene; cam = S.camera
try:
    import ctypes; k_ = ctypes.windll.kernel32; k_.SetThreadExecutionState(0x80000001); q_ = (ctypes.c_uint32 * 3)(1, 1, 0); k_.SetProcessInformation(ctypes.c_void_p(k_.GetCurrentProcess()), 4, ctypes.byref(q_), 12)
except Exception: pass
log = open(os.path.join(os.path.dirname(RA) or '.', 'nhatky_era.txt'), 'a', encoding='utf-8')
def ra(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); log.write(s + '\n'); log.flush()
pr = bpy.context.preferences.addons['cycles'].preferences; kieu = None
for k in ('OPTIX', 'CUDA'):
    try:
        pr.compute_device_type = k; pr.refresh_devices()
        if [d for d in pr.devices if d.type == k]: kieu = k; break
    except Exception: pass
for d in pr.devices: d.use = d.type == kieu
S.cycles.device = 'GPU' if kieu else 'CPU'; S.cycles.denoiser = 'OPTIX' if kieu == 'OPTIX' else 'OPENIMAGEDENOISE'; S.cycles.samples = SPP; S.render.resolution_percentage = PT; ra('THIET BI', kieu, 'mau', SPP)
J = json.load(open(os.path.join(H_, 'cam.json'))); C = {int(q[0]): q for q in J['cams']}; ks = sorted(C)
if '-' in CHI: x, y = map(int, CHI.split('-')); ks = [i for i in ks if x <= i <= y]
elif CHI.startswith('/'): ks = ks[::int(CHI[1:])]
elif CHI: ks = [i for i in map(int, CHI.split(',')) if i in C]
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = J['FOC'] * 36; cam.data.shift_x = 0
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x))); nay = lambda t, d=.8: 0. if t <= 0 else 1 - math.exp(-5.2 * t / d) * math.cos(5.2 * t / d)
MOC = {'pho': 127.2, 'xh': 132.3, 'mall': 134.4, 'truong': 136.5}; CAYT = 119.4   # giây phim mọc lên của từng nhóm
NHA = [o for o in bpy.data.objects if o.get('kieu') in ('nha', 'chu')]; CAY = [o for o in bpy.data.objects if o.get('kieu') == 'cay']; SZ = {o.name: tuple(o.scale) for o in NHA + CAY}; Z0 = {o.name: o.location.z for o in NHA}; TC = {o.name: CAYT + (hash((round(o.location.x), round(o.location.y))) % 100) / 100 * .7 + (.004 * math.hypot(o.location.x, o.location.y)) for o in CAY}
LAN = json.loads(S['LAN']); XEC = json.loads(S['XEC']); DD = []
for P, v, n in LAN: P = np.array(P); DD.append((P, np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))], v))
PH = [(PX, ) for PX in ()]; SH = J['SH']; asp = 1920 / 1080
# tâm ảnh lệch dọc: flycam đặt điểm nhìn ở H·8/18 + SH
xong = lambda i: os.path.exists(os.path.join(RA, f'{i:04d}.exr')); con = [i for i in ks if not xong(i)]; ra('KHUNG', len(ks), 'con', len(con)); t0 = time.time(); n = 0; cho = []
def goi(ds):
    if not ds: return
    z = os.path.join(os.path.dirname(RA) or '.', f'era_{ds[0]:04d}.zip')
    with zipfile.ZipFile(z + '.tmp', 'w', zipfile.ZIP_STORED) as f: [f.write(os.path.join(RA, f'{i:04d}.exr'), f'{i:04d}.exr') for i in ds]
    os.replace(z + '.tmp', z); ra('GOI', os.path.basename(z), len(ds))
for i in con:
    q = C[i]; t = q[1]; e = Vector(q[2:5]); g = Vector(q[5:8]); fw = (g - e).normalized(); r = Vector((fw.y, -fw.x, 0)).normalized(); u = r.cross(fw); cam.matrix_world = Matrix.Translation(e) @ Matrix((r, u, -fw)).transposed().to_4x4()
    cam.data.shift_y = SH * J['FOC']
    for o in NHA:
        T = MOC[o['nhom']]; tr = float(o.get('tre', .5)); k = max(0., nay(t - T - tr)); an = k <= .004
        if o['kieu'] == 'chu': k = 1.; an = t < T + 1.0
        if o.hide_render != an: o.hide_render = an
        if not an and o['kieu'] == 'nha': s = SZ[o.name]; o.scale = (s[0], s[1], s[2] * k)
    for o in CAY:
        k = max(0., nay(t - TC[o.name], .9)); an = k <= .01
        if o.hide_render != an: o.hide_render = an
        if not an and abs(o.scale.x - SZ[o.name][0] * k) > 1e-4: s = SZ[o.name]; o.scale = (s[0] * k, s[1] * k, s[2] * k)
    for ten, li, p0 in XEC:
        P, L, v = DD[li]; x = (p0 * L[-1] + v * t) % L[-1]; o = bpy.data.objects[ten]; X, Y = np.interp(x, L, P[:, 0]), np.interp(x, L, P[:, 1]); X2, Y2 = np.interp(x + 3, L, P[:, 0]), np.interp(x + 3, L, P[:, 1]); o.location.x, o.location.y = float(X), float(Y)
        if math.hypot(X2 - X, Y2 - Y) > .5: o.rotation_euler.z = math.atan2(Y2 - Y, X2 - X)
    S.render.filepath = os.path.join(RA, f'{i:04d}'); bpy.ops.render.render(write_still=True); n += 1; cho.append(i)
    if n % 10 == 0: ra('XONG', i, f'{(time.time() - t0) / n:.2f} s/khung', f'{n}/{len(con)}')
    if len(cho) >= 40 and len(a) < 5: goi(cho); cho = []
if len(a) < 5: goi(cho)
ra('HET', len(con), f'{time.time() - t0:.0f} s'); open(os.path.join(os.path.dirname(RA) or '.', 'ERA_XONG.txt'), 'w').write(str(len(ks)))
