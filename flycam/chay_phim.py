# Dựng khung TRỌN PHIM (cảnh của bl_phim.py): blender -b canh.blend --python chay_phim.py -- <ra> [mẫu] [khung a-b | i,j,k | /n] [% cỡ]
import bpy, json, math, os, sys, time, glob, zipfile, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]; RA = a[0]; SPP = int(a[1]) if len(a) > 1 else 48; CHI = a[2] if len(a) > 2 else ''; PT = int(a[3]) if len(a) > 3 else 100; os.makedirs(RA, exist_ok=True); S = bpy.context.scene; cam = S.camera; ra = lambda *x: print(*x, flush=True)
try:
    import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
except Exception: pass
pr = bpy.context.preferences.addons['cycles'].preferences; kieu = None
for k in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
    try:
        pr.compute_device_type = k; pr.refresh_devices()
        if [d for d in pr.devices if d.type == k]: kieu = k; break
    except Exception: pass
for d in pr.devices: d.use = (d.type == kieu)
S.cycles.device = 'GPU' if kieu else 'CPU'; S.cycles.denoiser = 'OPTIX' if kieu == 'OPTIX' else 'OPENIMAGEDENOISE'; S.cycles.denoising_use_gpu = True; S.cycles.samples = SPP; S.render.use_persistent_data = True; S.render.resolution_percentage = PT; S.cycles.use_auto_tile = False
ra('THIET BI', kieu, [(d.name, d.type, d.use) for d in pr.devices])
J = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'phim.json'))); O = bpy.data.objects; D = np.array(J['d']); NF = len(D); FOC = J['FOC']; SH = J['SH']
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x)))
nay = lambda t, d=.75: 0. if t <= 0 else 1 - math.exp(-5.5 * t / d) * math.cos(6 * t / d)
TD = np.convolve(np.pad(D, 7, 'edge'), np.ones(15) / 15, 'valid')
TDc = np.convolve(np.pad(np.array(J.get('d_cu', J['d'])), 7, 'edge'), np.ones(15) / 15, 'valid')   # dựng lại 1 đoạn: xe phải khớp vị trí với đoạn cũ ở hai đầu
class Tuyen:
    def __init__(s, r):
        s.r = r; s.o = O[r['ten']]; s.p = np.array(r['p']); s.L = np.r_[0, np.cumsum(np.hypot(*np.diff(s.p[:, :2], axis=0).T))]; s.wr = r['rong']; s.k = r['k']; s.w = np.maximum(s.wr, TD * {'SAT': .010, 'NHANH': .0055, 'VONG': .0085}.get(s.k, .0115)); kw = {'SAT': .010, 'NHANH': .0055, 'VONG': .0085}.get(s.k, .0115); ph = lambda D_: np.r_[0, np.cumsum(np.maximum(24., .85 * np.maximum(s.wr, D_ * kw)))[:-1] / 30]; s.phi = ph(TD)
        if 'd_cu' in J: i0, i1 = J['doan']; pc = ph(TDc); s.phi = s.phi + (pc[i0] - s.phi[i0]) + np.clip((np.arange(NF) - i0) / (i1 - i0), 0, 1) * ((pc[i1] - pc[i0]) - (s.phi[i1] - s.phi[i0]))
    def tai(s, u): x = np.interp(u, s.L, s.p[:, 0]); y = np.interp(u, s.L, s.p[:, 1]); z = np.interp(u, s.L, s.p[:, 2]); return x, y, z
TY = [Tuyen(r) for r in J['tuyen']]; NHA = [o for o in O if o.get('kieu') in ('nha', 'nuoc')]; CAY = [o for o in O if o.get('kieu') == 'cay']; KT = [k['t'] for k in J['khu']]; POOL = [[O[f'xe{i}_{j}'] for j in range(46)] for i in range(10)]
a_, b_ = (np.array(q) for q in J['bang']); run = float(np.hypot(*(b_ - a_)[:2])); ux = (b_ - a_)[:2] / run; hbay = math.atan2(ux[1], ux[0])
BAY = [('ha', 24.6), ('cat', 27.0), ('ha', 21.2), ('ha', 45.0), ('cat', 43.5), ('ha', 40.2), ('cat', 47.6), ('ha', 49.3), ('cat', 51.6), ('ha', 55.0)]
def maybay(loai, u):   # u = giây so với lúc chạm/nhấc bánh → (dọc trục, cao, chúi) hoặc None
    if loai == 'ha':
        if u < -9 or u > 5: return None
        if u < 0: x = 420 + 270 * u; z = -270 * u * math.tan(math.radians(5.5)); return x, z, .05
        return 420 + 270 * u - 21 * u * u, 0., .05 * max(0, 1 - u)
    if u < -5 or u > 10: return None
    if u < 0: return 1750 + 250 * u + 20 * u * u, 0., 0.
    return 1750 + 250 * u + 6 * u * u, 26 * u + 9 * u * u, min(.22, .16 * u)
