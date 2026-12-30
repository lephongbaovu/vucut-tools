# Bộ chia lô: ranh + tim đường + mốc loại đất → ảnh mặt bằng (kiểu phối cảnh) + danh sách vật đặt 3D
import math, json, cv2, numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity, prepared
from ban_do import anh
D2 = np.deg2rad
def dg(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 1]
def dg2(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > .02]
def cong(P, n=10):   # Catmull-Rom qua các điểm
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; r = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): r.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(p) for p in r + [P[-1]]]
QC = {'lk': (5.6, 18.3, 2.2, 14.6), 'sh': (6.0, 18.3, .8, 16.), 'bt': (17, 18.3, 3.5, 12.), 'sl': (19, 18.3, 3.4, 12.), 'nen': (6.3, 18.2, 0, 18.2), 'btn': (24, 26, 7., 13.)}   # rộng, sâu lô, lùi, sâu nhà
class Khu:
    def __init__(s, ten, ranh, cx=None, cy=None, R=None, r=.3, hat=1, ven=150):
        s.ten, s.P = ten, Polygon(ranh).buffer(0); x0, y0, x1, y1 = s.P.bounds; s.cx, s.cy = (x0 + x1) / 2 if cx is None else cx, (y0 + y1) / 2 if cy is None else cy
        s.R = R or max(x1 - x0, y1 - y0) / 2 + ven; s.N = int(min(4800, 2 * s.R / r)); s.r = 2 * s.R / s.N; s.D = []; s.G = np.random.default_rng(hat); s.duong_ = []; s.vat = []; s.cay_ = []; s.xe = []; s.lan = []; s.nuoc_ = []; s.chiem = []; s.CO = []; s.ngoai = []; s.bo = []; s.O = []
        s.im = None
    # ---------- vẽ
    def px(s, p): return (np.asarray(p, float) - [s.cx - s.R, s.cy + s.R]) * [1 / s.r, -1 / s.r]
    def _phu(s, L, le=0):   # các vòng đa giác → mặt nạ trong khung bao
        L = [[s.px(q.coords) for q in (p.exterior, *p.interiors)] for p in L]
        if not L: return None
        A = np.vstack([q for r in L for q in r]); x0, y0 = np.maximum(np.floor(A.min(0)).astype(int) - 2 - le, 0); x1, y1 = np.minimum(np.ceil(A.max(0)).astype(int) + 3 + le, s.N)
        if x1 <= x0 or y1 <= y0: return None
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        for r in L: cv2.fillPoly(m, [np.round((q - [x0, y0]) * 16).astype(np.int32) for q in r], 255, cv2.LINE_AA, 4)
        return m, slice(y0, y1), slice(x0, x1)
    def to(s, g, c, op=1., nh=0, mem=0):   # tô đa giác (có lỗ)
        r = s._phu(dg(g), int(3 * mem / s.r) if mem else 0)
        if r is None: return
        m, a, b = r
        if mem: m = cv2.GaussianBlur(m, (0, 0), mem / s.r)
        w = m[..., None] * (op / 255.); q = np.array(c[::-1], np.float32)[None, None]
        if nh: q = q * (1 + nh * s.nhieu[a, b, None])
        s.im[a, b] = s.im[a, b] * (1 - w) + q * w
    def net(s, L, w, c, op=1., dut=None):
        L = list(L.geoms) if hasattr(L, 'geoms') else [L]; F = []
        for l in L:
            if l.is_empty or l.length < .5: continue
            ds = [l]
            if dut:
                ds = []; u = 0.
                while u < l.length: ds.append(LineString([l.interpolate(u), l.interpolate(min(l.length, u + dut[0] / 2)), l.interpolate(min(l.length, u + dut[0]))])); u += dut[0] + dut[1]
            if dut or len(F) > 60: F += [p for q in ds for p in dg2(q.buffer(w / 2, cap_style=2))]
            else: F += [p for q in ds for p in dg2(q.buffer(w / 2, cap_style=2))]
        for i in range(0, len(F), 6):
            r = s._phu(F[i:i + 6])
            if r is None: continue
            m, a, b = r; k = m[..., None] * (op / 255.); s.im[a, b] = s.im[a, b] * (1 - k) + np.array(c[::-1], np.float32) * k
    # ---------- khai báo
    def duong(s, L, w=12, he=3., phan=0, xe=2, v=7, cat=True):   # tim đường, bề rộng mặt đường, hè, dải phân cách
        L = LineString(L); C = L.intersection(s.P.buffer(.6)) if cat else L
        for l in sorted((g for g in getattr(C, 'geoms', [C]) if g.geom_type == 'LineString' and g.length > 14), key=lambda g: -g.length): s.duong_.append((l, w, he, phan, xe, v, True))
    def tron(s, c, r, w=10): s.duong_.append((LineString([(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, math.tau, 73)]), w, 3., 0, 2, 5, True))
    def chia(s):
        nhua = unary_union([L.buffer(w / 2, join_style=1, cap_style=2 if L.length > 1 else 1) for L, w, *_ in s.duong_]); s.nhua0 = nhua
        th = s.P.difference(unary_union([L.buffer(w / 2, join_style=2, cap_style=2) for L, w, *_ in s.duong_])); s.O = []
        for g in dg(th):
            if g.area < 60: continue
            h = g.buffer(-5.5).buffer(5.5) if g.area > 900 else g.buffer(-2).buffer(2)
            s.O.append({'nho': g, 'tron': h, 'loai': None, 'k': {}})
    def loai(s, x, y, l, **k):
        p = Point(x, y); o = min(s.O, key=lambda o: o['nho'].distance(p)); o['loai'] = l; o['k'] = k; return o
    # ---------- xếp nhà quanh rìa ô phố
    def xep(s, vung, l, he=3., lmin=0, day=None, tang=None, bo=None, tay=None, cach=0):
        nhan = prepared.prep(unary_union([s.nhua0.buffer(he + 1.6)] + [L.buffer(he + 1.6) for L in s.ngoai])); W, D, lui, sau = QC[l]; D = day or D; g0 = dg(vung.buffer(-he, join_style=2)); n0 = len(s.vat); xh = []
        for g in g0:
            pr = prepared.prep(g.buffer(.35)); cv = np.array(g.exterior.simplify(.4).coords); 
            if Polygon(cv).exterior.is_ccw is False: cv = cv[::-1]
            C = [cv]
            for q in g.interiors: h = np.array(q.simplify(.4).coords); C.append(h if not q.is_ccw else h[::-1])
            for cv in C:
                e = np.hypot(*np.diff(cv, axis=0).T); d = np.r_[0, np.cumsum(e)]; L = d[-1]; k0 = int(np.argmax(e)); f = lambda u: np.array([np.interp(u % L, d, cv[:, 0]), np.interp(u % L, d, cv[:, 1])]); 
                for luot in (0, 1):
                    u = d[k0] + .4; het = u + L - .4; dem = 0
                    while u < het:
                        a, b = f(u), f(u + W); c = b - a; q = np.hypot(*c)
                        i = np.searchsorted(d, u % L, 'right') - 1; dai = e[min(i, len(e) - 1)]
                        if q < W * .985 or (luot == 0 and dai < 38 and len(cv) < 9): u += 1.; continue
                        t = c / q; n = np.array([-t[1], t[0]]); R_ = Polygon([a, b, b + n * D, a + n * D])
                        if not nhan.contains(Point((a + b) / 2)) or not pr.contains(R_.buffer(-.3)) or any(R_.intersects(z) for z in xh if abs(z.centroid.x - a[0]) < 60 and abs(z.centroid.y - a[1]) < 60) or (bo is not None and bo.intersects(R_)): u += 1.; continue
                        xh.append(R_.buffer(-.4)); m = a + n * lui; dem += 1
                        s.vat.append([l, float(m[0]), float(m[1]), math.atan2(t[1], t[0]), float(q), float(sau), dem, tang or 0]); s.lo(R_, l, a, b, n, D); u += W + cach
                        if l in ('lk', 'sh') and dem % 14 == 0: u += 4.
        return len(s.vat) - n0
    def lo(s, R_, l, a, b, n, D):
        s.CO.append((R_, l, a, b, n, D))
    def dat(s, l, x, y, goc=0., *k): s.vat.append([l, float(x), float(y), D2(goc), *k])
    def cay(s, x, y, r, k='x'): s.cay_.append((float(x), float(y), float(r), k))
    def hang(s, L, b, r=2.3, k='x', nh=.5):   # hàng cây dọc tuyến
        L = LineString(L) if not hasattr(L, 'length') else L; u = b / 2
        while u < L.length: p = L.interpolate(u); s.cay(p.x + s.G.normal() * nh, p.y + s.G.normal() * nh, r * s.G.uniform(.85, 1.15), k); u += b
    def rung(s, g, day=1., r=(2.2, 4.2), k='x', tranh=None):   # rải cây trong vùng, thưa đều
        g = unary_union(dg(g)); 
        if g.is_empty: return 0
        if tranh is not None: g = g.difference(tranh)
        pr = prepared.prep(g); x0, y0, x1, y1 = g.bounds; n = int(g.area * day / 22); luoi = {}; c = 0
        for _ in range(n * 6):
            if c >= n: break
            x, y = s.G.uniform(x0, x1), s.G.uniform(y0, y1); q = (int(x // 6), int(y // 6)); r_ = s.G.uniform(*r)
            if any((a - x) ** 2 + (b - y) ** 2 < (.72 * (r_ + e)) ** 2 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, e in luoi.get((q[0] + i, q[1] + j), ())) or not pr.contains(Point(x, y)): continue
            luoi.setdefault(q, []).append((x, y, r_)); s.cay(x, y, r_, k); c += 1
        return c
    # ---------- xuất ảnh mặt bằng
    def ve(s, nen_ngoai=True, mau_co=(112, 134, 70)):
        N = s.N; s.nhieu = np.zeros((N, N), np.float32); g = np.random.default_rng(5)
        for q, a in ((3, .05), (24, .06), (160, .07)): s.nhieu += cv2.resize(g.normal(0, 1, (max(4, N // q), max(4, N // q))).astype(np.float32), (N, N), interpolation=cv2.INTER_CUBIC) * a
        z = 18 if s.r < .5 else 17; s.sat = anh(s.cx, s.cy, s.R, z, N); s.im = s.sat.astype(np.float32); s.to(s.P, mau_co, nh=1.)
        he = unary_union([L.buffer(w / 2 + h, join_style=1, cap_style=2) for L, w, h, *_ in s.duong_]) if s.duong_ else Polygon()
        HE = (186, 178, 164); NH = (72, 74, 78)
        s.to(he, HE, nh=.4)
        if getattr(s, 'tay', 0): s.to(s.P, HE, nh=.4)
        for o in s.O:
            t = o['tron']; l = o['loai'] or 'cv'; v = t.buffer(-3) if o['k'].get('he', 1) else t
            s.to(t, HE, nh=.4); s.to(v, {'nen': (128, 104, 74), 'bai': (92, 94, 98), 'tm': (184, 176, 162), 'truong': (170, 172, 150), 'noxh': (140, 150, 104), 'lk': (112, 134, 70), 'sh': (112, 134, 70)}.get(l, mau_co), nh=1.)
        for R_, l, a, b, n, D in s.CO:
            if l in ('bt', 'sl', 'btn'): s.to(R_, (104, 132, 62), nh=1.); lt = (b - a) / np.hypot(*(b - a)); q = a + lt * 2.2; s.to(Polygon([q, q + lt * 3.4, q + lt * 3.4 + n * 6.5, q + n * 6.5]), (190, 180, 162)); s.net(R_.exterior, .35, (206, 200, 186))
            elif l == 'nen': s.to(R_, [(118, 128, 72), (138, 112, 78), (126, 120, 74)][int(s.G.integers(3))], nh=1.4); s.net(R_.exterior, .42, (240, 238, 230))
            else: s.to(R_, (170, 164, 152), nh=.6); s.net(LineString([a, a + n * D]), .16, (120, 116, 108))
        tr = unary_union([o['tron'] for o in s.O]) if s.O else Polygon()
        nh = s.nhua0 if getattr(s, 'tay', 0) else s.nhua0.difference(tr.buffer(.01)) if s.O else s.nhua0; s.nhua = nh; s.to(nh, NH, nh=.55); s.net(nh.boundary if hasattr(nh, 'boundary') else nh, .3, (208, 204, 194))
        for i, (L, w, h, ph, xe, v, cat) in enumerate(s.duong_):
            khac = unary_union([M.buffer(u / 2 + 3) for j, (M, u, *_) in enumerate(s.duong_) if j != i] or [Polygon()]); T = L.difference(khac) if cat else L
            if ph: s.to(T.buffer(ph / 2, cap_style=2), HE); s.to(T.buffer(ph / 2 - .35, cap_style=2), (96, 128, 58), nh=1.); [s.net(T.parallel_offset(k * (ph / 2 + (w - ph) / 4), 'left') if T.geom_type == 'LineString' else LineString(), .16, (236, 236, 232), dut=(3, 6)) for k in (-1, 1)]; [s.hang(q, 9, 2.1) for q in (T.geoms if hasattr(T, 'geoms') else [T]) if q.length > 12]
            elif w >= 7: s.net(T, .17, (240, 238, 226), dut=(3, 5))
        return s
    # ---------- cảnh quan
    def nuoc(s, g, bo=2.2):   # mặt hồ + bờ kè
        s.to(g.buffer(bo + 2.4), (186, 176, 158)); s.to(g.buffer(bo * .5), (120, 112, 100)); s.to(g, (38, 84, 88), mem=.4); s.nuoc_.append(g)
    def loi(s, L, w=2.4, c=(206, 194, 172)): s.net(LineString(L) if not hasattr(L, 'length') else L, w, c)
    def vuon(s, o, ho=True, cay=1., san=True, k='x'):   # công viên: lối dạo lượn, sân tròn, hồ nhỏ, cây
        g = o['tron'].buffer(-3) if isinstance(o, dict) else o; g = max(dg(g), key=lambda p: p.area); c = g.representative_point() if not g.contains(g.centroid) else g.centroid; r = math.sqrt(g.area / math.pi); s.to(g, (104, 138, 62), nh=1.4)
        trong = Polygon()
        if r > 14:
            v = g.buffer(-r * .16); [s.net(p.exterior, 2.6, (206, 194, 172)) for p in dg(v)]; trong = unary_union([p.exterior.buffer(2.2) for p in dg(v)])
            for a in np.arange(4) * math.pi / 2 + .5:
                q = cong([(c.x, c.y), (c.x + r * .5 * math.cos(a + .35), c.y + r * .5 * math.sin(a + .35)), (c.x + r * 1.6 * math.cos(a), c.y + r * 1.6 * math.sin(a))]); l = LineString(q).intersection(g); s.net(l, 2.4, (206, 194, 172)); trong = trong.union(l.buffer(2.))
        if san: k_ = min(13, r * .3); s.to(Point(c.x, c.y).buffer(k_), (212, 196, 168)); s.to(Point(c.x, c.y).buffer(k_ * .62), (186, 160, 128)); s.to(Point(c.x, c.y).buffer(k_ * .5), (218, 206, 184)); trong = trong.union(Point(c.x, c.y).buffer(k_ + 1)); s.dat('quangtruong', c.x, c.y, 0, k_)
        if ho and r > 26:
            a = 2.2; q = [(c.x + r * .52 * math.cos(a) + r * .27 * (1 + .25 * math.sin(2 * t + 1) + .12 * math.sin(3 * t)) * math.cos(t) * 1.25, c.y + r * .5 * math.sin(a) + r * .24 * (1 + .25 * math.sin(2 * t + 1)) * math.sin(t)) for t in np.linspace(0, math.tau, 60)[:-1]]; w = Polygon(q).buffer(0).intersection(g.buffer(-r * .2))
            if not w.is_empty: s.nuoc(w, 1.); trong = trong.union(w.buffer(3))
        s.chiem.append(trong); s.rung(g.buffer(-1.5), .62 * cay, (1.8, 4.0), k, trong); return g
    def bai(s, o, goc):   # bãi đỗ xe
        g = o['tron'].buffer(-3) if isinstance(o, dict) else o; s.to(g, (88, 90, 94), nh=.5); c = g.centroid; h = affinity.rotate(g, -goc, (c.x, c.y)); x0, y0, x1, y1 = h.bounds; y = y0 + 3.5; pr = prepared.prep(h)
        while y + 5 < y1 - 1:
            for x in np.arange(x0 + 2, x1 - 2, 2.6):
                q = box(x, y, x + 2.5, y + 5)
                if pr.contains(q):
                    b = affinity.rotate(q, goc, (c.x, c.y)); s.net(b.exterior, .13, (232, 232, 228))
                    if s.G.random() < .62: m = b.centroid; s.xe.append((m.x, m.y, D2(goc + 90 + (180 if s.G.random() < .5 else 0))))
            y += 5.2 if int((y - y0) / 5) % 3 == 0 else 11.5
    def san(s, x, y, goc, kieu='bong', dai=None):   # sân thể thao vẽ trên mặt bằng
        L, W, c1, c2 = {'bong': (68, 42, (74, 134, 62), (86, 150, 70)), 'tennis': (34, 17, (58, 118, 156), (44, 98, 140)), 'ro': (28, 16, (176, 92, 66), (196, 112, 78))}[kieu]; T = lambda g: affinity.translate(affinity.rotate(g, goc, (0, 0)), x, y)
        s.to(T(box(-L / 2 - 4, -W / 2 - 4, L / 2 + 4, W / 2 + 4)), (150, 96, 72) if kieu != 'bong' else (92, 140, 70)); n = 8
        for i in range(n): s.to(T(box(-L / 2 + i * L / n, -W / 2, -L / 2 + (i + 1) * L / n, W / 2)), (c1, c2)[i % 2] if kieu == 'bong' else c1)
        for g in (box(-L / 2, -W / 2, L / 2, W / 2).exterior, LineString([(0, -W / 2), (0, W / 2)]), Point(0, 0).buffer(W * .16).exterior, box(-L / 2, -W * .28, -L / 2 + L * .15, W * .28).exterior, box(L / 2 - L * .15, -W * .28, L / 2, W * .28).exterior): s.net(T(g), .32 if kieu == 'bong' else .2, (244, 246, 240))
        s.dat('rao', x, y, goc, L + 8, W + 8)
    def golf(s, vung, duong_banh, ho=(), nha=None):   # duong_banh = [tim fairway…]; phát bóng đầu, green cuối
        s.to(vung, (92, 132, 60), nh=1.5); tranh = [h.buffer(4) for h in ho]
        for L in duong_banh:
            q = LineString(cong(L)); f = unary_union([q.interpolate(u, True).buffer(17 + 8 * math.sin(u * 9 + q.length)) for u in np.linspace(.12, .93, 40)]); f = f.intersection(vung.buffer(-5))
            if f.is_empty or f.area < 1500: continue
            s.to(f.buffer(7), (92, 138, 58), nh=1., mem=.8)
            xs = (106, 160, 66), (120, 174, 74); s.to(f, xs[0], nh=.8, mem=.5); a = math.atan2(L[1][1] - L[0][1], L[1][0] - L[0][0]); x0, y0, x1, y1 = f.bounds; m = max(x1 - x0, y1 - y0)
            for i in range(-int(m / 14), int(m / 14) + 1): s.to(affinity.rotate(box(f.centroid.x - m, f.centroid.y + i * 14, f.centroid.x + m, f.centroid.y + i * 14 + 7), math.degrees(a)).intersection(f), xs[1], op=.55)
            e = q.interpolate(.97, True); s.to(Point(e.x, e.y).buffer(17), (112, 164, 66)); s.to(affinity.scale(Point(e.x, e.y).buffer(12.5), 1.15, .9), (142, 196, 88), mem=.4); s.dat('co', e.x + 2, e.y + 1)
            for u, r in ((.0, 6), (.035, 5)): b = q.interpolate(u, True); s.to(affinity.rotate(box(b.x - r, b.y - 4, b.x + r, b.y + 4), math.degrees(a)), (140, 192, 86))
            for i in range(int(s.G.integers(3, 6))):   # hố cát
                b = q.interpolate(.955 if i < 2 else s.G.uniform(.35, .75), True); t = s.G.uniform(0, math.tau); d = 20 if i < 2 else 25; c = (b.x + d * math.cos(t), b.y + d * math.sin(t)); k = s.G.uniform(4.5, 8.5); p = Polygon([(c[0] + k * (1 + .35 * math.sin(3 * w + i)) * math.cos(w), c[1] + .72 * k * (1 + .3 * math.cos(2 * w)) * math.sin(w)) for w in np.linspace(0, math.tau, 26)[:-1]]).buffer(0)
                if any(p.intersects(z) for z in tranh): continue
                s.to(p.buffer(1.2), (84, 126, 54)); s.to(p, (228, 212, 170), nh=.4, mem=.25); tranh.append(p.buffer(3))
            v = q.parallel_offset(26, 'left'); [s.net(z, 2.2, (178, 172, 160)) for z in ([v.intersection(vung.buffer(-6))] if not v.is_empty else [])]; tranh.append(f.buffer(9)); tranh.append(Point(e.x, e.y).buffer(24))
        for h in ho: s.nuoc(h, .8)
        T = unary_union(tranh + ([nha] if nha is not None else [])); s.chiem.append(T); s.rung(vung.buffer(-3), .19, (3., 6.2), 'x', T)
    def cay_pho(s, b=9.):   # cây bóng mát trên hè
        for o in s.O:
            t = o['tron'].buffer(1.9 if getattr(s, 'tay', 0) else -1.1)
            for p in dg(t): s.hang(p.exterior, b, 2.0, nh=.15)
    def xuat(s, thu='.'):
        cv2.imwrite(f'{thu}/{s.ten}.png', s.im.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 4]); q = [(L, w, ph, xe, v) for L, w, h, ph, xe, v, c in s.duong_]
        json.dump({'ten': s.ten, 'cx': s.cx, 'cy': s.cy, 'R': s.R, 'ranh': [list(p.exterior.coords) for p in dg(s.P)], 'vat': s.vat, 'cay': s.cay_, 'lan': [{'L': [list(c) for c in L.coords], 'w': w, 'ph': ph, 'n': xe, 'v': v} for L, w, ph, xe, v in q] + getattr(s, 'them_lan', []), 'nuoc': [list(p.exterior.coords) for g in s.nuoc_ for p in dg(g)], 'xe': s.xe, 'bo': s.bo}, open(f'{thu}/{s.ten}.json', 'w'), default=float)
        from collections import Counter; print(s.ten, f'{s.P.area / 1e4:.1f} ha', 'px', s.N, f'{s.r:.2f} m', dict(Counter(v[0] for v in s.vat)), 'cây', len(s.cay_))
    def soat(s, f, cao=1300, R=None):   # ảnh soát: mặt bằng + ô nhà
        o = s.im.clip(0, 255).astype(np.uint8).copy(); M = {'lk': (60, 120, 255), 'sh': (40, 60, 230), 'bt': (60, 200, 250), 'sl': (90, 230, 200), 'btn': (60, 200, 250)}
        for v in s.vat:
            if v[0] in ('noxh', 'truong', 'mamnon', 'nhatd', 'mall', 'khachsan', 'thap', 'clb') and len(v) > 5:
                x, y, a, w, d = v[1:6]; c, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); p = np.array([x, y]); cv2.fillPoly(o, [np.round(s.px([p - c * w / 2 - n * d / 2, p + c * w / 2 - n * d / 2, p + c * w / 2 + n * d / 2, p - c * w / 2 + n * d / 2])).astype(np.int32)], (255, 120, 220)); continue
            if v[0] == 'rao': continue
            if v[0] in M or len(v) > 5:
                x, y, a, w, d = v[1:6]; c, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); p = np.array([x, y]); 
                if v[0] == 'nen': continue
                q = [p, p + c * w, p + c * w + n * d, p + n * d]; cv2.fillPoly(o, [np.round(s.px(q)).astype(np.int32)], M.get(v[0], (255, 120, 220))); cv2.polylines(o, [np.round(s.px(q)).astype(np.int32)], True, (20, 20, 20), 1)
        for x, y, r, k in s.cay_: cv2.circle(o, tuple(int(c) for c in s.px((x, y))), max(1, int(r / s.r)), (40, 110, 40), -1)
        cv2.polylines(o, [np.round(s.px(p.exterior.coords)).astype(np.int32) for p in dg(s.P)], True, (0, 160, 255), 5)
        cv2.imwrite(f, cv2.resize(o, (cao, cao), interpolation=cv2.INTER_AREA))
