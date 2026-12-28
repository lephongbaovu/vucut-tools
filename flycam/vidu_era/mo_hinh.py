# ERA CITY 3D theo hồ sơ studioMilou (06/2026), phối cảnh V01–V10 và sa bàn. Hệ toạ độ: mét trên mặt bằng (x sang phải, y lên trên của TMB), gốc = điểm (900, 470) của TMB rộng 1500.
import bpy, math, sys, os, json, numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); S_ = .41377; PX = lambda x, y: ((x - 900) * S_, -(y - 470) * S_); CR = lambda x, y: PX(770 + x / 3.1915, 190 + y / 3.1915)   # CR: toạ độ đọc trên ảnh cắt công viên
bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; COL = SC.collection; MT = {}; R = np.random.default_rng(12)
lm = lambda c: tuple((v / 255) ** 2.2 for v in c)
def vl(n, c, r=.7, kim=0., phat=0., spec=.35, bien=0., bump=0., scale=1.):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lm(c), 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = kim; b.inputs['Specular IOR Level'].default_value = spec
    if phat: b.inputs['Emission Color'].default_value = (*lm(c), 1); b.inputs['Emission Strength'].default_value = phat
    if bien:   # loang màu tự nhiên theo vị trí
        no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 5; ge = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(ge.outputs['Position'], no.inputs['Vector'])
        oi = nt.nodes.new('ShaderNodeObjectInfo'); ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(no.outputs[0], ad.inputs[0]); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = .5; nt.links.new(oi.outputs['Random'], mu.inputs[0]); nt.links.new(mu.outputs[0], ad.inputs[1])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = 1.2; mr.inputs[3].default_value = 1 - bien; mr.inputs[4].default_value = 1 + bien; nt.links.new(ad.outputs[0], mr.inputs[0])
        hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value = (*lm(c), 1); nt.links.new(mr.outputs[0], hs.inputs['Value']); nt.links.new(hs.outputs[0], b.inputs['Base Color'])
        if bump: bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .05; nt.links.new(no.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    MT[n] = m; return m
vl('than', (92, 85, 76), .72, bien=.10, scale=.6); vl('betong', (142, 135, 124), .8, bien=.12, scale=.9); vl('go', (166, 118, 82), .55, bien=.12, scale=1.5); vl('godam', (116, 78, 54), .6, bien=.1); vl('mai', (118, 104, 99), .5, .15, bien=.09, scale=.35); vl('gomai', (64, 57, 53), .6); vl('lam', (98, 90, 82), .5, .2)
vl('gach', (104, 95, 86), .85, bien=.2, scale=3.); vl('dong', (182, 128, 52), .35, .75); vl('khung', (30, 30, 32), .4, .4); vl('bec', (168, 162, 152), .85, bien=.08); vl('trang', (222, 221, 216), .6); vl('xamnhat', (168, 176, 186), .55, .1, bien=.05, scale=.2); vl('cam', (166, 108, 74), .55, bien=.08); vl('xanhkl', (92, 128, 168), .4, .3)
vl('la1', (88, 116, 58), .75, bien=.32, scale=.8); vl('la2', (112, 136, 66), .75, bien=.3, scale=.8); vl('la3', (70, 98, 54), .78, bien=.3, scale=.8); vl('lavang', (190, 172, 70), .75, bien=.22); vl('lahong', (212, 122, 160), .75, bien=.2); vl('hoahong', (224, 92, 140), .7); vl('hoatrang', (240, 236, 232), .7); vl('hoatim', (150, 104, 186), .7); vl('hoado', (206, 58, 44), .7); vl('than_cay', (92, 74, 58), .9)
vl('co', (112, 146, 62), .95, bien=.16, scale=.35, bump=.3); vl('lat', (206, 186, 156), .85, bien=.07, scale=2.); vl('da', (142, 130, 114), .9, bien=.25, scale=1.2, bump=.6); vl('sango', (150, 92, 54), .6, bien=.1, scale=2.); vl('lop', (22, 22, 24), .8); vl('denpha', (255, 246, 214), .5, phat=3.); vl('do', (196, 40, 34), .5); vl('nguoi1', (206, 198, 186), .8); vl('nguoi2', (60, 66, 84), .8); vl('nguoi3', (190, 84, 70), .8); vl('da_ng', (206, 160, 126), .7)
def kinh(n, nen, am, e, met=.0, r=.07, ti=.6, o=(1.5, 1.5, 3.6)):   # kính: phản chiếu trời + đèn ấm trong nhà, sáng khác nhau từng ô cửa
    m = vl(n, nen, r, met, spec=.9); nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); oi = nt.nodes.new('ShaderNodeObjectInfo'); sn = nt.nodes.new('ShaderNodeVectorMath'); sn.operation = 'SNAP'; sn.inputs[1].default_value = o; ad = nt.nodes.new('ShaderNodeVectorMath'); ad.inputs[1].default_value = (.03, .03, -.35); nt.links.new(tc.outputs['Object'], ad.inputs[0]); nt.links.new(ad.outputs[0], sn.inputs[0])
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '4D'; nt.links.new(sn.outputs[0], wn.inputs['Vector']); nt.links.new(oi.outputs['Random'], wn.inputs['W'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 1 - ti; mr.inputs[2].default_value = 1.; mr.inputs[3].default_value = .12 * e; mr.inputs[4].default_value = e; nt.links.new(wn.outputs['Value'], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*lm(am), 1)
kinh('kinh', (58, 64, 68), (255, 212, 160), .34); kinh('kinhtm', (74, 104, 134), (255, 226, 190), .20, .25, o=(3.1, 3.1, 4.2)); kinh('kinhtruong', (96, 142, 186), (226, 236, 255), .12, .35, ti=.5, o=(2.6, 2.6, 3.8)); kinh('kinhsanh', (60, 58, 54), (255, 214, 160), .55, ti=.9, o=(3.1, 3.1, 9))
def nuoc():
    m = vl('nuoc', (22, 62, 58), .05, spec=.6); nt = m.node_tree; b = nt.nodes['Principled BSDF']; no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 3; ge = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(ge.outputs['Position'], no.inputs['Vector']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .12; nt.links.new(no.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
nuoc()
class Gop:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.ten = []
    def them(s, v, f, m):
        k = len(s.v); s.v += [tuple(map(float, p)) for p in v]; s.f += [tuple(i + k for i in q) for q in f]; m in s.ten or s.ten.append(m); s.m += [s.ten.index(m)] * len(f)
    def hop(s, x0, x1, y0, y1, z0, z1, m, mt=None):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        s.them(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1)], m); s.them(v, [(4, 5, 6, 7)], mt or m)
    def thanh(s, p, q, w, h, m, z0, z1=None):   # thanh hộp đi từ p tới q (mặt bằng), dày w, cao z0→z1
        p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.hypot(*d); 
        if L < 1e-4: return
        n = np.array([-d[1], d[0]]) / L * w / 2; c = [p - n, q - n, q + n, p + n]; z1 = z0 + h if z1 is None else z1; v = [(*a, z0) for a in c] + [(*a, z1) for a in c]; s.them(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)], m)
    def khoi(s, P, z0, z1, m, mt=None):   # đa giác ngược chiều kim đồng hồ
        n = len(P); v = [(*p, z0) for p in P] + [(*p, z1) for p in P]; s.them(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m); s.them(v, [tuple(range(n, 2 * n)), tuple(range(n))[::-1]], mt or m)
    def tru(s, x, y, z0, z1, r, m, n=10, r2=None):
        r2 = r if r2 is None else r2; c = [(math.cos(i * math.tau / n), math.sin(i * math.tau / n)) for i in range(n)]; v = [(x + a * r, y + b * r, z0) for a, b in c] + [(x + a * r2, y + b * r2, z1) for a, b in c]; s.them(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))], m)
    def bui(s, x, y, z, rx, ry, rz, m, n=7, k=4, j=.22):   # khóm lá méo
        v = []; f = []
        for a in range(k + 1):
            ph = math.pi * a / k - math.pi / 2
            for i in range(n): q = R.uniform(1 - j, 1 + j); v.append((x + rx * q * math.cos(ph) * math.cos(i * math.tau / n), y + ry * q * math.cos(ph) * math.sin(i * math.tau / n), z + rz * q * math.sin(ph)))
        for a in range(k):
            for i in range(n): f.append((a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i))
        s.them(v, f, m)
    def la(s, x, y, z, rx, ry, rz, n, co, m):   # đám lá rời (tứ giác nhỏ) quanh khối cầu
        v = []; f = []
        d = R.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; r = R.uniform(.55, 1.05, n) ** .6; c = np.c_[x + d[:, 0] * rx * r, y + d[:, 1] * ry * r, z + d[:, 2] * rz * r]
        t = np.cross(d, R.normal(size=(n, 3))); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(d + R.normal(size=(n, 3)) * .5, t); b /= np.linalg.norm(b, axis=1)[:, None]; q = R.uniform(.6, 1.3, n)[:, None] * co
        V = np.stack([c - t * q - b * q * .6, c + t * q - b * q * .6, c + t * q + b * q * .6, c - t * q + b * q * .6], 1).reshape(-1, 3); k = len(s.v); s.v += [tuple(p) for p in V.tolist()]; s.f += [(k + 4 * i, k + 4 * i + 1, k + 4 * i + 2, k + 4 * i + 3) for i in range(n)]; m in s.ten or s.ten.append(m); s.m += [s.ten.index(m)] * n
    def luoi(s, n, muot=False):
        me = bpy.data.meshes.new(n); me.from_pydata(s.v, [], s.f); [me.materials.append(MT[t]) for t in s.ten]; me.polygons.foreach_set('material_index', s.m); muot and me.polygons.foreach_set('use_smooth', [True] * len(s.f)); me.update(); return me
