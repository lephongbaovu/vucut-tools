# Cảnh Blender TRỌN PHIM (24/12/2026, phim Buôn Jung): khu đô thị chi tiết + đường 3D có xe chạy + tàu + máy bay cất hạ cánh + cột sáng lô đất.
# python3 bl_phim.py <thư mục bl>: đọc xuat.json, kz.npz, them.json, dat.npz → canh.blend + phim.json (cho chay_phim.py)
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, 'bl_canh.py'), encoding='utf-8').read()
exec(src[:src.index('NHOM = []')])
T = json.load(open(os.path.join(BD, 'them.json'))); DAT = np.load(os.path.join(BD, 'dat.npz')); EX = 1.6; rng = np.random.default_rng(5)
# ---- vật liệu thêm (trắng hạ độ sáng cho khỏi cháy dưới nắng)
for n_, c_ in (('tr', (196, 199, 203)), ('trm', (206, 208, 210)), ('csv', (206, 200, 188)), ('cs', (196, 190, 178))): MT[n_].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lm(c_), 1)
_mt = mat_tuong; mat_tuong = lambda n, a, *k: _mt(n, tuple(int(x * .87) for x in a), *k)
_ton = ton; 
def ton(c):
    q = np.array(c, float); q = np.clip(q.mean() + (q - q.mean()) * 1.9, 20, 235) * .74; n = _ton(tuple(int(x) for x in q)); b = MT[n].node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = 0; b.inputs['Roughness'].default_value = .7; return n
vl('kinhlam', (34, 86, 120), .06, .75); vl('kinhla', (40, 92, 96), .07, .7); vl('dong', (196, 150, 96), .3, .7); vl('sanh', (214, 196, 160), .5); vl('xam', (120, 124, 130), .6); vl('co', (96, 140, 62), .9); vl('lop', (24, 24, 26), .8)
mat_tuong('t0', (222, 228, 234), (28, 84, 124), 3.8, 2.4, .8, 'kinh'); mat_tuong('t1', (60, 74, 88), (36, 104, 146), 3.8, 1.8, .86, 'kinh'); mat_tuong('t2', (206, 184, 150), (44, 84, 104), 3.8, 2.8, .72, 'kinh'); mat_tuong('t3', (238, 240, 242), (52, 120, 140), 3.6, 3.2, .7, 'kinh')
mat_tuong('c0', (240, 234, 224), (74, 92, 106), 3.2, 3.4, .55, 'cs'); mat_tuong('c1', (226, 206, 178), (70, 84, 96), 3.2, 3.0, .52, 'cs'); mat_tuong('c2', (214, 224, 230), (60, 90, 112), 3.2, 3.8, .58, 'cs')
PHO = [(244, 238, 226), (236, 214, 178), (214, 226, 226), (230, 190, 160), (250, 248, 242), (206, 214, 196), (238, 224, 200)]
for i, c in enumerate(PHO): mat_tuong(f'p{i}', c, (58, 74, 88), 3.4, 2.9, .56, 'cs')
MAIB = [(176, 78, 54), (156, 66, 48), (92, 98, 108), (198, 112, 74), (120, 74, 58)]
for i, c in enumerate(MAIB): mat_ton(f'mb{i}', c)
def phat(n, c, e):
    m = vl(n, c, .5); m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*lm(c), 1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e; return n
phat('denpha', (255, 246, 214), 7.); phat('denhau', (255, 40, 24), 5.); phat('vangsang', (255, 196, 74), 2.2)
def nuoc_mat(n='nuocho'):
    m = vl(n, (12, 40, 42), .09); nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .22; b.inputs['IOR'].default_value = 1.33
    tc = nut(nt, 'ShaderNodeTexCoord'); no = nut(nt, 'ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .11; no.inputs['Detail'].default_value = 4; bp = nut(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = 1.
    nt.links.new(tc.outputs['Object'], no.inputs['Vector']); nt.links.new(no.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
nuoc_mat()
m_ = vl('phunnuoc', (236, 246, 252), .9, phat=.5); m_.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .5
OBJ = []
def dat_vat(o, kieu, **k):
    o['kieu'] = kieu
    for a, v in k.items(): o[a] = v
    return o
def luoi_(n, g, muot=False):   # Gop toạ độ tuyệt đối (z thật) → vật
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(map(float, p)) for p in g.v], [], g.f); [me.materials.append(MT[t]) for t in g.ten]; me.polygons.foreach_set('material_index', g.m); muot and me.polygons.foreach_set('use_smooth', [True] * len(g.f)); me.update(); o = bpy.data.objects.new(n, me); COL.objects.link(o); return o
# ---- cây: 3 dáng, đặt bằng nhân bản theo đỉnh
def cay_luoi(n, hat, mau):
    r = np.random.default_rng(hat); g = Gop(); g.tru(0, 0, 0, .10, .9, 'than', n=5, r2=.06)
    for k in range(4 if hat % 2 else 3):
        a = k * 2.1 + r.uniform(0, 1); R_ = r.uniform(.52, .78); x, y, z = (0, 0, 1.75) if k == 0 else (math.cos(a) * .42, math.sin(a) * .42, r.uniform(1.15, 1.6)); s0 = len(g.v); g.cau(x, y, z, R_, R_ * .85, mau, n=8, m_=5)
        for i in range(s0, len(g.v)): p = g.v[i]; j = r.uniform(.86, 1.14); g.v[i] = (x + (p[0] - x) * j, y + (p[1] - y) * j, z + (p[2] - z) * j)
    return luoi_(n, g, True).data
