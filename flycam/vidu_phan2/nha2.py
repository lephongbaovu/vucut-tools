# Bộ mẫu nhà Phần 2 (dùng lại vật liệu + khối Gop của Era City)
import os, re
_e = open(os.path.join('/root/era', 'mo_hinh.py'), encoding='utf-8').read(); exec(_e[:_e.index('# ---- căn góc')].replace("HERE = os.path.dirname(os.path.abspath(__file__))", "HERE = '/root/p2'"))
_f = open('/root/era/mo_hinh2.py', encoding='utf-8').read(); cat_ = lambda a, b: _f[_f.index(a):_f.index(b)]
vl('kc', (214, 222, 232), .5, .05); exec(cat_("def truong():", "PT_ = CR(222")); exec(cat_("def cay(hat", "CX = [cay(i)")); exec(cat_("def xe(m,", "XE = [xe("))
vl('kem', (232, 220, 196), .7, bien=.06, scale=.3); vl('kem2', (222, 204, 174), .7, bien=.06, scale=.3); vl('tr2', (236, 234, 228), .62, bien=.04, scale=.3); vl('xam1', (150, 152, 154), .7, bien=.06, scale=.4); vl('xamd', (84, 86, 90), .6, bien=.06, scale=.4); vl('ngoi', (150, 74, 50), .72, bien=.14, scale=1.4); vl('ngoix', (78, 88, 100), .6, bien=.1, scale=1.4); vl('ngoin', (104, 70, 52), .75, bien=.12, scale=1.4)
vl('tranh_', (138, 112, 78), .95, bien=.2, scale=2.2, bump=.8); vl('tranhd', (106, 84, 58), .95, bien=.2, scale=2.2, bump=.8); vl('beboi', (52, 160, 190), .06, spec=.7); vl('gokt', (196, 142, 88), .55, bien=.1, scale=1.2); vl('camd', (214, 118, 60), .6); vl('xanhn', (70, 138, 168), .6); vl('vangn', (236, 184, 72), .6); vl('hongn', (214, 98, 110), .6); vl('lucn', (112, 172, 98), .6); vl('kinhlan', (150, 178, 190), .08, .1, spec=.9)
kinh('kinhnha', (66, 80, 92), (255, 220, 176), .22, .1, ti=.45); kinh('kinhthap', (70, 108, 142), (255, 230, 196), .12, .4, ti=.4, o=(3., 3., 3.5))
vl('trangsang', (250, 248, 240), .5)
def cs(g, x0, x1, y, z0, z1, n=2, s=-1, k='khung', m='kinhnha'):   # cửa sổ/vách kính trên mặt y, nhô ra phía s
    g.hop(x0, x1, y, y + s * .05, z0, z1, m)
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; g.hop(x - .035, x + .035, y, y + s * .1, z0, z1, k)
    for z in (z0, z1): g.hop(x0, x1, y, y + s * .1, z - .04, z + .04, k)
def lk(W, D, tang, kieu, mau):   # nhà liền kề: kieu 0 hiện đại hộp, 1 khung bao + lam gỗ, 2 mái ngói
    g = Gop(); h1 = 3.8; h = 3.35; T = [0] + [h1 + i * h for i in range(tang)]; H = T[-1]; t, vien = mau[:2]; e = .03; g.hop(e, W - e, 0, D, 0, H, t, 'bec')
    g.hop(0, W, -2.2, .05, 0, .06, 'bec'); g.hop(.3, W * .58, -.02, -.07, .06, 2.9, 'kinhsanh'); g.hop(W * .64, W - .35, -.02, -.08, .06, 2.7, 'godam'); g.hop(e, W - e, -1.25, 0, h1 - .75, h1 - .55, vien)
    for i in range(1, tang):
        z = T[i]; lech = (i % 2) * .5 if kieu == 0 else 0; g.hop(e, W - e, -1.15 - lech, 0, z - .16, z, vien)
        cs(g, .5, W * .62, -.01, z + .05, z + 2.55, 3); cs(g, W * .7, W - .4, -.01, z + .75, z + 2.4, 1)
        if kieu == 0: g.hop(.1, W - .1, -1.12 - lech, -1.08 - lech, z, z + 1., 'kinhlan'); g.hop(.1, W - .1, -1.15 - lech, -1.05 - lech, z + 1., z + 1.06, 'khung')
        else: lancan(g, (.12, -1.08), (W - .12, -1.08), z, .95, .34) if kieu == 2 else (g.hop(.1, W - .1, -1.14, -1.04, z, z + .95, vien))
        if R.random() < .7: x = W * R.uniform(.68, .86); g.bui(x, -.75, z + .55, .42, .3, .5, 'la1', 6, 3)
    if kieu == 1:
        for x in (.05, W - .3): g.hop(x, x + .25, -1.35, 0, h1 - .75, H + .5, 'tr2')
        g.hop(.05, W - .05, -1.35, 0, H + .3, H + .55, 'tr2')
        for i in range(7): x = W * .66 + i * .24; g.hop(x, x + .09, -1.3, -1.16, h1 - .1, H + .3, 'gokt')
    if kieu == 2:
        z = H; g.them([(0, -1., z), (W, -1., z), (W, D * .5, z + 2.5), (0, D * .5, z + 2.5), (W, D + .3, z), (0, D + .3, z)], [(0, 1, 2, 3), (3, 2, 4, 5)], mau[2] if len(mau) > 2 else 'ngoi'); g.them([(0, -1, z), (0, D * .5, z + 2.5), (0, D + .3, z), (W, -1, z), (W, D * .5, z + 2.5), (W, D + .3, z)], [(0, 1, 2), (3, 5, 4)], t); g.hop(e, W - e, -1.02, 0, z - .2, z, vien)
    else:
        for a, b, c, d in ((0, W, 0, .14), (0, W, D - .14, D), (0, .1, 0, D), (W - .1, W, 0, D)): g.hop(a, b, c, d, H, H + .75, t, vien)
        g.hop(.3, W * .62, D * .42, D * .78, H, H + 2.6, t, 'xam1'); g.hop(.1, W * .72, D * .36, D * .82, H + 2.6, H + 2.75, vien); cs(g, .8, W * .5, D * .42, H + .1, H + 2.2, 1)
        g.hop(W * .1, W * .9, .3, 2.6, H + 2.3, H + 2.4, 'lam') if kieu == 0 and R.random() < .6 else None; [g.bui(R.uniform(.6, W - .6), R.uniform(.8, D * .3), H + .4, .5, .5, .5, 'la2', 6, 3) for _ in range(4)]; g.tru(W * .82, D * .7, H, H + 1.3, .5, 'xamnhat', 10)
    for i in range(tang): z = T[i]; cs(g, .8, W * .45, D + .01, z + .9, z + 2.4, 2, 1); cs(g, W * .6, W - .7, D + .01, z + 1.2, z + 2.4, 1, 1)
    return g
