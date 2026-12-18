"""flycam.py — PHIM QUY HOẠCH MỘT CÚ MÁY (18/12/2026), gọi qua vc.py: P.flycam(a, b, chặng, mat=[…], …)
Cả phim là MỘT đường bay: toàn xã → tuyến → khu trung tâm → … trên vệ tinh + địa hình thật, nhà mọc lên khi bay tới gần.
mat=[(x, y), …] = đoạn cắt sang MẶT anh: máy bay ĐỨNG LẠI, cắt về bay tiếp đúng khung đó (giây trong mọi tham số vẫn là giây video).
chặng = [(đích, giây tới nơi, {tuỳ chọn})], đích = 'xã' | 'Đắk Lắk' | (lon, lat) kèm {'km': nửa bề ngang nhìn thấy} | P.tuyen(…) | [ring] | NHÃN trong dothi
  tuỳ chọn: ten= nho= sub= (tiêu đề) · km= · huong= (độ) · nghieng= (độ, 90 = nhìn thẳng xuống) · bay= (giây bay tới)
routes=[(NHÃN, tuyến, t, {'du': True})] · phanvung=[(NHÃN, 'xã'|[ring], 'do'|'vang'|'xanh'|'lam', t)] · pins=[(NHÃN, điểm, t)]
dothi=[(NHÃN, (lon, lat)|[ring], bán kính km, t, {'goc': độ})] khu công trình minh hoạ (≤ 3) · so=(số, đơn vị, t, nhãn, so sánh)
Máy dựng: flycam.c (tự biên dịch). ~1 s/khung → 1 s phim ≈ 30–45 s dựng; khung lưu ở $DA/s3d/fly…, dựng dở thì chạy lại sẽ làm tiếp."""
import sys, os, math, json, hashlib, subprocess, random
import numpy as np, cv2
MAU = {'do': (242, 80, 46), 'vang': (245, 168, 28), 'xanh': (47, 180, 90), 'lam': (58, 141, 224)}
FOC, SH, W, H = 1.11, -.15, 720, 1280          # tiêu cự, dịch dọc (tâm nhìn ở y 520/1280)
HERE = os.path.dirname(os.path.abspath(__file__))
def P(): return sys.modules.get('vc') or __import__('vc')
cl = lambda x: np.clip(x, 0., 1.)
SS = lambda x: (lambda q: q * q * q * (q * (6 * q - 15) + 10))(cl(x))
E3 = lambda x: 1 - (1 - cl(x)) ** 3
def nay(t, d=.75): return 0. if t <= 0 else float(1 - math.exp(-5.5 * t / d) * math.cos(6 * t / d))

def _may():   # biên dịch 1 lần cho mỗi bản mã + mỗi máy
    s = open(os.path.join(HERE, 'flycam.c'), 'rb').read(); f = os.path.join(P().HOME, 'flycam_' + hashlib.md5(s + os.uname().nodename.encode()).hexdigest()[:8])
    if not os.path.exists(f): subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-w', '-o', f, os.path.join(HERE, 'flycam.c'), '-lm', '-lpthread'], check=True)
    return f