def dat(n, me, x, y, z=0., goc=0., ti=1., **k):
    o = bpy.data.objects.new(n, me); COL.objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, goc); o.scale = (ti,) * 3 if np.ndim(ti) == 0 else ti
    for a, v in k.items(): o[a] = v
    return o
# ================= CĂN NHÀ PHỐ (mặt tiền hướng −y; thân y 0→14, ban công y −1.2→0; x 0→W) — cao độ 0 / 3.9 / 7.5 / 11.1 / 14.7
T_ = (0., 3.9, 7.5, 11.1, 14.7); HOA = ('hoahong', 'hoatrang', 'hoatim', 'hoado', 'la2')
def lancan(g, p, q, z, cao=1.0, buoc=.17):   # lan can lam gỗ đứng
    p, q = np.array(p, float), np.array(q, float); L = np.hypot(*(q - p)); d = (q - p) / max(L, 1e-6); n = max(2, int(L / buoc))
    for i in range(n + 1): c = p + d * L * i / n; g.thanh(c - d * .035, c + d * .035, .07, 0, 'go', z + .02, z + cao)
    g.thanh(p, q, .1, 0, 'go', z + cao, z + cao + .06)
def bon(g, x0, x1, y0, y1, z, hoa=True):   # bồn cây bê tông treo ngoài ban công
    g.hop(x0, x1, y0, y1, z - .28, z + .62, 'betong'); n = max(3, int((x1 - x0) / .42)); h = HOA[R.integers(5)]
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n; g.bui(x, (y0 + y1) / 2, z + .82, .34, .34, .34, ('la1', 'la2')[i % 2], 6, 3)
        if hoa: g.la(x, (y0 + y1) / 2 - .1, z + .95, .34, .36, .3, 14, .07, h)
        if R.random() < .6: g.bui(x, y0 - .05, z + .22, .2, .12, .5, 'la1', 5, 3)   # dây leo rủ
