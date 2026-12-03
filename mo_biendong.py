# vucut-tools · mo_biendong.py (01/12/2026) — mở đầu kiểu Google Maps. Lần đầu dùng ở video Hòa Hiệp: bản đồ vệ tinh Google lớn (Biển Đông · Hoàng Sa · Trường Sa) → zoom vào phường Hòa Hiệp
# python3 -I mo_biendong.py OUT_DIR [match.json]   → OUT_DIR/0000.jpg … + done
# biến môi trường (03/12/2026, dùng chung mọi video qua P.mo_biendong): MB_LON MB_LAT (đích) · MB_KM (bề rộng khung cuối, km) · MB_TEN (chữ vàng) · MB_SUB (chữ trắng nhỏ)
import sys, os, math, json
sys.path.insert(0, os.path.expanduser('~/.vucut/tools'))
import vc
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
Image.MAX_IMAGE_PIXELS = None

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
MATCH = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else None
W, H, FPS, DUR = 720, 1280, 30, 2.7
HOLD = 1.0
N = int(DUR * FPS) + 1
A = (360.0, 470.0)                        # điểm neo màn hình (trong vùng an toàn đồ hoạ)
def w0(lon, lat): x, y = vc._wm(lon, lat, 0); return np.array([x, y])
LON, LAT = float(os.environ.get('MB_LON', 109.392)), float(os.environ.get('MB_LAT', 12.958))
TEN, SUB = os.environ.get('MB_TEN', 'PHƯỜNG HÒA HIỆP'), os.environ.get('MB_SUB', 'ĐẮK LẮK')
HH = w0(LON, LAT)                         # điểm đích
C0 = w0(111.4, 13.2)                    # tâm khung rộng
KM0 = 40075 * math.cos(math.radians(13)) / 256   # km / đơn vị world0
S0 = 720 / (1700 / KM0)                   # khung rộng ≈ 1.300 km
# điểm kết thúc (khớp khung đầu bản đồ 3D) — mặc định ước lượng, match.json ghi đè
END = MATCH or {'s': 720 / (float(os.environ.get('MB_KM', 14)) / KM0), 'th': 0.0, 'c': list(HH)}
SE, THE, CE = END['s'], END['th'], np.array(END['c'])

def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def cam(t):
    if t <= HOLD:
        s = S0 * (0.93 + .07 * ss(t / HOLD)); return C0.copy(), s, 0.0
    k = ss((t - HOLD) / (DUR - HOLD))
    ls = math.log(S0) + (math.log(SE) - math.log(S0)) * k; s = math.exp(ls)
    # điểm Hòa Hiệp trượt dần từ vị trí ban đầu về đúng vị trí cuối, camera bám theo thang zoom
    p0 = S0 * (HH - C0)                    # toạ độ màn hình (so với neo) của Hòa Hiệp ở khung rộng
    pE = SE * np.array([[math.cos(THE), -math.sin(THE)], [math.sin(THE), math.cos(THE)]]) @ (HH - CE)
    th = THE * k
    p = p0 * (1 - k) + pE * k
    Rinv = np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]])
    c = HH - Rinv @ p / s
    return c, s, th
def to_scr(wp, c, s, th):
    d = (wp - c) * s; return A[0] + math.cos(th) * d[0] - math.sin(th) * d[1], A[1] + math.sin(th) * d[0] + math.cos(th) * d[1]

# ---- kim tự tháp ảnh: mỗi zoom 1 mosaic đủ phủ các khung dùng nó ----
ZMIN, ZMAX = 6, 14
def zfor(s):   # chọn zoom mà 1 px ảnh ≈ 1–2 px màn hình (ảnh luôn đủ nét, thu nhỏ có lọc)
    return int(min(ZMAX, max(ZMIN, math.ceil(math.log2(max(1e-9, s))))))
need = {}
for f in range(N):
    c, s, th = cam(f / FPS); z = zfor(s); r = math.hypot(W, H) / 2 / s * 1.08
    cc = c + np.array([(360 - A[0]) , (640 - A[1])]) / s * 0   # neo khác tâm: phủ cả khung
    cx, cy = c[0], c[1]; ext = (math.hypot(W, H)) / s
    b = need.get(z, [1e9, 1e9, -1e9, -1e9])
    need[z] = [min(b[0], cx - ext), min(b[1], cy - ext), max(b[2], cx + ext), max(b[3], cy + ext)]
