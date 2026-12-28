# ================= TRUNG TÂM THƯƠNG MẠI (V07, V10): kính + lam cam lượn sóng, tấm kim cương trắng ở đầu nam, sảnh hiên phía bắc
def ttTM():
    g = Gop(); F = [0, 5.0, 9.2, 13.4, 17.6, 21.8, 26.0, 30.2]; W, L = 29., 62.   # 7 tầng (anh Vũ 28/12/2026)
    def khoi(x0, x1, y0, y1, h): g.hop(x0, x1, y0, y1, 0, h - .1, 'kinhtm', 'xamnhat')
    khoi(0, W, 0, L, 31.0); khoi(-3.4, 27.5, L - 4, L + 15, 29.6)
    def mat(p, d, n, dai, h, tu=0., kc=None, ptr=1):   # mặt kính: p góc, d hướng chạy, n pháp tuyến ra ngoài; kc=(a, b) đoạn ốp kim cương
        p, d, n = (np.array(q, float) for q in (p, d, n)); Q = lambda u, o: p + d * u + n * o
        for z in F[1:-1] + [h]: g.thanh(Q(0, .12), Q(dai, .12), .3, 0, 'xamnhat', z - .22, z + .08)
        for u in np.arange(0, dai + .01, 1.55): g.thanh(Q(u - .05, .1), Q(u + .05, .1), .24, 0, 'xamnhat', 5.0, h)
        g.thanh(Q(0, .06), Q(dai, .06), .1, 0, 'kinhsanh', .2, 4.6); g.thanh(Q(0, .7), Q(dai, .7), 1.5, 0, 'lam', 4.55, 4.8)
        for u in np.arange(0, dai + .01, 6.2): g.thanh(Q(u - .3, .2), Q(u + .3, .2), .5, 0, 'khung', 0, 4.8)
        for i, u in enumerate(np.arange(.4, dai - .2, .78)):
            if kc and kc[0] - .3 < u < kc[1] + .3: continue
            for t in range(1, 7):
                pha = math.sin(u * .16 + t * 1.05) * .5 + .5
                if pha < .30: continue
                z0 = F[t] + .15 + (1 - pha) * 2.6; z1 = z0 + 1.4 + 3.4 * pha; g.thanh(Q(u - .13, .55), Q(u + .13, .55), .5, 0, 'cam', z0, min(z1, h + .3))
        if kc:
            a, b = kc; nu = max(1, round((b - a) / 2.3)); nz = 8; cu = (b - a) / nu; cz = (h + .6 - 5.) / nz; g.thanh(Q(a, .3), Q(b, .3), .5, 0, 'trang', 5., h + .6)
            for i in range(nu):
                for j in range(nz):
                    u0, z0 = a + i * cu, 5. + j * cz; c = [(*Q(u0, .56), z0), (*Q(u0 + cu, .56), z0), (*Q(u0 + cu, .56), z0 + cz), (*Q(u0, .56), z0 + cz)]; o = (.3 + .5 * ((i + j) % 2)); dn = (*Q(u0 + cu / 2, .56 + o * 1.5), z0 + cz * (.5 + .22 * (1 if j % 2 else -1)))
                    g.them(c + [dn], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)] if ptr > 0 else [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)], 'kc')
    mat((0, 0), (0, 1), (-1, 0), L - 4, 30.8, kc=(0, 17), ptr=-1); mat((W, 0), (0, 1), (1, 0), L, 30.8, kc=(0, 9.2)); mat((0, 0), (1, 0), (0, -1), W, 30.8, kc=(0, W)); mat((-3.4, L - 4), (0, 1), (-1, 0), 19, 29.4, ptr=-1); mat((-3.4, L + 15), (1, 0), (0, 1), 30.9, 29.4); mat((27.5, L), (0, 1), (1, 0), 15, 29.4)
    # mái: gờ, máy kỹ thuật, giếng trời
    for x0, x1, y0, y1, h in ((0, W, 0, L, 31.0), (-3.4, 27.5, L, L + 15, 29.6)):
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): g.thanh(a, b, .4, 0, 'xamnhat', h - .1, h + 1.1)
    for x, y, a, b, c in ((6, 8, 5, 3, 2.2), (6, 14, 5, 3, 2.2), (20, 9, 4, 6, 2.8), (21, 20, 3, 3, 1.6), (6, 46, 6, 4, 2.6), (18, 52, 4, 4, 3.2)): g.hop(x, x + a, y, y + b, 30.9, 30.9 + c, 'xamnhat'); [g.tru(x + a * .3 + i * 1.6, y + b / 2, 30.9 + c, 31.3 + c, .55, 'khung') for i in range(2)]
    for i in range(6): g.hop(11, 17, 24 + i * 3.2, 26.6 + i * 3.2, 30.9, 31.5, 'xamnhat', 'kinhtm')
    # hiên sảnh phía bắc + trụ chữ Y; biển quảng cáo trơn mặt tây
    g.hop(3, 21, L + 15, L + 22, 5.6, 6.1, 'trang'); [(g.tru(x, L + 20.5, 0, 3.6, .28, 'trang'), g.thanh((x - .1, L + 20.5), (x - 2.2, L + 20.5), .3, 0, 'trang', 5.1, 5.6), g.thanh((x + .1, L + 20.5), (x + 2.2, L + 20.5), .3, 0, 'trang', 5.1, 5.6)) for x in (6.5, 17.5)]
    g.hop(-1.0, -.7, 18.5, 26.5, 8.4, 24.8, 'khung'); g.hop(-1.06, -1.0, 18.8, 26.2, 8.7, 24.5, 'bienqc'); return g