def cua(g, x0, x1, y, z0, z1, n, m='kinh', ngang=(.72,)):   # vách kính + khung
    g.hop(x0, x1, y, y + .06, z0, z1, m)
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; g.hop(x - .035, x + .035, y - .05, y + .02, z0, z1, 'khung')
    for t in (0, 1, *ngang): z = z0 + (z1 - z0) * t; g.hop(x0, x1, y - .05, y + .02, z - .035, z + .035, 'khung')
def lam_go(g, x0, x1, y, z0, z1, doi=True):   # hệ lam gỗ cao 2 tầng rưỡi: thanh đứng đôi + thanh ngang đôi mỗi tầng
    n = 7
    for i in range(n): x = x0 + (x1 - x0) * i / (n - 1); g.hop(x - .05, x + .05, y - .16, y, z0, z1, 'go')
    for z in (z0, *[t + d for t in T_[1:4] for d in (.0, 1.0)], z1 - .1): g.hop(x0 - .05, x1 + .05, y - .12, y - .04, z, z + .1, 'go')
def mai_(g, W, x0=0., x1=None, y0=3., y1=14.):   # mái bằng panel nâu xám, gờ nổi 2 bên, ô lấy sáng
    x1 = W if x1 is None else x1; z = T_[4]; g.hop(x0, x1, y0 - .25, y1, z - .25, z, 'than', 'mai')
    for x in (x0, x1): g.hop(x - .11, x + .11, y0 - .3, y1 + .05, z, z + .3, 'gomai')
    g.hop(x0, x1, y1 - .12, y1 + .05, z, z + .22, 'gomai'); g.hop(x0, x1, y0 - .3, y0 - .12, z, z + .16, 'gomai')
    g.hop(x0 + W * .55, x0 + W * .55 + 1.1, 7.4, 8.8, z, z + .14, 'gomai', 'kinhtm')