def mai_hong(g, x0, x1, y0, y1, z, h, m, e=.7):   # mái dốc 4 phía
    x0 -= e; x1 += e; y0 -= e; y1 += e; w, d = x1 - x0, y1 - y0; k = min(w, d) / 2
    if w >= d: a, b = (x0 + k, (y0 + y1) / 2), (x1 - k, (y0 + y1) / 2)
    else: a, b = ((x0 + x1) / 2, y0 + k), ((x0 + x1) / 2, y1 - k)
    v = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (*a, z + h), (*b, z + h)]; g.them(v, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)] if w >= d else [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], m); g.hop(x0, x1, y0, y1, z - .22, z, 'tr2')
def bt(mau='tr2', mai='ngoi', be=False, W=17., phang=False):   # biệt thự 2 tầng trên lô 17 × 18,6
    g = Gop(); x0 = 4.; x1 = 14.6; g.hop(x0, x1, 0, 10.5, 0, 3.7, mau); g.hop(x0, x1 - 2.2, 0, 10., 3.7, 7.1, mau); g.hop(x1 - 2.2, x1, 2, 10, 3.7, 6.6, mau)
    cs(g, x0 + .6, x0 + 4., 0, .2, 2.9, 3, m='kinhsanh'); g.hop(x1 - 3.6, x1 - .5, -.02, -.1, .05, 2.6, 'godam'); g.hop(x0 + 4.4, x1 - .1, -2.4, 0, 3.1, 3.35, 'tr2'); [g.hop(x - .16, x + .16, -2.3, -2., 0, 3.1, 'tr2') for x in (x0 + 4.7, x1 - .5)]; g.hop(x0 + 4.4, x1, -1.4, 0, 3.6, 3.75, 'tr2'); lancan(g, (x0 + 4.5, -1.3), (x1 - .1, -1.3), 3.75, .95, .3)
    cs(g, x0 + .7, x0 + 3.6, 0, 4.4, 6.5, 2); cs(g, x0 + 5., x0 + 7.6, 0, 3.9, 6.5, 2); [cs(g, x0 + a, x0 + a + 2.2, 10.5 if z < 3 else 10., z + .8, z + 2.4, 2, 1) for a in (1., 5.) for z in (0, 3.7)]
    for y in (2.4, 6.4):
        for z in (0., 3.8): g.hop(x0 - .05, x0, y, y + 1.8, z + .9, z + 2.5, 'kinhnha')
    if phang: g.hop(x0 - .5, x1 - 1.7, -.6, 10.5, 7.1, 7.4, 'tr2', 'xam1'); g.hop(x1 - 2.6, x1 + .4, 1.5, 10.4, 6.6, 6.85, 'tr2', 'xam1'); g.hop(x0 + .2, x0 + .6, -.55, .1, 0, 7.4, 'gach')
    else: mai_hong(g, x0, x1 - 2.2, 0, 10., 7.1, 2.9, mai); mai_hong(g, x1 - 3., x1, 2, 10, 6.5, 1.9, mai, .5)
    if be: g.hop(.9, 3.1, 2., 9., -.02, .07, 'lat', 'beboi'); g.hop(.6, 3.4, 1.6, 9.4, -.02, .05, 'bec')
    P = [(.15, -3.4), (.15, 14.8), (W - .15, 14.8), (W - .15, -3.4)]
    for a, b in zip(P, P[1:]): g.thanh(a, b, .16, 0, 'tr2', 0, 1.1)
    for a, b in (((.15, -3.4), (2., -3.4)), ((6., -3.4), (W - .15, -3.4))): g.thanh(a, b, .18, 0, 'tr2', 0, .55); g.thanh(a, b, .3, 0, 'la1', .5, 1.35)
    return g