vl('kc', (214, 222, 232), .5, .05); vl('bienqc', (214, 178, 122), .5, phat=.12)
GM = math.atan2(502.7 - 469.8, 979.3 - 917.3); PM = PX(917.3, 502.7); dat('tttm', ttTM().luoi('tttm'), PM[0], PM[1], 0, GM, kieu='nha', nhom='mall', tre=0.)
def chu(t, co, m, day=.12):
    c = bpy.data.curves.new(t, 'FONT'); c.body = t; c.size = co; c.extrude = day; c.align_x = 'CENTER'; o = bpy.data.objects.new(t, c); COL.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(MT[m]); return me
def gan_chu(me, goc_nha, p0, x, y, z, xoay, nhom):   # chữ dựng đứng gắn lên mặt nhà
    X = p0[0] + x * math.cos(goc_nha) - y * math.sin(goc_nha); Y = p0[1] + x * math.sin(goc_nha) + y * math.cos(goc_nha); o = dat('chu', me, X, Y, z); o.rotation_euler = (math.pi / 2, 0, goc_nha + xoay); o['kieu'] = 'chu'; o['nhom'] = nhom; return o
gan_chu(chu('MALL', 3.6, 'do', .25), GM, PM, 30.1, 40, 26.6, math.pi / 2, 'mall'); gan_chu(chu('MALL', 3.0, 'do', .25), GM, PM, 12, 77.8, 25.4, math.pi, 'mall')
# ================= TRƯỜNG (V08): 4 tầng, khung kem, kính xanh, chữ trên trán mái + sân chơi
def truong():
    g = Gop(); W, D = 26., 13.; F = [0, 3.9, 7.7, 11.5, 15.3]; g.hop(0, W, 0, D, 0, 15.3, 'kinhtruong', 'bec')
    for z in F: g.hop(-.25, W + .25, -.25, D + .25, z - .3, z + .22, 'trang')
    for x in np.arange(0, W + .1, 6.5):
        for y in (-.12, D + .12): g.hop(x - .28, x + .28, y - .16, y + .16, 0, 15.3, 'trang')
    for x in np.arange(0, W, 1.3): [g.hop(x - .04, x + .04, y - .06, y + .06, 0, 15.3, 'khung') for y in (-.03, D + .03)]
    for y in np.arange(0, D + .1, 1.3): [g.hop(x - .06, x + .06, y - .04, y + .04, 0, 15.3, 'khung') for x in (-.03, W + .03)]
    g.hop(-.3, W + .3, -.3, D + .3, 15.3, 16.9, 'trang', 'bec'); g.hop(3, 10, 3, 9, 16.9, 19.6, 'trang', 'bec'); g.hop(14, 22, 4, 9, 16.9, 17.5, 'xamnhat', 'kinhtm'); g.hop(8, 18, D, D + 3.4, 3.6, 3.95, 'trang'); [g.tru(x, D + 3, 0, 3.6, .16, 'trang') for x in (8.5, 17.5)]; return g
PT_ = CR(222, 1236); dat('truong', truong().luoi('truong'), PT_[0], PT_[1], 0, GE, kieu='nha', nhom='truong', tre=0.); gan_chu(chu('TALENT SCHOOL', 1.5, 'khung', .1), GE, PT_, 13, 13.45, 15.55, math.pi, 'truong')
def san():   # sân chơi: đệm cao su màu, cầu trượt, hàng rào thấp
    g = Gop(); [vl(n, c, .85) for n, c in (('cs1', (226, 96, 74)), ('cs2', (246, 190, 70)), ('cs3', (84, 168, 196)), ('cs4', (120, 180, 92)))]
    for x, y, r, m in ((3, 17.5, 2.6, 'cs3'), (7.4, 19, 2.0, 'cs2'), (21, 18, 2.8, 'cs1'), (25.4, 19.6, 1.8, 'cs4'), (17.4, 20.2, 1.5, 'cs3')): g.tru(x, y, .02, .07, r, m, 28)
    for x, y in ((21, 18), (4, 18)): g.tru(x, y, 0, 2.6, .09, 'cs2'); g.tru(x + 1.4, y, 0, 2.6, .09, 'cs2'); g.hop(x - .2, x + 1.6, y - .8, y + .8, 1.3, 1.42, 'cs1'); g.tru(x + .7, y, 2.6, 3.6, 1.3, 'cs3', 8, .05); g.them([(x + 1.6, y - .3, 1.4), (x + 1.6, y + .3, 1.4), (x + 4.2, y + .3, .12), (x + 4.2, y - .3, .12)], [(0, 1, 2, 3)], 'cs2')
    P = [(-5, -3), (-5, 22.5), (30, 22.5), (30, -3)]
    for a, b in zip(P, P[1:]):
        g.thanh(a, b, .18, 0, 'bec', 0, .45); L = math.hypot(b[0] - a[0], b[1] - a[1]); n = int(L / .3)
        for i in range(n + 1): x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; g.hop(x - .025, x + .025, y - .025, y + .025, .45, 1.5, 'trang')
        g.thanh(a, b, .06, 0, 'trang', 1.44, 1.5)
    return g