def pergola(g, x0, x1, y0, y1, z, W):   # lam che sân tầng 4
    g.hop(x0, x1, y0, y0 + .16, z - .2, z, 'lam'); g.hop(x0, x1, y1 - .16, y1, z - .2, z, 'lam'); g.hop(x0, x0 + .16, y0, y1, z - .2, z, 'lam'); g.hop(x1 - .16, x1, y0, y1, z - .2, z, 'lam'); n = int((y1 - y0) / .3)
    for i in range(1, n): y = y0 + (y1 - y0) * i / n; g.hop(x0, x1, y - .035, y + .035, z - .17, z - .03, 'lam')
    for x in (x0 + .15, x1 - .15): g.hop(x - .09, x + .09, y0 + .25, y0 + .43, T_[3], z - .2, 'than')
def can(W=6., mau='A', lat=False, sau=True, biaT=False, biaP=False):
    g = Gop(); X = (lambda x: W - x) if lat else (lambda x: x); H = lambda x0, x1, *k: g.hop(X(x0), X(x1), *k); z4 = T_[3]
    H(0, W, .0, 14, .0, 3.75, 'than'); H(0, W, .75, 14, 3.75, z4, 'than'); H(0, W, 3.0, 14, z4, T_[4] - .25, 'than')
    for x in (.0, W): H(x - .1, x + .1, -1.45 if x == 0 else -1.0, 3.2, -.1, z4 + (1.55 if x == 0 else 1.0), 'than')   # vách ngăn hai căn nhô ra mặt tiền
    H(0, W, -2.2, .1, .0, .045, 'bec'); H(0, W, 14, 15.6, 0, .045, 'bec')
    # tầng 1: cửa đồng, lam gara, ốp gạch, mái hiên mỏng
    H(.3, 1.9, -.05, .02, 0, 2.95, 'dong'); H(1.06, 1.12, -.1, -.04, .7, 2.2, 'khung'); H(1.95, 2.55, -.25, .05, 0, 3.6, 'gach'); H(.1, .3, -.25, .05, 0, 3.6, 'gach')
    H(2.55, 5.85, -.02, .03, 0, 3.4, 'kinhsanh')
    for i in range(17): x = 2.62 + i * .195; H(x, x + .08, -.12, -.04, 0, 3.3, 'godam')
    H(.2, 5.8, -1.7, .1, 3.02, 3.12, 'godam'); H(0, W, -1.2, .75, 3.75, 3.9, 'than')
    H(.35, 1.85, -1.5, 0, -.1, .06, 'bec'); H(.35, 1.85, -1.9, -1.5, -.1, -.02, 'bec')
    if R.random() < .8: H(2.0, 2.5, -1.9, -.4, -.1, .3, 'betong'); [g.bui(X(2.25), y, .55, .34, .34, .45, 'la1', 6, 3) for y in (-1.6, -1.1, -.7)]
    # tầng 2-3-4: ban công, kính, lan can gỗ, bồn cây
    for t in (1, 2):
        z = T_[t]; tr = 1.2 if t == 1 else .9; H(.1, W - .1, -tr, .75, z - .3, z, 'than'); g_ = (.35, W - .35); xs = sorted((X(g_[0]), X(g_[1]))); cua(g, xs[0], xs[1], .68, z + .05, z + 2.95, 4); H(.0, .35, .5, .8, z, z + 3.3, 'than'); H(W - .35, W, .5, .8, z, z + 3.3, 'than')
        lancan(g, (X(.12), -tr + .06), (X(W - .12), -tr + .06), z)
        if (t == 1) == (mau == 'A') or R.random() < .35: xb = sorted((X(3.5), X(5.5))); bon(g, xb[0], xb[1], -tr - .42, -tr + .1, z + .25)
        if R.random() < .5: g.la(X(R.uniform(3, 5.4)), -.3, z + .8, .4, .35, .7, 40, .13, 'la1')
    H(.0, W, -1.2, 3.0, z4 - .3, z4, 'than', 'bec'); xs = sorted((X(.3), X(W - .3))); cua(g, xs[0], xs[1], 2.95, z4 + .05, z4 + 2.7, 4); lancan(g, (X(.12), -1.14), (X(W - .12), -1.14), z4)
    xb = sorted((X(3.2), X(5.3))); bon(g, xb[0], xb[1], -1.62, -1.1, z4 + .28)
    for q in range(R.integers(1, 4)): g.la(X(R.uniform(.6, W - .6)), R.uniform(-.6, 1.6), z4 + .75, .4, .4, .7, 46, .14, ('la1', 'la2')[q % 2])
    if R.random() < .7: H(2.2, 3.4, .6, 1.4, z4, z4 + .74, 'godam')
    if mau == 'A': lam_go(g, *sorted((X(.45), X(2.75))), -1.24, T_[1] - .35, z4 + 1.05)
    pergola(g, *sorted((X(.9 if mau == 'A' else .15), X(W - (.0 if mau == 'A' else 1.0)))), -1.3, 2.9, T_[4] - .12, W)
    if sau:   # mặt sau: cửa sổ + sân sau
        for t in range(4): z = T_[t]; cua(g, *sorted((X(1.0), X(3.4))), 14.0, z + (1.0 if t else .9), z + (2.4 if t else 2.0), 3); cua(g, *sorted((X(4.5), X(5.3))), 14.0, z + 1.6, z + 2.2, 2)
    mai_(g, W); return g