def sl_(mau, mai):   # song lập: hai nhà soi gương
    g = Gop()
    for k in (0, 1):
        X = (lambda x: x) if k == 0 else (lambda x: 19 - x); H = lambda a, b, *q: g.hop(X(a), X(b), *q); H(2.6, 9.5, 0, 11, 0, 7.2, mau); H(3.2, 6.2, -.02, -.08, .1, 2.9, 'kinhsanh'); H(6.8, 9.2, -.02, -.1, .1, 2.6, 'godam'); H(2.8, 9.4, -1.5, 0, 3.4, 3.65, 'tr2'); lancan(g, (X(2.9), -1.4), (X(9.3), -1.4), 3.65, .95, .3); H(3.3, 6.4, -.02, -.08, 3.9, 6.5, 'kinhnha'); H(7., 9., -.02, -.08, 4.4, 6.4, 'kinhnha'); H(2.55, 2.6, 2, 4.4, 4.2, 6.2, 'kinhnha'); H(2.55, 2.6, 6, 8, .9, 2.6, 'kinhnha'); H(3.4, 8.6, 11, 11.06, 4.2, 6.2, 'kinhnha')
    mai_hong(g, 2.6, 16.4, 0, 11, 7.2, 3., mai); return g
def btn(k):   # biệt thự nghỉ dưỡng: mái nâu lớn, sàn gỗ, bể bơi riêng
    g = Gop(); m = ('ngoin', 'tranhd', 'ngoix')[k]; g.hop(5, 18, 0, 9, .4, 3.7, 'kem'); g.hop(5, 13, 0, 8, 3.7, 6.6, 'gokt'); g.hop(3.6, 20, -4.5, 9.6, 0, .42, 'sango'); g.hop(6, 17, -.02, -.1, .6, 3.2, 'kinhsanh'); g.hop(6, 12, -.02, -.1, 4.1, 6.2, 'kinhnha'); mai_hong(g, 5, 13, 0, 8, 6.6, 3.4, m, 1.3); mai_hong(g, 12, 18, 0, 9, 3.7, 2.4, m, 1.1); [g.hop(x - .12, x + .12, -3.6, -3.4, .4, 3.4, 'gokt') for x in (5.2, 9.4, 13.4, 17.6)]; g.hop(4.6, 18.4, -4., 0, 3.35, 3.5, 'gokt'); g.hop(8, 17, -9.8, -5.4, -.02, .25, 'bec', 'beboi'); [g.hop(x, x + .7, -5.2, -3.4 - .1, .42, .62, 'tr2') for x in (9, 10.6, 14)]; return g
def noxh(L, D, tang, k=0):   # chung cư nhà ở xã hội: ban công từng căn, mảng màu
    g = Gop(); h = 3.2; H = 3.6 + (tang - 1) * h; n = int(L / 7.2); w = L / n; m1, m2 = (('kem', 'camd'), ('tr2', 'xanhn'), ('kem2', 'gach'))[k % 3]; g.hop(-L / 2, L / 2, -D / 2, D / 2, 0, H, m1, 'bec'); g.hop(-L / 2 - .1, L / 2 + .1, -D / 2 - .1, D / 2 + .1, 3.3, 3.6, m2)
    for s in (-1, 1):
        y = s * D / 2
        for i in range(n):
            x = -L / 2 + i * w; tham = i == n // 2
            if tham: g.hop(x + 1., x + w - 1., y, y + s * .5, 0, H + 1.6, m2); g.hop(x + 1.8, x + w - 1.8, y + s * .5, y + s * .56, .2, H + .6, 'kinhtm'); continue
            g.hop(x + .5, x + w - .5, y, y + s * .06, .3, 3., 'kinhsanh')
            for t in range(1, tang):
                z = 3.6 + (t - 1) * h; g.hop(x + .5, x + w * .55, y, y + s * 1.25, z - .1, z + .05, 'tr2'); g.hop(x + .5, x + w * .55, y + s * 1.17, y + s * 1.25, z, z + 1., 'kinhlan' if (i + t) % 3 else m2); g.hop(x + .8, x + w * .5, y, y + s * .06, z + .1, z + 2.45, 'kinhnha'); g.hop(x + w * .66, x + w - .5, y, y + s * .06, z + .9, z + 2.4, 'kinhnha')
            g.hop(x - .12, x + .12, y, y + s * .35, 3.6, H + .3, 'tr2')
    for a, b, c, d in ((-L / 2, L / 2, -D / 2, -D / 2 + .2), (-L / 2, L / 2, D / 2 - .2, D / 2), (-L / 2, -L / 2 + .2, -D / 2, D / 2), (L / 2 - .2, L / 2, -D / 2, D / 2)): g.hop(a, b, c, d, H, H + 1.1, m1, 'tr2')
    for x in (-L * .3, L * .3): g.hop(x - 3, x + 3, -2.6, 2.6, H, H + 2.8, m1, 'xam1')
    for i in range(int(L / 5)): x = -L / 2 + 3 + i * 5; abs(abs(x) - L * .3) > 4 and g.hop(x, x + 3.4, -D / 2 + 1.4, -D / 2 + 3.6, H + .3, H + .5, 'xamd')
    return g
