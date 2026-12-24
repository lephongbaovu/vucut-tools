"""khudothi.py — khu đô thị nút giao cao tốc (24/12/2026, phim Buôn Jung): vẽ mặt bằng (máy dò tia) + xuất danh sách công trình chi tiết cho Blender (bl_phim.py).
dothi=[(NHÃN, [ring bao], R, t, {'kieu': 'nutgiao', 'goc': độ, 'lo': [[ring]…] các lô đất, 'nut': (lon, lat) tâm nút giao})]"""
import math, numpy as np, cv2
def ve(k, ghi):
    N = 3072; R = k['R']; s = N / (2 * R); g = np.random.default_rng(k['hat']); A = math.radians(k['goc']); ca, sa = math.cos(A), math.sin(A); nx, ny = k['nut']
    xy = lambda u, v: (u * ca - v * sa, u * sa + v * ca); uv = lambda x, y: (x * ca + y * sa, -x * sa + y * ca); px = lambda x, y: ((x / R + 1) * N / 2, (1 - y / R) * N / 2)
    col = np.zeros((N, N, 3), np.uint8); dm = np.zeros((N, N), np.uint8); lo = [np.array([px(*p) for p in l], np.float32) for l in k['lo']]
    CO, NHUA, VIA, LAT = (84, 122, 58), (66, 70, 76), (178, 174, 166), (204, 196, 182)
    def q4(u, v, w, d): return np.round(np.array([px(*xy(u + a * w / 2, v + b * d / 2)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) * 16).astype(np.int32)
    for n, l in enumerate(lo):
        m = np.zeros((N, N), np.uint8); cv2.fillPoly(m, [np.round(l * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); L = np.zeros((N, N, 3), np.uint8); L[:] = CO
        def o(u, v, w, d, c): cv2.fillPoly(L, [q4(u, v, w, d)], c, cv2.LINE_AA, 4)
        trong = lambda u, v, w=0, d=0: min(cv2.pointPolygonTest(l, tuple(map(float, px(*xy(u + a * w / 2, v + b * d / 2)))), True) / s for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (0, 0)))
        U = np.array([uv(*p) for p in k['lo'][n]]); u0, v0 = U.min(0); u1, v1 = U.max(0); un, vn = uv(nx, ny)
        bu, bv, dg = 128., 104., 18.; nu, nv = max(1, round((u1 - u0) / bu)), max(1, round((v1 - v0) / bv)); bu, bv = (u1 - u0) / nu, (v1 - v0) / nv
        for i in range(nu + 1):   # đường nội khu, dải phân cách cây ở trục chính
            u = u0 + i * bu; c = i == nu // 2; w = 30 if c else dg; o(u, (v0 + v1) / 2, w + 9, v1 - v0, VIA); o(u, (v0 + v1) / 2, w, v1 - v0, NHUA); o(u, (v0 + v1) / 2, 4 if c else .5, v1 - v0, CO if c else (226, 226, 220))
        for j in range(nv + 1):
            v = v0 + j * bv; c = j == nv // 2; w = 30 if c else dg; o((u0 + u1) / 2, v, u1 - u0, w + 9, VIA); o((u0 + u1) / 2, v, u1 - u0, w, NHUA); o((u0 + u1) / 2, v, u1 - u0, 4 if c else .5, CO if c else (226, 226, 220))
        cay = []; G = lambda t, u, v, *a: ghi(t, *xy(u, v), *a)
        for i in range(nu + 1):
            for v in np.arange(v0 + 14, v1 - 10, 13.):
                if abs(((v - v0) / bv + .5) % 1 - .5) * bv > 20:
                    e = (30 if i == nu // 2 else dg) / 2 + 2.5; cay += [(u0 + i * bu - e, v), (u0 + i * bu + e, v)] + ([(u0 + i * bu, v)] if i == nu // 2 else [])
        for j in range(nv + 1):
            for u in np.arange(u0 + 14, u1 - 10, 13.):
                if abs(((u - u0) / bu + .5) % 1 - .5) * bu > 20:
                    e = (30 if j == nv // 2 else dg) / 2 + 2.5; cay += [(u, v0 + j * bv - e), (u, v0 + j * bv + e)] + ([(u, v0 + j * bv)] if j == nv // 2 else [])
        O = sorted(((math.hypot(u0 + (i + .5) * bu - un, v0 + (j + .5) * bv - vn), i, j) for i in range(nu) for j in range(nv)))
        cv = {(nu // 2 + a, nv // 2 + b) for a in (-1, 0) for b in (-1, 0)} if min(nu, nv) >= 6 else {(nu // 2, nv // 2)}   # công viên trung tâm có hồ
        ks = 0
        for th, (D, i, j) in enumerate(O):
            u, v = u0 + (i + .5) * bu, v0 + (j + .5) * bv; a, b = bu - dg - 9, bv - dg - 9; nh = 1 + min(6, int(D / 300)); d_ = trong(u, v, a * .9, b * .9)
            if trong(u, v) < 8: continue
            if d_ < 3:   # ô sát mép lô: vườn cây
                for _ in range(14):
                    x, y = u + g.uniform(-.48, .48) * a, v + g.uniform(-.48, .48) * b
                    trong(x, y) > 6 and cay.append((x, y))
                continue
            if (i, j) in cv:
                o(u, v, a + 24, b + 24, (92, 136, 62)); cu, cvv = (u0 + (nu // 2) * bu, v0 + (nv // 2) * bv) if len(cv) > 1 else (u, v); rw, rd = (bu * .62, bv * .50) if len(cv) > 1 else (a * .3, b * .26)
                for _ in range(46):
                    x, y = u + g.uniform(-.55, .55) * a, v + g.uniform(-.55, .55) * b
                    ((x - cu) / (rw + 9)) ** 2 + ((y - cvv) / (rd + 9)) ** 2 > 1 and cay.append((x, y))
                continue
            o(u, v, a, b, LAT if D < 1000 else (150, 150, 138))
            if D < 800 or th < 5:   # lõi quanh nút giao: tháp văn phòng, khách sạn, trung tâm thương mại
                k_ = th % 4; h = float(np.interp(D, [350, 800], [168, 96]) * g.uniform(.82, 1.18))
                if k_ == 1: G('tttm', u, v, a * .86, b * .78, 24., k['goc'], nh)
                elif k_ == 3: G('ks', u, v, a * .74, 24., h * .62, k['goc'], nh); G('be', u, v - b * .32, a * .4, 12., k['goc'], nh)
                else:
                    G('de', u, v, a * .84, b * .74, 15., k['goc'], nh); G('thap', u - a * .19, v + b * .04, 30., 30., h, k['goc'], int(g.integers(4)), nh); G('thap', u + a * .21, v - b * .06, 26., 28., h * .74, k['goc'], int(g.integers(4)), nh)
                cay += [(u + q * a * .47, v + y * b) for q in (-1, 1) for y in np.linspace(-.42, .42, 6)]
            elif D < 1250:   # chung cư cao tầng trên khối đế xanh
                G('de', u, v, a * .82, b * .72, 9., k['goc'], nh); h = float(np.interp(D, [800, 1250], [82, 52]))
                for q in (-1, 1): G('cc', u + q * a * .25, v, 19., b * .6, h * g.uniform(.86, 1.14), k['goc'], int(g.integers(3)), nh)
                G('be', u, v, 14., b * .34, k['goc'], nh); cay += [(u + x, v + y * b) for x in (-9.5, 9.5) for y in np.linspace(-.26, .26, 5)]
            else:   # nhà phố + biệt thự sân vườn
                o(u, v, a, 7, NHUA); bt = (i + j) % 2 == 0
                if bt:
                    for y in (-.28, .28):
                        for x in np.arange(-a / 2 + 10, a / 2 - 6, 19.): o(u + x, v + y * b, 17, b * .36, CO); G('bt', u + x, v + y * b, 11.5, 13., float(g.uniform(8, 10)), k['goc'], int(g.integers(5)), nh); cay.append((u + x + 7, v + y * b + g.choice([-11, 11])))
                else:
                    for y in (-.26, .26):
                        for x in np.arange(-a / 2 + 4, a / 2 - 2, 6.2): G('pho', u + x, v + y * b, 6., 18., float(g.choice([10.8, 14.2, 14.2, 17.6])), k['goc'] + (0 if y < 0 else 180), int(g.integers(7)), nh)
                    cay += [(u + x, v + y) for x in np.arange(-a / 2 + 6, a / 2, 15) for y in (-7, 7)]
        if len(cv) > 1 or nu * nv > 6:
            cu, cvv = (u0 + (nu // 2) * bu, v0 + (nv // 2) * bv) if len(cv) > 1 else (u0 + (nu // 2 + .5) * bu, v0 + (nv // 2 + .5) * bv); rw, rd = (bu * .62, bv * .50) if len(cv) > 1 else (bu * .24, bv * .2)
            p = [(cu + rw * math.cos(t) * (1 + .16 * math.sin(3 * t + n)), cvv + rd * math.sin(t) * (1 + .12 * math.cos(2 * t))) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
            r_ = lambda f: np.round(np.array([px(*xy(cu + (x - cu) * f, cvv + (y - cvv) * f)) for x, y in p]) * 16).astype(np.int32)
            cv2.fillPoly(L, [r_(1.12)], LAT, cv2.LINE_AA, 4); cv2.fillPoly(L, [r_(1.)], (52, 112, 130), cv2.LINE_AA, 4); ghi('ho', [tuple(map(float, xy(*q))) for q in p]); ghi('phun', *xy(cu, cvv), 26.)
        for u, v in cay:
            if trong(u, v) > 4: ghi('cay', *xy(u + g.uniform(-1, 1), v + g.uniform(-1, 1)), float(g.uniform(2.7, 4.3)))
        col[m > 0] = L[m > 0]; dm = np.maximum(dm, m)
    vn_ = cv2.resize(cv2.GaussianBlur(g.normal(0, 1, (N // 4, N // 4)).astype(np.float32), (0, 0), 1.2), (N, N)) * 9; col = np.clip(col.astype(np.float32) + vn_[..., None], 0, 255).astype(np.uint8)
    z = np.zeros((N, N), np.uint8); return np.dstack([col, cv2.GaussianBlur(dm, (0, 0), 2.5)]), np.dstack([z] * 4), np.zeros((N, N), np.float32), z