# ---- căn góc: vát góc, ban công lượn quanh 2 mặt (G1–G6)
def can_goc(W=6.6, lat=False):
    g = Gop(); X = (lambda x: W - x) if lat else (lambda x: x); s = -1 if lat else 1; H = lambda x0, x1, *k: g.hop(X(x0), X(x1), *k); z4 = T_[3]; c = 2.6
    def P(e, y1=14.): q = [(X(-e), y1), (X(-e), c), (X(c - e * .4), -e), (X(W), -e)]; q = [(X(-e), y1), (X(-e), c - e * .4), (X(c - e * .4), -e), (X(W), -e), (X(W), y1)]; return q if not lat else q[::-1]
    dg = lambda e: [(X(W - .1), -e), (X(c - e * .4), -e), (X(-e), c - e * .4), (X(-e), 9.5)]
    g.khoi(P(1.9, 14.), .0, .045, 'bec'); g.khoi(P(.0), 0, 3.75, 'gach'); g.khoi(P(-.7), 3.75, z4, 'than')
    q = P(-.7); g.khoi([(a if abs(a - X(W)) < .01 or 1 else a, max(b, 3.0) if abs(b) < 2.9 else b) for a, b in q], z4, T_[4] - .25, 'than')
    def vach(p, q_, z0, z1, n, m='kinh'):   # kính dọc cạnh bất kỳ
        p, q_ = np.array(p, float), np.array(q_, float); g.thanh(p, q_, .06, 0, m, z0, z1); d = q_ - p
        for i in range(n + 1): r_ = p + d * i / n; u = d / np.hypot(*d) * .035; g.thanh(r_ - u, r_ + u, .14, 0, 'khung', z0, z1)
        for t in (0, .72, 1): z = z0 + (z1 - z0) * t; g.thanh(p, q_, .13, 0, 'khung', z - .035, z + .035)
    g1 = dg(.05); [vach(np.array(g1[i]) * .93 + np.array(g1[i + 1]) * .07, np.array(g1[i]) * .07 + np.array(g1[i + 1]) * .93, .2, 3.3, (4, 4, 6)[i], 'kinhsanh') for i in range(3)]
    for t in (1, 2, 3):
        z = T_[t]; e = 1.25; g.khoi(P(e, 9.6), z - .3, z, 'betong', 'bec'); r_ = dg(e - .06); [lancan(g, r_[i], r_[i + 1], z) for i in range(3)]
        if t < 3: r0 = dg(-.66); [vach(np.array(r0[i]) * .93 + np.array(r0[i + 1]) * .07, np.array(r0[i]) * .07 + np.array(r0[i + 1]) * .93, z + .05, z + 2.95, (3, 3, 5)[i]) for i in range(3)]
        else: vach((X(W - .4), 2.94), (X(1.0), 2.94), z + .05, z + 2.75, 5); vach((X(.66), 3.4), (X(.66), 9.2), z + .05, z + 2.75, 5)
        for i in range(3):
            p, q_ = np.array(r_[i]), np.array(r_[i + 1]); d = (q_ - p) / np.hypot(*(q_ - p)); L = np.hypot(*(q_ - p))
            for u in np.arange(.5, L - .4, .55):
                if R.random() < .75: a = p + d * u; g.bui(a[0], a[1], z + .05, .22, .22, .34, 'la1', 5, 3); R.random() < .5 and g.la(a[0], a[1], z + .3, .25, .25, .25, 10, .07, HOA[R.integers(5)])
    for k in range(4): y = 9.7 + k * .5; H(-.55, -.4, y, y + .1, T_[1] - .35, z4 + 1.05, 'go')
    lam_go(g, *sorted((X(W - .2), X(W - 2.2))), -1.3, T_[1] - .35, z4 + 1.05)
    e = 1.0; z = T_[4]; M_ = P(e, 14.); g.khoi(M_, z - .28, z, 'than', 'mai')
    for i in range(5): a, b = M_[i], M_[(i + 1) % 5]; g.thanh(a, b, .16, 0, 'gomai', z, z + .22)
    H(W - .11, W + .11, -.9, 14, z, z + .3, 'gomai')
    for p in dg(.55)[1:3] + [(X(-.5), 8.8)]: g.hop(p[0] - .12, p[0] + .12, p[1] - .12, p[1] + .12, z4, z - .28, 'than')
    for t in range(4): cua(g, *sorted((X(1.2), X(3.8))), 14.0, T_[t] + .9, T_[t] + 2.3, 3)
    for t in range(1, 4):
        for y in (11.0, 12.6): vach((X(.66 if t else 0), y - .5), (X(.66), y + .5), T_[t] + .6, T_[t] + 2.5, 2)
    return g
