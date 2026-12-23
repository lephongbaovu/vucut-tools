# Dựng cảnh Blender từ bl/xuat.json (do P.flycam(..., blender=) xuất): công trình 3D chi tiết, khớp toạ độ phim vệ tinh.
# Chạy: python3 bl_canh.py <thư mục bl>  →  canh.blend + canh_bl.json (máy quay + nhịp mọc từng khung) cho chay_bl.py
import bpy, bmesh, json, math, sys, os, numpy as np
from mathutils import Vector, Matrix
BD = sys.argv[-1]; J = json.load(open(os.path.join(BD, 'xuat.json'))); KZ = np.load(os.path.join(BD, 'kz.npz'))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection; MT = {}
lm = lambda c: tuple((v / 255) ** 2.2 for v in c)
def nut(nt, t, **k):
    q = nt.nodes.new(t)
    for a, v in k.items(): setattr(q, a, v)
    return q
def vl(n, c, r=.7, kim=0., phat=0., trong=0.):
    if n in MT: return MT[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lm(c), 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = kim; b.inputs['Specular IOR Level'].default_value = .35
    if phat: b.inputs['Emission Color'].default_value = (*lm(c), 1); b.inputs['Emission Strength'].default_value = phat
    if trong: b.inputs['Transmission Weight'].default_value = trong
    MT[n] = m; return m
def math_(nt, op, a, c=None):
    q = nt.nodes.new('ShaderNodeMath'); q.operation = op
    for i, v in enumerate((a, c)):
        if v is None: continue
        if isinstance(v, (int, float)): q.inputs[i].default_value = v
        else: nt.links.new(v, q.inputs[i])
    return q.outputs[0]
def mat_tuong(n, tuong, kinh, hf=3.6, wf=3.2, ti=.62, kieu='kinh'):   # mặt đứng chia tầng (kính hoặc cửa sổ), theo toạ độ vật
    if n in MT: return MT[n]
    m = vl(n, tuong, .55); nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nut(nt, 'ShaderNodeTexCoord'); sp = nut(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0]); nn = nut(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Normal'], nn.inputs[0])
    nx = math_(nt, 'GREATER_THAN', math_(nt, 'ABSOLUTE', nn.outputs[0]), .7); u = math_(nt, 'ADD', math_(nt, 'MULTIPLY', nx, sp.outputs[1]), math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1, nx), sp.outputs[0]))
    fz = math_(nt, 'FRACT', math_(nt, 'DIVIDE', sp.outputs[2], hf)); fu = math_(nt, 'FRACT', math_(nt, 'DIVIDE', math_(nt, 'ADD', u, 5000.), wf))
    w = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', math_(nt, 'GREATER_THAN', fz, .5 - ti / 2), math_(nt, 'LESS_THAN', fz, .5 + ti / 2)), math_(nt, 'GREATER_THAN', fu, .1 if kieu == 'kinh' else .35))
    w = math_(nt, 'MULTIPLY', w, math_(nt, 'LESS_THAN', math_(nt, 'ABSOLUTE', nn.outputs[2]), .5))
    mx = nut(nt, 'ShaderNodeMix', data_type='RGBA'); nt.links.new(w, mx.inputs[0]); mx.inputs[6].default_value = (*lm(tuong), 1); mx.inputs[7].default_value = (*lm(kinh), 1); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    nt.links.new(math_(nt, 'SUBTRACT', .6, math_(nt, 'MULTIPLY', w, .5)), b.inputs['Roughness']); nt.links.new(math_(nt, 'MULTIPLY', w, .45 if kieu == 'kinh' else .2), b.inputs['Metallic']); return m
