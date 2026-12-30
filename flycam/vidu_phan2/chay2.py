# blender -b phan2.blend --python chay2.py -- <ra> <mẫu> <khung a-b | i,j | /n> [%cỡ]
import bpy, json, math, os, sys, time, zipfile, numpy as np
from mathutils import Vector, Matrix
import glob, shutil   # GHEP_MOI: có bản cảnh mới gửi sang thì ghép lại rồi mở
_h = os.path.dirname(os.path.abspath(bpy.data.filepath)); _p = sorted(glob.glob(os.path.join(_h, 'moi.blend.[0-9][0-9]'))); _m = os.path.join(_h, 'phan2_moi.blend')
if _p and os.path.exists(os.path.join(_h, 'moi_du.txt')) and len(_p) == int(open(os.path.join(_h, 'moi_du.txt')).read()):
    with open(_m, 'wb') as o: [shutil.copyfileobj(open(f, 'rb'), o) for f in _p]
    [os.remove(f) for f in _p + [f for f in glob.glob(os.path.join(_h, 'exr', '*.exr')) if int(os.path.basename(f)[:4]) < 1240] + [f for f in glob.glob(os.path.join(_h, 'p2_*.zip')) if os.path.isfile(f)]]
[shutil.rmtree(f, ignore_errors=True) for f in glob.glob(os.path.join(_h, 'p2_*.zip')) if os.path.isdir(f)]
_n = os.path.join(os.path.dirname(_h), 'nen5duan')
if glob.glob(os.path.join(_n, 'va_*.zip.*')) and os.path.exists(os.path.join(_n, 'va_du.txt')):   # nền phải dựng lại vài đoạn
    import subprocess; os.remove(os.path.join(_n, 'va_du.txt')); [os.remove(f) for f in (os.path.join(_n, 'XONG.txt'), os.path.join(_n, 'DUNG_GIUA.txt')) if os.path.exists(f)]
    subprocess.run([os.path.join(os.path.dirname(_h), 'blender', '5.3', 'python', 'bin', 'python.exe'), os.path.join(os.path.dirname(_h), 'dung_5duan.py')])
if os.path.exists(_m) and not bpy.data.filepath.endswith('phan2_moi.blend'): bpy.ops.wm.open_mainfile(filepath=_m)
a = sys.argv[sys.argv.index('--') + 1:]; RA = a[0]; SPP = int(a[1]); CHI = a[2] if len(a) > 2 else ''; PT = int(a[3]) if len(a) > 3 else 100; os.makedirs(RA, exist_ok=True); H_ = os.path.dirname(os.path.abspath(bpy.data.filepath)); S = bpy.context.scene; cam = S.camera
try:
    import ctypes; k_ = ctypes.windll.kernel32; k_.SetThreadExecutionState(0x80000001); q_ = (ctypes.c_uint32 * 3)(1, 1, 0); k_.SetProcessInformation(ctypes.c_void_p(k_.GetCurrentProcess()), 4, ctypes.byref(q_), 12)