CAYM = [cay_luoi(f'cay{i}', 11 + i, m) for i, m in enumerate(('la1', 'la2', 'la3'))]
for o in list(COL.objects): bpy.data.objects.remove(o)
def rung(pts, khu, nhom, ten):   # pts: [(x, y, z, r)]
    pts = np.array(pts); hang = np.digitize(pts[:, 3], [3.0, 3.8])
    for h in range(3):
        for k in range(3):
            q = pts[(hang == h) & ((np.abs(pts[:, 0] * 7.3 + pts[:, 1] * 3.1).astype(int) % 3) == k)]
            if not len(q): continue
            me = bpy.data.meshes.new(f'{ten}p{h}{k}'); me.from_pydata([tuple(map(float, p[:3])) for p in q], [], []); pa = bpy.data.objects.new(me.name, me); COL.objects.link(pa); pa.instance_type = 'VERTS'; pa['kieu'] = 'rung'; pa['khu'] = khu; pa['nhom'] = nhom
            c = bpy.data.objects.new(f'{ten}c{h}{k}', CAYM[k]); COL.objects.link(c); c.parent = pa; dat_vat(c, 'cay', khu=khu, nhom=nhom, co=float((2.6, 3.4, 4.2)[h]))
# ---- công trình chi tiết
def nha_ct(gg, q):
    t = q[0]
    if t == 'thap':
        _, x, y, w, d, h, a, st, g = q; a = math.radians(a); ca, sa = math.cos(a), math.sin(a); mt = f't{st}'; h1 = h * (.62 if st in (0, 2) else 1.)
        gg.hop(x, y, 14.5, w, d, h1 - 14.5, a, mt, 'trm')
        if h1 < h: gg.hop(x, y, h1, w * .78, d * .78, h - h1, a, mt, 'trm'); gg.hop(x, y, h1, w * .9, d * .9, 1.6, a, 'co')
        if st == 1:
            for e in (-1, 1): gg.hop(x + e * ca * w * .5, y + e * sa * w * .5, 14.5, 1.0, d * .3, h - 10, a, 'trm')
        if st == 3:
            for z in np.arange(22, h, 11.4): gg.hop(x, y, z, w + 2.4, d + 2.4, .7, a, 'trm')
        elif st == 2:
            for e in np.linspace(-.5, .5, 7): gg.hop(x + e * ca * w - sa * d * .5, y + e * sa * w + ca * d * .5, 14.5, .7, .9, h1 - 14, a, 'dong'); gg.hop(x + e * ca * w + sa * d * .5, y + e * sa * w - ca * d * .5, 14.5, .7, .9, h1 - 14, a, 'dong')
        gg.hop(x, y, h, w * .42, d * .42, 5, a, 'xam'); h > 120 and gg.tru(x, y, h + 5, .7, 22, 'trm', n=6, r2=.15)
    elif t == 'de':
        _, x, y, w, d, h, a, g = q; a = math.radians(a); gg.hop(x, y, 0, w, d, 5.2, a, 'kinhlam', 'trm'); gg.hop(x, y, 5.2, w + 1.6, d + 1.6, .8, a, 'trm'); gg.hop(x, y, 6., w * .97, d * .97, h - 6.4, a, 't3', 'co'); gg.hop(x, y, h - .5, w, d, .7, a, 'trm', 'co')
    elif t == 'tttm':
        _, x, y, w, d, h, a, g = q; a = math.radians(a); ca, sa = math.cos(a), math.sin(a); gg.hop(x, y, 0, w, d, h * .8, a, 't2', 'trm'); gg.hop(x, y, h * .8, w + 5, d + 5, 1.4, a, 'trm'); gg.hop(x, y, 0, w * .34, d + 7, h * .92, a, 'kinhlam', 'trm')
        for e in (-.33, .33): gg.cau(x + e * ca * w, y + e * sa * w, h * .8 + 1, d * .24, 9, 'kinhla', n=20, m_=5, nua=True)
        gg.hop(x - sa * -d * .53, y + ca * -d * .53, h * .5, w * .3, .8, 5, a, 'vangsang')
    elif t == 'ks':   # khách sạn cong
        _, x, y, w, d, h, a, g = q; a = math.radians(a); gg.hop(x, y, 0, w * 1.05, d * 2.1, 9, a, 'kinhlam', 'co'); n = 11; ca, sa = math.cos(a), math.sin(a)
        for i in range(n):
            e = (i - (n - 1) / 2) / n; u, v = e * w, 16 * (4 * e * e) - 4; b = a + math.atan(16 * 8 * e / w)
            gg.hop(x + u * ca - v * sa, y + u * sa + v * ca, 9, w / n * 1.12, d * .72, (h - 9) * (1 - .35 * abs(e) * 2), b, 't0', 'trm')
        gg.tru(x + 4 * sa, y - 4 * ca, h, 11, 1.2, 'trm', n=24, mtop='vang')
    elif t == 'cc':
        _, x, y, w, d, h, a, st, g = q; a = math.radians(a); ca, sa = math.cos(a), math.sin(a); gg.hop(x, y, 9, w, d, h - 9, a, f'c{st}', 'trm')
        for z in np.arange(12.4, h - 2, 3.2): gg.hop(x, y, z, w + 2.6, d * .30, .35, a, 'trm'); gg.hop(x - sa * d * .34, y + ca * d * .34, z, w + 2.6, d * .2, .35, a, 'trm'); gg.hop(x + sa * d * .34, y - ca * d * .34, z, w + 2.6, d * .2, .35, a, 'trm')
        gg.hop(x, y, h, w * .5, d * .3, 4.4, a, 'xam', 'trm'); gg.hop(x, y, h, w + .8, d + .8, 1.1, a, 'trm', 'co')
    elif t == 'pho':
        _, x, y, w, d, h, a, st, g = q; a = math.radians(a); ca, sa = math.cos(a), math.sin(a); gg.hop(x, y, 0, w, d, h, a, f'p{st}', 'xam'); gg.hop(x + sa * d * .56, y - ca * d * .56, 3.6, w, 2.4, .3, a, 'mb%d' % (st % 5)); gg.hop(x - sa * d * .2, y + ca * d * .2, h, w, d * .5, 3., a, f'p{st}', 'mb%d' % (st % 5))
    elif t == 'bt':
        _, x, y, w, d, h, a, st, g = q; a = math.radians(a); gg.hop(x, y, 0, w, d, h * .66, a, 'csv'); gg.hop(x, y, h * .66, w + 1.8, d + 1.8, h * .42, a, f'mb{st}', kx=.12, ky=.42); gg.hop(x + w * .5, y - d * .35, 0, w * .5, d * .4, h * .36, a, 'csv', 'trm')
    elif t == 'be':
        _, x, y, w, d, a, g = q; gg.hop(x, y, 9.3 if w < 20 else .1, w + 3, d + 3, .3, math.radians(a), 'sanh'); gg.hop(x, y, 9.5 if w < 20 else .3, w, d, .3, math.radians(a), 'nuocho')