def thap(W, D, tang, k=0):   # tháp hỗn hợp: đế thương mại + thân kính, lam đứng
    g = Gop(); h = 3.5; b = 5; HB = 3 * 4.8; g.hop(-W / 2 - b, W / 2 + b, -D / 2 - b, D / 2 + b, 0, HB, 'kinhtm', 'bec'); H = HB + (tang - 3) * h
    for z in (4.6, 9.4, HB): g.hop(-W / 2 - b - .4, W / 2 + b + .4, -D / 2 - b - .4, D / 2 + b + .4, z - .35, z, 'tr2')
    m = ('tr2', 'kem', 'xam1')[k % 3]; g.hop(-W / 2, W / 2, -D / 2, D / 2, HB, H, 'kinhthap', 'bec')
    for t in range(int((H - HB) / h) + 1): z = HB + t * h; q = .9 if t % 1 == 0 else .3; g.hop(-W / 2 - q, W / 2 + q, -D / 2 - q, D / 2 + q, z - .16, z + .16, m); g.hop(-W / 2 - q, W / 2 + q, -D / 2 - q, -D / 2 - q + .06, z + .16, z + 1.05, 'kinhlan'); g.hop(-W / 2 - q, W / 2 + q, D / 2 + q - .06, D / 2 + q, z + .16, z + 1.05, 'kinhlan')
    for x in np.arange(-W / 2, W / 2 + .1, W / 6): [g.hop(x - .28, x + .28, s * D / 2, s * (D / 2 + 1.05), HB, H + (3 if abs(x) < W * .3 else 1.4), m) for s in (-1, 1)]
    for y in np.arange(-D / 2, D / 2 + .1, D / 4): [g.hop(s * W / 2, s * (W / 2 + 1.05), y - .28, y + .28, HB, H + 1.4, m) for s in (-1, 1)]
    g.hop(-W * .3, W * .3, -D * .3, D * .3, H, H + 5.5, m, 'xam1'); g.hop(-W * .22, W * .22, -D * .2, D * .2, H + 5.5, H + 9., 'kinhtm', 'tr2'); g.hop(-W / 2 - 3, -W / 2 + 6, -D / 2 - 4., -D / 2 - 1.4, HB, HB + .2, 'lat', 'beboi'); [g.bui(R.uniform(-W / 2 - 4, W / 2 + 4), s * (D / 2 + 3), HB + .8, 1.2, 1.2, 1.3, 'la1', 7, 4) for s in (-1, 1) for _ in range(6)]; return g
def khachsan(L, D, tang):   # khách sạn nghỉ dưỡng: khối cong nhẹ giật cấp, ban công trồng cây, bể bơi trước
    g = Gop(); h = 3.4; n = 18; cong_ = lambda u: -.10 * L * (1 - (2 * u) ** 2)
    for t in range(tang):
        z = 0 if t == 0 else 4.6 + (t - 1) * h; z1 = 4.6 if t == 0 else z + h; k = 1 - .05 * max(0, t - tang * .45); 
        for i in range(n):
            u0, u1 = -.5 + i / n, -.5 + (i + 1) / n
            if t > tang * .5 and (i < (t - tang * .5) * .9): continue
            x0, x1 = u0 * L, u1 * L; y0, y1 = cong_(u0), cong_(u1); P = lambda o: [(x0, y0 - o), (x1, y1 - o)]; q = [*P(D / 2), *P(-D / 2)[::-1]]; g.khoi(q, z, z1 - .02, 'kinhsanh' if t == 0 else 'kem', 'bec')
            for s in (-1, 1):
                a, b = np.array(P(-s * D / 2 - s * .0)); g.thanh(a + [.5, s * .03], b + [-.5, s * .03], .06, 0, 'kinhnha' if t else 'kinhsanh', z + .1, z + 2.7); g.thanh(a + [0, s * .7], b + [0, s * .7], 1.5, 0, 'tr2', z1 - .22, z1 - .02); g.thanh(a + [0, s * 1.38], b + [0, s * 1.38], .06, 0, 'kinhlan', z1 - .02, z1 + .95) if t < tang - 1 else None
                if t and (i * 7 + t * 3) % 4 == 0: c = (a + b) / 2; g.bui(c[0], c[1] + s * 1.25, z + .5, 1.5, .4, .5, 'la1', 7, 3); g.bui(c[0], c[1] + s * 1.5, z - .2, 1.2, .2, .7, 'la2', 6, 3)
                g.thanh(a + [-.08, s * .6], a + [.08, s * .6], 1.4, 0, 'gokt', z, z1) if i and i % 3 == 0 else None
    H = 4.6 + (tang - 1) * h; g.hop(-L * .1, L * .16, -D * .4 - .08 * L, D * .1 - .08 * L, H, H + 3.4, 'tr2', 'xam1'); yb = -D / 2 - .1 * L - 10; g.hop(-L * .3, L * .3, yb - 9, yb, -.05, .22, 'lat', 'beboi'); g.hop(-L * .34, L * .34, yb - 12, yb + 3, -.05, .12, 'lat'); [g.hop(x, x + .7, yb + .6, yb + 2.4, .12, .4, 'tr2') for x in np.arange(-L * .28, L * .28, 2.4)]; g.hop(-9, 9, D / 2 - .1 * L, D / 2 - .1 * L + 9, 4.2, 4.7, 'gokt', 'tr2'); [g.tru(x, D / 2 - .1 * L + 8, 0, 4.2, .25, 'tr2') for x in (-8, 8)]; return g