def dat_khung(k):
    i = int(k[0]); t = i / 30; d = float(D[i]); o = Vector(k[1:4]); tg = Vector(k[4:7]); fw = (tg - o).normalized(); r = Vector((fw.y, -fw.x, 0)).normalized(); u = r.cross(fw); cam.matrix_world = Matrix.Translation(o) @ Matrix((r, u, -fw)).transposed().to_4x4(); cam.data.clip_start = max(.5, d * .01)
    on, fn, rn, un = (np.array(v) for v in (o, fw, r, u))
    def anh(x, y, z): q = np.c_[x - on[0], y - on[1], z - on[2]]; zc = q @ fn; zz = np.maximum(zc, 1e-3); return .5 + q @ rn / zz * FOC, q @ un / zz * FOC, zc
    for q in NHA:
        n, g = q['khu'], q['nhom']; v = max(0., nay(t - KT[n] - .13 * (g - 1), .85)) if q['kieu'] == 'nha' else 1. * (t > KT[n] - .3); an = v <= .004; q.hide_render != an and setattr(q, 'hide_render', an)
        if not an and q['kieu'] == 'nha' and abs(q.scale.z - v) > 1e-4: q.scale.z = v
    for q in CAY:
        v = max(0., nay(t - KT[q['khu']] - .2 - .16 * q['nhom'], .8)) * q['co']; an = v <= .02; q.parent.hide_render != an and setattr(q.parent, 'hide_render', an)
        if q.hide_render != an: q.hide_render = an
        if not an and abs(q.scale.x - v) > 1e-4: q.scale = (v, v, v)
    cho = [[] for _ in range(10)]
    for s in TY:
        q = s.o; la = s.r['lan'][0]; hi = sm((t - la[0]) / .25) * (1 - sm((t - la[1]) / .6)); dr = 1 - (1 - min(1, max(0, (t - la[0]) / (1.5 if s.k in ('VONG', 'NHANH') else 1.9)))) ** 3; w = float(s.w[i]); an = hi <= .01; q.hide_render = an
        if an:
            if s.k == 'VONG': O['man'].hide_render = True
            continue
        q['hien'] = hi; q['dr'] = dr * (s.L[-1] + 1); q['wf'] = w / s.wr; q['sg'] = 1. if s.k == 'VONG' else sm((w / s.wr - 1.3) / 3.2); q['foc'] = 1 - .72 * sm((t - la[0] - 5.5) / 1.2) if s.k not in ('VONG',) else 1.; q['ve'] = 2. if dr >= .999 else 1.; q.data.shape_keys.key_blocks['rong'].value = (w / s.wr - 1) / 5.; q.update_tag(); q.data.update_tag()
        if s.k == 'VONG': m = O['man']; m.hide_render = False; m['hien'] = hi; m['dr'] = q['dr']; m.update_tag(); continue
        if s.k == 'SAT': continue
        S0 = 40.; L = s.L[-1]; n = max(1, int(L / S0)); n = n - n % 64 if n > 64 else n; S1 = L / n; lv = math.log2(max(1., 5.4 * w / S1)); idx = np.arange(n); muc = np.where(idx == 0, 8, np.log2(np.maximum(1, idx & -idx))); hs = np.clip(muc - lv + 1, 0, 1); sc = .105 * w / 1.05
        for h, lan in ((1, -.24), (1, -.62), (-1, .24), (-1, .62)):
            if s.k == 'NHANH' and lan != -.24: continue
            jt = ((idx * 0.754877 + lan * 3.7) % 1) * .62; pos = ((idx + jt + (.5 if abs(lan) > .4 else 0)) * S1 + h * s.phi[i] * (1.12 if abs(lan) < .4 else .94) * .9) % L; ok = (hs > .05) & (pos < dr * L) & (pos > 5) & (pos < L - 25)
            if not ok.any(): continue
            p_ = pos[ok]; x, y, z = s.tai(p_); x2, y2, z2 = s.tai(np.minimum(p_ + 9, L)); tx, ty = x2 - x, y2 - y; ln = np.maximum(np.hypot(tx, ty), 1e-3); tx /= ln; ty /= ln; off = lan * w / 2 * (0 if s.k == 'NHANH' else 1); x = x - ty * off; y = y + tx * off; z = z + 3.15 + (w - s.wr) * .07; X, Y, Z = anh(x, y, z)
            v = (Z > d * .02) & (X > -.06) & (X < 1.06) & (Y > -1.4) & (Y < 1.4) & (Z < d * 3.2 + 1500); ii = idx[ok][v]
            for a in np.flatnonzero(v): i_ = int(idx[ok][a]); cho[(i_ * 7 + int(lan * 50) + i_ // 9) % 10].append((float(Z[a]), x[a], y[a], z[a], math.atan2(ty[a] * h, tx[a] * h), math.atan2((z2[a] - s.tai(p_[a])[2]) * h, 9.) if False else 0., sc * float(hs[ok][a]) * hi))
    for c, pl in zip(cho, POOL):
        c.sort()
        for j, q in enumerate(pl):
            if j < len(c): _, x, y, z, yaw, _p, sc = c[j]; q.hide_render = False; q.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(sc, 4)
            elif not q.hide_render: q.hide_render = True
    s = next(s for s in TY if s.k == 'SAT'); w = float(s.w[i]); sc = w / 9 * 1.45; hi = sm((t - 45.6) / .3); s0 = getattr(s, 's0', None)
    if s0 is None: q0 = np.array(J['lot'])[:2] + np.array([-1950., 330.]); s0 = s.s0 = float(s.L[np.argmin(np.hypot(*(s.p[:, :2] - q0).T))])
    dau = s0 + 330 + 120 * (t - 47.0)
    for j in range(10):
        q = O[f'toa{j}']; q.hide_render = hi <= .01
        if hi <= .01: continue
        p_ = np.clip(dau - j * 25. * sc, 0, s.L[-1] - 1); x, y, z = s.tai(p_); x1, y1, _ = s.tai(p_ - 10); x2, y2, _ = s.tai(p_ + 10); yaw = math.atan2(y2 - y1, x2 - x1) + (math.pi if j == 9 else 0); q.matrix_world = Matrix.Translation((x, y, z + 3.1 + (w - 9) * .07)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(sc * hi, 4)
    bay = [(l, m) for l, tt in BAY for m in [maybay(l, t - tt)] if m]
    for j in range(3):
        q = O[f'mb{j}']; q.hide_render = j >= len(bay)
        if j < len(bay): l, (x, z, chui) = bay[j]; K_ = max(1.5, .05 * d / 36); q.matrix_world = Matrix.Translation((a_[0] + ux[0] * x, a_[1] + ux[1] * x, a_[2] + (b_[2] - a_[2]) * min(1, max(0, x / run)) + z + 1.5)) @ Matrix.Rotation(hbay, 4, 'Z') @ Matrix.Rotation(-chui, 4, 'Y') @ Matrix.Scale(K_, 4)
    lx, ly, lz = J['lot']; hl = sm((t - .5) / .7); q = O['cot']; q.hide_render = hl <= .01; q.matrix_world = Matrix.Translation((lx, ly, lz + .5)) @ Matrix.Diagonal((.0055 * d + .8, .0055 * d + .8, max(.001, hl * .30 * d), 1))
    for j in range(3): q = O[f'vong{j}']; f = (t / 2.4 + j / 3) % 1; rr = max(.01, (.006 + .055 * f) * d * hl); q.hide_render = hl <= .01 or f > .97; q.matrix_world = Matrix.Translation((lx, ly, lz + 3 + .004 * d)) @ Matrix.Diagonal((rr, rr, 1, 1))
    for j, z in enumerate(J['tienich']): q = O[f'ti{j}']; v = max(0., nay(t - z[4], .8)) * (1 - sm((t - 12.5) / .35)); q.hide_render = v <= .01; sc = max(2.2, .0021 * d); q.scale = (sc, sc, max(.001, sc * v)); q.rotation_euler.z = math.atan2(o.y - z[2], o.x - z[1]) + math.pi / 2
def dong_goi(het=False):
    xs = sorted(f for f in os.listdir(RA) if f.endswith('.exr') and not f.endswith('.tmp.exr')); da = set()
    for z in glob.glob(os.path.join(RA, 'goi_*.zip')):
        try: da |= set(zipfile.ZipFile(z).namelist())
        except Exception: pass
    moi = [f for f in xs if f not in da]
    while len(moi) >= 60 or (het and moi):
        lo = moi[:60]; moi = moi[60:]; z = os.path.join(RA, 'goi_%s.zip' % lo[0][:4])
        with zipfile.ZipFile(z + '.tmp', 'w', zipfile.ZIP_STORED) as zf: [zf.write(os.path.join(RA, f), f) for f in lo]
        os.replace(z + '.tmp', z); ra('GOI', z, len(lo))
KS = J['cams']
if CHI: CH = set(range(int(CHI.split('-')[0]), int(CHI.split('-')[1]) + 1)) if '-' in CHI else set(range(0, NF, int(CHI[1:]))) if CHI[0] == '/' else {int(x) for x in CHI.split(',')}; KS = [k for k in KS if int(k[0]) in CH]
t0 = time.time(); n0 = 0
for k in KS:
    f = os.path.join(RA, '%04d.exr' % int(k[0]))
    if os.path.exists(f): continue
    t1 = time.time(); dat_khung(k); S.render.filepath = f + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(f + '.tmp.exr', f); n0 += 1
    if n0 <= 5 or n0 % 10 == 0: ra('KHUNG %d  %.1f s  tb %.2f s/khung  %d/%d' % (int(k[0]), time.time() - t1, (time.time() - t0) / n0, n0, len(KS)))
    n0 % 30 == 0 and not CHI.startswith('/') and dong_goi()
dong_goi(True); open(os.path.join(RA, 'XONG.txt'), 'w').write('%d khung' % n0); ra('XONG', n0)