# ---- nhà ở xã hội liền kề (mẫu D/E): 4 tầng, hẹp, khung hộp lam đồng, tường hậu kín
def can_xh(W=3.95, mau='D'):
    g = Gop(); z4 = T_[3]; g.hop(0, W, 0, 13, 0, 3.75, 'than'); g.hop(0, W, .7, 13, 3.75, z4, 'than'); g.hop(0, W, 2.8, 13, z4, T_[4] - .25, 'than')
    for x in (0, W): g.hop(x - .09, x + .09, -1.25, 3., -.1, z4 + 1.2, 'than')
    cua(g, .2, W - .2, -.02, .15, 3.2, 4, 'kinhsanh'); g.hop(0, W, -1.1, .7, 3.6, 3.9, 'than')
    for t in (1, 2): z = T_[t]; g.hop(.09, W - .09, -1.05, .7, z - .28, z, 'than'); cua(g, .3, W - .3, .64, z + .05, z + 2.9, 3); lancan(g, (.1, -1.), (W - .1, -1.), z)
    g.hop(0, W, -1.1, 2.8, z4 - .28, z4, 'than', 'bec'); cua(g, .3, W - .3, 2.76, z4 + .05, z4 + 2.6, 3); lancan(g, (.1, -1.05), (W - .1, -1.05), z4)
    if mau == 'D':
        for x in np.linspace(.15, W - .15, 7): g.hop(x - .05, x + .05, -1.32, -1.16, T_[1] - .3, T_[4] - .3, 'go') if x < W * .62 else None
        for z in (T_[1] - .3, T_[2], T_[3], T_[3] + 1.05, T_[4] - .4): g.hop(.1, W * .62, -1.3, -1.18, z, z + .1, 'go')
    else: bon(g, .6, W - .8, -1.55, -1.02, T_[1] + .25); bon(g, .6, W - .8, -1.6, -1.1, z4 + .28)
    pergola(g, .1, W - .1, -1.2, 2.7, T_[4] - .1, W); z = T_[4]; g.hop(0, W, 2.6, 13, z - .25, z, 'than', 'mai'); [g.hop(x - .09, x + .09, 2.5, 13.05, z, z + .26, 'gomai') for x in (0, W)]; g.hop(0, W, 12.9, 13.05, z, z + .22, 'gomai'); return g