def mall(W, D, tang):
    g = Gop(); h = 4.9; H = tang * h; g.hop(-W / 2, W / 2, -D / 2, D / 2, 0, H + .12, 'kinhtm', 'xamnhat')
    for t in range(1, tang + 1): g.hop(-W / 2 - .5, W / 2 + .5, -D / 2 - .5, D / 2 + .5, t * h - .5, t * h, 'tr2')
    for s in (-1, 1):
        for i, x in enumerate(np.arange(-W / 2, W / 2, 1.1)):
            p = math.sin(i * .32) * .5 + .5; g.hop(x, x + .3, s * (D / 2 + .2), s * (D / 2 + .8), h, h + (H - h) * (.35 + .65 * p), 'gokt')
        for i, y in enumerate(np.arange(-D / 2, D / 2, 1.1)): p = math.sin(i * .4 + 1) * .5 + .5; g.hop(s * (W / 2 + .2), s * (W / 2 + .8), y, y + .3, h, h + (H - h) * (.35 + .65 * p), 'gokt')
    g.hop(-W * .16, W * .16, -D / 2 - 4, -D / 2, 0, H + 2.4, 'tr2', 'xam1'); g.hop(-W * .13, W * .13, -D / 2 - 4.06, -D / 2 - 4., .3, H + 1., 'kinhsanh'); [g.hop(x, x + 5, -4, 2, H, H + 2.2, 'xamnhat') for x in (-W * .35, W * .22)]; g.hop(-6, 6, 4, 12, H, H + .6, 'xamnhat', 'kinhtm'); return g
def mamnon(W, D):   # trường mầm non 2 tầng, khối màu, sân chơi
    g = Gop(); M = ('vangn', 'xanhn', 'hongn', 'lucn', 'camd'); D2_ = D * .42; y0 = D / 2 - D2_; g.hop(-W / 2, W / 2, y0, D / 2, 0, 7.6, 'tr2', 'bec'); n = 8; w = W / n
    for i in range(n):
        x = -W / 2 + i * w; [g.hop(x + .5, x + w - .5, y0, y0 - .06, z + .5, z + 2.9, 'kinhnha') for z in (0, 3.8)]; g.hop(x, x + .35, y0 - 1.8, y0, 0, 7.9, M[i % 5]); g.hop(x + .5, x + w - .5, D / 2, D / 2 + .06, 1, 2.8, 'kinhnha')
    g.hop(-W / 2, W / 2, y0 - 1.8, y0, 3.6, 3.85, 'tr2'); g.hop(-W / 2, W / 2, y0 - 1.75, y0 - 1.65, 3.85, 4.85, 'kinhlan'); g.hop(-W / 2 - .3, W / 2 + .3, y0 - 2., D / 2 + .3, 7.6, 8.1, 'tr2', 'lucn'); g.tru(-W * .3, y0 - 1, 0, 10.5, 4.2, 'vangn', 24); g.tru(-W * .3, y0 - 1, 10.5, 13.6, 4.9, 'camd', 24, .1)
    for x, y, r, m in ((-4, y0 - 7, 3.2, 'xanhn'), (3, y0 - 8.5, 2.4, 'vangn'), (10, y0 - 6.8, 3.4, 'hongn'), (16, y0 - 8, 2., 'lucn')): g.tru(x, y, .02, .08, r, m, 26)
    for x in (4, 12): y = y0 - 7; g.tru(x, y, 0, 2.6, .1, 'vangn'); g.tru(x + 1.5, y, 0, 2.6, .1, 'vangn'); g.hop(x - .2, x + 1.7, y - .8, y + .8, 1.3, 1.45, 'camd'); g.tru(x + .75, y, 2.6, 3.8, 1.5, 'xanhn', 8, .05); g.them([(x + 1.7, y - .4, 1.4), (x + 1.7, y + .4, 1.4), (x + 4.6, y + .4, .12), (x + 4.6, y - .4, .12)], [(0, 1, 2, 3)], 'vangn')
    return g