def mb_luoi(gg, x, y, z, hd, k):   # máy bay phản lực: thân tròn, cánh vuốt, đuôi, động cơ — mũi hướng +u
    ca, sa = math.cos(hd), math.sin(hd); P_ = lambda u, v, w: (x + k * (u * ca - v * sa), y + k * (u * sa + v * ca), z + k * w); n = 12; pr = [(19, .15, 3.3), (18, .95, 3.4), (16, 1.6, 3.6), (12, 1.98, 3.7), (-9, 1.98, 3.7), (-14, 1.45, 4.1), (-18.6, .35, 4.7)]
    v = [P_(u, r * math.cos(i * math.tau / n), w + r * math.sin(i * math.tau / n)) for u, r, w in pr for i in range(n)]; f = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(pr) - 1) for i in range(n)]; gg.them(v, f + [tuple(range(n)), tuple(range(len(v) - n, len(v)))[::-1]], 'trm')
    def canh(ps, dz, mt):
        a = [P_(*p) for p in ps]; b = [P_(p[0], p[1], p[2] + dz) for p in ps] if dz else None; gg.them(a + b, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mt)
    for e in (-1, 1):
        canh([(4, e * 1.6, 2.7), (-3, e * 1.6, 2.7), (-6.4, e * 17.5, 4.3), (-4.6, e * 17.5, 4.3)], .35, 'tr'); canh([(-14, e * .8, 4.6), (-17.6, e * .8, 4.6), (-19, e * 6.4, 5.0), (-17.4, e * 6.4, 5.0)], .25, 'tr'); canh([(-4.7, e * 17.3, 4.3), (-6.4, e * 17.3, 4.3), (-7, e * 17.7, 6.4), (-6.2, e * 17.7, 6.4)], .12, 'xanhduoi')
        c = P_(2.6, e * 5.6, 1.75); a_ = hd
        vv = [P_(u, e * 5.6 + 1.15 * math.cos(i * math.tau / 10), 1.8 + 1.15 * math.sin(i * math.tau / 10)) for u in (3.6, -1.2) for i in range(10)]; gg.them(vv, [(i, 10 + i, 10 + (i + 1) % 10, (i + 1) % 10) for i in range(10)] + [tuple(range(10)), tuple(range(10, 20))[::-1]], 'xanhduoi')
    a = [P_(-12.6, -.2, 5.2), P_(-17.8, -.2, 5.2), P_(-19.8, -.2, 11.4), P_(-17.4, -.2, 11.4)]; b = [P_(-12.6, .2, 5.2), P_(-17.8, .2, 5.2), P_(-19.8, .2, 11.4), P_(-17.4, .2, 11.4)]; gg.them(a + b, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'xanhduoi')
