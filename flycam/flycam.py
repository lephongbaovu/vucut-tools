"""flycam.py — PHIM MỘT CÚ MÁY (anh Vũ, 21/12/2026: hồn của cách dựng), gọi qua vc.py: P.flycam(a, b, chặng, noi=[…], …)
Cả phim là MỘT đường bay không dừng trên vệ tinh + địa hình thật (trời, mây, bóng mây, nắng ấm), nhà mọc lên khi bay tới gần.
noi=[(x, y), …] = anh Vũ (tách nền) nổi lên trên phim đang bay — máy vẫn bay, không cắt.
chặng = [(đích, giây tới nơi, {tuỳ chọn})], đích = 'xã' | 'Đắk Lắk' | (lon, lat) kèm {'km': nửa bề ngang nhìn thấy} | P.tuyen(…) | [ring] | NHÃN trong dothi
  tuỳ chọn: ten= (nhãn nơi) · km= · huong= (độ) · nghieng= (độ, 90 = nhìn thẳng xuống) · bay= (giây bay tới)
routes=[(NHÃN, tuyến, t, {'du': True})] · phanvung=[(NHÃN, 'xã'|[ring], 'do'|'vang'|'xanh'|'lam', t)] · pins=[(NHÃN, điểm, t)]
dothi=[(NHÃN, (lon, lat)|[ring], bán kính km, t, {'goc': độ})] khu công trình minh hoạ (≤ 3). Tiêu đề, số: P.hud.
Máy dựng: flycam.c (tự biên dịch). Khung lưu ở $DA/s3d/fly…, dựng dở thì chạy lại sẽ làm tiếp."""
import sys, os, re, math, json, hashlib, subprocess, random
import numpy as np, cv2
MAU = {'do': (242, 80, 46), 'vang': (245, 168, 28), 'xanh': (47, 180, 90), 'lam': (58, 141, 224)}
_W = int(os.environ.get('VUCUT_W', 720)); FOC, SH, W, H = 1.11, -.15, _W, _W * 16 // 9          # tiêu cự, dịch dọc (tâm nhìn ở y 520/1280)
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

def _may_troi(jd):   # trường mây 1024² (bóng mây trôi trên đất + mây trời) cho máy dựng
    g = np.random.default_rng(7); f = np.abs(np.fft.fftfreq(1024) * 1024)[:, None] ** 2 + np.abs(np.fft.fftfreq(1024) * 1024)[None] ** 2
    m = np.real(np.fft.ifft2(np.fft.fft2(g.normal(0, 1, (1024, 1024))) * np.where(f > 0, 1 / np.maximum(f, 1) ** .85, 0) * (f < 4000)))
    (np.argsort(np.argsort(m.ravel())).reshape(m.shape) / m.size * 255).astype(np.uint8).tofile(os.path.join(jd, 'may.bin'))

_REC = None   # danh sách khối/cây/vòm của khu đang vẽ (mét, quanh tâm khu) — xuất sang Blender
def _ghi(*q):
    if _REC is not None: _REC.append(q)

# ---------- khu công trình minh hoạ: lưới phố, quảng trường, công viên, nhà cao dần vào tâm, cây ----------
def _khu(poly, R, goc, hat, kieu=None):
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
        _ghi('hop', u * math.cos(A) - v * math.sin(A), u * math.sin(A) + v * math.cos(A), w, d, float(h), goc, tuple(int(x) for x in c), int(g))
        o(col, u, v, w + 3 * k, d + 3 * k, (168, 164, 154)); o(hb, u, v, w, d, float(h)); o(gid, u, v, w, d, int(g)); o(roof, u, v, w, d, c); o(roof, u, v, w - 1.6 * k, d - 1.6 * k, tuple(int(x * .86) for x in c))
        if h > 14: o(hb, u + w * .1, v, w * .3, d * .35, h + 3.2 * k); o(roof, u + w * .1, v, w * .3, d * .35, (150, 152, 155)); _ghi('hop', (u + w * .1) * math.cos(A) - v * math.sin(A), (u + w * .1) * math.sin(A) + v * math.cos(A), w * .3, d * .35, float(h + 3.2 * k), goc, (150, 152, 155), int(g))
    def cay(u, v, r=None):
        r = (r or g_.uniform(2, 3.3)) * k; x, y = Pq(u, v)
        if xa(u, v) < 5 * k: return
        q = int(r * s) + 1; X, Y = int(x), int(y)
        if X - q < 0 or Y - q < 0 or X + q >= N or Y + q >= N: return
        yy, xx = np.mgrid[-q:q + 1, -q:q + 1] / s; d = np.hypot(xx, yy) / r; b = np.clip(1 - d * d, 0, 1) ** .5; S = np.s_[Y - q:Y + q + 1, X - q:X + q + 1]; m = (d < 1) & (hb[S] < .1)
        hb[S][m] = (r * .9 + b * r * 1.6)[m]; gid[S][m] = 8; roof[S][m] = (np.array([52, 76, 42]) * g_.uniform(.8, 1.2) + (b[..., None] - .6) * 18).clip(0, 255)[m]; _ghi('cay', u * math.cos(A) - v * math.sin(A), u * math.sin(A) + v * math.cos(A), float(r))
    bu, bv = (128 * k, 96 * k) if kieu == 'kho' else (62 * k, 58 * k); nu, nv = int(tr / bu) + 2, int(tr / bv) + 2; L = 2.4 * tr; via, nhua = (176, 172, 164), (74, 78, 84)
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
            if kieu == 'kho':   # kho vận: sân bê tông, 2 nhà kho mái tôn lớn, xe tải, hàng cây viền
                o(col, u0, v0, a, b, (138, 136, 128))
                for y in (-.23, .23): nha(u0, v0 + y * b, a * .84, b * .34, k * float(g_.choice([9.5, 11, 12.5, 14])), [(168, 172, 176), (140, 152, 164), (176, 170, 160), (120, 136, 150)][g_.integers(4)])
                for x in np.linspace(-.38, .38, 7): o(col, u0 + x * a, v0, 2.6 * k, 7 * k, [(232, 232, 230), (64, 96, 160), (200, 60, 44)][g_.integers(3)])
                cay_ += [(u0 + t * a, v0 - b / 2 - 1.2 * k) for t in np.arange(-.45, .46, .15)]; continue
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