dat('sanchoi', san().luoi('sanchoi'), PT_[0], PT_[1], .02, GE, kieu='nha', nhom='truong', tre=.25)
# ================= CÔNG VIÊN – QUẢNG TRƯỜNG
CQ = CR(693, 333); g = Gop()
def cung(g, c, r0, r1, a0, a1, z0, z1, m, n=40, zz=None):
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; h0 = z1 if zz is None else zz(i / n); h1 = z1 if zz is None else zz((i + 1) / n); p = lambda r, t: (c[0] + r * math.cos(t), c[1] + r * math.sin(t))
        g.them([(*p(r0, a), z0), (*p(r1, a), z0), (*p(r1, b), z0), (*p(r0, b), z0), (*p(r0, a), h0), (*p(r1, a), h0), (*p(r1, b), h1), (*p(r0, b), h1)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m)
g.tru(*CQ, .0, .10, 13.4, 'lat', 64); cung(g, CQ, 5.4, 5.7, 0, math.tau, .1, .115, 'bec', 64); cung(g, CQ, 9.3, 9.55, 0, math.tau, .1, .115, 'bec', 64)
song = lambda u: .5 + 1.5 * math.sin(math.pi * u) ** .8
cung(g, CQ, 13.4, 14.5, .35, 2.75, 0, 1, 'trang', 60, song); cung(g, CQ, 13.4, 14.5, 3.35, 4.3, 0, 1, 'trang', 30, lambda u: .45 + .7 * math.sin(math.pi * u)); cung(g, CQ, 13.4, 14.5, 5.2, 6.35, 0, 1, 'trang', 30, lambda u: .45 + .7 * math.sin(math.pi * u)); cung(g, CQ, 11.6, 13.4, .5, 2.6, .1, .55, 'bec', 48)
for a in (3.6, 4.1, 5.4, 5.95): x, y = CQ[0] + 11 * math.cos(a), CQ[1] + 11 * math.sin(a); g.thanh((x - 1.1 * math.sin(a), y + 1.1 * math.cos(a)), (x + 1.1 * math.sin(a), y - 1.1 * math.cos(a)), .6, 0, 'sango', .42, .55); g.thanh((x - .8 * math.sin(a), y + .8 * math.cos(a)), (x + .8 * math.sin(a), y - .8 * math.cos(a)), .4, 0, 'bec', .1, .42)
# hồ cảnh, cầu gỗ lượn, đá, giàn che hình hoa (V06, V07)
CH = PX(835, 452); hinh = lambda c, k, t: (c[0] + k * (6.6 + 1.3 * math.sin(2 * t + .6) + .7 * math.sin(3 * t)) * math.cos(t) * .82, c[1] + k * (6.6 + 1.3 * math.sin(2 * t + .6) + .7 * math.sin(3 * t)) * math.sin(t) * 1.35)
for c, k in ((CH, 1.), ((CH[0] - .6, CH[1] - 15.5), .72)):
    g.khoi([hinh(c, k * 1.16, i * math.tau / 60) for i in range(60)], 0, .09, 'co'); g.khoi([hinh(c, k, i * math.tau / 60) for i in range(60)], 0, .13, 'nuoc')
    for i in range(int(46 * k)):
        t = i * math.tau / int(46 * k) + R.uniform(-.05, .05); x, y = hinh(c, k * R.uniform(1., 1.08), t); s = R.uniform(.22, .62); g.bui(x, y, .1, s, s * R.uniform(.7, 1.2), s * .75, 'da', 7, 4, .2)
    for i in range(int(26 * k)): t = R.uniform(0, math.tau); x, y = hinh(c, k * R.uniform(.3, .88), t); g.tru(x, y, .14, .155, R.uniform(.14, .34), 'la2', 9); R.random() < .4 and g.la(x, y, .24, .1, .1, .08, 10, .06, 'hoahong')
cau = [(CH[0] - 8.6 + i * .55, CH[1] - 1.5 + 2.6 * math.sin(i * .36)) for i in range(33)]
for p, q in zip(cau, cau[1:]): g.thanh(p, q, 1.9, 0, 'sango', .42, .56)
for s in (-1, 1):
    for p, q in zip(cau, cau[1:]): d = np.array(q) - p; n = np.array([-d[1], d[0]]) / np.hypot(*d) * s * .95; g.thanh(np.array(p) + n, np.array(q) + n, .06, 0, 'khung', 1.28, 1.34); g.hop(p[0] + n[0] - .03, p[0] + n[0] + .03, p[1] + n[1] - .03, p[1] + n[1] + .03, .56, 1.3, 'khung')
for dx, dy, r, h in ((7.4, -5.4, 2.7, 4.3), (9.4, -1.8, 2.3, 3.7), (6.4, -9.2, 2.2, 3.9)):
    x, y = CH[0] + dx, CH[1] + dy; g.tru(x, y, 0, h, .11, 'trang'); g.tru(x, y, h - .5, h, .15, 'trang', 16, r * .45)
    for i in range(6): a = i * math.tau / 6; g.tru(x + r * .55 * math.cos(a), y + r * .55 * math.sin(a), h + i * .012, h + .07 + i * .012, r * .47, 'trang', 18)
    g.tru(x, y, h - .02, h + .16, r * .34, 'trang', 18)
    g.tru(x, y, .36, .46, .95, 'sango', 20)
for dx, dy in ((-5.6, 9.6), (6.5, 7.2)): [g.bui(CH[0] + dx, CH[1] + dy, .4 + i * .72, .8 - i * .17, .7 - i * .14, .5, 'da', 8, 5, .12) for i in range(4)]
# cổng chào: mái phẳng đồng lớn trên đường vào + vách lam
x0, y0 = PX(781, 273); x1, y1 = PX(823, 231); g.hop(x0, x1, y0, y1, 6.1, 6.75, 'godam', 'mai'); g.hop(x0 + .5, x1 - .5, y0 + .5, y1 - .5, 6.02, 6.1, 'go')
for i in range(26): y = y0 + .4 + i * (y1 - y0 - .8) / 25; g.hop(x1 - 1., x1 - .45, y - .1, y + .1, 0, 6.1, 'godam')
for y in (y0 + 1, y1 - 1): g.hop(x0 + .4, x0 + 1.1, y - .5, y + .5, 0, 6.1, 'gach')
# đèn đường, ghế
for x, y in [(520 + i * 38, yy) for yy in (322, 336, 437, 451, 551, 565, 664) for i in range(7) if 520 + i * 38 < 775] + [(1060 + i * 17, 236 + i * 32) for i in range(8)]:
    p = PX(x, y); g.tru(*p, 0, 7.2, .07, 'khung', 6, .05); g.hop(p[0] - .7, p[0] + .1, p[1] - .06, p[1] + .06, 7.1, 7.2, 'khung')
dat('congvien', g.luoi('congvien'), 0, 0, .03, kieu='nen')
# ================= CÂY
def cay(hat, kieu='xanh'):
    global R; R0 = R; R = np.random.default_rng(hat); g = Gop(); H = 1.
    if kieu == 'co_':   # cọ
        g.tru(0, 0, 0, .78, .035, 'than_cay', 7, .025)
        for i in range(16):
            a = i * math.tau / 16 + R.uniform(-.1, .1); l = R.uniform(.34, .44); cong = R.uniform(.05, .3); v = []; n = 6
            for j in range(n + 1): u = j / n; r = l * u; z = .8 + .16 * math.sin(u * 2.2) - cong * u * u; w = .055 * math.sin(math.pi * min(1, u * .9 + .1)); v += [(r * math.cos(a) - w * math.sin(a), r * math.sin(a) + w * math.cos(a), z - .03), (r * math.cos(a), r * math.sin(a), z), (r * math.cos(a) + w * math.sin(a), r * math.sin(a) - w * math.cos(a), z - .03)]
            g.them(v, [(3 * j + k, 3 * j + k + 1, 3 * j + k + 4, 3 * j + k + 3) for j in range(n) for k in (0, 1)], 'la2')
        R = R0; return g.luoi(f'cay{kieu}{hat}')
    g.tru(0, 0, 0, .42, .032, 'than_cay', 7, .02); lm_ = {'xanh': ('la1', 'la2', 'la3')[hat % 3], 'vang': 'lavang', 'hong': 'lahong'}[kieu]; ph = 'la2' if kieu == 'xanh' and hat % 2 else lm_
    for i in range(9):   # cành + cụm tán
        a = i * 2.4 + R.uniform(-.3, .3); r = 0. if i == 0 else R.uniform(.16, .31); z = .82 if i == 0 else R.uniform(.5, .78); x, y = r * math.cos(a), r * math.sin(a); d = np.array([x, y, z - .3]); 
        n_ = 4; [g.tru(x * u, y * u, .3 + (z - .3) * u, .3 + (z - .3) * (u + .25), .014 * (1.2 - u), 'than_cay', 5) for u in np.arange(0, 1, .25)]
        k = R.uniform(.17, .24); g.la(x, y, z, k, k, k * .78, 1500, .0145, lm_ if i % 3 else ph); g.bui(x, y, z, k * .66, k * .66, k * .48, 'la3' if kieu == 'xanh' else lm_, 7, 4)
        if kieu != 'xanh': g.la(x, y, z - .03, k, k, k * .6, 500, .014, 'la2')
    R = R0; return g.luoi(f'cay{kieu}{hat}')
CX = [cay(i) for i in range(6)]; CV_ = [cay(20 + i, 'vang') for i in range(2)]; CHG = [cay(30, 'hong')]; CO_ = [cay(40 + i, 'co_') for i in range(2)]
DS = json.load(open(os.path.join(HERE, 'cay.json'))); nc = 0; tr = []
def trong(x, y, r, l='xanh', nhom='cay'):   # r = bán kính tán (m); lưới cây cao 1, tán bán kính ~.48
    global nc; me = {'xanh': CX, 'vang': CV_, 'hong': CHG, 'co_': CO_}[l]; me = me[R.integers(len(me))]; h = (r / .47) * R.uniform(1.0, 1.18) if l != 'co_' else r; dat(f'c{nc}', me, x, y, 0, R.uniform(0, 6.28), (r / .47, r / .47, h) if l != 'co_' else h, kieu='cay', nhom=nhom); nc += 1; tr.append((x, y, r))
cam_ = lambda x, y: (math.hypot(x - CQ[0], y - CQ[1]) < 14.8) or any(math.hypot((x - c[0]) / 1.0, (y - c[1]) / 1.45) < 6.4 * k for c, k in ((CH, 1.), ((CH[0] - .6, CH[1] - 15.5), .72)))
PMI = lambda x, y: (lambda u, v: -5 < u < 31 and -2 < v < 79)((x - PM[0]) * math.cos(GM) + (y - PM[1]) * math.sin(GM), -(x - PM[0]) * math.sin(GM) + (y - PM[1]) * math.cos(GM)); PTI = lambda x, y: (lambda u, v: -4 < u < 29 and -2 < v < 21)((x - PT_[0]) * math.cos(GE) + (y - PT_[1]) * math.sin(GE), -(x - PT_[0]) * math.sin(GE) + (y - PT_[1]) * math.cos(GE))
for px, py, r, l in DS:
    x, y = PX(px, py); r = r * S_ * 1.12
    if cam_(x, y) or PMI(x, y) or PTI(x, y): continue
    pho = 495 < px < 800 and 190 < py < 700; r = min(max(r, 1.9), 2.35) if pho else min(max(r, 2.0), 6.2)
    if 800 < px < 1130 and 190 < py < 560 and l == 'xanh' and R.random() < .32: l = 'vang'
    if pho and 500 < px < 780 and R.random() < .0: l = 'vang'
    trong(x, y, r, l, 'pho' if pho else 'cv')
G_ = np.load(os.path.join(HERE, 'co.npy')); D_ = 0
def cach(x, y, k): return all((x - a) ** 2 + (y - b) ** 2 > (k * (r + 1)) ** 2 for a, b, r in tr[-400:])
for _ in range(9000):   # rừng cây bao quanh dự án như V01
    i, j = R.integers(690), R.integers(860)
    if G_[i, j] < 200 or D_ > 620: continue
    x, y = PX(470 + j, 140 + i); r = R.uniform(2.6, 5.2)
    if cach(x, y, .92): trong(x, y, r, 'xanh', 'rung'); D_ += 1
for px, py in ((806, 300), (806, 360), (806, 420), (806, 505), (842, 210), (900, 212), (958, 214), (1036, 262), (1066, 322), (1100, 386)): trong(*PX(px, py), 7.5 + R.uniform(-1, 1), 'co_', 'cv')
# khóm cây bụi + hoa quanh lối đi công viên
g = Gop(); G2 = np.load(os.path.join(HERE, 'cotrong.npy')).astype(np.float32); import cv2
e_ = cv2.Canny(cv2.GaussianBlur(G2, (0, 0), 1.2).astype(np.uint8), 60, 140); ys, xs = np.nonzero(e_); idx = R.permutation(len(xs)); da = []
for q in idx:
    px, py = 470 + xs[q], 140 + ys[q]; x, y = PX(px, py)
    if not (800 < px < 1130 and 190 < py < 570) or cam_(x, y) or PMI(x, y) or PTI(x, y) or any((x - a) ** 2 + (y - b) ** 2 < 1.1 for a, b in da) or len(da) > 620: continue
    da.append((x, y)); s = R.uniform(.38, .72); g.bui(x, y, s * .6, s * 1.2, s * 1.2, s * .85, ('la1', 'la2', 'la3')[len(da) % 3], 7, 4)
    if R.random() < .62: g.la(x, y, s * .85, s * 1.15, s * 1.15, s * .7, 34, .085, HOA[R.integers(4)])
for x_, y_, x2, y2 in ((536, 225 - 9, 772, 225 - 9), (536, 335 + 107 - 6, 731, 436)):   # dải cây bụi trước dãy A
    for u in np.arange(0, 1, .0075): x, y = PX(x_ + (x2 - x_) * u, 206 + R.uniform(-1.2, 1.2)); s = R.uniform(.35, .6); g.bui(x, y, s * .6, s, s, s * .8, ('la1', 'la2')[int(u * 400) % 2], 6, 3); R.random() < .4 and g.la(x, y, s, s, s, s * .6, 16, .08, HOA[R.integers(4)])
    break
dat('buihoa', g.luoi('buihoa'), 0, 0, .03, kieu='nen')
# ================= NGƯỜI, XE
def nguoi(a, q): g = Gop(); g.tru(-.1, 0, 0, .82, .085, q, 6, .1); g.tru(.1, 0, 0, .82, .085, q, 6, .1); g.tru(0, 0, .8, 1.42, .2, a, 8, .17); g.tru(-.25, 0, .85, 1.38, .055, a, 5); g.tru(.25, 0, .85, 1.38, .055, a, 5); g.bui(0, 0, 1.6, .115, .115, .14, 'da_ng', 7, 5, .02); g.bui(0, .02, 1.65, .125, .125, .12, 'lop', 7, 4, .02); return g
NG = [nguoi(a, q).luoi(f'ng{i}') for i, (a, q) in enumerate((('nguoi1', 'nguoi2'), ('nguoi3', 'nguoi1'), ('nguoi2', 'nguoi2'), ('trang', 'nguoi2'), ('cs2', 'nguoi1')))]
def ng(x, y): dat('ng', NG[R.integers(5)], x, y, .04, R.uniform(0, 6.28), R.uniform(.9, 1.03), kieu='nen')
for _ in range(26): a, r = R.uniform(0, 6.28), R.uniform(1, 9.5); ng(CQ[0] + r * math.cos(a), CQ[1] + r * math.sin(a))
for a, b, n in ((CR(560, 520), 9, 16), (CR(700, 700), 12, 14), (CR(560, 860), 8, 12), (CR(180, 760), 5, 8), (CR(330, 330), 8, 8), (CR(860, 640), 9, 10)):
    for _ in range(n): x, y = a[0] + R.normal() * b * .6, a[1] + R.normal() * b * .6; (PMI(x, y) or cam_(x, y)) or ng(x, y)
for _ in range(34): ng(*PX(R.uniform(540, 770), R.choice([211, 325, 440, 554, 667]) + R.uniform(-2, 2)))
def xe(m, cao=1.45, dai=4.5):
    vl(f'son{m}', {0: (232, 232, 232), 1: (40, 42, 48), 2: (150, 156, 164), 3: (170, 34, 30), 4: (196, 176, 140), 5: (46, 76, 120)}[m], .22, .35, spec=.7); s = f'son{m}'; g = Gop(); L, W = dai / 2, .92
    def tiet(P, w0, w1, mm):   # thân kéo theo tiết diện dọc
        n = len(P); v = [(x, -w0 if z < .8 else -w1, z) for x, z in P] + [(x, w0 if z < .8 else w1, z) for x, z in P]; g.them(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], mm)
    tiet([(-L, .35), (L, .35), (L, .72), (L * .62, .86), (-L * .9, .92), (-L, .78)], W, W, s); tiet([(-L * .86, .9), (L * .42, .86), (L * .12, cao), (-L * .62, cao)], W * .98, W * .8, 'khung'); g.hop(-L * .56, L * .1, -W * .76, W * .76, cao - .02, cao + .03, s)
    for x in (-L * .6, L * .6):
        for y in (-W, W): c = [(x + .33 * math.cos(i * math.tau / 14), y - .1, .33 + .33 * math.sin(i * math.tau / 14)) for i in range(14)] + [(x + .33 * math.cos(i * math.tau / 14), y + .1, .33 + .33 * math.sin(i * math.tau / 14)) for i in range(14)]; g.them(c, [tuple(range(14)), tuple(range(27, 13, -1))] + [(i, 14 + i, 14 + (i + 1) % 14, (i + 1) % 14) for i in range(14)], 'lop')
    for y in (-.6, .6): g.hop(L - .02, L + .03, y - .2, y + .2, .6, .72, 'denpha'); g.hop(-L - .03, -L + .02, y - .2, y + .2, .66, .78, 'do')
    return g