MOS = {}
for z, (x0, y0, x1, y1) in sorted(need.items()):
    n = 2 ** z
    X0, Y0, X1, Y1 = max(0, x0 * n), max(0, y0 * n), min(256 * n, x1 * n), min(256 * n, y1 * n)
    X0, Y0 = int(X0 // 256 * 256), int(Y0 // 256 * 256)
    print(f'  z{z}: {(X1 - X0) / 256:.0f}×{(Y1 - Y0) / 256:.0f} ô', flush=True)
    im = vc._tiles(z, X0, Y0, X1 - 1, Y1 - 1)
    MOS[z] = (im, X0, Y0)

# ---- chữ ----
FD = next((f for f in (os.path.expanduser('~/.vucut/tools/LPVDisplay-Black.ttf'), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine', 'assets', 'fonts', 'LPVDisplay-Black.ttf'), os.path.expanduser('~/.vucut/repo/engine/assets/fonts/LPVDisplay-Black.ttf')) if os.path.exists(f)), '')
FB = '/root/.claude/skills/synced/5a20551a-4195-4c9c-bbec-3664fae11c1c_c3ab65a9-f6ad-4f3d-a66d-9f04ff7675a9/realcut/assets/fonts/BeVietnamPro-ExtraBold.ttf'
FM = '/root/.claude/skills/synced/5a20551a-4195-4c9c-bbec-3664fae11c1c_c3ab65a9-f6ad-4f3d-a66d-9f04ff7675a9/realcut/assets/fonts/BeVietnamPro-Medium.ttf'
_fc = {}
def font(p, z):
    if (p, z) not in _fc: _fc[(p, z)] = ImageFont.truetype(p, z)
    return _fc[(p, z)]
GOLDG = None
def gold_text(base, xy, txt, fnt, alpha=1.0, anchor='mm', spacing=0, sheen=0.0):
    """chữ nhũ vàng có vệt sáng + viền tối mảnh + bóng"""
    if alpha <= 0.01: return
    xy = (float(xy[0]), float(xy[1])); l, t, r, b = [int(round(v)) for v in ImageDraw.Draw(base).textbbox(xy, txt, font=fnt, anchor=anchor)]
    pad = 24; w_, h_ = r - l + 2 * pad, b - t + 2 * pad
    m = Image.new('L', (w_, h_), 0); ImageDraw.Draw(m).text((xy[0] - l + pad, xy[1] - t + pad), txt, font=fnt, anchor=anchor, fill=255)
    yy = np.linspace(0, 1, h_)[:, None]; xx = np.linspace(0, 1, w_)[None, :]
    stops = [(0, (122, 90, 36)), (.22, (246, 226, 162)), (.38, (255, 246, 214)), (.55, (201, 162, 90)), (.75, (140, 106, 44)), (1, (232, 201, 131))]
    g = np.zeros((h_, w_, 3))
    u = np.clip(yy * .8 + xx * .2, 0, 1) + 0 * xx
    for ch in range(3):
        g[..., ch] = np.interp(u, [s[0] for s in stops], [s[1][ch] for s in stops])
    if sheen:
        band = np.exp(-((xx - sheen) * 6 + (yy - .5) * 1.5) ** 2 * 3) * .9
        g = g + (255 - g) * band[..., None]
    gi = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))
    sh = m.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .75 * alpha))
    edge = m.filter(ImageFilter.MaxFilter(3)).point(lambda v: int(v * .9 * alpha))
    base.paste((0, 0, 0), (l - pad + 2, t - pad + 6), sh)
    base.paste((48, 32, 8), (l - pad, t - pad + 1), edge)
    base.paste(gi, (l - pad, t - pad), m.point(lambda v: int(v * alpha)))
def plain_text(base, xy, txt, fnt, col=(255, 255, 255), alpha=1.0, anchor='mm', shadow=True):
    if alpha <= 0.01: return
    xy = (float(xy[0]), float(xy[1]))
    ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if shadow:
        sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0], xy[1] + 3), txt, font=fnt, anchor=anchor, fill=(0, 0, 0, int(200 * alpha)))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    d.text(xy, txt, font=fnt, anchor=anchor, fill=col + (int(255 * alpha),)); base.alpha_composite(ov)

