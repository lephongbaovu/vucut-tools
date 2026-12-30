# Một cảnh Blender cho cả phim Phần 2: 9 khu + Era City. Toạ độ mét của phim (gốc 108.10, 12.68), z = độ cao × 1.25
import sys; sys.path.insert(0, '/root/p2'); exec(open('/root/p2/nha2.py', encoding='utf-8').read())
import cv2
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from shapely import prepared
HZ = np.load('/root/p2/cao.npz'); CHI = [a for a in sys.argv[1:] if a.isdigit()] or list('123456789'); COL0 = SC.collection
# giờ mọc (giây phim) của từng khu / nhóm; TX: khoảng khu được dựng
T0 = {1: 10.4, 2: 37.6, 3: 52.6, 4: 71.0, 5: 92.2, 6: 101.0, 7: 107.7, 8: 113.0, 9: 118.6}
NHOM = {7: {'thap': 108.7, 'khachsan': 109.2}, 9: {'duquay': 120.0, 'laudai': 120.2}}
HIEN = {1: [(9.2, 39.8)], 2: [(36.4, 73.6)], 3: [(36.4, 73.6)], 4: [(70.2, 94.)], 5: [(90.2, 102.4)], 6: [(99.2, 109.2)], 7: [(106.2, 116.2)], 8: [(111.6, 121.)], 9: [(117., 200)], 'era': [(36.4, 73.6)]}
for k in HIEN: HIEN[k].append((122.3, 200)) if k != 9 else None
# ---------- hàng loạt: điểm + nút hình học (mọc nảy theo giờ)
def luoi_moc():
    g = bpy.data.node_groups.new('MOC', 'GeometryNodeTree'); I = g.interface; I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); I.new_socket('Lib', in_out='INPUT', socket_type='NodeSocketCollection'); I.new_socket('T', in_out='INPUT', socket_type='NodeSocketFloat'); I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = lambda t, **k: (lambda n: ([setattr(n, a, v) for a, v in k.items()], n)[1])(g.nodes.new(t)); K = g.links.new; gi, go = N('NodeGroupInput'), N('NodeGroupOutput')
    def at(n, t): a = N('GeometryNodeInputNamedAttribute', data_type=t); a.inputs['Name'].default_value = n; return a.outputs['Attribute']
    def M(op, a, b=None):
        n = N('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: K(v, n.inputs[i])
        return n.outputs[0]
    ci = N('GeometryNodeCollectionInfo'); ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; K(gi.outputs['Lib'], ci.inputs['Collection'])
    t = M('MAXIMUM', M('SUBTRACT', gi.outputs['T'], at('tre', 'FLOAT')), 0.); u = M('MULTIPLY', t, 5.2 / .8); s = M('SUBTRACT', 1., M('MULTIPLY', M('EXPONENT', M('MULTIPLY', u, -1.)), M('COSINE', u))); cx = N('ShaderNodeCombineXYZ'); cay = at('cay', 'FLOAT'); sxy = M('MAXIMUM', M('MULTIPLY', s, cay), M('MULTIPLY', M('SUBTRACT', 1., cay), M('GREATER_THAN', t, .005))); K(sxy, cx.inputs[0]); K(sxy, cx.inputs[1]); K(M('MAXIMUM', s, 0.), cx.inputs[2])
    vm = N('ShaderNodeVectorMath', operation='MULTIPLY'); K(cx.outputs[0], vm.inputs[0]); K(at('co', 'FLOAT_VECTOR'), vm.inputs[1])
    sep = N('GeometryNodeDeleteGeometry', domain='POINT') if 0 else None; ip = N('GeometryNodeInstanceOnPoints'); K(gi.outputs['Geometry'], ip.inputs['Points']); K(M('GREATER_THAN', t, .005), ip.inputs['Selection']); K(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; K(at('so', 'INT'), ip.inputs['Instance Index'])
    er = N('FunctionNodeEulerToRotation'); K(at('goc', 'FLOAT_VECTOR'), er.inputs[0]); K(er.outputs[0], ip.inputs['Rotation']); K(vm.outputs[0], ip.inputs['Scale']); K(ip.outputs[0], go.inputs[0]); return g
MOC = luoi_moc(); LIB = {}
def lib(ten, L):   # thư viện mẫu: không nằm trong cảnh, chỉ để nhân bản
    c = bpy.data.collections.new('LIB_' + ten); LIB[ten] = (c, len(L))
    for i, me in enumerate(L): c.objects.link(bpy.data.objects.new(f'{ten}_{i:02d}', me))
def rai(ten, l, Q, t0, khu, cay=False):   # Q: [x, y, z, goc, sx, sy, sz, so, tre]
    if not len(Q): return
    Q = np.array(Q, np.float32); me = bpy.data.meshes.new(ten); me.from_pydata(Q[:, :3].tolist(), [], []); A = lambda n, t, v: me.attributes.new(n, t, 'POINT').data.foreach_set('vector' if t == 'FLOAT_VECTOR' else 'value', v)
    n = len(Q); A('goc', 'FLOAT_VECTOR', np.c_[np.zeros((n, 2), np.float32), Q[:, 3]].ravel().astype(np.float32)); A('co', 'FLOAT_VECTOR', Q[:, 4:7].ravel()); A('so', 'INT', Q[:, 7].astype(np.int32)); A('tre', 'FLOAT', Q[:, 8].copy()); A('cay', 'FLOAT', np.full(n, float(cay), np.float32))
    o = bpy.data.objects.new(ten, me); COL.objects.link(o); m = o.modifiers.new('M', 'NODES'); m.node_group = MOC; ids = {s.name: s.identifier for s in MOC.interface.items_tree if s.in_out == 'INPUT'}; I_ = m.properties.inputs; getattr(I_, ids['Lib']).value = LIB[l][0]; getattr(I_, ids['T']).value = 99.; o['moc'] = float(t0); o['sockT'] = ids['T']; o['khu'] = khu; return o
R = np.random.default_rng(21)
MAU = {0: (('tr2', 'xamd'), ('tr2', 'gokt'), ('kem', 'godam'), ('xam1', 'tr2')), 1: (('kem2', 'tr2'), ('xam1', 'gokt'), ('tr2', 'gokt')), 2: (('kem', 'tr2', 'ngoi'), ('tr2', 'kem2', 'ngoix'), ('kem2', 'tr2', 'ngoin'))}
KD = [(k, m) for k in MAU for m in MAU[k]]
for t in (2, 3, 4, 5): lib(f'lk{t}', [lk(5.6, 14.6 if t < 4 else 16., t, k, m).luoi(f'lk{t}{i}') for i, (k, m) in enumerate(KD if t < 4 else KD[:7])])
lib('bt', [bt(*q).luoi(f'bt{i}') for i, q in enumerate((('tr2', 'ngoi', True), ('kem', 'ngoix', False), ('kem2', 'ngoin', True), ('tr2', 'ngoix', True, 17., True), ('kem', 'ngoi', False), ('xam1', 'ngoix', False, 17., True)))]); lib('sl', [sl_('tr2', 'ngoi').luoi('sl0'), sl_('kem', 'ngoix').luoi('sl1')]); lib('btn', [btn(i).luoi(f'btn{i}') for i in range(3)])
lib('x', [cay(i) for i in range(6)] + [cay(20, 'vang')]); lib('c', [cay(40 + i, 'co_') for i in range(2)]); XE = [xe(m, 1.45 if m % 2 else 1.68, 4.5).luoi(f'xe{m}') for m in range(6)]; lib('xe', XE); lib('co', [co().luoi('co')])
vl('cs2', (246, 190, 70), .85); lib('ng', [nguoi(a, b_).luoi(f'ng{i}') for i, (a, b_) in enumerate((('nguoi1', 'nguoi2'), ('nguoi3', 'nguoi1'), ('nguoi2', 'nguoi2'), ('trang', 'nguoi2'), ('cs2', 'nguoi1')))])
KHO = {}
def mau_(ten, f):
    if ten not in KHO: KHO[ten] = f().luoi(ten)
    return KHO[ten]
Kh = json.load(open('/root/vucut/5duan/sodo/kh/kh.json'))
sys.path.insert(0, '/root/p2'); from ban_do import xy
VUNG = [Polygon([xy(*p) for p in Kh[k]['ring']]).buffer(3) for k in ('era', 'eco')]
XEC = []; LANE = []
def dat_nen(J, k):   # mặt đất theo địa hình, ảnh mặt bằng, mép mờ; trả về hàm độ cao
    H = HZ[k].astype(np.float32); R_ = J['R']; cx, cy = J['cx'], J['cy']; m = H.shape[0]; b = 2 * R_ / (m - 1); u = np.linspace(-R_, R_, m); X, Y = np.meshgrid(cx + u, cy + u); P = unary_union([Polygon(q).buffer(0) for q in J['ranh']]); W = [Polygon(q).buffer(0) for q in J['nuoc']]
    M = np.zeros((m, m), np.float32); g = lambda G, v=1.: cv2.fillPoly(M, [np.round((np.array(q.exterior.coords) - [cx - R_, cy - R_]) / b * 16).astype(np.int32) for q in (G.geoms if hasattr(G, 'geoms') else [G])], v, 8, 4); g(P); M_ = cv2.GaussianBlur(M, (0, 0), 1.6); Hs = cv2.GaussianBlur(H, (0, 0), 3.2); H = H * (1 - M_) + Hs * M_
    for w in W:   # hồ: hạ/nâng nền về mực nước, thoải dần ra 80 m (không để vách dựng đứng)
        M[:] = 0; g(w.buffer(9)); lv = float(np.percentile(H[M > 0], 40)) if (M > 0).any() else 0.; ds = cv2.distanceTransform((M == 0).astype(np.uint8), 2, 5) * b; f_ = np.clip(ds / 85, 0, 1); f_ = f_ * f_ * (3 - 2 * f_); H = lv + (H - lv) * f_
    if k: gx, gy = np.gradient(H, b); print('DOC', k, 'max %.2f' % np.hypot(gx, gy)[M_ > .9].max(), flush=True)
    def z(x, y):
        a = np.clip((np.asarray(x, float) - cx + R_) / b, 0, m - 1.001); c = np.clip((np.asarray(y, float) - cy + R_) / b, 0, m - 1.001); i, j = a.astype(int), c.astype(int); p, q = a - i, c - j; return (H[j, i] * (1 - p) + H[j, i + 1] * p) * (1 - q) + (H[j + 1, i] * (1 - p) + H[j + 1, i + 1] * p) * q
    v = np.c_[X.ravel(), Y.ravel(), H.ravel() + .25]; idx = np.arange(m * m).reshape(m, m); F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); xm = X[:-1, :-1] + b / 2; ym = Y[:-1, :-1] + b / 2
    im = cv2.imread(f'/root/p2/{k}.png'); N = im.shape[0]; from ban_do import anh; sat = anh(cx, cy, R_, 18 if 2 * R_ / N < .5 else 17, N); khac = (np.abs(im.astype(int) - sat).max(2) > 5).astype(np.uint8); r = 2 * R_ / N
    al = np.zeros((N, N), np.uint8); px = lambda q: [np.round((np.array(c.exterior.coords) - [cx - R_, cy + R_]) * [1 / r, -1 / r]).astype(np.int32) for c in (q.geoms if hasattr(q, 'geoms') else [q])]; cv2.fillPoly(al, px(P.buffer(.5)), 255)
    if k in ('k1', 'k6', 'k7'): al = np.maximum(al, cv2.morphologyEx(cv2.morphologyEx(khac * 255, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)))
    if k == 'k1': yy, xx = np.mgrid[:N, :N]; al = (al * np.clip((640 - np.hypot((xx - N / 2) * r, (yy - N / 2) * r)) / 90, 0, 1)).astype(np.uint8)
    f = 2.5 / r; al = cv2.erode(al, np.ones((int(f * 1.2) | 1,) * 2, np.uint8)); al = cv2.GaussianBlur(al, (0, 0), f); 
    if k in ('k2', 'k3'): [cv2.fillPoly(al, px(q), 0) for q in VUNG]
    im = (im.astype(np.float32) * .86).clip(0, 255).astype(np.uint8); fn = f'/root/p2/{k}_bl.png'; cv2.imwrite(fn, np.dstack([im, al]), [cv2.IMWRITE_PNG_COMPRESSION, 3])
    a2 = cv2.resize(al, (m - 1, m - 1), interpolation=cv2.INTER_AREA)[::-1]; a2 = cv2.dilate(a2, np.ones((3, 3), np.uint8)); F = F[a2.ravel() > 0]
    me = bpy.data.meshes.new('nen_' + k); me.from_pydata(v.tolist(), [], F.tolist()); uv = me.uv_layers.new(); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); uv.data.foreach_set('uv', np.c_[(v[vi, 0] - cx + R_) / 2 / R_, (v[vi, 1] - cy + R_) / 2 / R_].ravel().astype(np.float32)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    mt = vl('nen_' + k, (128, 128, 128), .9, spec=.2); nt = mt.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(fn); t.image.pack(); bs = nt.nodes['Principled BSDF']; ge = nt.nodes.new('ShaderNodeNewGeometry'); hs = nt.nodes.new('ShaderNodeHueSaturation'); nt.links.new(t.outputs[0], hs.inputs['Color']); ns = [nt.nodes.new('ShaderNodeTexNoise') for _ in range(2)]
    for q, sc in zip(ns, (.9, 5.)): q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = 4; nt.links.new(ge.outputs['Position'], q.inputs['Vector'])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(ns[0].outputs[0], ad.inputs[0]); nt.links.new(ns[1].outputs[0], ad.inputs[1]); m2 = nt.nodes.new('ShaderNodeMapRange'); m2.inputs[1].default_value = .6; m2.inputs[2].default_value = 1.4; m2.inputs[3].default_value = .78; m2.inputs[4].default_value = 1.2; nt.links.new(ad.outputs[0], m2.inputs[0]); nt.links.new(m2.outputs[0], hs.inputs['Value']); nt.links.new(hs.outputs[0], bs.inputs['Base Color']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .18; bp.inputs['Distance'].default_value = .06; nt.links.new(ns[1].outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], bs.inputs['Normal']); vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'DISTANCE'; vm.inputs[1].default_value = (*J['tam'], float(z(*J['tam']))); nt.links.new(ge.outputs['Position'], vm.inputs[0]); hv = nt.nodes.new('ShaderNodeValue'); hv.name = 'HIEN'; hv.outputs[0].default_value = 1e5; mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; su = nt.nodes.new('ShaderNodeMath'); su.operation = 'SUBTRACT'; nt.links.new(hv.outputs[0], su.inputs[0]); nt.links.new(vm.outputs['Value'], su.inputs[1]); nt.links.new(su.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = 60; mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(mr.outputs[0], mu.inputs[0]); nt.links.new(t.outputs[1], mu.inputs[1]); nt.links.new(mu.outputs[0], bs.inputs['Alpha']); me.materials.append(mt); dat('nen_' + k, me, 0, 0, 0, khu=k)
    return z, P, W
def khu(n):
    global COL
    k = f'k{n}'; J = json.load(open(f'/root/p2/{k}.json')); D = json.load(open(f'/root/p2/{k}_diem.json')); J['tam'] = D['giua']; COL = bpy.data.collections.new('KHU_' + k); COL0.children.link(COL); z, P, W = dat_nen(J, k); tx, ty = J['tam']; Rm = max(math.hypot(x - tx, y - ty) for q in J['ranh'] for x, y in q); t0 = T0[n]; nh = NHOM.get(n, {})
    tre = lambda x, y: 1.5 * math.hypot(x - tx, y - ty) / Rm + float(R.uniform(0, .25)); B = {}
    for i, v in enumerate(J['vat']):
        l, x, y, a = v[:4]; rest = v[4:]; t1 = nh.get(l)
        if l in ('lk', 'sh', 'bt', 'sl', 'btn'):
            w = rest[0]; ca, sa = math.cos(a), math.sin(a); W0 = {'bt': 17., 'sl': 19., 'btn': 24.}.get(l, 5.6); zc = float(z(x + ca * w / 2 - sa * 6, y + sa * w / 2 + ca * 6)) + .27; day_ = i // 40
            if l in ('lk', 'sh'): tg = rest[3] or (3 if n in (1, 4, 6) else 4 if n in (3, 7) and l == 'sh' else 3); tg = 2 if n == 4 and i % 5 == 0 else tg; L_ = f'lk{tg}'; so = (int(x // 70) * 3 + int(y // 45) + rest[2] % 2) % LIB[L_][1]
            else: L_ = l; so = (int(x // 60) + rest[2]) % LIB[l][1]
            d0 = (rest[1] / (14.6 if L_ in ('lk2', 'lk3') else 16.)) if l in ('lk', 'sh') else 1.; B.setdefault((l, L_), []).append((x, y, zc, a, w / W0, d0, 1., so, (tre(x, y) if t1 is None else .5 * math.hypot(x - D[l][0], y - D[l][1]) / 160 if l in D else R.uniform(0, .5))))
        elif l == 'co': B.setdefault(('co', 'co'), []).append((x, y, float(z(x, y)) + .25, .6, 1.5, 1.5, 1.5, 0, 1.))
        elif l == 'nen': continue
        else:
            zc = float(z(x, y)) + .27
            if l == 'laudai': [dat(f'{k}_leu{q}', mau_(f'leu{q}', lambda q=q: leu(*(('hongn', 'trangsang'), ('xanhn', 'trangsang'), ('vangn', 'camd'), ('lucn', 'trangsang'))[q % 4])), x + dx, y + dy, zc, 0, khu=k, kieu='moc', moc=t1 or t0, tre=.1 * q) for q, (dx, dy) in enumerate(((0, 0), (22, 24), (30, -8), (64, -20), (8, 38), (50, 30)))]; continue
            if l == 'duquay': dat(k + '_chan', mau_('chanquay', chanquay), x, y, zc, 1.0, khu=k, kieu='moc', moc=t1 or t0, tre=0.); o = dat(k + '_quay', mau_('duquay', duquay), x, y, zc + 26, 1.0, khu=k, kieu='moc', moc=t1 or t0, tre=.15); o['quay'] = 1; continue
            F = {'noxh': lambda: noxh(rest[0], rest[1], int(rest[2]), i), 'thap': lambda: thap(rest[0], rest[1], int(rest[2]), i), 'khachsan': lambda: khachsan(rest[0], rest[1], int(rest[2])), 'mall': lambda: mall(rest[0], rest[1], int(rest[2])), 'mamnon': lambda: mamnon(rest[0], rest[1]), 'truong': lambda: truong(), 'nhatd': lambda: nhatd(rest[0], rest[1]), 'rao': lambda: rao(rest[0], rest[1]), 'clb': lambda: clb(rest[0]), 'nharong': lambda: nharong(rest[0]), 'nhadai': lambda: nhadai(rest[0]), 'lamcong': lambda: lamcong(rest[0]), 'non': lambda: non(rest[0]), 'baotang': lambda: baotang(rest[0]), 'quangtruong': lambda: quangtruong(rest[0])}[l]
            ten = f'{l}_' + '_'.join(f'{float(q):.0f}' if l != 'nhadai' and l != 'nharong' else f'{q}' for q in rest) + (f'_{i % 3}' if l in ('noxh', 'thap') else ''); me = mau_(ten, F)
            if l == 'truong': x, y = x - 13 * math.cos(a) + 6.5 * math.sin(a), y - 13 * math.sin(a) - 6.5 * math.cos(a); dat(f'{k}_{l}{i}b', me, x + 27 * math.cos(a), y + 27 * math.sin(a), zc, a, khu=k, kieu='moc', moc=t1 or t0, tre=.3)
            dat(f'{k}_{l}{i}', me, x, y, zc, a, khu=k, kieu='moc', moc=t1 or t0, tre=(tre(x, y) if t1 is None else float(R.uniform(0, .5))))
            if l in ('quangtruong', 'nharong', 'non', 'clb', 'lamcong', 'mall', 'khachsan'):
                rr = rest[0] if l == 'quangtruong' else 24
                for _ in range(10 if l == 'quangtruong' else 22): b_, c_ = R.uniform(0, 6.28), R.uniform(.35, 1.) * rr; B.setdefault(('ng', 'ng'), []).append((x + c_ * math.cos(b_), y + c_ * math.sin(b_), zc, b_, 1, 1, 1, R.integers(5), 1.6))
    for (l, L_), Q in B.items(): rai(f'{k}_{l}_{L_}', L_, Q, nh.get(l, t0), k)
    T = {'x': [], 'c': []}; ng_ = 0
    for x, y, r, q in J['cay']:
        if q == 'n': continue
        zc = float(z(x, y)) + .2
        if q == 'c': T['c'].append((x, y, zc, R.uniform(0, 6.28), 8, 8, 8, R.integers(2), .3 + .8 * tre(x, y) / 1.5))
        else: s = r / .47; T['x'].append((x, y, zc, R.uniform(0, 6.28), s, s, s * R.uniform(.9, 1.2), R.integers(6) if R.random() > .05 else 6, .1 + tre(x, y) * .8))
    [rai(f'{k}_cay_{q}', q, Q, t0 - .5, k, True) for q, Q in T.items()]
    rai(f'{k}_xedo', 'xe', [(x, y, float(z(x, y)) + .27, a, 1, 1, 1, R.integers(6), .3 + R.uniform(0, .6)) for x, y, a in J['xe']], t0, k)
    for i, w in enumerate(W):   # mặt nước
        g = Gop(); q = list(w.simplify(.5).exterior.coords)[:-1]; q = q if Polygon(q).exterior.is_ccw else q[::-1]; zz = float(z(*w.representative_point().coords[0])) + .42; me = bpy.data.meshes.new(f'{k}_nuoc{i}'); me.from_pydata([(*p, zz) for p in q], [], [tuple(range(len(q)))]); me.materials.append(MT['nuoc']); dat(f'{k}_nuoc{i}', me, 0, 0, 0, khu=k, kieu='nuoc', moc=t0)
    # ranh sáng vàng cam
    mt = vl('ranh_' + k, (255, 128, 18), .5, phat=1.5); nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (.02, .006, 0, 1); uvn = nt.nodes.new('ShaderNodeUVMap'); se = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uvn.outputs[0], se.inputs[0]); hv = nt.nodes.new('ShaderNodeValue'); hv.name = 'CHAY'; hv.outputs[0].default_value = 1.; op = nt.nodes.new('ShaderNodeValue'); op.name = 'MO'; op.outputs[0].default_value = 1.; ls = nt.nodes.new('ShaderNodeMath'); ls.operation = 'LESS_THAN'; nt.links.new(se.outputs[0], ls.inputs[0]); nt.links.new(hv.outputs[0], ls.inputs[1]); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(ls.outputs[0], mu.inputs[0]); nt.links.new(op.outputs[0], mu.inputs[1]); nt.links.new(mu.outputs[0], bs.inputs['Alpha'])
    rg = .7 if n == 4 else 1.1 if n in (1, 2, 3, 6, 8) else 1.8
    for i, q in enumerate(J['ranh']):
        l = LineString(q); m = int(l.length / 5); A_ = np.array([l.interpolate(j / m, True).coords[0] for j in range(m + 1)]); t = np.roll(A_, -1, 0) - np.roll(A_, 1, 0); t[0] = A_[1] - A_[0]; t[-1] = A_[-1] - A_[-2]; t[0] = t[1] if np.hypot(*t[0]) < .01 else t[0]; t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; nn = np.c_[-t[:, 1], t[:, 0]]; a, b = A_ + nn * rg, A_ - nn * rg; zz = z(A_[:, 0], A_[:, 1]) + .9; v = np.r_[np.c_[a, zz], np.c_[b, zz]]; me = bpy.data.meshes.new('ranh'); me.from_pydata(v.tolist(), [], [(j, j + 1, m + 1 + j + 1, m + 1 + j) for j in range(m)]); uv = me.uv_layers.new(); [setattr(uv.data[4 * j + c], 'uv', (((j + (c in (1, 2))) / m), 0.)) for j in range(m) for c in range(4)]; me.materials.append(mt); dat(f'{k}_ranh{i}', me, 0, 0, 0, khu=k, kieu='ranh')
    # xe chạy
    for ln in J['lan']:
        L_ = LineString(ln['L']); lg = L_.length
        if lg < 50 or not ln['n']: continue
        lech_ = ln['ph'] / 2 + (ln['w'] - ln['ph']) / 4 if not ln.get('mot') else 0.; ch = (1,) if ln.get('mot') else (1, -1); u = np.linspace(0, lg, max(3, int(lg / 6))); p = np.array([L_.interpolate(a).coords[0] for a in u]); t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None]; zz = z(p[:, 0], p[:, 1]) + .3
        if ln.get('cau'): c0, h, dd = ln['cau']; e = np.clip(1 - np.maximum(abs(u - c0) - 22, 0) / dd, 0, 1); zz = zz + h * e * e * (3 - 2 * e)
        for s in ch:
            q = p + np.c_[t[:, 1], -t[:, 0]] * lech_ * s; q3 = np.c_[q, zz]; q3 = q3 if s > 0 else q3[::-1]; LANE.append((q3.round(2).tolist(), ln['v'], k)); m = max(1, int(round(ln['n'] / len(ch) * (1.6 if lg > 300 else 1))))
            for i in range(m): o = dat(f'xc{len(XEC)}', XE[R.integers(6)], *q3[0], 0, kieu='xe', khu=k); XEC.append((o.name, len(LANE) - 1, float((i + R.uniform(.1, .9)) / m)))
        if ln.get('cau'):   # cầu vượt: mặt cầu + tường chắn
            w = ln['w'] / 2 + .4; nn = np.c_[-t[:, 1], t[:, 0]]; a, b = p + nn * w, p - nn * w; q = zz > z(p[:, 0], p[:, 1]) + .36; g = Gop(); vl('nhua', (70, 72, 76), .9, bien=.08, scale=.2)
            for i in range(len(p) - 1):
                if not (q[i] or q[i + 1]): continue
                g.them([(*b[i], zz[i] - .02), (*b[i + 1], zz[i + 1] - .02), (*a[i + 1], zz[i + 1] - .02), (*a[i], zz[i] - .02)], [(0, 1, 2, 3)], 'nhua'); mid = abs(u[i] + 3 - ln['cau'][0]) < 17
                for c in (a, b):
                    zd = lambda j: zz[j] - 1.7 if mid else float(z(*c[j])) - .5
                    g.them([(*c[i], zd(i)), (*c[i + 1], zd(i + 1)), (*c[i + 1], zz[i + 1] + .9), (*c[i], zz[i] + .9)], [(0, 1, 2, 3)], 'betong')
                g.thanh(p[i], p[i + 1], 2., 0, 'betong', zz[i], zz[i] + .75); [g.thanh(p[i] + nn[i] * o_, p[i + 1] + nn[i + 1] * o_, .22, 0, 'trang', zz[i], zz[i] + .03) for o_ in ([-6.8, 6.8] if i % 3 == 0 else [])]
            dat(k + '_cau', g.luoi(k + '_cau'), 0, 0, 0, khu=k, kieu='nen')
    print('KHU', n, 'vật', len(COL.objects), 'cây', len(T['x']) + len(T['c']), flush=True)
[khu(int(n)) for n in CHI]
# ================= ERA CITY: lấy từ era.blend (phần dự án)
if 'era' not in sys.argv[1:] or 1:
    COL = bpy.data.collections.new('KHU_era'); COL0.children.link(COL)
    if any(c in '23' for c in CHI):
        with bpy.data.libraries.load('/root/era/era.blend') as (a, b): b.objects = [o for o in a.objects if not o.startswith(('cx', 'cl', 've', 'nhadan', 'xuong', 'xc', 'cam', 'nang', 'xd'))]
        em = bpy.data.objects.new('ERA', None); COL.objects.link(em); th = math.radians(-56.2487); em.rotation_euler = (0, 0, th); H = HZ['era']; em.location = (-2129.4, 3137.2, float(np.median(H[60:90, 60:90])) + .5)
        for o in b.objects:
            if o is None or o.type != 'MESH' or (o.name.startswith('c') and o.name[1:].split('.')[0].isdigit() and o.get('nhom') == 'rung'): continue
            COL.objects.link(o); o.parent = em; o['kieu'] = 'tinh'; o['khu'] = 'era'
        print('ERA', len(COL.objects), flush=True)
# ================= NẮNG, TRỜI, MÁY
COL = COL0; sl = bpy.data.lights.new('nang', 'SUN'); sl.energy = math.pi * 1.5; sl.color = (1, .87, .70); sl.angle = .014; so = bpy.data.objects.new('nang', sl); COL.objects.link(so); so.rotation_euler = Vector((-.66, -.40, .66)).to_track_quat('Z', 'Y').to_euler()
i0 = _f.index("w = bpy.data.worlds.new('w')"); i1 = _f.index("print('LUOI'"); exec(_f[i0:i1]); cd.clip_start = 1.; cd.clip_end = 40000
SC['LAN'] = json.dumps(LANE); SC['XEC'] = json.dumps(XEC); SC['HIEN'] = json.dumps({str(k): v for k, v in HIEN.items()}); SC['T0'] = json.dumps({str(k): v for k, v in T0.items()})
J_ = {f'k{n}': (lambda q, d: max(math.hypot(x - d[0], y - d[1]) for r in q for x, y in r))(json.load(open(f'/root/p2/k{n}.json'))['ranh'], json.load(open(f'/root/p2/k{n}_diem.json'))['giua']) for n in range(1, 10)}; SC['RM'] = json.dumps(J_)
print('LUOI', len(bpy.data.meshes), 'VAT', len(bpy.data.objects), 'mat', sum(len(m.polygons) for m in bpy.data.meshes), flush=True); bpy.ops.wm.save_as_mainfile(filepath=os.environ.get('RA', '/root/p2/phan2.blend'), compress=True)