ncay = 0
for n, K in enumerate(J['khu']):
    if not K['vat']: continue
    TAM = K['tam']; R = K['R']; kz = KZ[f'k{n}']; kieu = K['kieu']; G = {}; O_ = 240.; CAY = {}
    gp = lambda g, x, y: G.setdefault((g, int(math.floor(x / O_)), int(math.floor(y / O_))), Gop()); z1 = lambda x, y: float(nen(kz, R, np.array([x]), np.array([y]))[0]) * EX
    for q in K['vat']:
        t = q[0]
        if t in ('thap', 'de', 'tttm', 'ks', 'cc', 'pho', 'bt', 'be'): q = [t, q[1] + TAM[0], q[2] + TAM[1], *q[3:]]; nha_ct(gp(q[-1], q[1], q[2]), q)
        elif t == 'hop':
            _, x, y, w, d, h, a, c, g = q; x += TAM[0]; y += TAM[1]; a = math.radians(a); gg = gp(g, x, y); hs = int(abs(x * 3.7 + y * 1.3))
            if kieu == 'kho' and tuple(c) == (150, 152, 155): continue
            if kieu == 'gahang' and w > 10 and d < 3 and h < 9: gg.hop(x, y, 0, w, d, h, a, ton(c))
            elif kieu == 'gahang' and tuple(c) == (226, 180, 40):   # cẩu giàn
                for e in (-1, 1):
                    for r in (-3, 3): gg.hop(x + r, y + e * d * .48, 0, 1.4, 1.4, h, 0, 'vang')
                gg.hop(x, y, h, 4, d + 26, 2.6, a, 'vang'); gg.hop(x, y + d * .15, h - 3.5, 5, 5, 3.2, a, 'do')
            elif kieu in ('gahang', 'kho') and h < 16: gg.hop(x, y, 0, w, d, h * .86, a, 'cs', ton(c)); gg.hop(x, y, h * .86, w + 1, d + 1, h * .2, a, ton(c), kx=1, ky=.1); [gg.hop(x + e * w, y - d * .5 * (1 if hs % 2 else -1), 0, 5, 1.2, 5, a, 'xanhduoi') for e in np.linspace(-.42, .42, 7)]
            elif kieu == 'nhaga': gg.hop(x, y, 0, w, d, h - .8, a, 'kg' if h > 14 else 'kxanh', 'trm'); gg.hop(x, y, h - .8, w + .6, d + 4, .8, a, 'trm')
            elif h < 11.5: nha_ct(gg, ['bt', x, y, w * .92, d * .92, h, math.degrees(a), hs % 5, g])
            elif h >= 40: gg.hop(x, y, 0, w * 1.25, d * 1.25, 10, a, 'kinhlam', 'co'); nha_ct(gg, ['thap', x, y, w, d, h, math.degrees(a), hs % 4, g])
            elif h == 12 and w > 40: gg.hop(x, y, 0, w, d, h, a, 't3', 'co')
            else: gg.hop(x, y, 0, w, d, h, a, f'c{hs % 3}', 'trm'); gg.hop(x, y, h, w * .4, d * .4, 2.6, a, 'xam')
        elif t == 'tru': _, x, y, r, h, c, g = q; x += TAM[0]; y += TAM[1]; gg = gp(g, x, y); gg.tru(x, y, 0, r * .6, h - 8, 'tr', r2=r * .45); gg.tru(x, y, h - 8, r * 1.1, 5, 'kinhx', mtop='tr', r2=r * 1.4); gg.tru(x, y, h - 3, r * 1.5, 1.2, 'tr'); gg.tru(x, y, h - 1.8, .3, 9, 'tr')
        elif t == 'vom': _, x, y, r, h = q; x += TAM[0]; y += TAM[1]; gg = gp(1, x, y); gg.tru(x, y, 0, r * 1.02, 6, 'kinhx', n=40); gg.cau(x, y, 6, r, h, 'trm', n=40, m_=10, nua=True)
        elif t == 'maybay': _, x, y, hd, k = q; x += TAM[0]; y += TAM[1]; mb_luoi(gp(7, x, y), x, y, 0, math.radians(hd + 90), k * 1.05)
        elif t == 'cay': _, x, y, r = q; x += TAM[0]; y += TAM[1]; CAY.setdefault(int(math.hypot(x - TAM[0], y - TAM[1]) / R * 3.2), []).append((x, y, z1(x, y), r))
        elif t in ('nuoc', 'ho'):
            from mathutils import geometry; p = [(a + TAM[0], b + TAM[1]) for a, b in q[1]]; X = np.array(p); lo, hi = X.min(0), X.max(0); b_ = 14. if t == 'nuoc' else 5.
            import cv2; W_, H_ = [int((hi[i] - lo[i]) / b_) + 3 for i in (0, 1)]; m = np.zeros((H_, W_), np.uint8); cv2.fillPoly(m, [np.round((X - lo) / b_ * 16 + 16).astype(np.int32)], 1, 8, 4); gg = Gop(); ix = {}
            zh = float(np.median([z1(*v) for v in p])) if t == 'ho' else None
            for r in range(H_):
                for c in range(W_):
                    if m[r, c]:
                        fc = []
                        for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                            e = (c + a, r + b)
                            if e not in ix: xx, yy = lo[0] + (e[0] - 1.5) * b_, lo[1] + (e[1] - 1.5) * b_; ix[e] = len(gg.v); gg.v.append((xx, yy, (zh if zh is not None else z1(xx, yy)) + .7))
                            fc.append(ix[e])
                        gg.f.append(tuple(fc)); gg.m.append(0)
            C_ = X.astype(np.float32)[:, None]; A_ = X; B_ = np.roll(X, -1, 0); AB = B_ - A_; L2_ = (AB ** 2).sum(1) + 1e-9   # mép nước ôm đúng bờ
            for i_, v_ in enumerate(gg.v):
                if cv2.pointPolygonTest(C_, (float(v_[0]), float(v_[1])), True) < 0: w_ = np.array(v_[:2]) - A_; s_ = np.clip((w_ * AB).sum(1) / L2_, 0, 1)[:, None]; P2 = A_ + AB * s_; j_ = int(((P2 - v_[:2]) ** 2).sum(1).argmin()); gg.v[i_] = (*P2[j_], v_[2])
            gg.ten = ['nuocho']; dat_vat(luoi_(f'ho{n}_{len(bpy.data.objects)}', gg, True), 'nuoc', khu=n, nhom=1)
        elif t == 'phun':
            _, x, y, h = q; x += TAM[0]; y += TAM[1]; gg = gp(6, x, y); gg.tru(x, y, .5, h * .035, h, 'phunnuoc', n=8, r2=h * .11)
            for i in range(10): a = i * math.tau / 10; gg.tru(x + math.cos(a) * h * .5, y + math.sin(a) * h * .5, .5, h * .02, h * .5, 'phunnuoc', n=6, r2=h * .06)
        elif t == 'thuyen': _, x, y, hd = q; x += TAM[0]; y += TAM[1]; a = math.radians(hd); gg = gp(6, x, y); gg.hop(x, y, .6, 13, 4, 1.8, a, 'trm', 'sanh', kx=1.15, ky=1.2); gg.hop(x, y, 2.4, .3, 6, 15, a, 'trm', kx=1, ky=.05)
    for (g, ti, tj), gg in G.items():
        Zt = float(nen(kz, R, np.array([(ti + .5) * O_]), np.array([(tj + .5) * O_]))[0]); o = gg.xong2(f'k{n}g{g}_{ti}_{tj}', kz, R, Zt, ex0=EX)
        if o: o.location.z = Zt * EX; dat_vat(o, 'nha', khu=n, nhom=g)
    for g, p in CAY.items(): rung(p, n, g, f'r{n}_{g}_'); ncay += len(p)