def E(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
HS = [(111.6, 16.55), (112.3, 16.45), (112.0, 16.95), (111.25, 16.05)]      # cụm đảo Hoàng Sa (minh hoạ vị trí)
TS = [(114.3, 10.4), (113.9, 9.9), (114.8, 10.9), (115.3, 9.2), (114.0, 8.7)] # cụm đảo Trường Sa
def ring(base, p, r, col, a, wdt=3):
    if a <= .01: return
    ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=col + (int(255 * a),), width=wdt); base.alpha_composite(ov)
def dot(base, p, r, col, a):
    if a <= .01: return
    ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col + (int(255 * a),), outline=(255, 255, 255, int(230 * a)), width=2)
    g = ov.filter(ImageFilter.GaussianBlur(6)); base.alpha_composite(g); base.alpha_composite(ov)
def dash_ellipse(base, ctr, rx, ry, a, rot=0):
    if a <= .01: return
    ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for k in range(36):
        if k % 2: continue
        u0, u1 = 2 * math.pi * k / 36, 2 * math.pi * (k + 1) / 36
        pts = []
        for q in range(5):
            u = u0 + (u1 - u0) * q / 4; x, y = rx * math.cos(u), ry * math.sin(u)
            pts.append((ctr[0] + x * math.cos(rot) - y * math.sin(rot), ctr[1] + x * math.sin(rot) + y * math.cos(rot)))
        d.line(pts, fill=(246, 214, 130, int(235 * a)), width=3)
    base.alpha_composite(ov)
def pin(base, p, a, drop):
    if a <= .01: return
    x, y = p[0], p[1] - (1 - drop) * 60
    ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    R_ = 17
    d.ellipse([p[0] - 10, p[1] - 4, p[0] + 10, p[1] + 4], fill=(0, 0, 0, int(140 * a * drop)))
    d.polygon([(x, y), (x - R_ * .9, y - R_ * 1.7), (x + R_ * .9, y - R_ * 1.7)], fill=(234, 67, 53, int(255 * a)))
    d.ellipse([x - R_, y - R_ * 2.9, x + R_, y - R_ * .9], fill=(234, 67, 53, int(255 * a)))
    d.ellipse([x - 6, y - R_ * 1.9 - 6, x + 6, y - R_ * 1.9 + 6], fill=(120, 20, 15, int(255 * a)))
    base.alpha_composite(ov)

VIG = None
def vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * .6)) ** 2 + ((yy - H * .45) / (H * .4)) ** 2)
    v = np.clip((r - .45) / .55, 0, 1) * .55
    top = np.clip(1 - yy / (H * .18), 0, 1) * .5; bot = np.clip((yy - H * .7) / (H * .3), 0, 1) * .6
    a = 1 - np.clip(v + top + bot, 0, .85)
    return a[..., None]