except Exception: pass
GOC = os.path.dirname(os.path.abspath(RA)); log = open(os.path.join(GOC, 'nhatky_p2.txt'), 'a', encoding='utf-8')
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
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = J['FOC'] * 36; cam.data.shift_x = 0; cam.data.shift_y = J['SH'] * J['FOC']
nay = lambda t, d=.8: 0. if t <= 0 else 1 - math.exp(-5.2 * t / d) * math.cos(5.2 * t / d); sm = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x)))
HIEN = json.loads(S['HIEN']); T0 = json.loads(S['T0']); RM = json.loads(S['RM']); LAN = [(np.array(P), v, k) for P, v, k in json.loads(S['LAN'])]; DL = [np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))] for P, v, k in LAN]; XEC = json.loads(S['XEC']); O = bpy.data.objects
GN = [(o, o['khu'], o['moc'], o['sockT']) for o in O if 'moc' in o and 'sockT' in o]; TO = [(o, o['khu'], o['moc'] + o.get('tre', 0.), o.get('quay')) for o in O if o.get('kieu') == 'moc']; NUOC = [(o, o['khu'], o['moc']) for o in O if o.get('kieu') == 'nuoc']; COL = {c.name[4:]: c for c in S.collection.children if c.name.startswith('KHU_')}
def khung(i):
    q = C[i]; t = q[1]; e = Vector(q[2:5]); g = Vector(q[5:8]); fw = (g - e).normalized(); r = Vector((fw.y, -fw.x, 0)).normalized(); u = r.cross(fw); cam.matrix_world = Matrix.Translation(e) @ Matrix((r, u, -fw)).transposed().to_4x4(); co = {}
    for k, c in COL.items():
        co[k] = any(x <= t <= y for x, y in HIEN[k if k == 'era' else k[1:]])
        if c.hide_render == co[k]: c.hide_render = not co[k]
        if c.hide_viewport == co[k]: c.hide_viewport = not co[k]
    for o, k, m, s in GN:
        if co[k]:
            v = round(min(9., max(-1., t - m)), 4)
            w = getattr(o.modifiers[0].properties.inputs, s)
            if abs(w.value - v) > 1e-5: w.value = v; o.update_tag()
    for o, k, m, quay in TO:
        if not co[k]: continue
        s = max(.0005, nay(t - m)); o.hide_render = t <= m
        if abs(o.scale.z - s) > 1e-5: o.scale.z = s; o.scale.x = o.scale.y = min(1., .6 + .4 * s) if not quay else 1.
        if quay: o.scale = (max(.0005, nay(t - m)),) * 3; o.rotation_euler = (0, t * .12, 1.)
    for o, k, m in NUOC: o.hide_render = not (co[k] and t > m + .1)
    for k in co:
        if k == 'era' or not co[k]: continue
        t0 = T0[k[1:]]; bpy.data.materials['nen_' + k].node_tree.nodes['HIEN'].outputs[0].default_value = -1. if t < t0 - .75 else (RM[k] + 700.) * sm((t - t0 + .75) / 1.5) if t < t0 + 1. else 1e5
        n = bpy.data.materials['ranh_' + k].node_tree.nodes; n['CHAY'].outputs[0].default_value = sm((t - t0 + 1.35) / 1.1); n['MO'].outputs[0].default_value = 1. if t < t0 + 3.2 or t > 122 else 1 - .45 * sm((t - t0 - 3.2) / .8)
    for ten, li, p0 in XEC:
        P, v, k = LAN[li]
        if not co[k]: continue
        L = DL[li]; x = (p0 * L[-1] + v * t) % L[-1]; p = [np.interp(x, L, P[:, j]) for j in range(3)]; p2 = [np.interp(min(x + 3, L[-1]), L, P[:, j]) for j in range(3)]; o = O[ten]; o.location = p; o.hide_render = t < T0[k[1:]] + .6
        if math.hypot(p2[0] - p[0], p2[1] - p[1]) > .4: o.rotation_euler = (0, -math.atan2(p2[2] - p[2], math.hypot(p2[0] - p[0], p2[1] - p[1])), math.atan2(p2[1] - p[1], p2[0] - p[0]))
xong = lambda i: os.path.exists(os.path.join(RA, f'{i:04d}.exr')); con = [i for i in ks if not xong(i)]; ra('KHUNG', len(ks), 'con', len(con)); t0_ = time.time(); n = 0; cho = []
def goi(ds):
    if not ds: return
    z = os.path.join(GOC, f'p2_{ds[0]:04d}.zip')
    with zipfile.ZipFile(z + '.tmp', 'w', zipfile.ZIP_STORED) as f: [f.write(os.path.join(RA, f'{i:04d}.exr'), f'{i:04d}.exr') for i in ds]
    os.replace(z + '.tmp', z); ra('GOI', os.path.basename(z), len(ds))
for i in con:
    khung(i); S.render.filepath = os.path.join(RA, f'{i:04d}'); bpy.ops.render.render(write_still=True); n += 1; cho.append(i)
    if n % 10 == 0 or PT < 100: ra('XONG', i, f'{(time.time() - t0_) / n:.2f} s/khung', f'{n}/{len(con)}')
    if len(cho) >= 40 and len(a) < 5: goi(cho); cho = []
if len(a) < 5: goi(cho)
ra('HET', len(con), f'{time.time() - t0_:.0f} s'); open(os.path.join(GOC, 'P2_XONG.txt'), 'w').write(str(len(ks)))