# ---- địa hình bắt bóng + che khuất
for t in ('gan', 'xa'):
    Z = DAT['z_' + t] * EX - (1.2 if t == 'gan' else 9.); cx, cy, h, N = DAT['b_' + t]; N = int(N); gx = np.linspace(cx - h, cx + h, N); gy = np.linspace(cy - h, cy + h, N); X, Y = np.meshgrid(gx, gy); me = bpy.data.meshes.new('dat' + t)
    I = np.arange(N * N).reshape(N, N); F_ = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    if t == 'xa': q = np.c_[X.ravel(), Y.ravel()][F_[:, 0]]; c0 = DAT['b_gan']; F_ = F_[~((abs(q[:, 0] - c0[0]) < c0[2] - 160) & (abs(q[:, 1] - c0[1]) < c0[2] - 160))]
    me.vertices.add(N * N); me.vertices.foreach_set('co', np.c_[X.ravel(), Y.ravel(), Z.ravel()].astype(np.float32).ravel()); me.loops.add(F_.size); me.loops.foreach_set('vertex_index', F_.ravel().astype(np.int32)); me.polygons.add(len(F_)); me.polygons.foreach_set('loop_start', np.arange(0, F_.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F_), bool)); me.update(); me.validate(); me.materials.append(MT['be'])
    o = bpy.data.objects.new('dat' + t, me); COL.objects.link(o); o.is_shadow_catcher = True; o.visible_glossy = False; o.visible_diffuse = False; o['kieu'] = 'dat'