def mat_ton(n, c):   # mái tôn sóng / vỏ container
    if n in MT: return MT[n]
    m = vl(n, c, .45, .35); nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nut(nt, 'ShaderNodeTexCoord'); sp = nut(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    sw = math_(nt, 'SINE', math_(nt, 'MULTIPLY', math_(nt, 'ADD', sp.outputs[0], sp.outputs[1]), 6.0)); k = math_(nt, 'ADD', .88, math_(nt, 'MULTIPLY', sw, .1))
    mx = nut(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; mx.inputs[6].default_value = (*lm(c), 1); cc = nut(nt, 'ShaderNodeCombineXYZ'); [nt.links.new(k, cc.inputs[i]) for i in range(3)]; nt.links.new(cc.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color']); return m
class Gop:   # gộp khối → 1 lưới; giữ cao độ riêng của từng đỉnh để mọc + phóng nền
    def __init__(s): s.v = []; s.h = []; s.f = []; s.m = []; s.ten = []
    def them(s, v, f, m):
        k = len(s.v); s.v += [tuple(p) for p in v]; s.f += [tuple(i + k for i in q) for q in f]; m in s.ten or s.ten.append(m); s.m += [s.ten.index(m)] * len(f)
    def hop(s, x, y, z, w, d, h, a, mt, mtop=None, kx=1., ky=1.):
        ca, sa = math.cos(a), math.sin(a); P = lambda u, v, q: (x + u * ca - v * sa, y + u * sa + v * ca, q); A_, B_ = w / 2, d / 2
        v = [P(-A_, -B_, z), P(A_, -B_, z), P(A_, B_, z), P(-A_, B_, z), P(-A_ * kx, -B_ * ky, z + h), P(A_ * kx, -B_ * ky, z + h), P(A_ * kx, B_ * ky, z + h), P(-A_ * kx, B_ * ky, z + h)]
        s.them(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mt); s.them(v, [(0, 3, 2, 1), (4, 5, 6, 7)], mtop or mt)
    def tru(s, x, y, z, r, h, mt, n=16, r2=None, mtop=None):
        r2 = r if r2 is None else r2; c = [(math.cos(i * math.tau / n), math.sin(i * math.tau / n)) for i in range(n)]; v = [(x + a * r, y + b * r, z) for a, b in c] + [(x + a * r2, y + b * r2, z + h) for a, b in c]
        s.them(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mt); s.them(v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))], mtop or mt)
    def cau(s, x, y, z, r, rz, mt, n=10, m_=6, nua=False):
        v = []; f = []
        for j in range(m_ + 1):
            ph = (math.pi / 2) * j / m_ if nua else math.pi * j / m_ - math.pi / 2
            for i in range(n): v.append((x + r * math.cos(ph) * math.cos(i * math.tau / n), y + r * math.cos(ph) * math.sin(i * math.tau / n), z + rz * math.sin(ph)))
        for j in range(m_):
            for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        s.them(v, f, mt)
    def xong2(s, n, kz, R, Zt, ex0=1.6, muot=False):   # lưới đặt tại cao độ ô Zt: z' = (nền − Zt)·ex0 + cao riêng; máy chạy đặt location.z = Zt·ex, scale.z = mọc
        if not s.v: return None
        V_ = np.array(s.v, np.float64); g = nen(kz, R, V_[:, 0], V_[:, 1]); B = V_.copy(); B[:, 2] = (g - Zt) * ex0 + V_[:, 2]
        me = bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in B], [], s.f)
        for t in s.ten: me.materials.append(MT[t])
        me.polygons.foreach_set('material_index', s.m); muot and me.polygons.foreach_set('use_smooth', [True] * len(s.f)); me.update(); o = bpy.data.objects.new(n, me); COL.objects.link(o); o['Zt'] = float(Zt); return o
    def xong(s, n, kz, R, tam, muot=False):
        if not s.v: return None
        V_ = np.array(s.v, np.float64); me = bpy.data.meshes.new(n); g = nen(kz, R, V_[:, 0], V_[:, 1])
        B = V_.copy(); B[:, 2] = g + V_[:, 2]; me.from_pydata([tuple(p) for p in B], [], s.f)
        for t in s.ten: me.materials.append(MT[t])
        me.polygons.foreach_set('material_index', s.m); muot and me.polygons.foreach_set('use_smooth', [True] * len(s.f)); me.update(); o = bpy.data.objects.new(n, me); COL.objects.link(o)
        o.shape_key_add(name='Basis'); k1 = o.shape_key_add(name='ex'); E = B.copy(); E[:, 2] = 2 * g + V_[:, 2]; k1.data.foreach_set('co', E.ravel().astype(np.float32)); k1.slider_min = -1; k1.slider_max = 4
        k2 = o.shape_key_add(name='thap'); L_ = B.copy(); L_[:, 2] = g + np.minimum(V_[:, 2], .05); k2.data.foreach_set('co', L_.ravel().astype(np.float32)); k2.slider_min = 0; k2.slider_max = 1
        return o
def nen(kz, R, x, y):   # nền khu (đã làm phẳng như máy dò tia), x y tuyệt đối
    k = kz.shape[0]; tx, ty = TAM
    u = np.clip(((x - tx) / R + 1) * .5 * (k - 1), 0, k - 1.001); v = np.clip(((ty - y) / R + 1) * .5 * (k - 1), 0, k - 1.001); i, j = u.astype(int), v.astype(int); p, q = u - i, v - j
    return (kz[j, i] * (1 - p) + kz[j, i + 1] * p) * (1 - q) + (kz[j + 1, i] * (1 - p) + kz[j + 1, i + 1] * p) * q