# ================= DỰNG CÁC DÃY
KH = {}
def lay(ten, f):
    if ten not in KH: KH[ten] = f().luoi(ten)
    return KH[ten]
VAR = 4; NHA = []; DEMN = [0, 0]
def day(p0, huong, n, W, loai='pho', t0=0., goc_dau=False, goc_cuoi=False):
    """dãy n căn: p0 = góc trái (nhìn từ mặt tiền vào thì là bên trái) trên đường mặt tiền; huong = góc của trục x dãy; mặt tiền nhìn về −y địa phương."""
    ca, sa = math.cos(huong), math.sin(huong); x = 0.
    for i in range(n):
        gt, gp = goc_dau and i == 0, goc_cuoi and i == n - 1
        if loai == 'xh': k = 'DE'[(i // 2) % 2] ; me = lay(f'xh{k}{i % VAR}', lambda: can_xh(3.95, k)); w0 = 3.95
        elif gt or gp: me = lay(f'goc{int(gp)}', lambda: can_goc(6.0, gp)); w0 = 6.
        else: k = 'AB'[(i // 1) % 2]; l = (i // 1) % 2 == 1; me = lay(f'can{k}{int(l)}{i % VAR}', lambda: can(6., k, l)); w0 = 6.
        o = dat(f'nha{len(NHA)}', me, p0[0] + x * ca, p0[1] + x * sa, 0, huong, (W / w0, 1, 1), kieu='nha', nhom='xh' if loai == 'xh' else 'pho', tre=t0 + i * .035); NHA.append(o); x += W; DEMN[loai == 'xh'] += 1
H14 = 14 / S_
for k, (a0, a1, b0, b1) in enumerate(((228, 264, 275, 315), (343, 382, 389, 430), (457, 498, 504, 544), (571, 612, 618, 658))):
    L = 114 * S_; w = L / 8; t0 = (3 - k) * .22
    # dãy trên: mặt tiền nhìn lên (+y) → xoay 180°, chạy từ phải sang trái
    x1 = 772 if k == 0 else 731; n = 8 if k == 0 else 5; day(PX(x1, a1 - H14), math.pi, n, (x1 - 658) * S_ / n, t0=t0, goc_dau=(k == 0)); day(PX(650, a1 - H14), math.pi, 8, w, t0=t0 + .15, goc_cuoi=True)
    day(PX(536, b0 + H14), 0., 8, w, t0=t0 + .1, goc_dau=True); day(PX(658, b0 + H14), 0., 5, 73 * S_ / 5, t0=t0 + .25)
    y0, y1 = (267, 315) if k == 0 else (a0, b1); m_ = 3 if k == 0 else 6; day(PX(733 + H14, y1), math.pi / 2, m_, (y1 - y0) * S_ / m_, t0=t0 + .3, goc_dau=True, goc_cuoi=k > 0)
GE = math.atan2(153, 275)
def E_(u, v): p = PX(811, 614); return p[0] + u * math.cos(GE) - v * math.sin(GE), p[1] + u * math.sin(GE) + v * math.cos(GE)   # u dọc dãy E, v về phía công viên
LE = math.hypot(140, 75) * S_; day(E_(0, -16.6), GE, 11, LE / 11, t0=1.0, goc_dau=True); u2 = math.hypot(144, 77) * S_ + 1.2; day(E_(u2, -16.6), GE, 10, 60.6 / 10, t0=1.15); day(E_(u2 + 60.6 + 1.4 + 14, -17.), GE + math.pi / 2, 3, 6., t0=1.3, goc_dau=True, goc_cuoi=True)
day(PX(647, 686), math.pi, 15, 143 * S_ / 15, 'xh', t0=0.); day(PX(776, 686), math.pi, 12, 115 * S_ / 12, 'xh', t0=.2)
for (a, b), n, t0 in ((((827, 681), (988, 599)), 19, .4), (((998, 594), (1156, 506)), 20, .6)):
    p, q = np.array(PX(*a)), np.array(PX(*b)); L = np.hypot(*(q - p)); day(q, math.atan2(*(p - q)[::-1]), n, L / n, 'xh', t0=t0)
print('CAN', DEMN)
exec(open(os.path.join(HERE, 'mo_hinh2.py'), encoding='utf-8').read())