# ---- đường 3D: mặt đường co giãn bề rộng (khoá hình), vẽ dần, mép phát sáng
def mat_duong(n, mau, du, ray=False):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; uv = nut(nt, 'ShaderNodeUVMap'); sp = nut(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0], sp.inputs[0]); u, v = sp.outputs[0], sp.outputs[1]
    M_ = lambda op, a, c=None: math_(nt, op, a, c)
    def at(k): a = nut(nt, 'ShaderNodeAttribute', attribute_type='OBJECT', attribute_name=k); return a.outputs['Fac']
    dr, hien, wf, sg, foc = at('dr'), at('hien'), at('wf'), at('sg'), at('foc'); au = M_('ABSOLUTE', u); lt = lambda a, c: M_('LESS_THAN', a, c); gt = lambda a, c: M_('GREATER_THAN', a, c); mul = lambda *a: a[0] if len(a) == 1 else M_('MULTIPLY', a[0], mul(*a[1:])); add = lambda a, c: M_('ADD', a, c)
    mep = gt(au, .84); du and (mep := mul(mep, lt(M_('FRACT', M_('DIVIDE', v, mul(wf, 46.))), .62)))
    if ray: vach = add(lt(M_('ABSOLUTE', M_('SUBTRACT', au, .36)), .045), 0.); ta = mul(lt(M_('FRACT', M_('DIVIDE', v, mul(wf, 1.9))), .42), lt(au, .62)); nen_, sang_ = (118, 108, 98), (214, 218, 224); mep = mul(gt(au, .9), 1.)
    else: vach = add(add(mul(lt(M_('ABSOLUTE', M_('SUBTRACT', au, .42)), .014), lt(M_('FRACT', M_('DIVIDE', v, mul(wf, 15.))), .45)), lt(M_('ABSOLUTE', M_('SUBTRACT', au, .79)), .014)), lt(au, .035)); ta = None; nen_, sang_ = (58, 62, 68), (240, 240, 234)
    def mix(f, a, c):
        x = nut(nt, 'ShaderNodeMix', data_type='RGBA'); nt.links.new(f, x.inputs[0])
        for i, q in ((6, a), (7, c)):
            if isinstance(q, tuple): x.inputs[i].default_value = (*lm(q), 1)
            else: nt.links.new(q, x.inputs[i])
        return x.outputs[2]
    c = nen_
    if ta: c = mix(ta, c, (74, 62, 54))
    c = mix(M_('MINIMUM', vach, 1.), c, sang_); c = mix(mep, c, tuple(mau)); nt.links.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7
    dau = mul(gt(v, M_('SUBTRACT', dr, mul(wf, 60.))), lt(at('ve'), 1.5)); em = add(add(mul(mep, add(.55, mul(foc, .9))), mul(sg, add(.16, mul(foc, .16 if ray else .42)))), mul(dau, 4.)); nt.links.new(em, b.inputs['Emission Strength']); nt.links.new(mix(M_('MINIMUM', dau, 1.), mix(M_('MULTIPLY', M_('MINIMUM', vach, 1.), sg), tuple(mau), (255, 255, 246)), (255, 252, 236)), b.inputs['Emission Color'])
    nt.links.new(mul(hien, lt(v, dr)), b.inputs['Alpha']); return m
KX = 5.   # 1 đơn vị khoá = +5 lần bề rộng
def duong3d(n, p, wr, m, day=1.1):
    p = np.array(p, float); tg = np.gradient(p[:, :2], axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; nr = np.c_[-tg[:, 1], tg[:, 0]]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; fs = [-1.02, -1., -.84, .84, 1., 1.02]; zz = [-day * 2.2, day, day, day, day, -day * 2.2]; k = len(fs); N = len(p)
    B = np.zeros((N, k, 3)); D = np.zeros((N, k, 3)); U = np.zeros((N, k, 2))
    for j, (f, z) in enumerate(zip(fs, zz)): B[:, j, :2] = p[:, :2] + nr * f * wr / 2; B[:, j, 2] = p[:, 2] + z + 2.0; D[:, j, :2] = nr * f * wr / 2 * KX; D[:, j, 2] = wr * .07 * KX; U[:, j, 0] = f; U[:, j, 1] = L
    F_ = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(N - 1) for j in range(k - 1)]; F_ = [q[::-1] for q in F_]
    me = bpy.data.meshes.new(n); me.from_pydata(B.reshape(-1, 3).tolist(), [], F_); ul = me.uv_layers.new(name='UVMap'); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); ul.data.foreach_set('uv', U.reshape(-1, 2)[vi].astype(np.float32).ravel()); me.materials.append(m); me.update(); o = bpy.data.objects.new(n, me); COL.objects.link(o)
    o.shape_key_add(name='Basis'); s1 = o.shape_key_add(name='rong'); s1.data.foreach_set('co', (B + D).reshape(-1, 3).astype(np.float32).ravel()); s1.slider_max = 10; s1.slider_min = 0
    for a, v in dict(dr=0., hien=0., wf=1., sg=0., foc=0., ve=0.).items(): o[a] = v
    return o, float(L[-1])
TY = []
lot = T['lot']; a = np.linspace(0, 2 * math.pi, 240)
def z_dat(x, y):
    Z = DAT['z_gan']; cx, cy, h, N = DAT['b_gan']; N = int(N); u = (np.asarray(x) - cx + h) / (2 * h) * (N - 1); v = (np.asarray(y) - cy + h) / (2 * h) * (N - 1); i, j = np.clip(u, 0, N - 2).astype(int), np.clip(v, 0, N - 2).astype(int); p, q = u - i, v - j; return ((Z[j, i] * (1 - p) + Z[j, i + 1] * p) * (1 - q) + (Z[j + 1, i] * (1 - p) + Z[j + 1, i + 1] * p) * q) * EX
vx, vy = lot[0] + 1500 * np.sin(a), lot[1] + 1500 * np.cos(a); vz = z_dat(vx, vy); vz = np.convolve(np.pad(vz, 6, 'wrap'), np.ones(13) / 13, 'valid') + 6
T['tuyen'].append({'k': 'VONG', 'p': np.c_[vx, vy, vz].tolist(), 'rong': 20, 'mau': (255, 200, 60), 'du': False, 'lan': [(2.35, 7.3)], 't': 2.35})
for i, r in enumerate(T['tuyen']):
    m = mat_duong(f'duong{i}', r['mau'], r['du'], r['k'] == 'SAT'); MT[f'duong{i}'] = m; o, L = duong3d(f'duong{i}', r['p'], r['rong'], m); dat_vat(o, 'duong', so=i); TY.append({'k': r['k'], 'L': L, 'rong': r['rong'], 'lan': r['lan'], 'p': r['p'], 'ten': o.name})