# ---- vật liệu
vl('tr', (238, 240, 243), .35, .1); vl('trm', (246, 247, 249), .22, .25); vl('kinhx', (40, 70, 92), .08, .6); vl('be', (206, 200, 188), .8); vl('nhua', (70, 72, 76), .85); vl('vang', (232, 182, 40), .5, .4)
vl('la1', (54, 92, 42), .85); vl('la2', (70, 108, 48), .85); vl('la3', (44, 80, 40), .85); vl('than', (92, 70, 54), .9); vl('xanhduoi', (36, 82, 150), .35, .2); vl('do', (196, 52, 40), .5, .2)
mat_tuong('kg', (226, 230, 234), (30, 92, 132), 4.2, 3.0, .74, 'kinh'); mat_tuong('kxanh', (200, 210, 218), (26, 78, 112), 3.6, 2.6, .78, 'kinh'); mat_tuong('cs', (232, 226, 214), (60, 78, 92), 3.3, 3.6, .5, 'cs'); mat_tuong('csv', (238, 232, 220), (70, 84, 96), 3.0, 4.0, .45, 'cs')
PAL = {}
def mai(c):
    k = tuple(int(round(x / 12) * 12) for x in c); n = 'm%d_%d_%d' % k
    if n not in MT: vl(n, k, .6)
    return n
def ton(c):
    k = tuple(int(round(x / 12) * 12) for x in c); n = 't%d_%d_%d' % k
    if n not in MT: mat_ton(n, k)
    return n
NHOM = []   # (vật, khu n, nhóm g)
for n, K in enumerate(J['khu']):
    if not K['vat']: continue
    TAM = K['tam']; R = K['R']; kz = KZ[f'k{n}']; kieu = K['kieu']; G = {}; O_ = 240.
    gp = lambda g, x=None, y=None: G.setdefault((g, int(math.floor((x if x is not None else TAM[0]) / O_)), int(math.floor((y if y is not None else TAM[1]) / O_))), Gop())
    for q in K['vat']:
        t = q[0]
        if t == 'hop':
            _, x, y, w, d, h, a, c, g = q; x += TAM[0]; y += TAM[1]; a = math.radians(a); gg = gp(g, x, y)
            if kieu == 'gahang' and w > 10 and d < 3 and h < 9: gg.hop(x, y, 0, w, d, h, a, ton(c))                         # container
            elif kieu == 'gahang' and tuple(c) == (226, 180, 40): gg.hop(x, y, 0, w, d, h, a, 'vang'); gg.hop(x, y, h - 2.5, w + 1, d + 1, 2.5, a, 'vang')
            elif kieu in ('gahang', 'kho') and h < 16: gg.hop(x, y, 0, w, d, h, a, 'cs', ton(c))                               # nhà kho mái tôn
            elif kieu == 'nhaga': gg.hop(x, y, 0, w, d, h - .8, a, 'kg' if h > 14 else 'kxanh', 'trm'); gg.hop(x, y, h - .8, w + .6, d + 4, .8, a, 'trm')   # nhà ga: kính + mái trắng vươn ra
            elif kieu == 'gakhach': gg.hop(x, y, 0, w, d, max(.5, h - .7), a, 'kg' if h > 10 else 'tr', 'trm'); gg.hop(x, y, h - .7, w + .4, d + 3, .7, a, 'trm')
            elif h < 11.5: gg.hop(x, y, 0, w, d, h * .62, a, 'csv'); gg.hop(x, y, h * .62, w + .8, d + .8, h * .38, a, mai(c), kx=.45, ky=.45)   # biệt thự mái dốc
            elif h >= 40: gg.hop(x, y, 0, w, d, h, a, 'kxanh', mai((206, 210, 214))); gg.hop(x, y, h, w * .6, d * .6, 3.5, a, 'tr')               # tháp kính
            else: gg.hop(x, y, 0, w, d, h, a, 'cs', mai(c))
        elif t == 'tru':
            _, x, y, r, h, c, g = q; x += TAM[0]; y += TAM[1]; gg = gp(g, x, y); gg.tru(x, y, 0, r, h - 8, 'tr'); gg.tru(x, y, h - 8, r * 1.7, 5, 'kinhx', mtop='tr'); gg.tru(x, y, h - 3, r * 1.9, 1.2, 'tr'); gg.tru(x, y, h - 1.8, .3, 6, 'tr')
        elif t == 'vom':
            _, x, y, r, h = q; x += TAM[0]; y += TAM[1]; gg = gp(1, x, y); gg.tru(x, y, 0, r * 1.02, 6, 'kinhx', n=40); gg.cau(x, y, 6, r, h, 'trm', n=40, m_=10, nua=True)
        elif t == 'maybay':
            _, x, y, hd, k = q; x += TAM[0]; y += TAM[1]; a = math.radians(hd + 90); ca, sa = math.cos(a), math.sin(a); gg = gp(7, x, y)
            for dl, ln in ((0, 38),): gg.hop(x, y, 2.2, 4.0 * k, ln * k, 4.2, a - math.pi / 2, 'tr')
            gg.hop(x + ca * 2, y + sa * 2, 3.0, 34 * k, 5 * k, .5, a - math.pi / 2, 'tr', kx=.35); gg.hop(x - ca * 16 * k, y - sa * 16 * k, 3.8, 12 * k, 3 * k, .4, a - math.pi / 2, 'tr')
            gg.hop(x - ca * 17 * k, y - sa * 17 * k, 6.0, .6, 5 * k, 6.5, a - math.pi / 2, 'xanhduoi', ky=.5)
            for e_ in (-1, 1): gg.tru(x + ca * 1 + e_ * (-sa) * 7 * k, y + sa * 1 + e_ * ca * 7 * k, 1.4, 1.1, 2.4, 'xanhduoi', n=8)
        elif t == 'cay':
            _, x, y, r = q; x += TAM[0]; y += TAM[1]; gg = gp(8, x, y); m_ = ('la1', 'la2', 'la3')[int(abs(x * 7.3 + y * 3.1)) % 3]
            gg.tru(x, y, 0, r * .12, r * 1.1, 'than', n=4); gg.cau(x, y, r * 1.6, r * 1.05, r * 1.0, m_, n=6, m_=3)
    for (g, ti, tj), gg in G.items():
        Zt = float(nen(kz, R, np.array([(ti + .5) * O_]), np.array([(tj + .5) * O_]))[0]); o = gg.xong2(f'k{n}g{g}_{ti}_{tj}', kz, R, Zt, muot=(g == 8))
        if o: o['khu'] = n; o['nhom'] = g
    # nền bắt bóng của khu
    a = np.linspace(-R, R, 96); X, Y = np.meshgrid(TAM[0] + a, TAM[1] + a); gg = Gop(); gg.v = np.c_[X.ravel(), Y.ravel(), np.full(X.size, -.4)].tolist(); I = np.arange(96 * 96).reshape(96, 96)
    gg.f = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4).tolist(); gg.ten = ['be']; gg.m = [0] * len(gg.f); o = gg.xong(f'nen{n}', kz, R, TAM); o.is_shadow_catcher = True; o.visible_glossy = False; o['khu'] = n; o['nhom'] = 0