def nhatd(L, W):   # nhà thi đấu mái vòm
    g = Gop(); n = 14; g.hop(-L / 2, L / 2, -W / 2, W / 2, 0, 6.5, 'tr2'); [g.hop(x, x + .5, s * W / 2, s * (W / 2 + .5), 0, 7., 'xamnhat') for x in np.arange(-L / 2, L / 2, 4.6) for s in (-1, 1)]; [g.hop(-L / 2 + 1, L / 2 - 1, s * W / 2, s * (W / 2 + .06), 3.4, 6, 'kinhtm') for s in (-1, 1)]
    p = [(-W / 2 - 1.2 + (W + 2.4) * i / n, 6.5 + 5.4 * math.sin(math.pi * i / n)) for i in range(n + 1)]; v = [(x, a, b) for x in (-L / 2 - 1, L / 2 + 1) for a, b in p]; g.them(v, [(i, i + n + 1, i + n + 2, i + 1) for i in range(n)], 'xanhn'); [g.them([(s * (L / 2 + .02), a, b) for a, b in p], [tuple(range(n + 1))], 'kinhtm') for s in (-1, 1)]; return g
def rao(L, W):
    g = Gop(); P = [(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)]
    for a, b in zip(P, P[1:] + P[:1]): g.thanh(a, b, .05, 0, 'lucn', 3.4, 3.5); d = math.dist(a, b); [g.hop(x - .05, x + .05, y - .05, y + .05, 0, 3.5, 'lucn') for x, y in [(a[0] + (b[0] - a[0]) * i / int(d / 4), a[1] + (b[1] - a[1]) * i / int(d / 4)) for i in range(int(d / 4))]]
    for x, y in P: g.tru(x, y, 0, 12, .13, 'xamnhat', 8, .08); g.hop(x - .9, x + .9, y - .15, y + .15, 11.6, 12.4, 'denpha')
    return g
def clb(L=60):   # nhà câu lạc bộ golf: mái trắng lượn, kính lớn, sân hiên
    g = Gop(); D = 20; n = 24; g.hop(-L * .42, L * .42, -D * .38, D * .38, 0, 4.4, 'kinhsanh'); g.hop(-L * .3, L * .3, -D * .3, D * .3, 4.4, 8.2, 'kinhtm'); g.hop(-L * .47, L * .47, -D * .7, D * .55, -.1, .25, 'lat')
    f = lambda u: 6.2 + 3.6 * math.cos(u * math.pi) ** 2 * (1 if abs(u) < .5 else 0) + 1.2 * abs(u) * 2
    for i in range(n):
        u0, u1 = -.5 + i / n, -.5 + (i + 1) / n; a, b = u0 * L, u1 * L; z0, z1 = f(u0) + 1.6, f(u1) + 1.6; y = D * .62; v = [(a, -y, z0), (b, -y, z1), (b, y, z1), (a, y, z0), (a, -y, z0 + .45), (b, -y, z1 + .45), (b, y, z1 + .45), (a, y, z0 + .45)]; g.them(v, [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)], 'trangsang')
    for x in np.arange(-L * .44, L * .45, L * .11): [g.tru(x, s * D * .54, 0, f(x / L) + 1.6, .22, 'tr2') for s in (-1, 1)]
    [g.hop(x, x + 2.2, -D * .66, -D * .5, .25, .9, 'godam') for x in np.arange(-L * .4, L * .4, 5)]; return g
def nharong(k=1.):   # nhà rông: sàn cao, mái tranh vút
    g = Gop(); L, W = 16 * k, 8 * k; z = 2.4 * k; H = 19 * k; [g.tru(x, y, 0, z, .24 * k, 'godam', 8) for x in np.linspace(-L / 2 + .6, L / 2 - .6, 6) for y in (-W / 2 + .5, 0, W / 2 - .5)]; g.hop(-L / 2 - 1.2, L / 2 + 1.2, -W / 2 - .8, W / 2 + .8, z, z + .3 * k, 'sango'); g.hop(-L / 2, L / 2, -W / 2, W / 2, z + .3 * k, z + 2.9 * k, 'gokt'); [g.hop(x, x + 1. * k, s * W / 2, s * (W / 2 + .05), z + .8 * k, z + 2.3 * k, 'khung') for x in np.arange(-L / 2 + 1, L / 2 - 1, 2.8 * k) for s in (-1, 1)]
    n = 10; zz = lambda u: z + 2.6 * k + (H - z - 2.6 * k) * u ** .92; w = lambda u: (W / 2 + 1.5 * k) * (1 - u) ** .82 + .12; l = lambda u: L / 2 + 1.6 * k - 2.3 * k * u + .9 * k * max(0, u - .8) * 5
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for s in (-1, 1): v = [(-l(a), s * w(a), zz(a)), (l(a), s * w(a), zz(a)), (l(b), s * w(b), zz(b)), (-l(b), s * w(b), zz(b))]; g.them(v, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], 'tranh_')
        for s in (-1, 1): v = [(s * l(a) * .97, -w(a), zz(a)), (s * l(a) * .97, w(a), zz(a)), (s * l(b) * .97, w(b), zz(b)), (s * l(b) * .97, -w(b), zz(b))]; g.them(v, [(0, 1, 2, 3)], 'tranhd')
    g.hop(-l(1), l(1), -.2, .2, zz(1) - .1, zz(1) + .35, 'godam'); [g.thanh((x, -.1), (x, .1), .16, 0, 'dong', zz(1), zz(1) + 1.6 * k) for x in np.linspace(-l(1), l(1), 9)]; g.them([(-1.3 * k, -W / 2 - .8, z), (1.3 * k, -W / 2 - .8, z), (1.3 * k, -W / 2 - 4.6 * k, 0), (-1.3 * k, -W / 2 - 4.6 * k, 0)], [(0, 1, 2, 3)], 'godam'); return g