# màn sáng đứng cho vòng 1,5 km
m = bpy.data.materials.new('man'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; uv = nut(nt, 'ShaderNodeUVMap'); sp = nut(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0], sp.inputs[0]); at = lambda k: nut(nt, 'ShaderNodeAttribute', attribute_type='OBJECT', attribute_name=k)
a1, a2 = at('dr'), at('hien'); b.inputs['Base Color'].default_value = (1, .6, .08, 1); b.inputs['Emission Color'].default_value = (1, .62, .12, 1); b.inputs['Emission Strength'].default_value = 1.3
nt.links.new(math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', a2.outputs['Fac'], math_(nt, 'LESS_THAN', sp.outputs[1], a1.outputs['Fac'])), math_(nt, 'MULTIPLY', .42, math_(nt, 'POWER', math_(nt, 'SUBTRACT', 1., sp.outputs[0]), 1.7))), b.inputs['Alpha'])
N = len(a); L = np.r_[0, np.cumsum(np.hypot(np.diff(vx), np.diff(vy)))]; me = bpy.data.meshes.new('man'); me.from_pydata(np.r_[np.c_[vx, vy, vz], np.c_[vx, vy, vz + 150]].tolist(), [], [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)]); ul = me.uv_layers.new(name='UVMap'); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); ul.data.foreach_set('uv', np.r_[np.c_[np.zeros(N), L], np.c_[np.ones(N), L]][vi].astype(np.float32).ravel()); me.materials.append(m); o = bpy.data.objects.new('man', me); COL.objects.link(o); o['kieu'] = 'man'; o['dr'] = 0.; o['hien'] = 0.; o.visible_shadow = False
# ---- xe: 10 mẫu, mỗi mẫu 46 chiếc
def xe(n, kieu, c):
    vl('x_' + n, c, .25, .3); g = Gop(); m = 'x_' + n
    if kieu == 'con':
        g.hop(0, 0, .35, 4.5, 1.86, .62, 0, m); g.hop(-.25, 0, .97, 2.5, 1.66, .55, 0, 'kinhx', m, kx=.72, ky=.86); f, r = 2.26, -2.26; h = .62
    elif kieu == 'suv':
        g.hop(0, 0, .4, 4.8, 2.0, .85, 0, m); g.hop(-.35, 0, 1.25, 3.3, 1.8, .62, 0, 'kinhx', m, kx=.85, ky=.9); f, r = 2.42, -2.42; h = .8
    elif kieu == 'khach': g.hop(0, 0, .5, 11.5, 2.5, 2.9, 0, m, 'trm'); g.hop(0, 0, 1.7, 11.6, 2.56, 1.0, 0, 'kinhx'); f, r = 5.8, -5.8; h = 1.
    else: g.hop(-1.5, 0, 1.1, 11.5, 2.5, 2.75, 0, m); g.hop(5.7, 0, .7, 2.4, 2.45, 2.5, 0, 'trm'); g.hop(6.7, 0, 1.9, .5, 2.3, 1.0, 0, 'kinhx'); g.hop(-.5, 0, .5, 13.5, 1.6, .6, 0, 'lop'); f, r = 6.98, -7.26; h = .95
    for e in (-1, 1):
        g.hop(f, e * .66, h, .1, .42, .22, 0, 'denpha'); g.hop(r, e * .66, h, .1, .42, .2, 0, 'denhau')
        for u in (f * .62, r * .62): g.hop(u, e * .86, 0, .7, .26, .7, 0, 'lop')
    return luoi_(n, g).data
XE = [xe('x0', 'con', (240, 242, 244)), xe('x1', 'con', (28, 30, 34)), xe('x2', 'con', (186, 30, 26)), xe('x3', 'con', (170, 176, 182)), xe('x4', 'suv', (244, 244, 240)), xe('x5', 'suv', (30, 60, 110)), xe('x6', 'suv', (120, 40, 30)), xe('x7', 'khach', (236, 120, 40)), xe('x8', 'tai', (200, 56, 40)), xe('x9', 'tai', (40, 100, 170))]
for o in [o for o in COL.objects if o.name[0] == 'x' and o.name[1:].isdigit()]: bpy.data.objects.remove(o)
for i, me in enumerate(XE):
    for j in range(46): o = bpy.data.objects.new(f'xe{i}_{j}', me); COL.objects.link(o); o.hide_render = True
# ---- tàu
def toa(n, dau):
    g = Gop(); g.hop(0, 0, .9, 24, 3.1, 3.3, 0, 'trm', 'tr', kx=.8 if dau else 1, ky=.9); g.hop(0, 0, 2.3, 21 if dau else 23, 3.16, 1.0, 0, 'kinhx'); g.hop(0, 0, .95, 23.7 if not dau else 22.6, 3.2, 1.15, 0, 'do'); [g.hop(e * 8, 0, 0, 4, 2.4, 1., 0, 'lop') for e in (-1, 1)]
    if dau: [g.hop(12, e, 1.6, .3, .5, .4, 0, 'denpha') for e in (-1, 1)]
    return luoi_(n, g)