XE = [xe(m, 1.45 if m % 2 else 1.68, 4.5).luoi(f'xe{m}') for m in range(6)]
LAN = []   # đường xe chạy: (đường gấp khúc theo mét, vận tốc m/s, số xe)
def lan(P, v, n): LAN.append(([list(map(float, q)) for q in P], v, n))
QL = [(-67.6, 430), (18, 232), (96, 62), (134, -2), (184, -123), (301, -430)]
def lech(P, o): r = []; P = [np.array(p, float) for p in P]; [r.append(tuple(P[k] + (lambda d: np.array([d[1], -d[0]]) / np.hypot(*d) * o)(P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]))) for k in range(len(P))]; return r
lan(lech(QL, -4.6), 12, 15); lan(lech(QL, -8.2), 10.5, 12); lan(lech(QL[::-1], -4.6), 12, 14); lan(lech(QL[::-1], -8.2), 10.5, 12)
for P, v, n in (((480, 192), (1000, 196)), 7, 3), (((1000, 189), (480, 185)), 7, 3), (((790, 285), (790, 690)), 5, 2), (((784, 690), (784, 285)), 5, 1), (((520, 332), (775, 332)), 4, 1), (((775, 441), (520, 441)), 4, 1), (((520, 671), (800, 671)), 5, 1), (((818, 676), (1186, 474)), 5, 2): lan([PX(*q) for q in P], v, n)
XEC = []; h_ = 0
for li, (P_, v, n) in enumerate(LAN):
    for i in range(n): o = dat(f'xc{li}_{i}', XE[R.integers(6)], *P_[0], .03, math.atan2(P_[1][1] - P_[0][1], P_[1][0] - P_[0][0]), kieu='xe'); XEC.append((o.name, li, float(i / n + R.uniform(-.25, .25) / n)))