def nhadai(k=1.):   # nhà dài Ê Đê
    g = Gop(); L, W = 30 * k, 6.4 * k; z = 1.3 * k; [g.tru(x, y, 0, z, .16, 'godam', 6) for x in np.arange(-L / 2 + .5, L / 2, 3 * k) for y in (-W / 2 + .4, W / 2 - .4)]; g.hop(-L / 2 - 3 * k, L / 2 + .4, -W / 2 - .4, W / 2 + .4, z, z + .22, 'sango'); g.hop(-L / 2, L / 2, -W / 2, W / 2, z + .22, z + 2.5 * k, 'gokt'); [g.hop(x, x + 1.2 * k, s * W / 2, s * (W / 2 + .05), z + .9 * k, z + 2. * k, 'khung') for x in np.arange(-L / 2 + 1.2, L / 2 - 1.5, 3.2 * k) for s in (-1, 1)]
    h0, h1 = z + 2.2 * k, z + 6.2 * k; e = W / 2 + 1.1 * k; a, b = L / 2 + .8 * k, L / 2 + 2.6 * k; [g.them([(-a, s * e, h0), (a, s * e, h0), (b, 0, h1), (-b, 0, h1)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], 'tranh_') for s in (-1, 1)]; [g.them([(s * a, -e, h0), (s * a, e, h0), (s * b, 0, h1)], [(0, 1, 2)], 'gokt') for s in (-1, 1)]; g.hop(-b, b, -.16, .16, h1 - .08, h1 + .2, 'godam'); return g