# ---- nắng + trời như phim vệ tinh
sl = bpy.data.lights.new('nang', 'SUN'); sl.energy = math.pi * 1.72; sl.color = (1, 1.40 / 1.72, 1 / 1.72); sl.angle = .012; so = bpy.data.objects.new('nang', sl); COL.objects.link(so); so.rotation_euler = Vector((-.66, -.40, .60)).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])
r_ = nt.nodes.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].color = (.62, .70, .80, 1); r_.color_ramp.elements[1].color = (.20, .36, .62, 1); r_.color_ramp.elements[1].position = .45; nt.links.new(sp.outputs[2], r_.inputs[0]); nt.links.new(r_.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .9
ou = [q for q in nt.nodes if q.type == 'OUTPUT_WORLD']; nt.links.new(bg.outputs[0], (ou[0] if ou else nt.nodes.new('ShaderNodeOutputWorld')).inputs[0])
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); COL.objects.link(cam); S.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.lens = J['FOC'] * 9 / 16 * 36; cd.shift_y = J['SH'] * J['FOC'] * 9 / 16; cd.clip_start = 2; cd.clip_end = 80000
S.render.engine = 'CYCLES'; cy = S.cycles; cy.samples = 96; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.max_bounces = 5; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 4; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.use_denoising = True
S.render.film_transparent = True; S.render.resolution_x = 1080; S.render.resolution_y = 1920; S.render.resolution_percentage = 100; S.render.use_persistent_data = True; S.render.use_compositing = False; S.render.use_sequencer = False
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; im = S.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.exr_codec = 'ZIP'; im.color_mode = 'RGBA'
# ---- bảng nhịp từng khung: máy quay, phóng nền ex, mọc từng nhóm (giống hệt flycam.c)
def nay(t, d=.75): return 0. if t <= 0 else 1 - math.exp(-5.5 * t / d) * math.cos(6 * t / d)
KH = []
for i, ox, oy, oz, tx, ty, tz, ex in J['cams']:
    t = i / 30; v = {}
    for n, K in enumerate(J['khu']):
        u = t - K['t']
        for g in range(1, 9): v[f'{n}_{g}'] = max(0., nay(u - .25, .9)) if g == 8 else max(0., nay(u - .12 * (g - 1), .8))
    KH.append({'i': i, 'o': [ox, oy, oz], 'tg': [tx, ty, tz], 'ex': ex, 'v': v})
json.dump({'khung': KH}, open(os.path.join(BD, 'canh_bl.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BD, 'canh.blend'), compress=True)
print('XONG', len([o for o in bpy.data.objects if 'khu' in o]), 'ô', len(KH), 'khung', sum(len(o.data.vertices) for o in bpy.data.objects if o.type == 'MESH'), 'đỉnh')