for x, y, a in [(540 + i * 14.2 + 7, 218, math.pi / 2) for i in range(16) if i % 3]: dat('xd', XE[R.integers(6)], *PX(x, y), .03, a, kieu='nen')   # xe đỗ trước nhà
for i in range(5): dat('xd', XE[i], *PX(786 + i * 7, 706 + i), .03, math.pi / 2 + .1, kieu='nen')
SC['LAN'] = json.dumps(LAN); SC['XEC'] = json.dumps(XEC)
# ================= NỀN: ảnh mặt bằng 3D của dự án (đã xoá chữ), mép mờ dần vào ảnh vệ tinh
me = bpy.data.meshes.new('nen'); a, b = PX(470, 830), PX(1330, 140); me.from_pydata([(a[0], a[1], 0), (b[0], a[1], 0), (b[0], b[1], 0), (a[0], b[1], 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
m = vl('nen', (128, 128, 128), .92, spec=.2); nt = m.node_tree; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, 'nen.png')); im.image.pack(); bs = nt.nodes['Principled BSDF']; ga = nt.nodes.new('ShaderNodeHueSaturation'); ga.inputs['Value'].default_value = .67; ga.inputs['Saturation'].default_value = 1.05; nt.links.new(im.outputs[0], ga.inputs['Color']); nt.links.new(ga.outputs[0], bs.inputs['Base Color']); nt.links.new(im.outputs[1], bs.inputs['Alpha']); me.materials.append(m); dat('nen', me, 0, 0, 0, kieu='nen')
# ================= VÙNG QUANH: ảnh vệ tinh thật + nhà dân + cây
QU = json.load(open(os.path.join(HERE, 'quanh.json'))); B_ = QU['B']; me = bpy.data.meshes.new('ve'); me.from_pydata([(-B_, -B_, 0), (B_, -B_, 0), (B_, B_, 0), (-B_, B_, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
m = vl('ve', (128, 128, 128), .95, spec=.15); nt = m.node_tree; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, 've.png')); im.image.pack(); bs = nt.nodes['Principled BSDF']; ga = nt.nodes.new('ShaderNodeHueSaturation'); ga.inputs['Value'].default_value = 1.05; ga.inputs['Saturation'].default_value = 1.0; nt.links.new(im.outputs[0], ga.inputs['Color']); nt.links.new(ga.outputs[0], bs.inputs['Base Color']); nt.links.new(im.outputs[1], bs.inputs['Alpha']); me.materials.append(m); dat('ve', me, 0, 0, -.12, kieu='nen')
v = []; f = []; mau = []; TU = [(226, 220, 206), (206, 200, 188), (236, 232, 224), (214, 206, 176), (196, 208, 206), (222, 200, 176)]
for cx, cy, w_, d_, a_, r_, g_, b_ in QU['nha']:
    ca, sa = math.cos(a_), math.sin(a_); h = R.choice([3.8, 4.2, 7.2, 7.6, 10.6], p=[.36, .24, .22, .12, .06]) + R.uniform(-.2, .3); P = lambda u, q, z: (cx + u * ca - q * sa, cy + u * sa + q * ca, z); k = len(v); W2, D2 = w_ / 2 - .1, d_ / 2 - .1; doc = R.random() < .62; hm = min(1.6, w_ * .2) if doc else 0
    v += [P(-W2, -D2, 0), P(W2, -D2, 0), P(W2, D2, 0), P(-W2, D2, 0), P(-W2, -D2, h), P(W2, -D2, h), P(W2, D2, h), P(-W2, D2, h), P(0, -D2, h + hm), P(0, D2, h + hm)]; t = TU[R.integers(6)]; t = tuple(int(c * .84) for c in t); mm = tuple(min(205, c * .92 + 4) for c in (r_, g_, b_))
    f += [(k, k + 1, k + 5, k + 8, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 9, k + 6), (k + 3, k, k + 4, k + 7), (k + 4, k + 8, k + 9, k + 7), (k + 8, k + 5, k + 6, k + 9)]; mau += [t] * 4 + [mm] * 2
    if h > 6:   # cửa sổ tối
        for z in ((1., 2.6), (4.2, 5.8), (7.6, 9.2))[:int(h // 3.4)]:
            for s_ in (-1, 1): k = len(v); y_ = s_ * (D2 + .03); v += [P(-W2 * .7, y_, z[0]), P(W2 * .7, y_, z[0]), P(W2 * .7, y_, z[1]), P(-W2 * .7, y_, z[1])]; f.append((k, k + 1, k + 2, k + 3)); mau.append((74, 84, 94))
me = bpy.data.meshes.new('nhadan'); me.from_pydata([tuple(map(float, p)) for p in v], [], f); at = me.attributes.new('mau', 'FLOAT_COLOR', 'FACE'); at.data.foreach_set('color', np.array([(*lm(c), 1) for c in mau], np.float32).ravel()); m = vl('nhadan', (200, 200, 200), .75); nt = m.node_tree; an = nt.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'mau'; nt.links.new(an.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); me.materials.append(m); dat('nhadan', me, 0, 0, -.1, kieu='nen')
g = Gop(); vl('tonxanh', (84, 108, 132), .5, .25, bien=.1, scale=.15); vl('tonxam', (150, 158, 150), .5, .2, bien=.1, scale=.15)   # nhà xưởng cạnh dự án
for P, h, m_ in ((((885, 1345), (945, 1460), (1345, 1245), (1290, 1125)), 7.5, 'tonxanh'), (((735, 1430), (840, 1630), (970, 1565), (880, 1360)), 6.5, 'tonxanh')): g.khoi([CR(*q) for q in P], 0, h, 'bec', m_)
dat('xuong', g.luoi('xuong'), 0, 0, 0, kieu='nen')
NHX = [(q[0], q[1], max(q[2], q[3]) / 2) for q in QU['nha']]; tq = [(x, y, r) for x, y, r in QU['cay'] if 120 < y < 262 and -140 < x < 110]   # tán cây lấp khoảng trống sát phía bắc khu (như phối cảnh V01)
for _ in range(5000):
    x, y = R.uniform(-125, 92), R.uniform(137, 255); xd = np.interp(-y, [-430, -232, -62], [-67.6, 18, 96])
    if abs(x - xd) < 17 or any(math.hypot(x - a, y - b) < c * .8 + 1.6 for a, b, c in NHX): continue
    r = R.uniform(2.3, 4.4)
    if all((x - a) ** 2 + (y - b) ** 2 > (.72 * (r + c)) ** 2 for a, b, c in tq): tq.append((x, y, r)); dat(f'cl{len(tq)}', CX[R.integers(6)], x, y, -.1, R.uniform(0, 6.28), (r / .47, r / .47, r / .47), kieu='nen')
for x, y, r in QU['cay']: dat(f'cx{x}', CX[R.integers(6)], x, y, -.1, R.uniform(0, 6.28), (r / .47, r / .47, r / .47 * R.uniform(.85, 1.15)), kieu='nen')
# ================= NẮNG, TRỜI, KHUNG
TD = json.load(open(os.path.join(HERE, 'td.json'))); th = math.atan2(TD['b'], TD['a']); d = np.array([-.66, -.40]); dx = d[0] * math.cos(th) + d[1] * math.sin(th); dy = -d[0] * math.sin(th) + d[1] * math.cos(th)
sl = bpy.data.lights.new('nang', 'SUN'); sl.energy = math.pi * 1.5; sl.color = (1, .87, .70); sl.angle = .014; SX, SY = .40, .56; so = bpy.data.objects.new('nang', sl); COL.objects.link(so); so.rotation_euler = Vector((SX, SY, .60)).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(sp.outputs[2], cr.inputs[0]); cr.color_ramp.elements[0].color = (.70, .72, .74, 1); cr.color_ramp.elements[1].color = (.20, .36, .66, 1); cr.color_ramp.elements[1].position = .75; nt.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .85
ou = [q for q in nt.nodes if q.type == 'OUTPUT_WORLD']; nt.links.new(bg.outputs[0], (ou[0] if ou else nt.nodes.new('ShaderNodeOutputWorld')).inputs[0])
SC.render.engine = 'CYCLES'; cy = SC.cycles; cy.max_bounces = 5; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 4; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.sample_clamp_indirect = 4; cy.caustics_reflective = cy.caustics_refractive = False
SC.render.film_transparent = True; SC.render.resolution_x = 1080; SC.render.resolution_y = 1920; SC.render.use_persistent_data = True; SC.view_settings.view_transform = 'Standard'; im = SC.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.exr_codec = 'ZIP'; im.color_mode = 'RGBA'
cd = bpy.data.cameras.new('cam'); co_ = bpy.data.objects.new('cam', cd); COL.objects.link(co_); SC.camera = co_; cd.clip_start = .5; cd.clip_end = 6000
print('LUOI', len(bpy.data.meshes), 'VAT', len(bpy.data.objects), 'mat', sum(len(m.polygons) for m in bpy.data.meshes), 'cay', nc)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'era.blend'), compress=True)