def render(t):
    global VIG
    c, s, th = cam(t); z = zfor(s); im, X0, Y0 = MOS[z]; n = 2 ** z; r = n / s   # px ảnh / px màn hình
    # vùng ảnh cần (hộp chứa khung đã xoay)
    corners = []
    for x, y in ((0, 0), (W, 0), (W, H), (0, H)):
        dx, dy = x - A[0], y - A[1]
        wx = c[0] + (math.cos(th) * dx + math.sin(th) * dy) / s; wy = c[1] + (-math.sin(th) * dx + math.cos(th) * dy) / s
        corners.append((wx * n - X0, wy * n - Y0))
    xs = [p[0] for p in corners]; ys = [p[1] for p in corners]
    bx0, by0, bx1, by1 = int(min(xs)) - 4, int(min(ys)) - 4, int(max(xs)) + 5, int(max(ys)) + 5
    crop = im.crop((bx0, by0, bx1, by1))
    sc = 1 / r; cw, ch = max(1, round(crop.width * sc)), max(1, round(crop.height * sc))
    small = crop.resize((cw, ch), Image.LANCZOS, reducing_gap=2.0)
    kx, ky = cw / crop.width, ch / crop.height
    # affine: màn hình (x,y) → toạ độ trong ảnh 'small'
    a_ = math.cos(th) / s * n * kx; b_ = math.sin(th) / s * n * kx
    d_ = -math.sin(th) / s * n * ky; e_ = math.cos(th) / s * n * ky
    c_ = ((c[0] * n - X0 - bx0) * kx) - a_ * A[0] - b_ * A[1]
    f_ = ((c[1] * n - Y0 - by0) * ky) - d_ * A[0] - e_ * A[1]
    fr = small.transform((W, H), Image.AFFINE, (a_, b_, c_, d_, e_, f_), resample=Image.BICUBIC, fillcolor=(11, 16, 22))
    # màu: hơi tối + tương phản như bản đồ 3D
    arr = np.asarray(fr).astype(np.float32)
    arr = np.clip((arr / 255 - .5) * 1.08 + .5, 0, 1) * 255 * 1.02
    if VIG is None: VIG = vignette()
    arr = arr * VIG
    gk = E((t - 1.4) / (DUR - 1.4)); arr = arr * (1 + gk * (np.array([1.165, 1.152, 1.195], np.float32) - 1))   # khớp độ sáng khung đầu bản đồ 3D
    base = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    P = lambda lon, lat: to_scr(w0(lon, lat), c, s, th)
    # nhãn khung rộng
    aW = E((t + .05) / .3) * (1 - E((t - 1.0) / .3))
    plain_text(base, P(105.6, 17.4), 'VIỆT NAM', font(FB, 30), (255, 255, 255), aW * .95)
    plain_text(base, P(114.6, 14.1), 'B I Ể N   Đ Ô N G', font(FM, 26), (205, 228, 255), E((t - .05) / .3) * (1 - E((t - 1.0) / .3)) * .9)
    aH = E((t - .0) / .3) * (1 - E((t - 1.1) / .3)); aT = E((t - .12) / .3) * (1 - E((t - 1.1) / .3))
    for (lo, la) in HS: dot(base, P(lo, la), 4.5, (246, 214, 130), aH)
    for (lo, la) in TS: dot(base, P(lo, la), 4.5, (246, 214, 130), aT)
    ph = P(111.85, 16.45); pt_ = P(114.35, 9.85)
    dash_ellipse(base, ph, 60 * s / S0, 40 * s / S0, aH * .9, -.2); dash_ellipse(base, pt_, 70 * s / S0, 92 * s / S0, aT * .9, .3)
    pul = (t * 1.6) % 1
    ring(base, ph, 20 + 40 * pul, (246, 214, 130), aH * (1 - pul) * .8); ring(base, pt_, 20 + 40 * pul, (246, 214, 130), aT * (1 - pul) * .8)
    plain_text(base, (ph[0], ph[1] - 70 * s / S0 - 24), 'Q U Ầ N   Đ Ả O   H O À N G   S A', font(FM, 19), (205, 228, 255), aH * .95)
    plain_text(base, (pt_[0] - 10, pt_[1] - 92 * s / S0 - 22), 'Q U Ầ N   Đ Ả O   T R Ư Ờ N G   S A', font(FM, 19), (205, 228, 255), aT * .95)
    # ghim + tên phường
    hp = P(LON, LAT)
    aP = E((t + .1) / .2) * (1 - E((t - 2.25) / .3)); drop = 1 - (1 - E((t + .05) / .3)) ** 2
    pul2 = (t * 1.3) % 1
    ring(base, hp, 10 + 46 * pul2, (255, 230, 160), aP * (1 - pul2)); ring(base, hp, 10 + 46 * ((pul2 + .5) % 1), (255, 230, 160), aP * (1 - (pul2 + .5) % 1))
    pin(base, hp, aP, drop)
    aL = E((t - .1) / .3) * (1 - E((t - 2.15) / .3))
    gold_text(base, (hp[0] - 6, hp[1] - 86), TEN, font(FD, 42 if len(TEN) <= 16 else 34), aL, sheen=(t - .15) * 1.0)
    plain_text(base, (hp[0] - 6, hp[1] - 48), SUB, font(FB, 20), (255, 255, 255), aL * .9)
    plain_text(base, (40, 985), 'Ảnh vệ tinh: Google', font(FM, 14), (255, 255, 255), .55, 'lm', False)
    return base.convert('RGB')

if __name__ == '__main__':
    only = os.environ.get('ONLY')
    fr = [int(x) for x in only.split(',')] if only else range(N)
    for f in fr:
        render(f / FPS).save(os.path.join(OUT, f'{f:04d}.jpg'), quality=90)
    if not only: open(os.path.join(OUT, 'done'), 'w').write(str(N))
    print('✓ intro', len(list(fr)), 'khung')