for i in range(10): toa(f'toa{i}', i in (0, 9)).hide_render = True
# ---- máy bay cất hạ cánh
for i in range(3): g = Gop(); mb_luoi(g, 0, 0, 0, 0, 1.); luoi_(f'mb{i}', g).hide_render = True
# ---- lô đất: cột sáng + vòng lan
m = bpy.data.materials.new('cot'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nut(nt, 'ShaderNodeTexCoord'); sp = nut(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0]); b.inputs['Base Color'].default_value = (1, .62, .1, 1); b.inputs['Emission Color'].default_value = (1, .66, .16, 1); b.inputs['Emission Strength'].default_value = 3.2; nt.links.new(math_(nt, 'MULTIPLY', .8, math_(nt, 'POWER', math_(nt, 'SUBTRACT', 1., math_(nt, 'MINIMUM', sp.outputs[2], 1.)), 1.4)), b.inputs['Alpha']); MT['cot'] = m
g = Gop(); g.tru(0, 0, 0, 1, 1, 'cot', n=24, r2=.55); o = luoi_('cot', g, True); o.visible_shadow = False
for i in range(3):
    v = [(r * math.cos(k * math.tau / 72), r * math.sin(k * math.tau / 72), 0) for r in (.94, 1.) for k in range(72)]; g = Gop(); g.them(v, [(k, (k + 1) % 72, 72 + (k + 1) % 72, 72 + k) for k in range(72)], 'vangsang'); o = luoi_(f'vong{i}', g); o.visible_shadow = False
# ---- tiện ích: UBND, trường, chợ, trung tâm y tế
def tienich(n, k):
    g = Gop()
    if k == 'ubnd': g.hop(0, 0, 0, 34, 14, 11, 0, 'c1', 'trm'); g.hop(0, -2, 0, 12, 16, 14, 0, 'p1', 'trm'); g.hop(0, -2, 14, 14, 18, 4, 0, 'mb0', kx=.1, ky=.3); g.hop(0, -20, 0, 40, 22, .3, 0, 'sanh'); g.tru(0, -24, 0, .25, 18, 'trm', n=6); g.hop(2.6, -24, 14.5, 5, .15, 3.2, 0, 'do'); g.hop(2.6, -24.1, 15.5, 1.1, .16, 1.1, 0, 'vangsang')
    elif k == 'truong':
        for x, y, w, d in ((0, 8, 46, 9), (-20, -8, 9, 24), (20, -8, 9, 24)): g.hop(x, y, 0, w, d, 11, 0, 'p1', 'trm'); g.hop(x, y, 11, w + 1.5, d + 1.5, 3, 0, 'mb0', kx=.9 if w > d else .2, ky=.2 if w > d else .9)
        g.hop(0, -9, 0, 30, 26, .3, 0, 'sanh'); g.tru(0, -4, 0, .2, 14, 'trm', n=6); g.hop(2, -4, 11, 4, .15, 2.6, 0, 'do')
    elif k == 'cho': [(g.hop(x, 0, 0, 15, 40, 6, 0, 'csv'), g.hop(x, 0, 6, 17, 42, 4, 0, 'mb%d' % j, kx=.15, ky=.95)) for j, x in enumerate((-18, 0, 18))]; g.hop(0, -26, 0, 30, 4, 9, 0, 'p3', 'trm')
    else: g.hop(0, 0, 0, 40, 15, 15, 0, 'c0', 'trm'); g.hop(0, -9, 0, 14, 10, 6, 0, 'kinhlam', 'trm'); g.hop(0, -8, 9.5, 2, .6, 5.4, 0, 'do'); g.hop(0, -8, 11.2, 5.4, .6, 2, 0, 'do')
    return luoi_(n, g)
for i, q in enumerate(T['tienich']): o = tienich(f'ti{i}', q[0]); o.location = (q[1], q[2], q[3]); o.hide_render = True
# ---- nắng, trời, máy quay, thông số (như phim vệ tinh)
exec(src[src.index('# ---- nắng + trời'):src.index('# ---- bảng nhịp')]); cd.clip_end = 120000; bg.inputs[1].default_value = 1.45; S.render.resolution_x = 1080; S.render.resolution_y = 1920; cy.samples = 64; cy.max_bounces = 4; cy.transparent_max_bounces = 12; im.exr_codec = 'DWAA'; S.cycles.sample_clamp_indirect = 4
kt = [{'t': K['t'], 'kieu': K['kieu']} for K in J['khu']]
json.dump({'FOC': J['FOC'], 'SH': J['SH'], 'cams': J['cams'], 'd': T['d'], 'khu': kt, 'tuyen': TY, 'lot': lot, 'tienich': T['tienich'], 'bang': T['bang']}, open(os.path.join(BD, 'phim.json'), 'w'), default=lambda x: np.asarray(x).tolist())
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BD, 'canh.blend'), compress=True)
print('XONG', len(bpy.data.objects), 'vật', ncay, 'cây', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'mặt')