# ---------- công trình dựng riêng theo quy hoạch: sân bay mở rộng, đường CHC số 2, ga đường sắt, đô thị cửa ngõ ----------
CT_KIEU = ('nhaga', 'chc', 'gahang', 'gakhach', 'cuango', 'cuango2')
def _ct(kieu, poly, R, goc, hat, ho=None, golf=None):
    """Vẽ trong hệ (u dọc trục chính theo góc goc, v vuông góc). Chỉ phần vẽ ra mới phủ lên ảnh vệ tinh."""
    N = 3072; s = N / (2 * R); g_ = np.random.default_rng(hat); A = math.radians(goc); px = lambda x, y: ((x / R + 1) * N / 2, (1 - y / R) * N / 2)
    Pq = lambda u, v: px(u * math.cos(A) - v * math.sin(A), u * math.sin(A) + v * math.cos(A))
    hb = np.zeros((N, N), np.float32); gid = np.zeros((N, N), np.uint8); col = np.zeros((N, N, 3), np.uint8); roof = np.zeros((N, N, 3), np.uint8); dm = np.zeros((N, N), np.uint8)
    pg = np.array([px(*p) for p in poly], np.float32); pm = np.zeros((N, N), np.uint8); cv2.fillPoly(pm, [np.round(pg).astype(np.int32)], 255)
    Q = lambda u, v, w, d: np.round(np.array([Pq(u - w / 2, v - d / 2), Pq(u + w / 2, v - d / 2), Pq(u + w / 2, v + d / 2), Pq(u - w / 2, v + d / 2)]) * 16).astype(np.int32)
    def o(im, u, v, w, d, c): cv2.fillPoly(im, [Q(u, v, w, d)], c, cv2.LINE_AA if im.ndim == 3 else 8, 4)
    def mat(u, v, w, d, c): o(col, u, v, w, d, c); o(dm, u, v, w, d, 255)          # mặt phẳng (sân, đường, bãi)
    def khoi(u, v, w, d, h, c, g=3, ven=(150, 150, 146)):                         # khối nhà
        o(col, u, v, w + 4, d + 4, ven); o(dm, u, v, w + 4, d + 4, 255); o(hb, u, v, w, d, float(h)); o(gid, u, v, w, d, int(g)); o(roof, u, v, w, d, c); _ghi('hop', u * math.cos(A) - v * math.sin(A), u * math.sin(A) + v * math.cos(A), w, d, float(h), goc, tuple(int(x) for x in c), int(g))
    def tron(u, v, r, im, c):
        x, y = Pq(u, v); cv2.circle(im, (int(x * 16), int(y * 16)), int(r * s * 16), c, -1, cv2.LINE_AA if im.ndim == 3 else 8, 4)
    def thap(u, v, r, h, c, g=4): tron(u, v, r + 3, col, (160, 158, 152)); tron(u, v, r + 3, dm, 255); tron(u, v, r, hb, float(h)); tron(u, v, r, gid, int(g)); tron(u, v, r, roof, c); _ghi('tru', u * math.cos(A) - v * math.sin(A), u * math.sin(A) + v * math.cos(A), r, float(h), tuple(int(x) for x in c), int(g))
    def cay(u, v, r=None):
        r = r or g_.uniform(2.6, 4.2); x, y = Pq(u, v); q = int(r * s) + 1; X, Y = int(x), int(y)
        if X - q < 0 or Y - q < 0 or X + q >= N or Y + q >= N: return
        yy, xx = np.mgrid[-q:q + 1, -q:q + 1] / s; d = np.hypot(xx, yy) / r; b = np.clip(1 - d * d, 0, 1) ** .5; S = np.s_[Y - q:Y + q + 1, X - q:X + q + 1]; m = (d < 1) & (hb[S] < .1)
        hb[S][m] = (r * .9 + b * r * 1.5)[m]; gid[S][m] = 8; roof[S][m] = (np.array([50, 80, 42]) * g_.uniform(.8, 1.2) + (b[..., None] - .6) * 18).clip(0, 255)[m]; dm[S][m] = 255; _ghi('cay', u * math.cos(A) - v * math.sin(A), u * math.sin(A) + v * math.cos(A), float(r))
    def mbay(u, v, huong=90., k=1.):   # máy bay đỗ: thân, cánh, đuôi
        _ghi('maybay', u * math.cos(A) - v * math.sin(A), u * math.sin(A) + v * math.cos(A), huong + goc, k)
        a = math.radians(huong); ca, sa = math.cos(a), math.sin(a); f = lambda du, dv: (u + du * ca - dv * sa, v + du * sa + dv * ca)
        for du, dv, w, d, h in ((0, 0, 4.2 * k, 40 * k, 5.2), (0, 2 * k, 36 * k, 5 * k, 3.6), (0, -16 * k, 13 * k, 3 * k, 4.2), (0, -18 * k, 1.2, 5 * k, 9)):
            x, y = f(du, dv); o2 = Q(x, y, w, d) if abs(ca) > .7 else Q(x, y, d, w); o(hb, x, y, (w if abs(ca) > .7 else d), (d if abs(ca) > .7 else w), float(h)); o(roof, x, y, (w if abs(ca) > .7 else d), (d if abs(ca) > .7 else w), (238, 240, 244)); o(gid, x, y, (w if abs(ca) > .7 else d), (d if abs(ca) > .7 else w), 7)
    TRANG, KINH, NHUA, BT, CO = (238, 240, 242), (112, 150, 176), (62, 64, 68), (176, 176, 170), (98, 128, 70)
    if kieu == 'chc':   # đường cất hạ cánh số 2 + đường lăn nối
        L, W = 3000, 45
        mat(0, 0, L + 120, W + 40, (128, 126, 116)); mat(0, 0, L, W, NHUA)
        for x in np.arange(-L / 2 + 120, L / 2 - 120, 50): mat(x, 0, 30, .9, TRANG)
        mat(0, W / 2 - 1, L, .9, TRANG); mat(0, -W / 2 + 1, L, .9, TRANG)
        for e in (-1, 1):
            for y in np.linspace(-W / 2 + 4, W / 2 - 4, 8): mat(e * (L / 2 - 25), y, 30, 1.8, TRANG)
            for y in (-6, 6): mat(e * (L / 2 - 400), y, 45, 3.5, TRANG)
        mat(0, -150, L - 300, 23, NHUA)
        for x in np.arange(-L / 2 + 150, L / 2 - 150, 30): mat(x, -150, 15, .5, (232, 196, 60))
        for x in (-1300, -450, 450, 1300): mat(x, -75, 23, 150, NHUA); mat(x, -75 - 190, 23, 230, NHUA)
        return _ct_ra(col, roof, gid, hb, dm, s)
    if kieu == 'nhaga':   # nhà ga hành khách mở rộng: mái lượn sóng, 3 ngón đỗ, sân đỗ, máy bay, đài kiểm soát, bãi xe
        mat(0, 150, 900, 260, (184, 184, 178))
        for x in np.arange(-420, 421, 70): mat(x, 150, .6, 240, (232, 196, 60))
        u = np.arange(-300, 300, 2.)
        for x in u: khoi(x, -40, 2.2, 120, 20 + 7 * math.sin((x + 300) / 600 * 3 * math.pi) ** 2, (int(232 - 8 * math.cos(x / 9)), 236, 240), g=2)
        for x in (-220, 0, 220): khoi(x, 75, 34, 110, 11, (214, 218, 222), g=4); mat(x, 75, 60, 120, (170, 170, 164))
        for x in (-220, 0, 220):
            for e in (-1, 1):
                for y in (55, 105): mbay(x + e * 50, y, 0 if e < 0 else 180)
        for x in (-330, 330, -390, 390):
            for y in (165, 225): mbay(x, y, 90)
        thap(380, -20, 8, 52, (226, 230, 234), g=5); khoi(380, -20, 22, 22, 9, (200, 204, 208), g=5)
        mat(0, -130, 760, 22, NHUA); mat(0, -170, 700, 50, (150, 150, 146))
        for x in np.arange(-330, 331, 6):
            for y in (-160, -180):
                if g_.random() < .7: o(col, x, y, 2.2, 4.6, [(220, 220, 222), (40, 44, 52), (170, 40, 36), (60, 90, 150), (200, 200, 196)][g_.integers(5)])
        for x in np.arange(-370, 371, 14): cay(x, -198); cay(x, -110)
        return _ct_ra(col, roof, gid, hb, dm, s)
    if kieu in ('gahang', 'gakhach'):   # u dọc đường ray
        def ray(y, L):
            mat(0, y, L, 6, (122, 112, 100))
            for x in np.arange(-L / 2, L / 2, 2.4): o(col, x, y, .5, 3.4, (84, 70, 58))
            mat(0, y - .75, L, .22, (60, 60, 62)); mat(0, y + .75, L, .22, (60, 60, 62))
        if kieu == 'gakhach':
            for y in (-14, -4, 6, 16): ray(y, 700)
            for y in (-9, 11):
                mat(0, y, 380, 7, (196, 192, 184))
                for x in np.arange(-180, 181, 3): khoi(x, y, 2.6, 8.5, 7 + .8 * math.sin(x / 11), (226, 230, 234), g=5)
            for x in np.arange(-110, 110, 2.):
                khoi(x, 52, 2.2, 52, 16 + 6 * math.sin((x + 110) / 220 * math.pi), (int(236 - 10 * (abs(x) % 18 < 2)), 238, 240), g=2)
            mat(0, 100, 260, 46, (206, 198, 184)); mat(0, 135, 320, 18, NHUA); mat(0, 165, 300, 40, (150, 150, 146))
            for x in np.arange(-140, 141, 5):
                for y in (157, 173):
                    if g_.random() < .7: o(col, x, y, 2.2, 4.6, [(220, 220, 222), (40, 44, 52), (170, 40, 36), (60, 90, 150)][g_.integers(4)])
            for x in np.arange(-120, 121, 12): cay(x, 85); cay(x, 118)
            for x in (-60, 60): o(col, x, 100, 26, 20, (72, 134, 150))
        else:
            for y in np.arange(-24, 25, 8): ray(y, 900)
            mat(-40, 80, 640, 110, (156, 154, 148))
            for x in np.arange(-340, 260, 14):
                for y in np.arange(40, 122, 3.2):
                    if g_.random() < .82: khoi(x, y, 12, 2.5, 2.6 * g_.integers(1, 4), [(186, 64, 44), (40, 96, 160), (214, 160, 40), (70, 130, 90), (200, 200, 196), (120, 70, 60)][g_.integers(6)], g=4)
            for x in (-180, 60): khoi(x, 81, 3, 118, 22, (226, 180, 40), g=6)
            for x in (-80, 180): khoi(x, -70, 260, 46, 13, (150, 162, 174), g=3); mat(x, -105, 260, 22, (156, 154, 148))
            khoi(330, 60, 50, 30, 16, (220, 224, 228), g=5)
            for x in np.arange(-380, 380, 16): cay(x, 150); cay(x, -130)
        return _ct_ra(col, roof, gid, hb, dm, s)
    if kieu == 'cuango2':   # đô thị cửa ngõ phía Đông theo phối cảnh: hồ ở giữa, bờ hồ đi dạo, biệt thự theo đường bờ (Bắc, Đông), cao tầng (Đông Nam), trung tầng, golf (Tây Nam), hội nghị bờ Tây
        n1 = cv2.resize(cv2.GaussianBlur(g_.normal(0, 1, (N // 16, N // 16)).astype(np.float32), (0, 0), 2), (N, N))
        hm = np.zeros((N, N), np.uint8); cv2.fillPoly(hm, [np.round(np.array([px(*p) for p in ho]) * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        _ghi('nuoc', [tuple(map(float, p)) for p in ho]); golf and _ghi('golf', [tuple(map(float, p)) for p in golf])
        din = cv2.distanceTransform(hm, cv2.DIST_L2, 5) / s; rr = np.random.default_rng(hat + 7); L2 = lambda x, y: (x / N * 2 * R - R, R - y / N * 2 * R)
        yi, xi = np.unravel_index(int(np.argmax(din)), din.shape); ph = [(xi, yi)]
        for _ in range(400):
            y2, x2 = int(rr.integers(N)), int(rr.integers(N))
            if din[y2, x2] > .55 * din[yi, xi] and all(math.hypot(x2 - a, y2 - b) / s > 260 for a, b in ph): ph.append((x2, y2))
            if len(ph) >= 3: break
        for k_, (x2, y2) in enumerate(ph): _ghi('phun', *L2(x2, y2), 34. if k_ == 0 else 20.)
        nb = 0
        for _ in range(4000):
            y2, x2 = int(rr.integers(N)), int(rr.integers(N))
            if din[y2, x2] > 45 and all(math.hypot(x2 - a, y2 - b) / s > 70 for a, b in ph): _ghi('thuyen', *L2(x2, y2), float(rr.uniform(0, 360))); nb += 1
            if nb >= 16: break
        gmk = np.zeros((N, N), np.uint8)
        if golf: cv2.fillPoly(gmk, [np.round(np.array([px(*p) for p in golf]) * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        dl = cv2.distanceTransform(255 - hm, cv2.DIST_L2, 5) / s
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); X = xx / N * 2 * R - R; Y = R - yy / N * 2 * R
        hc = np.array(ho).mean(0); land = (pm > 0) & (hm == 0); gm = land & (gmk > 0)
        Vz = land & ~gm & ((Y > hc[1] + 80) | (X > hc[0] + 650)); Tz = land & ~gm & ~Vz & (X > hc[0] - 250); Mz = land & ~gm & ~Vz & ~Tz
        base = np.zeros((N, N, 3), np.float32); base[:] = (98, 116, 76); base += n1[..., None] * 4
        gc = np.zeros((N, N, 3), np.float32); gc[:] = (86, 128, 60); gc += n1[..., None] * np.array([6, 9, 4])
        col[:] = np.where(gm[..., None], gc, base).clip(0, 255).astype(np.uint8); dm[:] = np.where(land, 255, 0)
        sb = land & (dl < 32); col[sb] = (206, 198, 184)                     # bờ hồ đi dạo
        for lv, w_ in ((330, 13), (620, 11)): r_ = land & ~gm & (np.abs(dl - lv) < w_); col[r_] = (70, 74, 80); col[land & ~gm & (np.abs(dl - lv) < 2.5)] = (96, 140, 72)   # đại lộ vòng quanh hồ
        def duong_vien(lv, step):   # điểm cách đều trên đường đồng mức cách bờ lv mét
            cs, _ = cv2.findContours((dl < lv).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); out = []
            for c in cs:
                c = c[:, 0].astype(np.float32); L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))] / s
                for d in np.arange(0, L_[-1], step):
                    i = int(np.searchsorted(L_, d)); i = min(i, len(c) - 1); j = min(i + 3, len(c) - 1); a = math.degrees(math.atan2(-(c[j, 1] - c[max(0, i - 3), 1]), c[j, 0] - c[max(0, i - 3), 0]))
                    out.append((c[i, 0], c[i, 1], a))
            return out
        def o_px(x, y, w, d, h, c, a, g):   # khối xoay theo góc a (độ) tại điểm ảnh x, y
            q = cv2.boxPoints(((float(x), float(y)), (w * s, d * s), -a)); qi = np.round(q * 16).astype(np.int32)
            cv2.fillPoly(hb, [qi], float(h), cv2.LINE_8, 4); cv2.fillPoly(gid, [qi], int(g), cv2.LINE_8, 4); cv2.fillPoly(roof, [qi], c, cv2.LINE_AA, 4)
            q2 = cv2.boxPoints(((float(x), float(y)), ((w + 4) * s, (d + 4) * s), -a)); cv2.fillPoly(col, [np.round(q2 * 16).astype(np.int32)], (172, 168, 158), cv2.LINE_AA, 4); _ghi('hop', x / N * 2 * R - R, R - y / N * 2 * R, w, d, float(h), a, tuple(int(z) for z in c), int(g))
        def cayp(x, y, r=None):
            r = r or g_.uniform(2.8, 4.4); q = int(r * s) + 1; X0, Y0 = int(x), int(y)
            if X0 - q < 0 or Y0 - q < 0 or X0 + q >= N or Y0 + q >= N: return
            yy2, xx2 = np.mgrid[-q:q + 1, -q:q + 1] / s; d = np.hypot(xx2, yy2) / r; bb = np.clip(1 - d * d, 0, 1) ** .5; S_ = np.s_[Y0 - q:Y0 + q + 1, X0 - q:X0 + q + 1]; m = (d < 1) & (hb[S_] < .1) & (hm[S_] == 0)
            hb[S_][m] = (r * .9 + bb * r * 1.5)[m]; gid[S_][m] = 8; roof[S_][m] = (np.array([46, 78, 40]) * g_.uniform(.8, 1.2) + (bb[..., None] - .6) * 18).clip(0, 255)[m]; _ghi('cay', x / N * 2 * R - R, R - y / N * 2 * R, float(r))
        for x, y, a in duong_vien(16, 13): cayp(x, y)          # hàng cây bờ hồ
        gof = lambda x, y: 1 + min(6, int(dl[int(y), int(x)] / 110))
        ok_ = lambda x, y, Z: 0 <= int(x) < N and 0 <= int(y) < N and Z[int(y), int(x)]
        MAI = [(186, 98, 68), (172, 84, 58), (198, 122, 82), (160, 92, 70)]
        for lv in (62, 98, 134, 170, 206, 242, 278):            # biệt thự xếp theo đường bờ hồ
            for x, y, a in duong_vien(lv, 19):
                if ok_(x, y, Vz): o_px(x, y, 15, 12, 8 + g_.uniform(0, 2.5), MAI[g_.integers(4)], a, gof(x, y)); cayp(x + g_.uniform(-12, 12) * s, y + g_.uniform(-12, 12) * s)
        for lv in (80, 116, 152, 188, 224, 260): 
            r_ = Vz & (np.abs(dl - lv) < 3.2); col[r_] = (92, 96, 100)
        for x0 in np.arange(-R, R, 88):                          # cao tầng Đông Nam: tháp + khối đế, cao dần về phía hồ
            for y0 in np.arange(-R, R, 88):
                x, y = px(x0, y0)
                if not ok_(x, y, Tz) or dl[int(y), int(x)] < 45 or dl[int(y), int(x)] > 640: continue
                h = (70 + 70 * max(0, 1 - dl[int(y), int(x)] / 520)) * g_.uniform(.75, 1.15)
                o_px(x, y + 10 * s, 52, 38, 12, (200, 202, 204), 0, gof(x, y)); o_px(x - 8 * s, y - 6 * s, 24, 24, h, [(214, 218, 222), (190, 200, 210), (224, 218, 206)][g_.integers(3)], 0, gof(x, y))
                if g_.random() < .5: o_px(x + 20 * s, y - 14 * s, 18, 18, h * .7, (206, 210, 214), 0, gof(x, y))
                for k_ in range(4): cayp(x + g_.uniform(-40, 40) * s, y + g_.uniform(-40, 40) * s)
        for x0 in np.arange(-R, R, 64):                          # trung tầng còn lại
            for y0 in np.arange(-R, R, 64):
                x, y = px(x0, y0)
                if not ok_(x, y, Mz) or dl[int(y), int(x)] < 45: continue
                if g_.random() < .18:
                    for k_ in range(8): cayp(x + g_.uniform(-26, 26) * s, y + g_.uniform(-26, 26) * s)
                    continue
                for dx, dy in ((-14, -12), (14, -12), (-14, 12), (14, 12)): o_px(x + dx * s, y + dy * s, 20, 15, g_.choice([12, 15, 18, 22]), [(210, 204, 194), (196, 110, 80), (204, 200, 190)][g_.integers(3)], 0, gof(x, y))
        # sân golf theo phối cảnh: 18 đường lăn bóng uốn lượn có sọc cắt cỏ, green, bẫy cát trắng, hồ nước, dải cây dày giữa các lỗ
        if golf:
            ys_, xs_ = np.nonzero(gm[::8, ::8]); rough = np.zeros((N, N, 3), np.float32); rough[:] = (66, 84, 50); rough += n1[..., None] * np.array([5, 8, 4])
            col[gm] = rough[gm].clip(0, 255).astype(np.uint8)
            fw = np.zeros((N, N), np.uint8); gr = np.zeros((N, N), np.uint8); sand = np.zeros((N, N), np.uint8); aoh = np.zeros((N, N), np.uint8)
            dinh = []
            for _ in range(18):
                for _t in range(30):
                    i = g_.integers(len(xs_)); x, y = float(xs_[i] * 8), float(ys_[i] * 8)
                    if all(math.hypot(x - a_, y - b_) / s > 170 for a_, b_ in dinh): break
                dinh.append((x, y)); ang = g_.uniform(0, 2 * math.pi); cong = g_.uniform(-.5, .5); L_ = g_.uniform(300, 430); w_ = g_.uniform(20, 26)
                pts = []
                for k_ in range(7):
                    u = k_ / 6; a2 = ang + cong * u; x2 = x + math.cos(a2) * L_ * u * s; y2 = y + math.sin(a2) * L_ * u * s
                    if not (0 <= int(x2) < N and 0 <= int(y2) < N) or not gm[int(y2), int(x2)]: break
                    pts.append((x2, y2))
                if len(pts) < 3: continue
                for (x1, y1), (x2, y2) in zip(pts[:-1], pts[1:]):
                    cv2.line(fw, (int(x1 * 16), int(y1 * 16)), (int(x2 * 16), int(y2 * 16)), 255, int(w_ * 2 * s), cv2.LINE_AA, 4)
                    _ghi('elip', 'fair', *L2((x1 + x2) / 2, (y1 + y2) / 2), math.hypot(x2 - x1, y2 - y1) / s / 2 + w_, w_, -math.degrees(math.atan2(y2 - y1, x2 - x1)))
                gx, gy = pts[-1]; cv2.circle(gr, (int(gx * 16), int(gy * 16)), int(15 * s * 16), 255, -1, cv2.LINE_AA, 4); _ghi('elip', 'green', *L2(gx, gy), 15., 15., 0.)
                tx_, ty_ = pts[0]; cv2.circle(gr, (int(tx_ * 16), int(ty_ * 16)), int(7 * s * 16), 255, -1, cv2.LINE_AA, 4)
                for k_ in range(3):
                    aa = g_.uniform(0, 2 * math.pi); bx_, by_ = gx + math.cos(aa) * 21 * s, gy + math.sin(aa) * 21 * s; br_ = g_.uniform(5, 8)
                    cv2.ellipse(sand, (int(bx_ * 16), int(by_ * 16)), (int(br_ * s * 16), int(br_ * .7 * s * 16)), math.degrees(aa), 0, 360, 255, -1, cv2.LINE_AA, 4); _ghi('elip', 'cat', *L2(bx_, by_), br_, br_ * .7, -math.degrees(aa))
                xm, ym = pts[len(pts) // 2]; aa = ang + math.pi / 2; bx_, by_ = xm + math.cos(aa) * (w_ + 6) * s, ym + math.sin(aa) * (w_ + 6) * s
                cv2.ellipse(sand, (int(bx_ * 16), int(by_ * 16)), (int(11 * s * 16), int(6 * s * 16)), math.degrees(ang), 0, 360, 255, -1, cv2.LINE_AA, 4); _ghi('elip', 'cat', *L2(bx_, by_), 11., 6., -math.degrees(ang))
            for _ in range(7):
                i = g_.integers(len(xs_)); ea, eb, eg = g_.uniform(45, 85), g_.uniform(28, 45), g_.uniform(0, 180)
                cv2.ellipse(aoh, (int(xs_[i] * 8 * 16), int(ys_[i] * 8 * 16)), (int(ea * s * 16), int(eb * s * 16)), eg, 0, 360, 255, -1, cv2.LINE_AA, 4); _ghi('elip', 'ao', *L2(xs_[i] * 8, ys_[i] * 8), ea, eb, -eg)
            fw &= gm.astype(np.uint8) * 255; gr &= gm.astype(np.uint8) * 255; sand &= gm.astype(np.uint8) * 255; aoh &= gm.astype(np.uint8) * 255
            soc = ((np.floor((X * .6 + Y * .8) / 9) % 2) * 2 - 1)[..., None]   # sọc cắt cỏ
            mf = (fw / 255.)[..., None]; mg = (gr / 255.)[..., None]; ms = (sand / 255.)[..., None]; ma = (aoh / 255.)[..., None]
            c_ = col.astype(np.float32)
            c_ = c_ * (1 - mf) + (np.array([104, 132, 78]) + soc * 6 + n1[..., None] * 3) * mf
            c_ = c_ * (1 - mg) + np.array([124, 154, 94]) * mg
            c_ = c_ * (1 - ms) + np.array([214, 204, 176]) * ms
            ven = (cv2.GaussianBlur(aoh, (0, 0), 2.5) / 255.)[..., None]; c_ = c_ * (1 - ven * .6) + np.array([168, 170, 140]) * ven * .6
            c_ = c_ * (1 - ma) + np.array([38, 72, 78]) * ma
            col[:] = c_.clip(0, 255).astype(np.uint8)
            xa = (fw > 0) | (gr > 0) | (sand > 0) | (aoh > 0); xa = cv2.dilate(xa.astype(np.uint8), np.ones((int(6 * s) | 1, int(6 * s) | 1), np.uint8)) > 0
            ys2, xs2 = np.nonzero(gm[::4, ::4] & ~xa[::4, ::4])
            for _ in range(5200):   # dải cây dày giữa các lỗ
                i = g_.integers(len(xs2)); cayp(xs2[i] * 4 + g_.uniform(-2, 2), ys2[i] * 4 + g_.uniform(-2, 2), g_.uniform(3.2, 5.2))
        # trung tâm hội nghị MICE: mái vòm trắng sát bờ Tây của hồ
        hp = np.array([px(*p) for p in ho]); w_i = int(np.argmin(hp[:, 0])); wx, wy = hp[w_i]; mx, my = wx - 170 * s, wy
        cv2.circle(col, (int(mx * 16), int(my * 16)), int(110 * s * 16), (210, 202, 188), -1, cv2.LINE_AA, 4)
        for r_, h_ in ((72, 28), (36, 17)):
            q = int(r_ * s) + 2; X0, Y0 = int(mx + (0 if r_ > 50 else 60 * s)), int(my - (0 if r_ > 50 else 50 * s)); yy2, xx2 = np.mgrid[-q:q + 1, -q:q + 1] / s; d = np.hypot(xx2, yy2) / r_; S_ = np.s_[Y0 - q:Y0 + q + 1, X0 - q:X0 + q + 1]; m = d < 1
            _ghi('vom', X0 / N * 2 * R - R, R - Y0 / N * 2 * R, float(r_), float(h_)); hb[S_][m] = (h_ * np.sqrt(np.clip(1 - d * d, 0, 1)) + 6)[m]; gid[S_][m] = 1; roof[S_][m] = (np.array([240, 242, 246]) - d[..., None] * 34).clip(0, 255)[m]
        hb[~land] = 0; col = np.asarray(col)
        return _ct_ra(col, roof, gid, hb, dm, s)
    if kieu == 'cuango':   # đô thị cửa ngõ phía Đông: lưới đô thị cao tầng (Đông), sân golf + hồ nhỏ (Tây), trung tâm hội nghị mái vòm bên hồ
        c4, r4, hb, ao = _khu(poly, R, goc, hat); col = np.ascontiguousarray(c4[..., :3]); al = c4[..., 3].copy(); roof = np.ascontiguousarray(r4[..., :3]); gid = np.ascontiguousarray(r4[..., 3])
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); X = xx / N * 2 * R - R; Y = R - yy / N * 2 * R; U = X * math.cos(A) + Y * math.sin(A); Vv = -X * math.sin(A) + Y * math.cos(A)
        gm = (U < -180 + 60 * np.sin(Vv / 230)) & (al > 0)   # nửa Tây thành sân golf
        n1 = cv2.resize(cv2.GaussianBlur(g_.normal(0, 1, (N // 16, N // 16)).astype(np.float32), (0, 0), 2), (N, N))
        gc = np.zeros_like(col); gc[:] = (70, 100, 50); gc = (gc.astype(np.float32) + n1[..., None] * np.array([6, 9, 4])).clip(0, 255).astype(np.uint8)
        for i in range(14):
            u0, v0 = g_.uniform(-1300, -250), g_.uniform(-350, 750); x, y = Pq(u0, v0)
            cv2.ellipse(gc, (int(x), int(y)), (int(g_.uniform(110, 170) * s), int(g_.uniform(18, 26) * s)), g_.uniform(0, 180), 0, 360, (118, 160, 80), -1, cv2.LINE_AA)
            for k_ in range(2): x2, y2 = Pq(u0 + g_.uniform(-60, 60), v0 + g_.uniform(-20, 20)); cv2.circle(gc, (int(x2), int(y2)), int(g_.uniform(5, 9) * s), (222, 210, 170), -1, cv2.LINE_AA)
        for u0, v0, a_, b_ in ((-700, 120, 80, 45), (-1000, 420, 55, 32), (-450, -60, 50, 28), (-850, -150, 45, 30)):
            x, y = Pq(u0, v0); cv2.ellipse(gc, (int(x), int(y)), (int(a_ * s), int(b_ * s)), g_.uniform(0, 180), 0, 360, (54, 108, 124), -1, cv2.LINE_AA)
        col[gm] = gc[gm]; hb[gm] = 0; gid[gm] = 0
        def cay2(u, v):
            r = g_.uniform(3, 4.6); x, y = Pq(u, v); q = int(r * s) + 1; X0, Y0 = int(x), int(y)
            if X0 - q < 0 or Y0 - q < 0 or X0 + q >= N or Y0 + q >= N or not gm[Y0, X0]: return
            if (gc[Y0, X0].astype(int) - (118, 160, 80)).__abs__().sum() < 30 or gc[Y0, X0][2] > 110: return
            yy2, xx2 = np.mgrid[-q:q + 1, -q:q + 1] / s; d = np.hypot(xx2, yy2) / r; bb = np.clip(1 - d * d, 0, 1) ** .5; S = np.s_[Y0 - q:Y0 + q + 1, X0 - q:X0 + q + 1]; m = d < 1
            hb[S][m] = (r * .9 + bb * r * 1.5)[m]; gid[S][m] = 8; roof[S][m] = (np.array([46, 76, 40]) * g_.uniform(.8, 1.2) + (bb[..., None] - .6) * 18).clip(0, 255)[m]
        for _ in range(2600): cay2(g_.uniform(-1400, -150), g_.uniform(-500, 900))
        x, y = Pq(-480, 560); 
        # trung tâm hội nghị MICE: mái vòm trắng phía hồ (góc Đông Bắc)
        def vom(u, v, r, h):
            x, y = Pq(u, v); q = int(r * s) + 2; X0, Y0 = int(x), int(y); yy2, xx2 = np.mgrid[-q:q + 1, -q:q + 1] / s; d = np.hypot(xx2, yy2) / r; S = np.s_[Y0 - q:Y0 + q + 1, X0 - q:X0 + q + 1]; m = d < 1
            hb[S][m] = np.maximum(hb[S][m], (h * np.sqrt(np.clip(1 - d * d, 0, 1)) + 6)[m]); gid[S][m] = 2; roof[S][m] = (np.array([238, 240, 244]) - (d[..., None] * 30)).clip(0, 255)[m]
            cv2.circle(col, (X0 * 16 + 8, Y0 * 16 + 8), int((r + 30) * s * 16), (206, 198, 186), -1, cv2.LINE_AA, 4)
        vom(820, 820, 70, 26); vom(700, 880, 34, 16)
        ao = cv2.GaussianBlur(np.minimum(hb, 20), (0, 0), max(1., 2.7 * s)); ao = np.clip(ao / 13 * 255, 0, 255).astype(np.uint8)
        return np.dstack([col, al]), np.dstack([roof, gid]), hb, ao
    raise SystemExit('✖ kiểu công trình lạ: ' + str(kieu))

def _sodo(F, k):
    """kiểu 'sodo' (28/12/2026): khối nhà dựng thẳng từ sơ đồ mặt bằng đã khớp toạ độ. khoi = npz h (cao, m) · g (nhóm 1–8 mọc theo k['nt']) · m (vật liệu tường) · r (màu mái), khung wm/z như banve. Mặt bằng đen = không tô, chỉ san nền; màu do banve phủ"""
    N = 3072; q = np.load(k['khoi']); h0, w0 = q['h'].shape; X0, Y0, X1, Y1 = k['wm']; f = 2 ** (k['z'] - 14); g = ((np.arange(N) + .5) / N * 2 - 1) * k['R']
    px = (((k['tam'][0] + g) / F.mpp + F.w0[0]) * f - X0) / (X1 - X0) * w0 - .5; py = ((-(k['tam'][1] - g) / F.mpp + F.w0[1]) * f - Y0) / (Y1 - Y0) * h0 - .5
    mx, my = np.meshgrid(px.astype(np.float32), py.astype(np.float32)); rm = lambda a: cv2.remap(a, mx, my, cv2.INTER_NEAREST, borderValue=0); hb, gid, m, roof = rm(q['h']), rm(q['g']), rm(q['m']), rm(q['r'])
    s = N / (2 * k['R']); pm = np.zeros((N, N), np.uint8); cv2.fillPoly(pm, [np.round(np.array([((x / k['R'] + 1) * N / 2, (1 - y / k['R']) * N / 2) for x, y in k['poly']])).astype(np.int32)], 255); al = cv2.GaussianBlur(cv2.dilate(pm, np.ones((int(3 * s) | 1,) * 2, np.uint8)), (0, 0), max(1.5, .8 * s))
    m = m.astype(np.uint8); ao = np.clip(cv2.GaussianBlur(np.minimum(hb, 20), (0, 0), max(1., 2.7 * s)) / 13 * 255, 0, 255).astype(np.uint8)
    return np.dstack([np.zeros((N, N, 3), np.uint8), al]), np.dstack([roof, gid]), hb, ao, m

def _ct_ra(col, roof, gid, hb, dm, s):
    al = cv2.GaussianBlur(dm, (0, 0), 1.2); ao = cv2.GaussianBlur(np.minimum(hb, 20), (0, 0), max(1., 2.7 * s)); ao = np.clip(ao / 13 * 255, 0, 255).astype(np.uint8)
    return np.dstack([col, al]), np.dstack([roof, gid]), hb, ao

# ---------- chữ, biển ----------
def _font(c): from PIL import ImageFont; return ImageFont.truetype(os.path.join(P().ENGINE, 'assets', 'fonts', 'BeVietnamPro-ExtraBold.ttf'), c)
def _the(chu, nen, vien, co=34, kieu='bien'):   # thẻ chữ → RGBA (khung 1080), vẽ 1 lần
    from PIL import Image, ImageDraw, ImageFilter
    f = _font(co); w = int(f.getlength(chu)); pw, ph = (22, 13) if kieu != 'vung' else (22, 11); bw, bh = w + pw * 2, int(co * 1.12) + ph * 2; m = 16; im = Image.new('RGBA', (bw + 2 * m, bh + 2 * m)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((m, m, m + bw, m + bh), 13, vien + (255,)); d.rounded_rectangle((m + 4, m + 4, m + bw - 4, m + bh - 4), 10, nen); d.text((m + bw / 2, m + bh / 2), chu, (255, 255, 255, 255), f, 'mm')
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda q: int(q * .55))); sh.alpha_composite(im); return np.asarray(sh)[..., [2, 1, 0, 3]].copy()
def _icon(svg):   # ghim biểu tượng: tròn vàng + icon tối, khớp thẻ chữ bên trái
    import cairosvg, io
    from PIL import Image, ImageDraw, ImageFilter
    D = 66; m = 16; im = Image.new('RGBA', (D + 2 * m, D + 2 * m)); d = ImageDraw.Draw(im)
    d.ellipse((m, m, m + D, m + D), (255, 250, 236, 255)); d.ellipse((m + 4, m + 4, m + D - 4, m + D - 4), (246, 196, 82, 255)); d.ellipse((m + 8, m + 8, m + D - 8, m + D - 20), (252, 218, 128, 255))
    d.ellipse((m + 4, m + 4, m + D - 4, m + D - 4), outline=(214, 150, 40, 255), width=2)
    ic = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=('<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#2A1C06" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + svg + '</svg>').encode()))).convert('RGBA')
    im.alpha_composite(ic, (m + (D - 36) // 2, m + (D - 36) // 2))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda q: int(q * .6))); sh.alpha_composite(im); return np.asarray(sh)[..., [2, 1, 0, 3]].copy()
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
    def __init__(s, dur, C, routes, phanvung, pins, dothi, banve=None):
        s.BV = banve; v = P(); s.dur = dur; s.C = C; lo = [p[0] for p in C[-1]['ll']]; la = [p[1] for p in C[-1]['ll']]; s.c0 = ((min(lo) + max(lo)) / 2, (min(la) + max(la)) / 2)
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
        if getattr(s, 'LOPCO', None): L = [(float(h), (float(a), float(b))) for h, (a, b) in s.LOPCO]   # giữ nguyên các lớp cũ → dùng lại khung thô đã dựng
        os.environ.get('LOP_DUMP') and json.dump([(float(h), [float(q) for q in c]) for h, c in L], open(os.environ['LOP_DUMP'], 'w'))
        print(f'  · P.flycam: {len(L)} lớp ảnh vệ tinh', flush=True)
        if len(L) > 19: sys.exit('✖ P.flycam: quá nhiều nơi cách xa nhau trong 1 cú bay → bớt chặng hoặc tách 2 cú')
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
        s.tao_vung(); s.ALP = []; zd = []
        for n, q in enumerate(s.V): q['m'].tofile(os.path.join(jd, f'v{n}.bin')); hh, ww = q['m'].shape; c = [(x / 255) ** 2.2 for x in q['mau']]; zd.append(' '.join(f'{x:.5g}' for x in (*q['b'], ww, hh, int(q['ngoai']), *c, *q['c'], q['R'])))
        kd = []
        global _REC; s.BLK = []
        for n, k in enumerate(khu):
            _REC = []
            c, r, hb, ao, *vl_ = (_sodo(s, k) if k.get('kieu') == 'sodo' else __import__('khudothi').ve(k, _ghi) if k.get('kieu') == 'nutgiao' else _ct(k['kieu'], k['poly'], k['R'], k['goc'], k['hat'], k.get('ho'), k.get('golf')) if k.get('kieu') in CT_KIEU else _khu(k['poly'], k['R'], k['goc'], k['hat'], k.get('kieu'))); [x.tofile(os.path.join(jd, f'k{n}{t}.bin')) for x, t in ((c, 'c'), (r, 'r'), (hb, 'h'), (ao, 'a'), (vl_[0] if vl_ else np.zeros(hb.shape[:2], np.uint8), 'm'))]
            s.ALP.append(cv2.resize(c[..., 3], (512, 512), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)
            g = np.linspace(-1, 1, 256); X, Y = np.meshgrid(k['tam'][0] + g * k['R'], k['tam'][1] - g * k['R']); z = cv2.GaussianBlur(s.cao(X, Y).astype(np.float32), (0, 0), 26); z.tofile(os.path.join(jd, f'k{n}z.bin')); s.BLK.append({'ten': k['ten'], 'tam': k['tam'], 'R': k['R'], 't': k['t'], 'kieu': k.get('kieu'), 'kz': z, 'vat': _REC}); _REC = None; kd.append(f"{k['tam'][0]:.2f} {k['tam'][1]:.2f} {k['R']:.2f} 3072 256")
        for nb, b in enumerate(s.BV or []):   # bản vẽ quy hoạch đã khớp toạ độ (RGBA, khung Web Mercator z15) phủ lên mặt đất
            im = cv2.imread(b['anh'], cv2.IMREAD_UNCHANGED); im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA); X0, Y0, X1, Y1 = b['wm']; k = 2 ** (b.get('z', 15) - 14)
            lx = lambda X: (X / k - s.w0[0]) * s.mpp; ly = lambda Y: -(Y / k - s.w0[1]) * s.mpp; x0, x1, y0, y1 = lx(X0), lx(X1), ly(Y1), ly(Y0); hh, ww = im.shape[:2]
            al = im[..., 3] > 8; ys, xs = np.nonzero(al); cx, cy = x0 + (xs.mean() + .5) / ww * (x1 - x0), y1 - (ys.mean() + .5) / hh * (y1 - y0); R = float(np.max(np.hypot(x0 + xs[::7] / ww * (x1 - x0) - cx, y1 - ys[::7] / hh * (y1 - y0) - cy)))
            im.tofile(os.path.join(jd, f'b{nb}.bin')); open(os.path.join(jd, 'banve.txt'), 'a' if nb else 'w').write(f'{x0:.3f} {y0:.3f} {x1:.3f} {y1:.3f} {ww} {hh} {cx:.3f} {cy:.3f} {R:.3f}\n')
        _may_troi(jd); s.FS = 9 + 2 * len(s.V) + 9 * len(khu) + 1; s.N = int(math.ceil(s.dur * 30)) + 1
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
        for ten, ps, mau, t, ngoai, cat, *het in [('', [[s.xy(q) for q in r] for r in c['R']], (255, 194, 58), c['t_ve'], 1, 0) for c in xa] + [(lb, [[s.xy(q) for q in r] for r in R], MAU.get(m, m), t, 0, 1, *h) for lb, R, m, t, *h in s.Pv]:
            q = np.concatenate([np.array(p) for p in ps]); x0, y0 = q.min(0); x1, y1 = q.max(0); d = max(x1 - x0, y1 - y0) * .05; b = [x0 - d, y0 - d, x1 + d, y1 + d]; k = 1500 / max(b[2] - b[0], b[3] - b[1]); w, h = max(8, int((b[2] - b[0]) * k)), max(8, int((b[3] - b[1]) * k)); m = rast(ps, b, w, h)
            if cat:   # phân vùng: cắt theo ranh xã nhỏ nhất chứa tâm của nó
                tong = m.sum(); bao = [c for c in xa if c['loai'] == 'xa']
                if bao:
                    mm = [m & rast([[s.xy(z) for z in r] for r in c['R']], b, w, h) for c in bao]; j = int(np.argmax([x.sum() for x in mm]))
                    if mm[j].sum() < .02 * tong: print(f'  ⚠ phân vùng "{ten}" nằm NGOÀI ranh {bao[j]["ten0"]} → đã bỏ, kiểm tra lại toạ độ'); continue
                    if mm[j].sum() < .6 * tong: print(f'  ⚠ phân vùng "{ten}" chỉ {100 * mm[j].sum() / tong:.0f}% nằm trong ranh {bao[j]["ten0"]} — kiểm tra lại toạ độ')
                    m = mm[j]
            D = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5); iy, ix = np.unravel_index(int(D.argmax()), D.shape); c = (b[0] + (ix + .5) / w * (b[2] - b[0]), b[3] - (iy + .5) / h * (b[3] - b[1])); sd = np.clip(127.5 + (D - cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)) * 127.5 / 26, 0, 255).astype(np.uint8)
            s.V.append({'ten': ten, 'het': het[0] if het else None, 'b': b, 'm': sd, 'mau': mau, 't': t, 'ngoai': bool(ngoai), 'c': c, 'R': max(math.dist(c, z) for z in q[::5])})
        if len(s.V) > 20: sys.exit('✖ P.flycam: tối đa 20 ranh + phân vùng trong 1 cú bay')
    # ---- máy quay: mỗi chặng là 1 trạng thái TRÔI CHẬM mãi (tiến + xoay); giữa 2 chặng pha mượt → không bao giờ khựng
    def may_quay(s):
        for n, c in enumerate(s.C):
            to = c['rong']; c['ex'] = getattr(s, 'EX', None) or round(float(np.clip(1.1 + .42 * math.log2(max(1, to / 1500)), 1.1, 2.6)), 2); yaw = c.get('huong', [0, 14, -12, 18, -10][n % 5]); pit = c.get('nghieng', 62 if c['loai'] == 'tinh' else 52 if to > 6000 else 40 if to > 1800 else 28)
            if c.get('d'): c['v'] = np.array([*c['tam'], math.log(c['d']), yaw, pit, c['ex'], c.get('nang', 0.)]); continue   # máy đặt thẳng: khoảng cách d mét, nhìn vào tam, nâng điểm nhìn 'nang' mét (khu nằm thấp xuống trong khung)
            fit = c.get('fit') or ([600, 450, 520, 360] if c['loai'] in ('xa', 'tinh', 'tuyen') else [620, 560, 540, 360]); T = np.array([*c['tam'], 0.]); d = to * 1.8
            q = np.c_[c['q'], s.cao(c['q'][:, 0], c['q'][:, 1]) * c['ex']]
            for _ in range(40):
                T[2] = s.cao(T[0], T[1]) * c['ex']; cam = s._dat(T, d, yaw, pit); x, y, z = s._chieu(cam, q, 720); a = [x.min(), y.min(), x.max(), y.max()]; k = max((a[2] - a[0]) / fit[0], (a[3] - a[1]) / fit[1])
                g = math.radians(yaw); dx, dy = ((a[0] + a[2]) / 2 - fit[3]) / (FOC * 720) * d, -((a[1] + a[3]) / 2 - fit[2]) / (FOC * 720) * d / math.sin(math.radians(pit)); T[0] += .7 * (dx * math.cos(g) + dy * math.sin(g)); T[1] += .7 * (-dx * math.sin(g) + dy * math.cos(g)); d *= k ** .8
            c['v'] = np.array([T[0], T[1], math.log(d), yaw, pit, c['ex'], 0.])
        s.C[0]['di'] = 0.
        for n in range(1, len(s.C)):
            a, c = s.C[n - 1], s.C[n]; xa = np.hypot(*(a['v'][:2] - c['v'][:2])) / math.exp(max(a['v'][2], c['v'][2])); can = float(np.clip(1.7 + .5 * abs(a['v'][2] - c['v'][2]) / math.log(2) + .9 * xa, 2., 4.8)); lau = c.get('bay') or min(can, c['t'] - (a['t'] if n > 1 else .4) - .3)
            c['di'] = c['t'] - lau
            if lau < can * .55: print(f'  ⚠ P.flycam: bay tới "{c["ten0"] or n + 1}" chỉ có {lau:.1f} s (nên ≥ {can * .7:.1f} s) → lao quá nhanh, giãn mốc giây')
    def _troi(s, n, t):
        c = s.C[n]; v = c['v'].copy(); u = t - (c['t'] if n else 0); gan = c['rong'] < 4000; v[3] += c.get('xoay', 2.6 if gan else 1.4) * u; v[2] -= c.get('tien', .020 if gan else .010) * u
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
        v = s.trang_thai(t); T = np.array([v[0], v[1], float(s.cao(v[0], v[1])) * v[5] + v[6]]); d = math.exp(v[2]); c = s._dat(T, d, v[3], v[4]); san = float(s.cao(c[0][0], c[0][1])) * v[5] + max(25., d * .12); c[0][2] = max(c[0][2], san); return c, v[5], d
    def ghi_cam(s, jd, khu):
        o = np.zeros((s.N, s.FS), np.float32)
        for i in range(s.N):
            t = s.KT[i] / 30; c, ex, d = s.cam(t); r = [*c[0], *c[1], SH, ex, t * .012]
            for q in s.V:
                if q['ngoai']: r += [1.1, float(SS((t - q['t']) / .9)) * float(SS((d / q['R'] - .10) / .55))]
                else: r += [float(E3((t - q['t']) / 1.5)) * 1.08, float(cl((t - q['t']) / .3)) * (1 - float(SS((t - q['het']) / .6)) if q.get('het') is not None else 1)]
            bl = 1 - max([float(SS((t - x + .45) / .45)) * (1 - float(SS((t - y) / .45))) for x, y in getattr(s, 'BLC', [])], default=0.)   # trong cửa Blender: nhà do Blender dựng, máy dò tia chỉ giữ mặt bằng
            for k in khu: u = t - k['t']; r += [float(SS((u + .5) / .7))] + ([max(0., nay(t - q, .95)) * (bl if k.get('bl') else 1.) for q in k['nt']] if k.get('nt') else [max(0., nay(u - .12 * g, .8)) * bl for g in range(7)] + [max(0., nay(u - .25, .9)) * bl])
            o[i] = r + [.8 * float(SS((d - 2500) / 9000))]
        o.tofile(os.path.join(jd, 'cam.bin'))
        if s.BV:   # mỗi khung × mỗi bản vẽ: độ phủ, bán kính lan (0→1.16 của R), sáng mép lan
            q = np.zeros((s.N, len(s.BV), 3), np.float32)
            for i in range(s.N):
                t = s.KT[i] / 30
                for nb, b in enumerate(s.BV):
                    for h0, h1, t0, t1 in b['lan']:
                        if t < h0 - .05 or t > t1 + .05: continue
                        q[i, nb] = [float(SS((t - h0) / .35)) * (1 - float(SS((t - t0) / (t1 - t0)))), 1.16 * float(E3((t - h0) / (h1 - h0))), b.get('vien', 1.)]
            q.tofile(os.path.join(jd, 'bv.bin'))
    # ---- lớp nét vẽ: ranh vàng kim có vệt sáng chạy, tuyến, biển số, ghim, nhãn
    def chuan_bi_net(s, khu):
        def deu(p, n, kin):
            p = np.array(p, float); p = np.vstack([p, p[:1]]) if kin else p; d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = np.linspace(0, d[-1], n); x, y = np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1]); return np.c_[x, y, s.cao(x, y)]
        s.RN = [(deu([s.xy(q) for q in r], int(np.clip(len(r) * 6, 500, 2400)), True), c) for c in s.R_ for r in c['R']]
        s.TY = []
        for lb, ln, t, kw in s.Rt: p = deu([s.xy(q) for q in ln], int(np.clip(len(ln) * 4, 400, 2000)), False); w = kw.get('tai'); g = _mau_bien(lb); s.TY.append({'p': p, 't': t, 'bl': kw.get('bl'), 'du': kw.get('du'), 'mau': tuple(kw.get('mau') or (232, 44, 30)), 'rong': kw.get('rong', 8), 'lan': kw.get('lan'), 'het': kw.get('het'), 'nhan': kw.get('nhan'), 'tai': None if not w else int(np.argmin(np.hypot(*(p[:, :2] - s.xy(w)).T))), 'sp': _the(lb, g + (255,), (250, 250, 248), 36) if lb else None})
        s.NH = []
        for q in s.V:
            if q['ten']: s.NH.append({'at': (*q['c'], float(s.cao(*q['c']))), 't': q['t'] + .25, 'het': q.get('het'), 'sp': _the(q['ten'], (12, 11, 10, 222), q['mau'], 30, 'vung'), 'R': q['R'], 'cot': 0})
        for lb, p, t, *het in s.Pn:
            m_ = re.match(r'\^(-?\d+),(-?\d+)\|', lb); lb = lb[m_.end():] if m_ else lb   # '^cao,ngang|NHÃN' = nhãn đặt lệch, có dây dẫn (các nơi sát nhau)
            x, y = s.xy(p); ic = lb.startswith('<'); s.NH.append({'at': (x, y, float(s.cao(x, y))), 't': t, 'het': het[0] if het else None, 'sp': _icon(lb) if ic else _the(lb, (8, 12, 16, 214), (255, 255, 255), 29), 'R': None, 'cot': int(m_[1]) if m_ else 40 if ic else 54, 'dx': int(m_[2]) if m_ else 0, 'ghim': 1, 'icon': ic})
        for k in khu:
            if k['ten']: s.NH.append({'at': (*k['tam'], float(s.cao(*k['tam'])) + 24), 't': k['t'] + .5, 'het': k.get('het'), 'sp': _the(k['ten'], (12, 11, 10, 222), (255, 210, 122), 32), 'R': None, 'cot': 120})
    BLD = None; BLC = []
    def ghep_bl(s, g, t):   # lớp Blender (RGBA, bóng đổ đã nằm trong) ghép dưới nét vẽ, mờ vào/ra ở mép mỗi cửa
        if not s.BLD: return g
        f = os.path.join(s.BLD, f'{getattr(s, "IK", int(round(t * 30))):04d}.png'); fa = max([float(SS((t - x + .45) / .45)) * (1 - float(SS((t - y) / .45))) for x, y in s.BLC], default=0.)
        if fa <= .01 or not os.path.exists(f): return g
        b = cv2.imread(f, cv2.IMREAD_UNCHANGED)
        if b is None or b.ndim < 3 or b.shape[2] < 4: return g
        if b.shape[:2] != g.shape[:2]: b = cv2.resize(b, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_AREA)
        a = b[..., 3:].astype(np.float32) / 255 * fa; q = g * (1 - a) + b[..., :3] * a
        if os.path.exists(f[:-4] + 'g.jpg'): q = 255 - (255 - q.clip(0, 255)) * (1 - cv2.resize(cv2.imread(f[:-4] + 'g.jpg'), (g.shape[1], g.shape[0])).astype(np.float32) / 255 * .85 * fa)   # quầng sáng tuyến đường
        return q.clip(0, 255).astype(np.uint8)
    def ve(s, rgb, dep, t):
        """rgb 720 + độ sâu → khung BGR 1080×1920 đã vẽ nét"""
        WW, HH = 1080, 1920; g = cv2.resize(rgb[..., ::-1], (WW, HH), interpolation=cv2.INTER_LANCZOS4); g = cv2.addWeighted(g, 1.45, cv2.GaussianBlur(g, (0, 0), 1.6), -.45, 0); g = s.ghep_bl(g, t); c, ex, d = s.cam(t); sang = np.zeros((HH // 4, WW // 4, 3), np.uint8)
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
            vo = max(float(SS((t - a_) / .45)) * (1 - float(SS((t - b_) / .6))) for a_, b_ in r['lan']) if r.get('lan') else 1.
            if vo <= .01: continue
            p = r['p']; n = len(p); x, y, z = chieu(p); dr = float(E3(u / 1.7)); ok = (z > gan) & thay(x, y, z) & (np.arange(n) <= dr * n); ii = np.arange(n)
            g0_ = g
            # nét bản đồ sạch: viền tối mảnh + nét màu đặc, vẽ ra 1 lần; tuyến đang nói nổi bật, tuyến đã nói lùi xuống
            foc = max([float(SS((t - a_) / .3)) * (1 - float(SS((t - a_ - 6.5) / 1.0))) for a_, b_ in r['lan']], default=0.) if r.get('lan') else 1 - float(SS((u - 6.5) / 1.0))
            ts = max([float(SS((t - a_) / .5)) * (1 - float(SS((t - b_ + .5) / .5))) for a_, b_ in getattr(s, 'SANG', [])], default=0.)   # khoảnh khắc toàn cảnh: mọi tuyến cùng sáng
            foc = max(foc, ts); op = vo * (.62 + .38 * foc); w_ = r['rong'] * (.9 + .5 * foc)
            m_ = r['mau']; hi = tuple(int(c + (255 - c) * .55) for c in m_)
            # kiểu phim Khu Đông: vạch sáng NỔI trên mặt đất + màn sáng mỏng buông xuống + bóng đổ; xe chạy dọc tuyến khi được nhắc
            Hn = float(np.clip(d * .011, 16, 150)) * (.4 + .6 * foc); pr = p + np.array([0, 0, Hn / max(ex, 1e-3)])
            okg = ok; xg, yg = x, y; x, y, z = chieu(pr); ok = (z > gan) & thay(x, y, z) & (ii <= dr * n)
            msk = np.zeros((HH // 2, WW // 2), np.uint8); dg = doan(xg / 2, yg / 2, okg); ds_ = [q for q in dg]
            ds_ and cv2.polylines(msk, ds_, False, 255, max(1, int(w_ * .9)), cv2.LINE_AA, 4)
            msk = cv2.resize(cv2.GaussianBlur(msk, (0, 0), 3), (WW, HH))
            k_ = (1 - msk.astype(np.float32)[..., None] / 255 * .42 * op); g = (g * k_).astype(np.uint8)   # bóng đổ của vạch
            cu = okg & ok; cu2 = cu[:-1] & cu[1:]; jj = np.flatnonzero(cu2)[::2]
            if len(jj) and foc > .05:   # màn sáng: dải đứng nối vạch nổi với mặt đất, sáng dần về phía trên
                Q1 = np.stack([np.c_[xg[jj], yg[jj]], np.c_[xg[jj + 1], yg[jj + 1]], np.c_[x[jj + 1], y[jj + 1]], np.c_[x[jj], y[jj]]], 1)
                Q2 = np.stack([(Q1[:, 3] + Q1[:, 0]) / 2, (Q1[:, 2] + Q1[:, 1]) / 2, Q1[:, 2], Q1[:, 3]], 1)
                for Qs, al in ((Q1, .13), (Q2, .16)):
                    CL = g.copy(); cv2.fillPoly(CL, list(np.round(Qs * 16).astype(np.int32)), m_[::-1], cv2.LINE_AA, 4); a2 = al * foc * vo; g = cv2.addWeighted(CL, a2, g, 1 - a2, 0)
            dsa = doan(x, y, ok); L = g.copy()
            net(L, dsa, (14, 12, 16), w_ + 4)
            if r['du']:
                net(L, dsa, tuple(int(c * .35) for c in m_), w_); net(L, doan(x, y, ok & ((ii // max(3, n // 90)) % 2 == 0)), m_, w_)
            else: net(L, dsa, m_, w_); net(L, dsa, hi, max(1.5, w_ * .3))
            if dr < .999:   # đầu bút sáng khi tuyến đang được vẽ
                hd = doan(x, y, ok & (ii > dr * n - n * .012)); net(L, hd, (255, 252, 240), w_ + 3)
            elif foc > .3:   # xe chạy: các hạt sáng đi dọc tuyến
                for k2 in range(10):
                    j = int(((t - r['t']) / 14 + k2 / 10) % 1 * (n - 1))
                    if ok[j] and 0 < x[j] < WW and 0 < y[j] < HH: cv2.circle(L, (int(x[j] * 16), int(y[j] * 16)), int(max(2.5, w_ * .5) * 16), (236, 250, 255), -1, cv2.LINE_AA, 4)
            for a_, b_ in getattr(s, 'SANG', []):   # một vệt sáng chạy dọc mọi tuyến lúc toàn cảnh bắt đầu
                ph = (t - a_) / 1.8
                if 0 <= ph <= 1.05: net(L, doan(x, y, ok & (np.abs(ii / n - ph) < .035)), (255, 252, 236), w_ + 2)
            g = cv2.addWeighted(L, op, g, 1 - op, 0) if not r['bl'] else g0_
            if r['sp'] is not None:
                o = r['tai']
                if o is None or not ok[o]:   # biển số bám điểm giữa phần tuyến đang thấy trong khung
                    tr = np.flatnonzero(ok & (x > 150) & (x < 930) & (y > 470) & (y < 1080)); o = None if not len(tr) else r.get('o')
                    if len(tr): m = tr[len(tr) // 2]; o = m if o is None else o + (m - o) * .08; r['o'] = o; o = int(o)
                if o is not None: dan.append((float(x[o]), float(y[o]) - 46, r['sp'], (max([float(SS((t - a_ - .4) / .3)) * (1 - float(SS((t - a_ - 4.8) / .5))) for a_, b_ in r['lan'] if (r.get('het') is None or a_ < r['het']) and (r.get('nhan') is None or a_ >= r['nhan'] - .01)], default=0.) * (1 - float(cl((t - r['het']) / .4)) if r.get('het') is not None else 1) if r.get('lan') else float(cl((u - .5) / .25)) * (1 - float(cl((t - r['het']) / .4)) if r.get('het') is not None else 1)) * vo, nay(u - .5, .5), None))
        g = cv2.add(g, cv2.resize(cv2.GaussianBlur(sang, (0, 0), 3.2), (WW, HH), interpolation=cv2.INTER_LINEAR))
        for q in s.NH:
            u = t - q['t']
            if u <= 0: continue
            x, y, z = (float(a[0]) for a in chieu(np.array([q['at']])))
            if z < gan: continue
            op = float(cl(u / .25)) * (1 - float(cl((t - q['het']) / .4)) if q.get('het') is not None else 1)
            if q['R']: op *= float(cl((d / q['R'] - .55) / .35))   # bay sát vào trong vùng thì nhãn vùng lui đi
            if q.get('ghim') and op > .35 and 0 < x < WW and 0 < y < HH: cv2.circle(g, (int(x * 16), int(y * 16)), int(13 * 16), (255, 255, 255), -1, cv2.LINE_AA, 4); cv2.circle(g, (int(x * 16), int(y * 16)), int(9 * 16), (82, 196, 246) if q.get('icon') else (47, 40, 232), -1, cv2.LINE_AA, 4); cv2.circle(g, (int(x * 16), int(y * 16)), int((13 + 26 * ((u / 1.6) % 1)) * 16), (150, 220, 255) if q.get('icon') else (200, 200, 255), 2, cv2.LINE_AA, 4)
            dan.append((x + q.get('dx', 0), y - q['cot'], q['sp'], op, nay(u, .55), (x, y) if q['cot'] > 60 or q.get('dx') else None))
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

def _gian(gian, N):
    k = np.arange(N, dtype=float); lech = 0
    for t0, t1, n in sorted(gian):
        i0, m = int(round(t0 * 30)) + lech, int(round((t1 - t0) * 30)); u = np.linspace(0, 1, m + n + 1); L = m + n
        x = u * L - n * (u ** 3 * (10 - 15 * u + 6 * u * u)); k[i0:i0 + L + 1] = (int(round(t0 * 30)) + x)[:max(0, min(L + 1, N - i0))]; k[i0 + L:] = np.arange(N - i0 - L) + i0 + L - lech - n; lech += n
    return k
def flycam(a, b, chang, noi=(), routes=(), phanvung=(), pins=(), dothi=(), nguon=None, mau=2, thu=None, banve=None, blender=None, sang=(), lop_co=None, ex=None, gian=()):
    """MỘT CÚ MÁY KHÔNG DỪNG a → b. noi=[(x, y)] = anh Vũ nổi lên trên phim đang bay (P.noi), máy vẫn bay, không cắt.
    thu=[giây, …] → chỉ dựng các giây đó, ghép lưới qc/flycam.jpg rồi dừng. nguon=None → 'Tuyến đường và phối cảnh minh hoạ' khi có phần tự vẽ.
    gian=[(t0, t1, n), …] → mọi mốc giây của phim giữ nguyên, riêng khoảng t0→t1 bay chậm lại cho dài thêm n khung (lời giãn ra mà không phải dựng lại khung thô ngoài các khoảng đó)."""
    v = P(); V = v.V; tau = lambda t: t - a
    D = v._dtinh(); ring = lambda o: [r for r in D[v._pick(D, o)]['r'] if len(r) > 8] if isinstance(o, str) else [list(o)]; C = _doc(chang, a, tau, dothi); dur = tau(b); KT = _gian(gian, int(math.ceil(dur * 30)) + 1); MOI = lambda t: float(np.searchsorted(KT, t * 30 - 1e-6)) / 30 if gian else t   # KT[khung mới] = khung theo giờ phim; MOI: giây phim → giây lời
    if len(dothi) > 8: sys.exit('✖ P.flycam: tối đa 8 khu công trình trong 1 cú bay')
    RT = [(lb, v._road(o), tau(t), {'du': bool(k and k[0].get('du')), 'tai': v._pt(o['lab_at']) if isinstance(o, dict) and o.get('lab_at') else None, 'mau': (k[0].get('mau') if k else None), 'bl': bool(k and k[0].get('bl')), 'rong': (k[0].get('rong', 8) if k else 8), 'het': (tau(k[0]['het']) if k and k[0].get('het') is not None else None), 'lan': ([(tau(x), tau(y)) for x, y in k[0]['lan']] if k and k[0].get('lan') else None), 'nhan': (tau(k[0]['nhan']) if k and k[0].get('nhan') is not None else None)}) for lb, o, t, *k in routes]; mh = bool(dothi) or any(not isinstance(q[1], str) for q in phanvung) or any(r[3]['du'] for r in RT)
    F = Phim(dur, C, RT, [(lb, ring(o), m, tau(t), *[tau(h) for h in het]) for lb, o, m, t, *het in phanvung], [(lb, v._pt(o), tau(t), *[tau(h) for h in het]) for lb, o, t, *het in pins], dothi, banve=[dict(b, lan=[tuple(tau(x) for x in w) for w in b['lan']]) for b in (banve or [])] or None); F.SANG = [(tau(x), tau(y)) for x, y in sang]; F.LOPCO = lop_co; F.KT = KT; F.EX = ex; F.TUYEN_ = RT; khu = []
    for lb, o, bk, t, *kw in dothi:
        kw = kw[0] if kw else {}; g = random.Random(lb)
        if isinstance(o[0], (list, tuple)): q = np.array([F.xy(z) for z in o]); c = (q.min(0) + q.max(0)) / 2; pg = (q - c).tolist()
        else: c = np.array(F.xy(v._pt(o))); R = bk * 1000; pg = [(R * r * math.cos(x), R * r * math.sin(x)) for x, r in ((math.tau * k / 11, g.uniform(.74, 1.)) for k in range(11))]
        khu.append({'ten': lb, 'tam': tuple(float(x) for x in c), 'poly': pg, 'R': max(max(abs(x), abs(y)) for x, y in pg) * 1.06, 'goc': kw.get('goc', g.uniform(-20, 20)), 'hat': int(hashlib.md5(lb.encode()).hexdigest()[:6], 16), 't': tau(t), 'kieu': kw.get('kieu'), 'ho': [tuple(float(a) for a in np.array(F.xy(z)) - c) for z in kw['ho']] if kw.get('ho') else None, 'golf': [tuple(float(a) for a in np.array(F.xy(z)) - c) for z in kw['golf']] if kw.get('golf') else None, 'lo': [[tuple(float(a) for a in np.array(F.xy(z)) - c) for z in l] for l in kw['lo']] if kw.get('lo') else None, 'nut': tuple(float(a) for a in np.array(F.xy(kw['nut'])) - c) if kw.get('nut') else None, 'het': tau(kw['het']) if kw.get('het') is not None else None, 'khoi': kw.get('khoi'), 'wm': kw.get('wm'), 'z': kw.get('z'), 'nt': [tau(q) for q in kw['nt']] if kw.get('nt') else None, 'bl': kw.get('bl')})
    for n, c in enumerate(C):
        if c.get('R'): c['t_ve'] = tau(c['ve']) if c.get('ve') is not None else max(.2, c['t'] - .5) if n else max(.2, c['t'])
    nd = json.dumps([dur, mau, [{k: x for k, x in c.items()} for c in C], RT, F.Pv, F.Pn, khu, F.BV, [os.path.getmtime(b['anh']) for b in (banve or [])], blender, gian, sorted(os.listdir(os.path.join(v.DA_, 'bl', 'khung'))) if blender and os.path.isdir(os.path.join(v.DA_, 'bl', 'khung')) else []], sort_keys=True, default=lambda x: x.__name__ if callable(x) else np.asarray(x).tolist()) + str(ex) + str(W) + open(__file__, encoding='utf-8').read() + open(os.path.join(HERE, 'flycam.c')).read(); key = 'fly' + hashlib.md5(nd.encode()).hexdigest()[:10]; jd = os.path.join(v.DA_ or v.HOME, 's3d', key); N = int(math.ceil(dur * 30)) + 1; du = os.path.exists(os.path.join(jd, 'done'))
    if not du or thu:
        os.makedirs(jd, exist_ok=True); print(f'  · P.flycam: 1 cú bay {dur:.1f} s, {N} khung, ước chừng {N * 1.4 / 60:.0f} phút…', flush=True)
    F.L = F.lop(); F.BLC = [(tau(x), tau(y)) for x, y in blender['cua']] if blender else []
    if not du or thu:
        F.du_lieu(jd, khu); F.may_quay()
        F.ghi_cam(jd, khu); F.chuan_bi_net(khu); json.dump([c['di'] for c in C], open(os.path.join(jd, 'di.json'), 'w')); ks = [min(N - 1, int(round(MOI(tau(t)) * 30))) for t in thu] if thu else [i for i in range(N) if not os.path.exists(os.path.join(jd, f'{i:04d}.jpg'))]
        if thu: anh = []
        import threading
        hs = hashlib.md5((str(mau) + ('' if W == 720 else str(W)) + open(os.path.join(HERE, 'flycam.c')).read()).encode())   # khung thô (máy dò tia) chỉ phụ thuộc dữ liệu đã ghi → dùng lại khi chỉ đổi nét vẽ
        for fn in sorted(os.listdir(jd)):
            if (fn.endswith('.bin') and fn not in ('cam.bin', 'bv.bin') and not re.match(r'k\d+[crham]\.bin$', fn)) or fn == 'canh.txt' or fn == 'banve.txt':   # khu: xét theo khung có khu đó   # máy quay từng khung xét riêng (khoá .k) → đổi 1 đoạn bay không phải dựng lại cả phim
                with open(os.path.join(jd, fn), 'rb') as fh:
                    for blk in iter(lambda: fh.read(1 << 24), b''): hs.update(blk)
        rw = os.path.join(v.DA_ or v.HOME, 's3d', 'raw' + hs.hexdigest()[:10]); os.makedirs(rw, exist_ok=True)
        if blender:   # xuất máy quay + công trình cho Blender (máy anh Vũ dựng bằng card đồ hoạ)
            bd = os.path.join(v.DA_, 'bl'); os.makedirs(bd, exist_ok=True); cua = [(tau(x), tau(y)) for x, y in blender['cua']]
            fr = [i for i in range(N) if any(x - .5 <= KT[i] / 30 <= y + .5 for x, y in cua)]; cams = []; F.KT = KT
            for i in fr: c_, ex_, _ = F.cam(KT[i] / 30); cams.append([i, *map(float, c_[0]), *map(float, c_[1]), float(ex_)])
            np.savez_compressed(os.path.join(bd, 'kz.npz'), **{f'k{n}': q['kz'] for n, q in enumerate(F.BLK)})
            bay = [dict(q, a=[*F.xy(q['a']), float(F.cao(*F.xy(q['a'])))], b=[*F.xy(q['b']), float(F.cao(*F.xy(q['b'])))], t=tau(q['t'])) for q in blender.get('bay', [])]   # máy bay cất/hạ cánh
            json.dump({'FOC': FOC, 'SH': SH, 'W': W, 'H': H, 'cua': cua, 'cams': cams, 'bay': bay, 'khu': [{x: q[x] for x in ('ten', 'tam', 'R', 't', 'kieu', 'vat')} for q in F.BLK]}, open(os.path.join(bd, 'xuat.json'), 'w'), default=lambda x: np.asarray(x).tolist())
            if blender.get('xuat'): blender['xuat'](F, bd)
            print(f'  · Blender: xuất {len(fr)} khung, {sum(len(q["vat"]) for q in F.BLK)} vật → {bd}', flush=True)
        F.BLD = os.path.join(v.DA_, 'bl', 'khung') if blender else None; F.BLC = [(tau(x), tau(y)) for x, y in blender['cua']] if blender else []
        CB = np.fromfile(os.path.join(jd, 'cam.bin'), np.float32).reshape(F.N, -1); BB = np.fromfile(os.path.join(jd, 'bv.bin'), np.float32).reshape(F.N, -1) if os.path.exists(os.path.join(jd, 'bv.bin')) else np.zeros((F.N, 0), np.float32)
        HK = [hashlib.md5(b''.join(open(os.path.join(jd, f'k{n}{t}.bin'), 'rb').read() for t in 'crham')).hexdigest()[:8] for n in range(len(F.BLK))]; C0 = 9 + 2 * len(F.V)
        khoa = lambda i: hashlib.md5(CB[i].tobytes() + BB[i].tobytes() + ''.join(h for n, h in enumerate(HK) if CB[i][C0 + 9 * n] > 0).encode()).hexdigest()[:12]
        def co_san(i):
            fk = os.path.join(rw, f'{i:04d}.k')
            return os.path.exists(os.path.join(rw, f'{i:04d}d.png')) and os.path.exists(fk) and open(fk).read() in (khoa(i), 'MAY_ANH')
        thieu = [i for i in ks if not co_san(i)]; THI = set(thieu)
        if os.environ.get('VUCUT_PC_EP'): thieu = sorted(set(thieu) | {int(x) for x in os.environ['VUCUT_PC_EP'].split(',')}); THI = set(thieu)
        pcd = os.environ.get('VUCUT_PC')   # dựng khung thô trên máy anh Vũ: đóng gói đầu vào → flycam.exe (pc/DUNG_NEN.bat) → vc.py pcnhan
        if pcd and thieu:
            import shutil, zipfile; shutil.rmtree(pcd, ignore_errors=True); os.makedirs(pcd); fs = sorted((f for f in os.listdir(jd) if not f.lower().endswith(('.jpg', '.png')) and os.path.isfile(os.path.join(jd, f))), key=lambda f: -os.path.getsize(os.path.join(jd, f))); nh = []
            for f in fs:   # gom file đầu vào thành các gói ≤ 380 MB (giới hạn chuyển file sang máy anh)
                q = next((g for g in nh if g[0] + os.path.getsize(os.path.join(jd, f)) <= 380e6), None)
                if q is None: q = [0, []]; nh.append(q)
                q[0] += os.path.getsize(os.path.join(jd, f)); q[1].append(f)
            for n_, (_, g) in enumerate(nh):
                with zipfile.ZipFile(os.path.join(pcd, f'in_{n_}.zip'), 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
                    for f in g: z.write(os.path.join(jd, f), f)
            open(os.path.join(pcd, 'khung.txt'), 'w').write('\n'.join(map(str, thieu)) + '\n')
            json.dump({'raw': rw, 'W': W, 'mau': mau, 'khoa': {str(i): khoa(i) for i in thieu}}, open(os.path.join(pcd, 'khoa.json'), 'w'))
            mb = sum(os.path.getsize(os.path.join(pcd, f)) for f in os.listdir(pcd)) / 1e6
            sys.exit(f'⏸ P.flycam: {len(thieu)} khung thô cần dựng → đã đóng gói {pcd} ({mb:.0f} MB). Gửi sang máy anh, chạy pc/DUNG_NEN.bat, lấy kết quả về rồi: vc.py pcnhan <thư mục kết quả> {pcd} → build lại')
        e = subprocess.Popen([_may(), jd, str(W), str(mau)], stdin=subprocess.PIPE, stdout=subprocess.PIPE); threading.Thread(target=lambda: (e.stdin.write('\n'.join(map(str, thieu)).encode()), e.stdin.close()), daemon=True).start()
        LD = math.log(1e6)
        for i in ks:
            fa, fd = os.path.join(rw, f'{i:04d}.jpg'), os.path.join(rw, f'{i:04d}d.png')
            if i not in THI: rgb = cv2.imread(fa)[..., ::-1].copy(); dep = np.exp(cv2.imread(fd, cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535 * LD)
            else:
                r = e.stdout.read(W * H * 3); d = e.stdout.read(W * H * 4)
                if len(d) < W * H * 4: sys.exit('✖ P.flycam: máy dựng dừng giữa chừng — chạy lại build, sẽ làm tiếp từ khung đã có')
                rgb = np.frombuffer(r, np.uint8).reshape(H, W, 3); dep = np.frombuffer(d, np.float32).reshape(H, W)
                cv2.imwrite(fa, rgb[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 96]); cv2.imwrite(fd + '.tmp.png', np.clip(np.log(np.maximum(dep, 1)) / LD * 65535, 0, 65535).astype(np.uint16)); os.replace(fd + '.tmp.png', fd); open(os.path.join(rw, f'{i:04d}.k'), 'w').write(khoa(i))
            F.IK = i; im = F.ve(rgb, dep, KT[i] / 30)
            if thu: anh.append(cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA)); continue
            tam = os.path.join(jd, f'_{i:04d}.jpg'); cv2.imwrite(tam, im, [cv2.IMWRITE_JPEG_QUALITY, 93]); os.replace(tam, os.path.join(jd, f'{i:04d}.jpg'))
            if i % 150 == 0: print(f'    khung {i}/{N}', flush=True)
        e.wait()
        if thu: anh += [np.zeros_like(anh[0])] * (-len(anh) % 4); q = os.path.join(v.DA_ or v.HOME, 'qc'); os.makedirs(q, exist_ok=True); f = os.path.join(q, 'flycam.jpg'); cv2.imwrite(f, np.vstack([np.hstack(anh[k:k + 4]) for k in range(0, len(anh), 4)])); sys.exit(f'✓ ảnh soát: {f} (bỏ thu= rồi build lại để dựng cả phim)')
        [os.remove(os.path.join(jd, f)) for f in os.listdir(jd) if f.endswith('.bin')]; cv2.imwrite(os.path.join(jd, 'sat.jpg'), cv2.imread(os.path.join(jd, f'{N - 1:04d}.jpg'))); open(os.path.join(jd, 'done'), 'w').write('1')
    di = json.load(open(os.path.join(jd, 'di.json')))
    # ---- ghép vào trang dựng: mỗi đoạn giữa 2 nhịp mặt là 1 cảnh, khung nối tiếp nhau
    import cine; sf = os.path.join(v.DA_, 'sfx'); os.makedirs(sf, exist_ok=True); v._sfx_ranh(os.path.join(sf, 'ranh.wav'), 1.0); e = lambda x: str(x).replace('&', '&amp;').replace('<', '&lt;'); rel = os.path.relpath(jd, os.path.join(v.DA_, 'build'))
    ve_ = bool(routes or phanvung or dothi or any(c.get('R') for c in C)); src = nguon if nguon is not None else ('Tuyến đường và phối cảnh minh hoạ' if ve_ else '')
    i = v._id('fly'); f1 = N - 1
    h = (f'<div class="vc" data-mg="flycam" id="{i}" style="left:0;top:0;width:720px;height:1280px;z-index:7;overflow:hidden;background:#0b1016"><img class="s3" data-seq="{rel}/%04d.jpg" data-f="0" src="{rel}/0000.jpg" style="position:absolute;left:0;top:0;width:720px;height:1280px"/>'
         + (f'<div style="position:absolute;left:50px;top:952px;font-family:VCB6,sans-serif;font-weight:600;font-size:13.5px;color:rgba(255,255,255,.8);text-shadow:0 1px 3px rgba(0,0,0,.8);white-space:nowrap">{e(src)}</div>' if src else ''))
    js = [f"tl.set('#{i}',{{autoAlpha:0}},0);tl.set('#{i}',{{autoAlpha:1}},{a});tl.set('#{i}',{{autoAlpha:0}},{b});", f"(function(){{var o={{f:0}},el=document.querySelector('#{i} .s3');tl.fromTo(o,{{f:0}},{{f:{f1},duration:{max(.03, f1 / 30):.3f},ease:'none',onUpdate:function(){{el.dataset.f=Math.round(o.f)}}}},{a});}})();"]
    co = lambda t: a <= t < b; mo_ = lambda t: a + MOI(t - a); cue = [(a, 'whoosh')] + [(mo_(a + d + .2), 'whoosh') for d in di[1:] if co(a + d)] + [(mo_(q[3]), 'thud') for q in dothi if co(q[3])] + [(mo_(q[2]), 'pop') for q in pins if co(q[2])] + [(mo_(w[0]), 'shimmer') for b_ in (banve or []) for w in b_['lan'] if co(w[0])]
    for c in C:
        if c.get('R') and not c['lap'] and co(a + c['t_ve']): cine.sfx(a + c['t_ve'], 'ranh')
    tr = sorted(w[0] for r in RT for w in (r[3]['lan'] or [(r[2], None)]) if co(w[0]))   # tiếng "vút + lấp lánh" khi mỗi tuyến đường hiện (như phim quy hoạch BMT), cách nhau ≥ 0.9 s cho khỏi dồn
    tc = -9
    for t_ in tr:
        if t_ - tc >= .9: cine.sfx(t_, 'ranh'); tc = t_
    V.full((h + '</div>', js, cue)); V.L_full(a, b, 'SAT'); (a, b) in V.PIPS and V.PIPS.remove((a, b)); v.NEN_XA.append((a, jd))
    for x, y in noi: v.noi(x, y)
    return key