# ---------- khu công trình minh hoạ: lưới phố, quảng trường, công viên, nhà cao dần vào tâm, cây ----------
def _khu(poly, R, goc, hat):
    """poly: đa giác (mét, quanh tâm khu) · R: nửa cạnh lưới → mặt bằng RGBA, mái RGB + nhóm (1–7 nhà theo vòng, 8 cây), cao nhà, bóng chân nhà"""
    N = 3072; s = N / (2 * R); g_ = np.random.default_rng(hat); A = math.radians(goc); px = lambda x, y: ((x / R + 1) * N / 2, (1 - y / R) * N / 2)
    Pq = lambda u, v: px(u * math.cos(A) - v * math.sin(A), u * math.sin(A) + v * math.cos(A))
    pg = np.array([px(*p) for p in poly], np.float32); pm = np.zeros((N, N), np.uint8); cv2.fillPoly(pm, [np.round(pg).astype(np.int32)], 255)
    tr = max(math.hypot(*p) for p in poly); k = max(1., tr / 600)   # khu rất rộng: nhà/lô phóng theo cho khỏi lấm tấm
    hb = np.zeros((N, N), np.float32); gid = np.zeros((N, N), np.uint8); col = np.zeros((N, N, 3), np.uint8); col[:] = (106, 124, 76); roof = np.zeros((N, N, 3), np.uint8)
    Q = lambda u, v, w, d: np.round(np.array([Pq(u - w / 2, v - d / 2), Pq(u + w / 2, v - d / 2), Pq(u + w / 2, v + d / 2), Pq(u - w / 2, v + d / 2)]) * 16).astype(np.int32)
    def o(im, u, v, w, d, c): cv2.fillPoly(im, [Q(u, v, w, d)], c, cv2.LINE_AA if im.ndim == 3 else 8, 4)
    xa = lambda u, v: cv2.pointPolygonTest(pg, tuple(map(float, Pq(u, v))), True) / s   # mét tới mép khu (dương = trong)
    def nha(u, v, w, d, h, c=None):
        if min(xa(u + x * w / 2, v + y * d / 2) for x in (-1, 1) for y in (-1, 1)) < 4 * k: return
        c = c or [(196, 190, 180), (186, 98, 68), (170, 82, 60), (204, 198, 188), (132, 142, 152), (178, 116, 84)][g_.integers(6)]; g = 1 + min(6, int(math.hypot(u, v) / tr * 7))
        o(col, u, v, w + 3 * k, d + 3 * k, (168, 164, 154)); o(hb, u, v, w, d, float(h)); o(gid, u, v, w, d, int(g)); o(roof, u, v, w, d, c); o(roof, u, v, w - 1.6 * k, d - 1.6 * k, tuple(int(x * .86) for x in c))
        if h > 14: o(hb, u + w * .1, v, w * .3, d * .35, h + 3.2 * k); o(roof, u + w * .1, v, w * .3, d * .35, (150, 152, 155))
    def cay(u, v, r=None):
        r = (r or g_.uniform(2, 3.3)) * k; x, y = Pq(u, v)
        if xa(u, v) < 5 * k: return
        q = int(r * s) + 1; X, Y = int(x), int(y)
        if X - q < 0 or Y - q < 0 or X + q >= N or Y + q >= N: return
        yy, xx = np.mgrid[-q:q + 1, -q:q + 1] / s; d = np.hypot(xx, yy) / r; b = np.clip(1 - d * d, 0, 1) ** .5; S = np.s_[Y - q:Y + q + 1, X - q:X + q + 1]; m = (d < 1) & (hb[S] < .1)
        hb[S][m] = (r * .9 + b * r * 1.6)[m]; gid[S][m] = 8; roof[S][m] = (np.array([52, 76, 42]) * g_.uniform(.8, 1.2) + (b[..., None] - .6) * 18).clip(0, 255)[m]
    bu, bv = 62 * k, 58 * k; nu, nv = int(tr / bu) + 2, int(tr / bv) + 2; L = 2.4 * tr; via, nhua = (176, 172, 164), (74, 78, 84)
    for i in range(-nu, nu + 1): o(col, (i + .5) * bu, 0, 13 * k, L, via)
    for j in range(-nv, nv + 1): o(col, 0, (j + .5) * bv, L, 13 * k, via)
    for i in range(-nu, nu + 1): o(col, (i + .5) * bu, 0, 8 * k, L, nhua)
    for j in range(-nv, nv + 1): o(col, 0, (j + .5) * bv, L, 8 * k, nhua)
    for i in range(-nu, nu + 1):
        for j in range(-nv, nv + 1):
            for t in np.arange(-bu * .4, bu * .41, 8 * k): o(col, i * bu + t, (j + .5) * bv, 3.2 * k, .35 * k, (228, 228, 222))
    cay_ = []
    for i in range(-nu, nu + 1):
        for j in range(-nv, nv + 1):
            u0, v0 = i * bu, j * bv; r = math.hypot(u0, v0) / tr
            if xa(u0, v0) < -bu: continue
            a, b = bu - 13 * k, bv - 13 * k
            if (i, j) == (0, 0):   # quảng trường + trụ sở
                o(col, u0, v0, a, b, (206, 198, 184)); o(col, u0, v0 - b * .22, a * .8, b * .16, (72, 134, 150)); nha(u0, v0 + b * .2, a * .62, b * .3, 30 * k, (226, 220, 208)); cay_ += [(u0 + q * a * .46, v0 + y * b) for q in (-1, 1) for y in np.linspace(-.45, .45, 7)]; continue
            if (i, j) == (0, -1) or g_.random() < (.12 if r < .52 else .24):   # công viên, hồ
                o(col, u0, v0, a, b, (96, 134, 66)); cv2.ellipse(col, tuple(int(q) for q in Pq(u0, v0)), (int(a * .3 * s), int(b * .2 * s)), -goc, 0, 360, (58, 118, 130), -1, cv2.LINE_AA)
                for _ in range(26):
                    x, y = g_.uniform(-.47, .47, 2)
                    if (x / .34) ** 2 + (y / .25) ** 2 > 1: cay_.append((u0 + x * a, v0 + y * b))
                continue
            if r < .52:
                for y in (-.36, -.02, .33):
                    for x in (-.33, 0, .33): nha(u0 + x * a, v0 + y * b, a * .28, b * .23, k * float(g_.choice([20, 27, 33.5, 43] if r < .26 else [13.4, 16.5, 23, 27])))
            else:
                w = 6.3 * k
                for y in (-.36, .36):
                    for x in np.arange(-a / 2 + w / 2, a / 2, w + .4 * k): nha(u0 + x, v0 + y * b, w, b * .24, k * float(g_.choice([7, 10.4, 10.4, 13.6])))
                cay_ += [(u0 + x * a, v0) for x in np.linspace(-.42, .42, 6)]
            for t in np.arange(-.45, .46, .18): cay_ += [(u0 + t * a, v0 - b / 2 - 1.2 * k), (u0 + t * a, v0 + b / 2 + 1.2 * k)]
    for u, v in cay_: cay(u + g_.uniform(-1, 1) * k, v + g_.uniform(-.6, .6) * k)
    n1 = sum(cv2.resize(cv2.GaussianBlur(g_.normal(0, 1, (N // q, N // q)).astype(np.float32), (0, 0), 1.2), (N, N)) * w for q, w in ((1, 16), (6, 16), (40, 12)))   # vân cỏ, vân đường
    c16 = col.astype(np.int16); co = (c16[..., 1] > c16[..., 0] + 12) & (c16[..., 1] > c16[..., 2] + 30); c2 = col.astype(np.float32); c2[co] = c2[co] * .74 + n1[co][:, None] * np.array([.9, 1, .6]); c2[~co] += n1[~co][:, None] * .35
    hb[pm < 10] = 0; al = cv2.GaussianBlur(pm, (0, 0), max(1.5, 4 * s)); ao = cv2.GaussianBlur(np.minimum(hb, 20 * k), (0, 0), max(1., 2.7 * s * k)); ao = np.clip(ao / (13 * k) * 255, 0, 255).astype(np.uint8)
    return np.dstack([c2.clip(0, 255).astype(np.uint8), al]), np.dstack([roof, gid]), hb, ao

# ---------- chữ, biển ----------
def _font(c): from PIL import ImageFont; return ImageFont.truetype(os.path.join(P().ENGINE, 'assets', 'fonts', 'BeVietnamPro-ExtraBold.ttf'), c)
def _the(chu, nen, vien, co=34, kieu='bien'):   # thẻ chữ → RGBA (khung 1080), vẽ 1 lần
    from PIL import Image, ImageDraw, ImageFilter
    f = _font(co); w = int(f.getlength(chu)); pw, ph = (22, 13) if kieu != 'vung' else (22, 11); bw, bh = w + pw * 2, int(co * 1.12) + ph * 2; m = 16; im = Image.new('RGBA', (bw + 2 * m, bh + 2 * m)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((m, m, m + bw, m + bh), 13, vien + (255,)); d.rounded_rectangle((m + 4, m + 4, m + bw - 4, m + bh - 4), 10, nen); d.text((m + bw / 2, m + bh / 2), chu, (255, 255, 255, 255), f, 'mm')
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda q: int(q * .55))); sh.alpha_composite(im); return np.asarray(sh)[..., [2, 1, 0, 3]].copy()
def _mau_bien(t):
    p = P()._plain(t).upper()
    if p.startswith(('CAO TOC', 'CT.', 'CT ')): return (106, 44, 145)
    if p.startswith(('QL', 'QUOC LO')): return (16, 74, 168)
    if p.startswith(('DT.', 'DT ', 'TL', 'HL', 'DUONG TINH', 'TINH LO')): return (8, 112, 62)
    return (20, 19, 17)
def _dan(im, sp, x, y, op, k=1.):   # dán thẻ (tâm x, y) lên khung BGR
    if op <= .01 or k <= .05: return
    if k < .99: sp = cv2.resize(sp, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    h, w = sp.shape[:2]; M = np.float32([[1, 0, x - w / 2 - math.floor(x - w / 2)], [0, 1, y - h / 2 - math.floor(y - h / 2)]]); X, Y = math.floor(x - w / 2), math.floor(y - h / 2); sp = cv2.warpAffine(sp, M, (w + 1, h + 1)); h += 1; w += 1
    a, b, c, d = max(0, X), max(0, Y), min(im.shape[1], X + w), min(im.shape[0], Y + h)
    if a >= c or b >= d: return
    q = sp[b - Y:d - Y, a - X:c - X]; al = q[..., 3:].astype(np.float32) / 255 * op; r = im[b:d, a:c]; r[:] = (r * (1 - al) + q[..., :3] * al).astype(np.uint8)

class Phim:
    """một cú bay: dữ liệu cảnh, máy quay, lớp nét vẽ"""
    def __init__(s, dur, C, routes, phanvung, pins, dothi):
        v = P(); s.dur = dur; s.C = C; lo = [p[0] for p in C[-1]['ll']]; la = [p[1] for p in C[-1]['ll']]; s.c0 = ((min(lo) + max(lo)) / 2, (min(la) + max(la)) / 2)
        s.w0 = v._wm(*s.c0, 14); s.mpp = 156543.03392 * math.cos(math.radians(s.c0[1])) / 2 ** 14
        s.Rt, s.Pv, s.Pn, s.Dt = routes, phanvung, pins, dothi
        for c in C:
            q = np.array([s.xy(p) for p in c['ll']]); c['bb'] = [*q.min(0), *q.max(0)]; c['rong'] = max(60., (q.max(0) - q.min(0)).max()); c['tam'] = (q.min(0) + q.max(0)) / 2; c['q'] = q[::max(1, len(q) // 160)]
    def xy(s, p): q = P()._wm(p[0], p[1], 14); return ((q[0] - s.w0[0]) * s.mpp, -(q[1] - s.w0[1]) * s.mpp)
    # ---- các lớp vệ tinh + cao độ: rộng → hẹp, mỗi chặng 1 lớp nét, chênh nhiều thì xen lớp đệm
    def lop(s):
        L = []; n0 = max(s.C, key=lambda c: c['rong']); L.append((n0['rong'] * 3.6, tuple(n0['tam'])))
        for c in sorted(s.C, key=lambda c: -c['rong']):
            h = c['rong'] * (.85 if c['rong'] > 4000 else 1.5); bao = [q for q in L if max(abs(c['tam'] - q[1])) + h < q[0] * .86]; h0 = min([q[0] for q in bao] or [L[0][0]])
            while h0 / h > 8: h0 = max(h, h0 / 6); h0 > h * 1.7 and L.append((h0, tuple(c['tam'])))
            if not any(abs(math.log(h / q[0])) < .35 and max(abs(c['tam'] - q[1])) < h * .25 for q in L): L.append((h, tuple(c['tam'])))
        L.sort(key=lambda q: -q[0])
        if len(L) > 11: sys.exit('✖ P.flycam: quá nhiều nơi cách xa nhau trong 1 cú bay → bớt chặng hoặc tách 2 cú')
        return L
    def du_lieu(s, jd, khu):
        v = P(); s.L = s.lop(); s.Hh = []; truoc = []; tx = open(os.path.join(jd, 'canh.txt'), 'w')
        def o(z, R, m): k = 2 ** (14 - z); x, y = (m[0] / s.mpp + s.w0[0]) / k, (-m[1] / s.mpp + s.w0[1]) / k; h = R / s.mpp / k; return x - h, y - h, x + h, y + h
        dong = []
        for n, (R, m) in enumerate(s.L):
            TN = 4096 if n else 3072; z = min(19, int(math.ceil(14 + math.log2(TN / (2 * R / s.mpp)) - .35))); a = cv2.resize(np.asarray(v._tiles(z, *o(z, R, m)).convert('RGB')), (TN, TN), interpolation=cv2.INTER_AREA)
            if a.mean() < 3: sys.exit('✖ P.flycam: không tải được ảnh vệ tinh — kiểm tra mạng rồi chạy lại')
            for R_, m_, A in reversed(truoc):   # cân màu theo lớp rộng chứa nó → qua lớp không nhảy màu
                if max(abs(m[0] - m_[0]), abs(m[1] - m_[1])) + R <= R_:
                    f = A.shape[0] / (2 * R_); w = 2 * R * f; nh = cv2.getRectSubPix(A, (max(8, int(w)),) * 2, ((m[0] - m_[0] + R_) * f, (m_[1] - m[1] + R_) * f)); mo = lambda q: cv2.GaussianBlur(cv2.resize(q, (256, 256), interpolation=cv2.INTER_AREA), (0, 0), 10).astype(np.float32)
                    g = cv2.resize(np.clip((mo(nh) + 8) / (mo(a) + 8), .5, 2.), (TN, TN)); a = np.clip(a * g, 0, 255).astype(np.uint8); break
            truoc.append((R, m, a)); HN = 2048 if R < 5000 else 1400; ze = min(14, max(6, int(round(14 + math.log2(900 / (2 * R / s.mpp)))))); e = np.clip(v._elev(ze, *o(ze, R, m)), 0, None).astype(np.float32)
            e = cv2.resize(cv2.GaussianBlur(e, (0, 0), 1.2), (HN, HN), interpolation=cv2.INTER_CUBIC if e.shape[0] < HN else cv2.INTER_AREA); s.Hh.append(e); a.tofile(os.path.join(jd, f't{n}.bin')); dong.append(f'{m[0]:.2f} {m[1]:.2f} {R:.2f} {TN} {HN}')
        s.day = float(np.percentile(s.Hh[-1], 5)); s.Hh = [h - s.day for h in s.Hh]
        for n, (R, m) in enumerate(s.L):   # tán cây nổi nhẹ ở lớp gần, đoán từ màu ảnh
            h = s.Hh[n]
            if R < 4500: g = cv2.resize(truoc[n][2], h.shape, interpolation=cv2.INTER_AREA).astype(np.float32); l = g.mean(2); ex = g[..., 1] - g[..., 0]; d = cv2.GaussianBlur(np.clip((ex + 2) / 14, 0, 1) * np.clip((105 - l) / 40, 0, 1), (0, 0), max(1., 1.8 * h.shape[0] / (2 * R))); h = h + d * (4 + np.clip((l - cv2.GaussianBlur(l, (0, 0), 9)) * .12, -3, 4))
            h.astype(np.float32).tofile(os.path.join(jd, f'h{n}.bin'))
        # vùng + ranh → ảnh khoảng cách có dấu
        s.tao_vung(); zd = []
        for n, q in enumerate(s.V): q['m'].tofile(os.path.join(jd, f'v{n}.bin')); hh, ww = q['m'].shape; c = [(x / 255) ** 2.2 for x in q['mau']]; zd.append(' '.join(f'{x:.5g}' for x in (*q['b'], ww, hh, int(q['ngoai']), *c, *q['c'], q['R'])))
        kd = []
        for n, k in enumerate(khu):
            c, r, hb, ao = _khu(k['poly'], k['R'], k['goc'], k['hat']); [x.tofile(os.path.join(jd, f'k{n}{t}.bin')) for x, t in ((c, 'c'), (r, 'r'), (hb, 'h'), (ao, 'a'))]
            g = np.linspace(-1, 1, 256); X, Y = np.meshgrid(k['tam'][0] + g * k['R'], k['tam'][1] - g * k['R']); z = cv2.GaussianBlur(s.cao(X, Y).astype(np.float32), (0, 0), 26); z.tofile(os.path.join(jd, f'k{n}z.bin')); kd.append(f"{k['tam'][0]:.2f} {k['tam'][1]:.2f} {k['R']:.2f} 3072 256")
        s.FS = 9 + 2 * len(s.V) + 9 * len(khu); s.N = int(math.ceil(s.dur * 30)) + 1
        tx.write(f'{FOC} {len(s.L)} {len(s.V)} {len(khu)} {s.N} {s.FS}\n' + '\n'.join(dong + zd + kd) + '\n'); tx.close()
    def cao(s, x, y):   # cao độ (mét, chưa nhân) — cùng cách pha lớp với flycam.c
        x, y = np.asarray(x, float), np.asarray(y, float); w = np.ones_like(x); h = np.zeros_like(x)
        for n in range(len(s.L) - 1, -1, -1):
            R, m = s.L[n]; A = s.Hh[n]; k = A.shape[0]; u = np.clip(((x - m[0]) / R + 1) * .5 * k - .5, 0, k - 1.01); t = np.clip((1 - (y - m[1]) / R) * .5 * k - .5, 0, k - 1.01); i, j = u.astype(int), t.astype(int); p, q = u - i, t - j
            g = (A[j, i] * (1 - p) + A[j, i + 1] * p) * (1 - q) + (A[j + 1, i] * (1 - p) + A[j + 1, i + 1] * p) * q; b = np.ones_like(x)
            if n: z = np.maximum(abs(x - m[0]), abs(y - m[1])) / R; f = cl((z - .86) / .135); b = 1 - f * f * (3 - 2 * f)
            h += w * b * g; w = w * (1 - b)
        return h
    def tao_vung(s):
        s.V = []
        def rast(ps, b, w, h):
            m = np.zeros((h, w), np.uint8)
            for p in ps: cv2.fillPoly(m, [np.round((np.array(p) - [b[0], b[3]]) / [(b[2] - b[0]) / w, -(b[3] - b[1]) / h] * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
            return m > 0
        xa = [c for c in s.C if c.get('R') and not c['lap']]; s.R_ = xa
        for ten, ps, mau, t, ngoai, cat in [('', [[s.xy(q) for q in r] for r in c['R']], (255, 194, 58), c['t_ve'], 1, 0) for c in xa] + [(lb, [[s.xy(q) for q in r] for r in R], MAU.get(m, m), t, 0, 1) for lb, R, m, t in s.Pv]:
            q = np.concatenate([np.array(p) for p in ps]); x0, y0 = q.min(0); x1, y1 = q.max(0); d = max(x1 - x0, y1 - y0) * .05; b = [x0 - d, y0 - d, x1 + d, y1 + d]; k = 1500 / max(b[2] - b[0], b[3] - b[1]); w, h = max(8, int((b[2] - b[0]) * k)), max(8, int((b[3] - b[1]) * k)); m = rast(ps, b, w, h)
            if cat:   # phân vùng: cắt theo ranh xã nhỏ nhất chứa tâm của nó
                tong = m.sum(); bao = [c for c in xa if c['loai'] == 'xa']
                if bao:
                    mm = [m & rast([[s.xy(z) for z in r] for r in c['R']], b, w, h) for c in bao]; j = int(np.argmax([x.sum() for x in mm]))
                    if mm[j].sum() < .02 * tong: print(f'  ⚠ phân vùng "{ten}" nằm NGOÀI ranh {bao[j]["ten0"]} → đã bỏ, kiểm tra lại toạ độ'); continue
                    if mm[j].sum() < .6 * tong: print(f'  ⚠ phân vùng "{ten}" chỉ {100 * mm[j].sum() / tong:.0f}% nằm trong ranh {bao[j]["ten0"]} — kiểm tra lại toạ độ')
                    m = mm[j]
            D = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5); iy, ix = np.unravel_index(int(D.argmax()), D.shape); c = (b[0] + (ix + .5) / w * (b[2] - b[0]), b[3] - (iy + .5) / h * (b[3] - b[1])); sd = np.clip(127.5 + (D - cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)) * 127.5 / 26, 0, 255).astype(np.uint8)
            s.V.append({'ten': ten, 'b': b, 'm': sd, 'mau': mau, 't': t, 'ngoai': bool(ngoai), 'c': c, 'R': max(math.dist(c, z) for z in q[::5])})
        if len(s.V) > 20: sys.exit('✖ P.flycam: tối đa 20 ranh + phân vùng trong 1 cú bay')
    # ---- máy quay: mỗi chặng là 1 trạng thái TRÔI CHẬM mãi (tiến + xoay); giữa 2 chặng pha mượt → không bao giờ khựng
    def may_quay(s):
        for n, c in enumerate(s.C):
            to = c['rong']; c['ex'] = round(float(np.clip(1.1 + .42 * math.log2(max(1, to / 1500)), 1.1, 2.6)), 2); yaw = c.get('huong', [0, 14, -12, 18, -10][n % 5]); pit = c.get('nghieng', 62 if c['loai'] == 'tinh' else 52 if to > 6000 else 40 if to > 1800 else 28)
            fit = c.get('fit') or ([600, 450, 520, 360] if c['loai'] in ('xa', 'tinh', 'tuyen') else [620, 560, 540, 360]); T = np.array([*c['tam'], 0.]); d = to * 1.8
            q = np.c_[c['q'], s.cao(c['q'][:, 0], c['q'][:, 1]) * c['ex']]
            for _ in range(40):
                T[2] = s.cao(T[0], T[1]) * c['ex']; cam = s._dat(T, d, yaw, pit); x, y, z = s._chieu(cam, q, W); a = [x.min(), y.min(), x.max(), y.max()]; k = max((a[2] - a[0]) / fit[0], (a[3] - a[1]) / fit[1])
                g = math.radians(yaw); dx, dy = ((a[0] + a[2]) / 2 - fit[3]) / (FOC * W) * d, -((a[1] + a[3]) / 2 - fit[2]) / (FOC * W) * d / math.sin(math.radians(pit)); T[0] += .7 * (dx * math.cos(g) + dy * math.sin(g)); T[1] += .7 * (-dx * math.sin(g) + dy * math.cos(g)); d *= k ** .8
            c['v'] = np.array([T[0], T[1], math.log(d), yaw, pit, c['ex']])
        s.C[0]['di'] = 0.
        for n in range(1, len(s.C)):
            a, c = s.C[n - 1], s.C[n]; xa = np.hypot(*(a['v'][:2] - c['v'][:2])) / math.exp(max(a['v'][2], c['v'][2])); can = float(np.clip(1.7 + .5 * abs(a['v'][2] - c['v'][2]) / math.log(2) + .9 * xa, 2., 4.8)); lau = c.get('bay') or min(can, c['t'] - (a['t'] if n > 1 else .4) - .3)
            c['di'] = c['t'] - lau
            if lau < can * .55: print(f'  ⚠ P.flycam: bay tới "{c["ten0"] or n + 1}" chỉ có {lau:.1f} s (nên ≥ {can * .7:.1f} s) → lao quá nhanh, giãn mốc giây')
    def _troi(s, n, t):
        c = s.C[n]; v = c['v'].copy(); u = t - (c['t'] if n else 0); gan = c['rong'] < 4000; v[3] += (2.0 if gan else 1.0) * u; v[2] -= (.016 if gan else .007) * u
        if not n: v[2] += .24 * (1 - SS(.5 + min(t, 2.8) / 5.6)) * 2   # mở đầu: đang lao vào
        return v
    def trang_thai(s, t):
        v = s._troi(0, t)
        for n in range(1, len(s.C)):
            c = s.C[n]
            if t <= c['di']: break
            k = float(SS((t - c['di']) / (c['t'] - c['di']))); b = s._troi(n, t); da, db = math.exp(v[2]), math.exp(b[2]); tl = max(da / db, db / da); e = v + (b - v) * k; d = math.exp(e[2]); f = (d - da) / (db - da) if tl > 1.6 else k
            w = float(np.clip((math.log(tl) - math.log(1.3)) / .4, 0, 1)) if tl > 1.3 else 0.; f = k * (1 - w) + (f if tl > 1.6 else k) * w; e[:2] = v[:2] + (b[:2] - v[:2]) * f
            xa = np.hypot(*(v[:2] - b[:2])) / max(da, db); e[2] += math.log(1 + .75 * xa * math.sin(math.pi * k) ** 2) * max(0., 1 - math.log(tl) / 2.2); v = e   # hai nơi ngang tầm: nhấc cao qua rồi hạ xuống
        return v
    def _dat(s, T, d, yaw, pit): a, p = math.radians(yaw), math.radians(pit); return np.array([T[0] - d * math.sin(a) * math.cos(p), T[1] - d * math.cos(a) * math.cos(p), T[2] + d * math.sin(p)]), T
    def _chieu(s, cam, q, w):   # → x, y (điểm ảnh trên khung rộng w), z (mét phía trước máy)
        o, T = cam; f = T - o; f = f / np.linalg.norm(f); r = np.array([f[1], -f[0], 0]); r /= np.linalg.norm(r); u = np.cross(r, f); e = np.asarray(q) - o; z = e @ f; zz = np.maximum(z, 1e-3); F = FOC * w; return w / 2 + e @ r / zz * F, w * 8 / 9 - (e @ u / zz - SH) * F, z
    def cam(s, t):
        v = s.trang_thai(t); T = np.array([v[0], v[1], float(s.cao(v[0], v[1])) * v[5]]); d = math.exp(v[2]); c = s._dat(T, d, v[3], v[4]); san = float(s.cao(c[0][0], c[0][1])) * v[5] + max(25., d * .12); c[0][2] = max(c[0][2], san); return c, v[5], d
    def ghi_cam(s, jd, khu):
        o = np.zeros((s.N, s.FS), np.float32)
        for i in range(s.N):
            t = i / 30; c, ex, d = s.cam(t); r = [*c[0], *c[1], SH, ex, 0.]
            for q in s.V:
                if q['ngoai']: r += [1.1, float(SS((t - q['t']) / .9)) * float(SS((d / q['R'] - .10) / .55))]
                else: r += [float(E3((t - q['t']) / 1.5)) * 1.08, float(cl((t - q['t']) / .3))]
            for k in khu: u = t - k['t']; r += [float(SS((u + .5) / .7))] + [max(0., nay(u - .12 * g, .8)) for g in range(7)] + [max(0., nay(u - .25, .9))]
            o[i] = r
        o.tofile(os.path.join(jd, 'cam.bin'))
    # ---- lớp nét vẽ: ranh vàng kim có vệt sáng chạy, tuyến, biển số, ghim, nhãn
    def chuan_bi_net(s, khu):
        def deu(p, n, kin):
            p = np.array(p, float); p = np.vstack([p, p[:1]]) if kin else p; d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = np.linspace(0, d[-1], n); x, y = np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1]); return np.c_[x, y, s.cao(x, y)]
        s.RN = [(deu([s.xy(q) for q in r], int(np.clip(len(r) * 6, 500, 2400)), True), c) for c in s.R_ for r in c['R']]
        s.TY = []
        for lb, ln, t, kw in s.Rt: p = deu([s.xy(q) for q in ln], int(np.clip(len(ln) * 4, 400, 2000)), False); w = kw.get('tai'); g = _mau_bien(lb); s.TY.append({'p': p, 't': t, 'du': kw.get('du'), 'tai': None if not w else int(np.argmin(np.hypot(*(p[:, :2] - s.xy(w)).T))), 'sp': _the(lb, g + (255,), (250, 250, 248), 36) if lb else None})
        s.NH = []
        for q in s.V:
            if q['ten']: s.NH.append({'at': (*q['c'], float(s.cao(*q['c']))), 't': q['t'] + .25, 'sp': _the(q['ten'], (12, 11, 10, 222), q['mau'], 30, 'vung'), 'R': q['R'], 'cot': 0})
        for lb, p, t in s.Pn: x, y = s.xy(p); s.NH.append({'at': (x, y, float(s.cao(x, y))), 't': t, 'sp': _the(lb, (8, 12, 16, 214), (255, 255, 255), 29), 'R': None, 'cot': 54, 'ghim': 1})
        for k in khu:
            if k['ten']: s.NH.append({'at': (*k['tam'], float(s.cao(*k['tam'])) + 24), 't': k['t'] + .5, 'sp': _the(k['ten'], (12, 11, 10, 222), (255, 210, 122), 32), 'R': None, 'cot': 120})
    def ve(s, rgb, dep, t):
        """rgb 720 + độ sâu → khung BGR 1080×1920 đã vẽ nét"""
        WW, HH = 1080, 1920; g = cv2.resize(rgb[..., ::-1], (WW, HH), interpolation=cv2.INTER_LANCZOS4); g = cv2.addWeighted(g, 1.45, cv2.GaussianBlur(g, (0, 0), 1.6), -.45, 0); c, ex, d = s.cam(t); sang = np.zeros((HH // 4, WW // 4, 3), np.uint8)
        def chieu(p): q = p * [1, 1, ex]; x, y, z = s._chieu(c, q, WW); return x, y, z
        def thay(x, y, z):   # điểm nào không bị đồi/nhà che
            X, Y = np.clip(x * W / WW, 0, W - 1).astype(int), np.clip(y * W / WW, 0, H - 1).astype(int); return z < dep[Y, X] * 1.03 + 12
        def doan(x, y, ok):   # các đoạn liền nhìn thấy được → toạ độ dịch 4 bit
            ok = ok & (abs(x - WW / 2) < 4000) & (abs(y - HH / 2) < 4000); o = []; i = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
            for a, b in zip(i[::2], i[1::2]):
                if b - a > 1: o.append(np.round(np.c_[x[a:b], y[a:b]] * 16).astype(np.int32))
            return o
        def net(im, ds, mau, w, f=1): ds and cv2.polylines(im, [q // f for q in ds], False, mau[::-1], max(1, int(round(w))), cv2.LINE_AA, 4)
        gan = d * .02
        for p, r in s.RN:
            u = t - r['t_ve']; op = float(SS(u / .3)) * float(SS((d / r['rong'] - .12) / .30))
            if op <= .01: continue
            n = len(p); x, y, z = chieu(p); ok = (z > gan) & thay(x, y, z); dr = float(E3(u / 1.8)); ok &= np.arange(n) <= dr * n; ds = doan(x, y, ok); L = g.copy(); net(L, ds, (60, 38, 8), 11); net(L, ds, (201, 152, 66), 7); net(L, ds, (255, 226, 150), 3); g = cv2.addWeighted(L, op, g, 1 - op, 0); net(sang, ds, tuple(int(q * op) for q in (92, 58, 16)), 3, 4)
            ph = (dr if dr < 1 and u < 1.8 else 0) if u < 1.8 else ((u - 1.8) / 4.2) % 1; i = np.arange(n) / n   # vệt sáng chạy quanh ranh
            for dai, m, w in ((.16, (80, 52, 18), 3), (.07, (150, 108, 46), 4), (.025, (255, 225, 160), 5)): ds = doan(x, y, ok & (((ph - i) % 1) < dai)); net(sang, ds, tuple(int(q * op) for q in m), w, 4); dai < .1 and net(g, ds, (255, 246, 214), 4)
        dan = []
        for r in s.TY:
            u = t - r['t']
            if u <= 0: continue
            p = r['p']; n = len(p); x, y, z = chieu(p); dr = float(E3(u / 1.7)); ok = (z > gan) & thay(x, y, z) & (np.arange(n) <= dr * n); ii = np.arange(n)
            if r['du']: ok2 = ok & ((ii // max(3, n // 90)) % 2 == 0)
            else: ok2 = ok
            net(g, doan(x, y, ok), (250, 244, 232) if not r['du'] else (40, 24, 20), 13); net(g, doan(x, y, ok2), (232, 44, 30), 8); net(sang, doan(x, y, ok & (ii > dr * n - n * .05) & (dr < .999)), (255, 190, 110), 5, 4)
            if r['sp'] is not None:
                o = r['tai']
                if o is None or not ok[o]:   # biển số bám điểm giữa phần tuyến đang thấy trong khung
                    tr = np.flatnonzero(ok & (x > 150) & (x < 930) & (y > 470) & (y < 1080)); o = None if not len(tr) else r.get('o')
                    if len(tr): m = tr[len(tr) // 2]; o = m if o is None else o + (m - o) * .08; r['o'] = o; o = int(o)
                if o is not None: dan.append((float(x[o]), float(y[o]) - 46, r['sp'], float(cl((u - .5) / .25)), nay(u - .5, .5), None))
        g = cv2.add(g, cv2.resize(cv2.GaussianBlur(sang, (0, 0), 3.2), (WW, HH), interpolation=cv2.INTER_LINEAR))
        for q in s.NH:
            u = t - q['t']
            if u <= 0: continue
            x, y, z = (float(a[0]) for a in chieu(np.array([q['at']])))
            if z < gan: continue
            op = float(cl(u / .25));
            if q['R']: op *= float(cl((d / q['R'] - .55) / .35))   # bay sát vào trong vùng thì nhãn vùng lui đi
            if q.get('ghim') and op > 0 and 0 < x < WW and 0 < y < HH: cv2.circle(g, (int(x * 16), int(y * 16)), int(13 * 16), (255, 255, 255), -1, cv2.LINE_AA, 4); cv2.circle(g, (int(x * 16), int(y * 16)), int(9 * 16), (47, 40, 232), -1, cv2.LINE_AA, 4); cv2.circle(g, (int(x * 16), int(y * 16)), int((13 + 26 * ((u / 1.6) % 1)) * 16), (200, 200, 255), 2, cv2.LINE_AA, 4)
            dan.append((x, y - q['cot'], q['sp'], op, nay(u, .55), (x, y) if q['cot'] > 60 else None))
        o = []
        for x, y, sp, op, k, goc in dan:
            h, w = sp.shape[0] - 32, sp.shape[1] - 32; op *= float(cl((x - 20) / 60) * cl((WW - 20 - x) / 60) * cl((y - 400) / 50) * cl((1190 - y) / 50)); x = min(max(x, 70 + w / 2), 1000 - w / 2); y = max(y, 425 + h / 2)
            if op <= .01: continue
            for X, Y, w_, h_, p_ in o:   # né nhau: đẩy dần theo phần chồng (không nhảy)
                if abs(x - X) < (w + w_) / 2 + 8 and abs(y - Y) < (h + h_) / 2 + 8: q_ = (h + h_) / 2 + 8; y += (q_ - abs(y - Y)) * (1 if y >= Y else -1) * p_
            o.append((x, y, w, h, op)); goc and cv2.line(g, (int(goc[0]), int(goc[1])), (int(x), int(y)), (235, 240, 245), 3, cv2.LINE_AA); _dan(g, sp, x, y, op, min(1.12, k))
        return g

def _doc(C0, a, tau, dothi):   # chặng người dùng → cấu trúc
    v = P(); D = v._dtinh(); C = []; ring = lambda o: [r for r in D[v._pick(D, o)]['r'] if len(r) > 8]
    for q in C0:
        o, t, kw = (list(q) + [{}])[:3]; c = dict(kw); c['t'] = tau(max(a, t)); k_ = next((x for x in dothi if isinstance(o, str) and x[0] == o), None)
        if k_: c.setdefault('ten', o); c.setdefault('km', k_[2] * .62); o = k_[1] if not isinstance(k_[1][0], (list, tuple)) else tuple(np.mean(k_[1], 0))
        if isinstance(o, dict): c.update(loai='tuyen', ll=[tuple(p) for p in o['line']])
        elif (isinstance(o, tuple) and len(o) == 2 and not isinstance(o[0], (tuple, list))) or c.get('km'):
            x, y = v._pt(o); k = c.get('km', 1.5); dy = k / 111.2; dx = dy / math.cos(math.radians(y)); c.update(loai='diem', ll=[(x - dx, y - dy * .6), (x + dx, y + dy * .6), (x - dx, y + dy * .6), (x + dx, y - dy * .6)])
        elif isinstance(o, str):
            k = v._pick(D, o); c.update(loai='tinh' if k == '__tinh' else 'xa', R=ring(o), khoa=k); c['ll'] = [p for r in c['R'] for p in r]; c.setdefault('ten', ('TỈNH ' if k == '__tinh' else '') + D[k]['ten'].upper()); f_ = D[k].get('full', ''); c.setdefault('nho', f_.split()[0].upper() if f_ and k != '__tinh' and v._plain(f_) != v._plain(D[k]['ten']) else '')
        else: c.update(loai='khu', R=[[tuple(p) for p in o]], ll=[tuple(p) for p in o])
        c['lap'] = bool(c.get('khoa')) and any(x.get('khoa') == c['khoa'] for x in C); c['ten0'] = c.get('ten', ''); c['ten'] = '' if c['lap'] and 'ten' not in kw else c.get('ten', ''); C.append(c)
    return C

def flycam(a, b, chang, mat=(), routes=(), phanvung=(), pins=(), dothi=(), so=None, nguon='', tieude=True, mau=2, thu=None):
    """thu=[giây, …] → chỉ dựng các giây đó (soát góc máy trong ~1 phút), ghép lưới qc/flycam.jpg rồi dừng"""
    v = P(); V = v.V; mat = sorted((max(a, x), min(b, y)) for x, y in mat if y > a and x < b); tau = lambda t: (t - a) - sum(max(0., min(t, y) - x) for x, y in mat if t > x); doan = []; p = a
    for x, y in mat + [(b, b)]:
        if x - p > .05: doan.append((p, x))
        p = y
    if not doan: sys.exit('✖ P.flycam: mat= phủ kín cả cú bay')
    for x, y in doan:
        if y - x < 1.6: print(f'  ⚠ P.flycam: đoạn bay {x:.1f}–{y:.1f} s chỉ {y - x:.1f} s → người xem chưa kịp nhìn, gộp bớt nhịp mặt')
    D = v._dtinh(); ring = lambda o: [r for r in D[v._pick(D, o)]['r'] if len(r) > 8] if isinstance(o, str) else [list(o)]; C = _doc(chang, a, tau, dothi); dur = tau(b)
    if len(dothi) > 3: sys.exit('✖ P.flycam: tối đa 3 khu công trình trong 1 cú bay')
    RT = [(lb, v._road(o), tau(t), {'du': bool(k and k[0].get('du')), 'tai': v._pt(o['lab_at']) if isinstance(o, dict) and o.get('lab_at') else None}) for lb, o, t, *k in routes]; mh = bool(dothi) or any(not isinstance(q[1], str) for q in phanvung) or any(r[3]['du'] for r in RT)
    F = Phim(dur, C, RT, [(lb, ring(o), m, tau(t)) for lb, o, m, t in phanvung], [(lb, v._pt(o), tau(t)) for lb, o, t in pins], dothi); khu = []
    for lb, o, bk, t, *kw in dothi:
        kw = kw[0] if kw else {}; g = random.Random(lb)
        if isinstance(o[0], (list, tuple)): q = np.array([F.xy(z) for z in o]); c = (q.min(0) + q.max(0)) / 2; pg = (q - c).tolist()
        else: c = np.array(F.xy(v._pt(o))); R = bk * 1000; pg = [(R * r * math.cos(x), R * r * math.sin(x)) for x, r in ((math.tau * k / 11, g.uniform(.74, 1.)) for k in range(11))]
        khu.append({'ten': lb, 'tam': tuple(float(x) for x in c), 'poly': pg, 'R': max(max(abs(x), abs(y)) for x, y in pg) * 1.06, 'goc': kw.get('goc', g.uniform(-20, 20)), 'hat': int(hashlib.md5(lb.encode()).hexdigest()[:6], 16), 't': tau(t)})
    for n, c in enumerate(C):
        if c.get('R'): c['t_ve'] = tau(c['ve']) if c.get('ve') is not None else max(.2, c['t'] - .5) if n else max(.2, c['t'])
    nd = json.dumps([dur, mau, [{k: x for k, x in c.items()} for c in C], RT, F.Pv, F.Pn, khu], sort_keys=True, default=lambda x: np.asarray(x).tolist()) + open(__file__, encoding='utf-8').read() + open(os.path.join(HERE, 'flycam.c')).read(); key = 'fly' + hashlib.md5(nd.encode()).hexdigest()[:10]; jd = os.path.join(v.DA_ or v.HOME, 's3d', key); N = int(math.ceil(dur * 30)) + 1; du = os.path.exists(os.path.join(jd, 'done'))
    if not du or thu:
        os.makedirs(jd, exist_ok=True); print(f'  · P.flycam: 1 cú bay {dur:.1f} s, {N} khung, ước chừng {N * 1.4 / 60:.0f} phút…', flush=True)
    F.L = F.lop()
    if not du or thu:
        F.du_lieu(jd, khu); F.may_quay()
        F.ghi_cam(jd, khu); F.chuan_bi_net(khu); json.dump([c['di'] for c in C], open(os.path.join(jd, 'di.json'), 'w')); ks = [min(N - 1, int(round(tau(t) * 30))) for t in thu] if thu else [i for i in range(N) if not os.path.exists(os.path.join(jd, f'{i:04d}.jpg'))]
        if thu: anh = []
        import threading
        e = subprocess.Popen([_may(), jd, str(W), str(mau)], stdin=subprocess.PIPE, stdout=subprocess.PIPE); threading.Thread(target=lambda: (e.stdin.write('\n'.join(map(str, ks)).encode()), e.stdin.close()), daemon=True).start()
        for i in ks:
            r = e.stdout.read(W * H * 3); d = e.stdout.read(W * H * 4)
            if len(d) < W * H * 4: sys.exit('✖ P.flycam: máy dựng dừng giữa chừng — chạy lại build, sẽ làm tiếp từ khung đã có')
            im = F.ve(np.frombuffer(r, np.uint8).reshape(H, W, 3), np.frombuffer(d, np.float32).reshape(H, W), i / 30)
            if thu: anh.append(cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA)); continue
            tam = os.path.join(jd, f'_{i:04d}.jpg'); cv2.imwrite(tam, im, [cv2.IMWRITE_JPEG_QUALITY, 93]); os.replace(tam, os.path.join(jd, f'{i:04d}.jpg'))
            if i % 150 == 0: print(f'    khung {i}/{N}', flush=True)
        e.wait()
        if thu: anh += [np.zeros_like(anh[0])] * (-len(anh) % 4); q = os.path.join(v.DA_ or v.HOME, 'qc'); os.makedirs(q, exist_ok=True); f = os.path.join(q, 'flycam.jpg'); cv2.imwrite(f, np.vstack([np.hstack(anh[k:k + 4]) for k in range(0, len(anh), 4)])); sys.exit(f'✓ ảnh soát: {f} (bỏ thu= rồi build lại để dựng cả phim)')
        [os.remove(os.path.join(jd, f)) for f in os.listdir(jd) if f.endswith('.bin')]; cv2.imwrite(os.path.join(jd, 'sat.jpg'), cv2.imread(os.path.join(jd, f'{N - 1:04d}.jpg'))); open(os.path.join(jd, 'done'), 'w').write('1')
    di = json.load(open(os.path.join(jd, 'di.json')))
    # ---- ghép vào trang dựng: mỗi đoạn giữa 2 nhịp mặt là 1 cảnh, khung nối tiếp nhau
    import cine; sf = os.path.join(v.DA_, 'sfx'); os.makedirs(sf, exist_ok=True); v._sfx_ranh(os.path.join(sf, 'ranh.wav'), 1.0); e = lambda x: str(x).replace('&', '&amp;').replace('<', '&lt;'); rel = os.path.relpath(jd, os.path.join(v.DA_, 'build'))
    src = 'Google · AWS Terrain' + (' · Bộ NN&MT' if any(c['loai'] in ('xa', 'tinh') for c in C) else '') + (' · OSM' if routes else '') + (' · Ranh vùng, phối cảnh: minh hoạ' if mh else '') + (' · ' + nguon if nguon else '')
    def that(x):   # giây phim → giây video
        t = a + x
        for p, q in mat:
            if t >= p - 1e-6: t += q - p
        return t
    moc = [(n, that(di[n] + (tc - di[n]) * .6) if n else a + .12) for n, tc in ((n, c['t']) for n, c in enumerate(C)) if tieude and C[n].get('ten')]
    for x, y in doan:
        i = v._id('fly'); f0, f1 = int(round(tau(x + 1e-6) * 30)), min(N - 1, int(round(tau(y - 1e-6) * 30)))
        h = (f'<div class="vc" data-mg="flycam" id="{i}" style="left:0;top:0;width:720px;height:1280px;z-index:7;overflow:hidden;background:#0b1016"><img class="s3" data-seq="{rel}/%04d.jpg" data-f="{f0}" src="{rel}/{f0:04d}.jpg" style="position:absolute;left:0;top:0;width:720px;height:1280px"/>'
             '<div style="position:absolute;left:0;top:700px;width:720px;height:330px;background:linear-gradient(180deg,rgba(4,4,5,0),rgba(4,4,5,.42) 32%,rgba(4,4,5,.42) 70%,rgba(4,4,5,0))"></div>'
             f'<div style="position:absolute;left:50px;top:974px;font-family:VCB6,sans-serif;font-weight:600;font-size:14px;color:rgba(255,255,255,.6);white-space:nowrap">{e(src)}</div>')
        js = [f"tl.set('#{i}',{{autoAlpha:0}},0);tl.set('#{i}',{{autoAlpha:1}},{x});tl.set('#{i}',{{autoAlpha:0}},{y});", f"(function(){{var o={{f:{f0}}},el=document.querySelector('#{i} .s3');tl.fromTo(o,{{f:{f0}}},{{f:{f1},duration:{max(.03, (f1 - f0) / 30):.3f},ease:'none',onUpdate:function(){{el.dataset.f=Math.round(o.f)}}}},{x});}})();"]
        for m, (n, t0) in enumerate(moc):
            t1 = moc[m + 1][1] if m + 1 < len(moc) else b; p, q = max(t0, x), min(t1, y)
            if q - p < .5: continue
            c = C[n]; k = f'{i}t{n}'; sub = c.get('sub', '') or ('Phối cảnh minh hoạ' if any(z[0] == c['ten0'] for z in dothi) else ''); h += f'<div id="{k}" style="position:absolute;left:0;top:0;opacity:0">' + v._khoi_td(k, c.get('nho', ''), c['ten'], sub) + '</div>'
            js.append(f"tl.set('#{k}',{{opacity:1}},{p:.2f});" + (v._khoi_td_js(k, p, q) if t0 >= x - .05 else '') + (f"tl.to('#{k}',{{opacity:0,duration:.25}},{q - .25:.2f});" if q < y else ''))
        if so and x <= so[2] < y: h_, j_ = v._so_ranh(i, so, y); h += h_; js += j_; v._sfx_count(os.path.join(sf, 'countup.wav')); cine.sfx(so[2], 'countup')
        co = lambda t: x <= t < y; cue = [(x, 'whoosh')] if x == a else []; cue += [(that(d) + .2, 'whoosh') for d in di[1:] if co(that(d))] + [(q[3], 'thud') for q in dothi if co(q[3])] + [(q[2], 'pop') for q in pins if co(q[2])]
        for c in C:
            if c.get('R') and not c['lap'] and co(that(c['t_ve'])): cine.sfx(that(c['t_ve']), 'ranh')
        V.full((h + '</div>', js, cue)); V.L_full(x, y, 'SAT'); (x, y) in V.PIPS and V.PIPS.remove((x, y)); v.NEN_XA.append((x, jd))
    for x, y in mat: v.mat(x, y, push=True)
    return key
