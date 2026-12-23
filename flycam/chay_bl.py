# Dựng các khung Blender đã xếp lịch (máy anh Vũ: RTX 3060 Ti, OptiX ~1–2 s/khung). blender -b canh.blend --python chay_bl.py -- <thư mục ra> [bước] [mẫu] [khung: a-b | i,j,k]
# Không có card (dựng trên máy Claude): tự hạ 75 % độ phân giải, 8 mẫu, ít nảy tia (~7–15 s/khung).
import bpy, json, math, os, sys, time
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; RA = a[0] if a else os.path.join(os.path.dirname(bpy.data.filepath), 'khung_bl'); BUOC = int(a[1]) if len(a) > 1 else 1; SPP = int(a[2]) if len(a) > 2 else 64; CHI = a[3] if len(a) > 3 else ''
os.makedirs(RA, exist_ok=True); S = bpy.context.scene; cam = S.camera; ra = lambda *x: print(*x, flush=True)
try:
    import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
except Exception: pass
pr = bpy.context.preferences.addons['cycles'].preferences; kieu = None
for k in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):   # OptiX cần driver NVIDIA mới (anh cài 22/12/2026); lỗi thì xuống CUDA
    try:
        pr.compute_device_type = k; pr.refresh_devices()
        if [d for d in pr.devices if d.type == k]: kieu = k; break
    except Exception: pass
for d in pr.devices: d.use = (d.type == kieu)
S.cycles.device = 'GPU' if kieu else 'CPU'; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPTIX' if kieu == 'OPTIX' else 'OPENIMAGEDENOISE'; S.cycles.denoising_use_gpu = True; S.cycles.adaptive_threshold = .02
if SPP: S.cycles.samples = SPP
S.render.use_persistent_data = True
ra('THIET BI', kieu, [(d.name, d.type, d.use) for d in pr.devices])
J = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'canh_bl.json')))['khung'][::BUOC]
if CHI: CH = set(range(int(CHI.split('-')[0]), int(CHI.split('-')[1]) + 1)) if '-' in CHI else set(int(x) for x in CHI.split(',')); J = [k for k in J if k['i'] in CH]
OB = {o.name: o for o in bpy.data.objects}; OBK = [o for o in bpy.data.objects if 'khu' in o]
S.render.resolution_x = 720; S.render.resolution_y = 1280; S.render.resolution_percentage = 100 if kieu else 75; S.cycles.use_auto_tile = False
if not kieu:
    S.cycles.samples = min(S.cycles.samples, 8); S.cycles.max_bounces = 3; S.cycles.diffuse_bounces = 1; S.cycles.glossy_bounces = 1; S.cycles.denoising_prefilter = 'FAST'; S.cycles.denoising_quality = 'BALANCED'
import numpy as np
def khung_nhin(fw, r, u, o):   # vùng ảnh có công trình (chiếu hộp bao) → chỉ dựng vùng đó
    FOC_ = cam.data.lens / (36 * 9 / 16); SH_ = cam.data.shift_y / (FOC_ * 9 / 16); F_ = FOC_ * 720; W_, H_ = 720, 1280; lo = [1e9, 1e9]; hi = [-1e9, -1e9]; truoc = False
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or ob.hide_render or ob.get('nhom', 1) == 0: continue
        e = ob.evaluated_get(dg); P = np.array([e.matrix_world @ Vector(c) for c in e.bound_box]); d = P - np.array(o)
        zc = d @ np.array(fw); xr = d @ np.array(r); yu = d @ np.array(u)
        if (zc <= 1).all(): continue
        if (zc <= 1).any(): truoc = True; continue
        x = W_ / 2 + xr / zc * F_; y = H_ / 2 - (yu / zc - SH_) * F_
        lo = [min(lo[0], x.min()), min(lo[1], y.min())]; hi = [max(hi[0], x.max()), max(hi[1], y.max())]
    if truoc: return (0, 0, W_, H_)
    if hi[0] < lo[0]: return None
    x0, y0 = max(0, lo[0] - 60), max(0, lo[1] - 90); x1, y1 = min(W_, hi[0] + 60), min(H_, hi[1] + 120)
    return None if x1 <= x0 or y1 <= y0 else (x0, y0, x1, y1)
import zipfile, glob
def dong_goi(het=False):   # gói mỗi 100 khung thành 1 tệp zip để gửi về
    xs = sorted(f for f in os.listdir(RA) if f.endswith('.exr') and not f.endswith('.tmp.exr')); da = set()
    for z in glob.glob(os.path.join(RA, 'goi_*.zip')):
        try: da |= set(zipfile.ZipFile(z).namelist())
        except Exception: pass
    moi = [f for f in xs if f not in da]
    while len(moi) >= 100 or (het and moi):
        lo = moi[:100]; moi = moi[100:]; z = os.path.join(RA, 'goi_%s.zip' % lo[0][:4])
        with zipfile.ZipFile(z + '.tmp', 'w', zipfile.ZIP_STORED) as zf: [zf.write(os.path.join(RA, f), f) for f in lo]
        os.replace(z + '.tmp', z); ra('GOI', z, len(lo))
t0 = time.time(); n0 = 0
for k in J:
    f = os.path.join(RA, '%04d.exr' % k['i'])
    if os.path.exists(f): continue
    ex = k['ex']; ok = False; V_ = k['v']
    for o in OBK:
        n, g = o['khu'], o['nhom']
        if g == 0:
            v = max(V_.get(f'{n}_{q}', 0) for q in range(1, 9)); an = v <= .004
            if o.hide_render != an: o.hide_render = an
            kb = o.data.shape_keys.key_blocks; e1 = round(ex - 1, 4)
            if not an and abs(kb['ex'].value - e1) > 1e-4: kb['ex'].value = e1
            continue
        v = V_.get(f'{n}_{g}', 0); an = v <= .004
        if o.hide_render != an: o.hide_render = an
        if an: continue
        ok = True; o.location.z = o['Zt'] * ex; o.scale.z = min(1.5, v)
    if not ok: continue
    o = Vector(k['o']); tg = Vector(k['tg']); o.z *= 1; fw = (tg - o).normalized(); r = Vector((fw.y, -fw.x, 0)).normalized(); u = r.cross(fw)
    cam.matrix_world = Matrix.Translation(o) @ Matrix((r, u, -fw)).transposed().to_4x4(); cam.data.clip_start = max(.5, (tg - o).length * .01)
    bpy.context.view_layer.update(); bx = khung_nhin(fw, r, u, o)
    if bx is None: open(f, 'wb').close(); continue
    x0, y0, x1, y1 = bx; rd = S.render; rd.use_border = True; rd.use_crop_to_border = False; rd.border_min_x = x0 / 720; rd.border_max_x = x1 / 720; rd.border_min_y = 1 - y1 / 1280; rd.border_max_y = 1 - y0 / 1280
    S.render.filepath = f + '.tmp.exr'; t1 = time.time(); bpy.ops.render.render(write_still=True); tr = time.time() - t1; os.replace(f + '.tmp.exr', f); n0 += 1
    ra('KHUNG %d  ve %.1f s  tb %.1f s/khung' % (k['i'], tr, (time.time() - t0) / n0)); n0 % 20 == 0 and dong_goi()
dong_goi(True); ra('XONG', n0)
open(os.path.join(RA, 'XONG.txt'), 'w').write('%d khung' % n0)