def lamcong(L):   # nhà văn hoá lam gỗ, khối cong (theo phối cảnh)
    g = Gop(); n = 26; D = 17; H = 12.5; R_ = L * 1.1; f = lambda u: (R_ * math.sin(u * L / R_), R_ * (1 - math.cos(u * L / R_)))
    for i in range(n):
        u0, u1 = -.5 + i / n, -.5 + (i + 1) / n; p, q = np.array(f(u0)), np.array(f(u1)); t = (q - p) / np.hypot(*(q - p)); m = np.array([-t[1], t[0]]); g.khoi([tuple(p - m * D / 2), tuple(q - m * D / 2), tuple(q + m * D / 2), tuple(p + m * D / 2)], .3, H - .6, 'kinhsanh', 'bec'); g.khoi([tuple(p - m * (D / 2 + 1.2)), tuple(q - m * (D / 2 + 1.2)), tuple(q + m * (D / 2 + 1.2)), tuple(p + m * (D / 2 + 1.2))], H - .6, H, 'gokt', 'kem2')
        for s in (-1, 1):
            for k in (0, .33, .66): c = p + (q - p) * k + m * s * (D / 2 + .8); g.thanh(c - t * .12, c + t * .12, .6, 0, 'gokt', 2.6 if (i // 3) % 3 else .2, H)
            a, b = p + m * s * (D / 2 + .6), q + m * s * (D / 2 + .6); g.thanh(a, b, 1.3, 0, 'tr2', 4.3, 4.6)
    return g
def non(k=1.):   # nhà tròn mái tranh hình nón cụt (theo phối cảnh)
    g = Gop(); g.tru(0, 0, 0, .5, 21 * k, 'lat', 40); g.tru(0, 0, .5, 5.2, 13 * k, 'kinhsanh', 40); [g.tru(16 * k * math.cos(a), 16 * k * math.sin(a), 0, 5., .3, 'godam', 6) for a in np.arange(0, 6.28, math.tau / 24)]
    P = [(19.5, 4.6), (15.5, 7.), (10.5, 9.4), (6., 11.6), (3.6, 13.6)]
    for (r0, z0), (r1, z1) in zip(P, P[1:]): g.tru(0, 0, z0, z1, r0 * k, 'tranhd', 40, r1 * k)
    g.tru(0, 0, 13.6, 15.4, 3. * k, 'kinhsanh', 20); g.tru(0, 0, 15.3, 18.5, 4.6 * k, 'tranhd', 24, .3); return g
def baotang(k=1.):   # bảo tàng xoắn ốc trắng (theo phối cảnh hồ Ea Tam)
    g = Gop(); n = 90
    for i in range(n):
        a0, a1 = i / n * math.tau * 1.55, (i + 1) / n * math.tau * 1.55; r0, r1 = (25 - 14 * i / n) * k, (25 - 14 * (i + 1) / n) * k; w = 6.5 * k * (1 - .35 * i / n); h = 4 + 10 * i / n; p = lambda r, a: (r * math.cos(a), r * math.sin(a)); q = [p(r0 - w, a0), p(r0, a0), p(r1, a1), p(r1 - w, a1)]; g.khoi(q, 0, h, 'trangsang'); g.khoi([p(r0, a0), p(r0 + .1, a0), p(r1 + .1, a1), p(r1, a1)], h * .35, h * .8, 'kinhtm') if i % 6 else None
    return g
def quangtruong(r):
    g = Gop(); q = r * .3; g.tru(0, 0, 0, .55, q, 'da', 32); g.tru(0, 0, .5, .58, q * .9, 'beboi', 32); g.tru(0, 0, .5, 1.6, q * .3, 'tr2', 20); g.tru(0, 0, 1.5, 1.6, q * .5, 'tr2', 24); [g.la(0, 0, 1.8 + i * .5, .3 + .22 * i, .3 + .22 * i, .5, 40, .07, 'trangsang') for i in range(4)]
    for a in np.arange(0, 6.28, math.pi / 4): x, y = r * .78 * math.cos(a), r * .78 * math.sin(a); g.thanh((x - .9 * math.sin(a), y + .9 * math.cos(a)), (x + .9 * math.sin(a), y - .9 * math.cos(a)), .5, 0, 'sango', .35, .47)
    return g
def duquay():   # vòng quay (đứng yên trong mẫu; quay ở máy dựng)
    g = Gop(); Rv = 23
    for y in (-1.6, 1.6):
        for i in range(48): a, b = i * math.tau / 48, (i + 1) * math.tau / 48; p, q = (Rv * math.cos(a), Rv * math.sin(a)), (Rv * math.cos(b), Rv * math.sin(b)); v = [(p[0], y - .16, p[1]), (q[0], y - .16, q[1]), (q[0] * 1.018, y - .16, q[1] * 1.018), (p[0] * 1.018, y - .16, p[1] * 1.018)]; v += [(x, y + .16, z) for x, _, z in v]; g.them(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (3, 2, 6, 7)], 'trangsang')
        for i in range(16): a = i * math.tau / 16; c, s = math.cos(a), math.sin(a); g.them([(-s * .1, y, c * .1), (s * .1, y, -c * .1), (Rv * c + s * .1, y, Rv * s - c * .1), (Rv * c - s * .1, y, Rv * s + c * .1)], [(0, 1, 2, 3)], 'xamnhat')
    for i in range(16): a = i * math.tau / 16 + .1; x, z = Rv * math.cos(a), Rv * math.sin(a); g.tru(x, 0, z - 2.4, z - .3, 1.15, ('hongn', 'vangn', 'xanhn', 'lucn', 'camd')[i % 5], 10)
    return g
def chanquay():
    g = Gop(); [g.them([(s * 11 - .5, y - .4, 0), (s * 11 + .5, y - .4, 0), (.35, y - .4, 26), (-.35, y - .4, 26), (s * 11 - .5, y + .4, 0), (s * 11 + .5, y + .4, 0), (.35, y + .4, 26), (-.35, y + .4, 26)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)], 'trangsang') for s in (-1, 1) for y in (-3, 3)]; g.hop(-14, 14, -5, 5, 0, .6, 'lat'); return g
def leu(m1, m2):   # lều khu vui chơi
    g = Gop(); n = 16
    for i in range(n): a, b = i * math.tau / n, (i + 1) * math.tau / n; p = lambda r, t, z: (r * math.cos(t), r * math.sin(t), z); m = (m1, m2)[i % 2]; g.them([p(8, a, 4), p(8, b, 4), p(2.6, b, 7), p(2.6, a, 7), (0, 0, 10.5)], [(0, 1, 2, 3), (3, 2, 4)], m); g.them([p(8, a, 3.3), p(8, b, 3.3), p(8, b, 4), p(8, a, 4)], [(0, 1, 2, 3)], (m2, m1)[i % 2]); i % 2 == 0 and g.tru(7.6 * math.cos(a), 7.6 * math.sin(a), 0, 4, .12, 'trangsang', 6)
    g.tru(0, 0, 0, 3.2, 3.4, 'kem', 16); g.tru(0, 0, 10.4, 12.4, .06, 'trangsang', 5); g.hop(0, 1.4, -.03, .03, 11.6, 12.4, 'do'); return g
def co():
    g = Gop(); g.tru(0, 0, 0, 2.6, .05, 'trangsang', 5); g.hop(0, .95, -.02, .02, 1.95, 2.55, 'do'); return g
exec(cat_("def nguoi(a, q)", "NG = ["))
