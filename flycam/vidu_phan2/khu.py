import sys
from lo import *
def khung(o, goc): c, n = math.cos(D2(goc)), math.sin(D2(goc)); return lambda u, v: (o[0] + u * c - v * n, o[1] + u * n + v * c)
def kc(o, a=0.): return o['tron'].centroid
OSM = json.load(open('/root/vucut/phan2/nguon/osm.json'))
def ho_osm(i):
    from ban_do import xy
    e = next(e for e in OSM['elements'] if e['id'] == i); return Polygon([xy(p['lon'], p['lat']) for p in e['geometry']]).buffer(0)
def lap(K, mac='lk', **q):   # xếp nhà cho mọi ô theo loại
    for o in K.O:
        l = o['loai'] or mac; k = o['k']
        if l in QC: K.xep(o['nho'], l, he=k.get('he', 3.), day=k.get('day'), tang=k.get('tang'), cach=k.get('cach', 0))
        elif l == 'lkbt': K.xep(o['nho'], 'lk')
def nha_sau(K):   # sau khi K.ve(): cảnh quan từng ô
    for o in K.O:
        l = o['loai']; k = o['k']; 
        if l == 'cv': K.vuon(o, ho=k.get('ho', True), cay=k.get('cay', 1.))
        elif l == 'bai': K.bai(o, k.get('goc', 0))
        elif l in QC and l != 'nen':
            g = unary_union(dg(o['tron'].buffer(-4.5))).difference(unary_union([c[0].buffer(.6) for c in K.CO if c[0].distance(o['nho']) < 1] or [Polygon()])).buffer(-1.6)
            if not g.is_empty and g.area > 60: K.rung(g, .5, (1.6, 3.2))
            if l in ('bt', 'sl', 'btn'):
                for R_, l2, a, b, n, D in K.CO:
                    if l2 == l and o['nho'].contains(R_.centroid): t = (b - a) / np.hypot(*(b - a)); [K.cay(*(a + t * u + n * w), K.G.uniform(1.3, 2.1)) for u, w in ((7.5, 1.6), (np.hypot(*(b - a)) - 1.2, 2.), (3., D - 1.2), (9., D - 1.)) if K.G.random() < .7]
def ngoai_cay(K, r=120, day=.35):   # cây quanh khu theo ảnh vệ tinh
    im = K.sat; L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(int); H = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = ((L[..., 1] < 125) & (H[..., 2] < 150)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((max(3, int(1.6 / K.r)),) * 2, np.uint8))
    v = np.zeros((K.N, K.N), np.uint8)
    for p in dg(K.P.buffer(r)): cv2.fillPoly(v, [np.round(K.px(p.exterior.coords)).astype(np.int32)], 1)
    for p in dg(K.P.buffer(2)): cv2.fillPoly(v, [np.round(K.px(p.exterior.coords)).astype(np.int32)], 0)
    for p in [q for g in K.cam for q in dg(g)]: cv2.fillPoly(v, [np.round(K.px(p.exterior.coords)).astype(np.int32)], 0)
    dt = cv2.distanceTransform(m & v, 2, 5) * K.r; ys, xs = np.nonzero(dt > .8); i = K.G.permutation(len(ys)); luoi = {}; n = 0; nmax = int(day * len(ys) * K.r ** 2 / 14)
    for j in i[:120000]:
        if n > min(nmax, 5200): break
        d = dt[ys[j], xs[j]]; q = min(4.2, max(1.5, d * K.G.uniform(.7, 1.2) + .8)); x, y = K.cx - K.R + xs[j] * K.r, K.cy + K.R - ys[j] * K.r; g = (int(x // 5), int(y // 5))
        if any((a - x) ** 2 + (b - y) ** 2 < (.66 * (q + e)) ** 2 for u in (-1, 0, 1) for w in (-1, 0, 1) for a, b, e in luoi.get((g[0] + u, g[1] + w), ())): continue
        luoi.setdefault(g, []).append((x, y, q)); K.cay(x, y, q, 'n'); n += 1
# ============ 1 · HÒA THẮNG 27 ha: 528 lô đất nền, 184 liền kề, 27 biệt thự, ~800 căn NOXH, mầm non, thể thao, công viên, bãi xe
def k1():   # đúng bản đồ quy hoạch anh Vũ gửi 30/12/2026: khu tam giác 26,79 ha (toạ độ đọc trên ảnh phóng 2,3 lần)
    T = lambda L: [(-2585 + (510 + x / 2.3 - 940) * 1.1376, -2501 - (240 + y / 2.3 - 408) * 1.1376) for x, y in L]
    P = T([(40, 50), (60, 38), (420, 92), (870, 160), (1140, 192), (1300, 198), (1460, 196), (1640, 182), (1900, 155), (1915, 182), (1010, 1285), (985, 1297), (962, 1285)]); K = Khu('k1', P, hat=1, ven=230, r=.27)
    O = [('nen', [(62, 58), (92, 52), (322, 368), (298, 384)]), ('nen', [(165, 80), (225, 78), (395, 305), (345, 345)]), ('truong', [(310, 150), (520, 175), (545, 215), (425, 288), (395, 270)]), ('nen', [(290, 80), (503, 112), (503, 143), (290, 117)]), ('nen', [(565, 126), (1125, 196), (1125, 257), (548, 182)]), ('nen', [(1175, 200), (1465, 199), (1465, 262), (1170, 260)]),
         ('nen', [(318, 425), (348, 408), (552, 690), (527, 706)]), ('nen', [(375, 385), (430, 345), (635, 625), (580, 665)]), ('cv', [(470, 345), (520, 315), (700, 555), (645, 605)]), ('lk', [(560, 265), (620, 235), (805, 490), (755, 535)]), ('cv', [(715, 295), (760, 250), (990, 280), (990, 318), (880, 322), (770, 375)]), ('bai', [(1010, 282), (1220, 290), (1285, 335), (1235, 385), (1150, 325), (1010, 318)]),
         ('lk', [(800, 410), (880, 342), (1135, 345), (1205, 415), (1150, 475), (1085, 430), (905, 430), (845, 470)]), ('tt', [(875, 505), (920, 472), (1085, 480), (1120, 515), (1030, 635), (950, 635)]), ('bt', [(790, 575), (850, 535), (935, 655), (880, 700)]), ('bt', [(1200, 590), (1150, 540), (1050, 655), (1105, 705)]), ('bt', [(945, 665), (1040, 665), (1040, 745), (945, 745)]), ('cv', [(885, 705), (935, 668), (938, 745), (915, 745)]), ('cv', [(1048, 667), (1100, 710), (1070, 745), (1048, 745)]),
         ('nen', [(695, 640), (740, 612), (860, 755), (800, 800)]), ('nen', [(1115, 750), (1245, 622), (1290, 665), (1165, 810)]), ('nen', [(615, 705), (665, 668), (780, 820), (725, 865)]), ('nen', [(1195, 830), (1320, 690), (1365, 730), (1245, 875)]), ('nen', [(562, 748), (590, 733), (707, 882), (683, 905)]), ('nen', [(1275, 895), (1398, 752), (1422, 772), (1297, 925)]),
         ('noxh', [(765, 900), (900, 790), (1085, 795), (1215, 910), (1040, 1130), (930, 1130)]), ('nen', [(712, 935), (737, 920), (905, 1148), (884, 1172)]), ('nen', [(1055, 1150), (1235, 933), (1262, 950), (1078, 1170)]), ('cv', [(915, 1165), (1052, 1165), (1050, 1190), (985, 1272)]),
         ('lk', [(1260, 410), (1355, 300), (1410, 345), (1290, 480)]), ('bt', [(1185, 500), (1245, 430), (1290, 480), (1240, 545)]), ('cv', [(1300, 555), (1490, 335), (1535, 385), (1350, 610)]), ('nen', [(1360, 630), (1580, 380), (1625, 420), (1405, 685)]), ('nen', [(1435, 705), (1652, 440), (1674, 460), (1450, 738)]), ('nen', [(1535, 275), (1600, 198), (1650, 235), (1580, 318)]), ('nen', [(1612, 350), (1740, 192), (1785, 217), (1660, 380)]), ('nen', [(1690, 405), (1888, 165), (1908, 185), (1717, 428)]),
         ('cv', [(1478, 200), (1525, 199), (1482, 256)]), ('cv', [(1620, 198), (1692, 194), (1658, 224)])]
    for l, q in O: g = Polygon(T(q)).buffer(0); K.O.append({'nho': g, 'tron': g.buffer(-3).buffer(3), 'loai': l, 'k': {'he': 0} if l != 'cv' else {'he': 0, 'ho': False}}) if hasattr(K, 'O') else setattr(K, 'O', [{'nho': g, 'tron': g.buffer(-3).buffer(3), 'loai': l, 'k': {'he': 0}}])
    K.tay = 1; B = unary_union([o['tron'].buffer(3.2, join_style=1) for o in K.O]); K.nhua0 = K.P.difference(B).buffer(-.6).buffer(.6)
    NG = [(T([(400, -20), (520, 145) if 0 else (30, 5), (500, 620), (960, 1345)]), 34, 5), (T([(2010, 85), (1500, 700), (960, 1345)]), 34, 5), (T(cong([(-60, -20), (300, 40), (700, 105), (1100, 155), (1500, 155), (2010, 85)])), 28, 4)]; NG[0] = (T([(-60, -115), (30, 5), (960, 1345), (1060, 1478)]), 34, 5); NG[1] = (T([(2090, -10), (960, 1345), (850, 1477)]), 34, 5)
    dai_ = lambda L, k=330: [tuple(np.array(L[0]) + (np.array(L[0]) - L[1]) / np.hypot(*(np.array(L[0]) - L[1])) * k), *L, tuple(np.array(L[-1]) + (np.array(L[-1]) - L[-2]) / np.hypot(*(np.array(L[-1]) - L[-2])) * k)]; NG = [(dai_(L), w, p) for L, w, p in NG]
    for L, n in ((((120, 56), (333, 356), (361, 396), (566, 678), (602, 719), (716, 873), (751, 910), (912, 1132)), 5), (((1838, 188), (1662, 405), (1650, 440), (1420, 695), (1382, 741), (1260, 885), (1225, 922), (1058, 1130)), 5), (((255, 105), (415, 312), (450, 345), (640, 615), (680, 654), (788, 808)), 4), (((1557, 383), (1355, 620), (1305, 678), (1182, 818)), 4), (((295, 133), (512, 159), (560, 206), (1130, 279), (1515, 277)), 4), (((640, 222), (845, 500), (745, 575), (868, 742)), 3), (((345, 372), (490, 300)), 1), (((575, 690), (750, 580), (870, 490)), 2), (((720, 890), (890, 768), (1085, 770), (1240, 900)), 3), (((1130, 490), (1230, 590), (1105, 725)), 2), (((880, 330), (790, 400), (845, 500)), 2)): K.duong_.append((LineString(T(L)), 9., 0., 0, n, 7, True))
    def ngan(g):   # hai dãy lưng tựa lưng: chia đều bề ngang ô
        c = np.array(g.minimum_rotated_rectangle.exterior.coords); w = min(np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1]))); return min(15.6, (w - 1.9) / 2) if w > 23 else None
    q = {k: QC[k] for k in ('nen', 'lk', 'bt')}; QC['nen'] = (6.9, 15.6, 0, 15.6); QC['lk'] = (5.6, 15.8, .9, 14.6); QC['bt'] = (17, 15.6, 2.6, 12.); K.ngoai = [LineString(o['nho'].exterior.coords) for o in K.O]; K.cam = [LineString(L).buffer(w / 2 + 5) for L, w, _ in NG]
    for o in K.O:
        if o['loai'] in QC and K.xep(o['nho'], o['loai'], he=.3, day=ngan(o['nho']) if o['loai'] == 'nen' else None) < o['nho'].area / 190 and o['loai'] == 'nen': m0 = [v for v in K.CO if o['nho'].contains(v[0].centroid)]; K.CO = [v for v in K.CO if not o['nho'].contains(v[0].centroid)]; K.vat = [v for v in K.vat if not o['nho'].contains(Point(v[1], v[2]))]; K.xep(o['nho'], 'nen', he=.3, day=11.6)
    QC.update(q); n8 = K.duong_; K.duong_ = []; K.ve(); K.duong_ = n8; [K.net(L.intersection(K.nhua0.buffer(-1)), .17, (240, 238, 226), dut=(3, 5)) for L, *_ in n8]
    for L, w, p in NG:
        L = LineString(L); K.to(L.buffer(w / 2 + 4).difference(K.P), (186, 178, 164), nh=.4); K.to(L.buffer(w / 2).difference(K.P), (72, 74, 78), nh=.5)
    for L, w, p in NG:
        L = LineString(L); L2 = L.difference(unary_union([LineString(M).buffer(u / 2 + 6) for M, u, _ in NG if M is not None and LineString(M).distance(L) < 1 and not LineString(M).equals(L)])); K.to(L2.buffer(p / 2, cap_style=2), (100, 134, 62), nh=1.); [K.hang(g, 10, 2.3) for g in getattr(L2, 'geoms', [L2]) if g.length > 20]
        for k in (-1, 1): [K.net(g.parallel_offset(k * (p / 2 + (w - p) / 4), 'left'), .2, (238, 238, 232), dut=(4, 7)) for g in getattr(L2, 'geoms', [L2]) if g.length > 20]
    nha_sau(K); c = {i: kc(o) for i, o in enumerate(K.O)}
    x, y = c[2].x, c[2].y; K.dat('mamnon', x - 4, y + 4, -8, 46, 24); K.san(*T([(998, 545)])[0], 0, 'bong'); K.dat('nhatd', *T([(998, 612)])[0], 0, 30, 15)
    for x, y, L, g in ((850, 905, 56, 0), (990, 850, 58, 0), (1125, 905, 56, 0), (890, 985, 58, 0), (1085, 985, 58, 0), (985, 920, 50, 0), (985, 1060, 58, 0)): K.dat('noxh', *T([(x, y)])[0], g, L, 15, 9)
    K.rung(K.O[25]['nho'].buffer(-4), .3, (1.8, 3.2), 'x', unary_union([Point(T([(x, y)])[0]).buffer(33) for x, y in ((850, 905), (990, 850), (1125, 905), (890, 985), (1085, 985), (985, 920), (985, 1060))]))
    K.them_lan = [dict(L=L, w=w, ph=p, n=12, v=14) for L, w, p in NG]
    D = lambda x, y: T([(x, y)])[0]; K.diem = {'giua': D(985, 560), 'nen': D(520, 560), 'nen2': D(560, 520), 'lk': D(1000, 385), 'bt': D(985, 640), 'noxh': D(985, 950), 'mamnon': D(425, 210), 'nhatd': D(998, 612), 'tt': D(998, 550), 'cv': D(585, 460), 'bai': D(1150, 310)}; return K
# ============ 2 · TỔ DÂN PHỐ 8 (Lô 11): 19,25 ha, 2–5 tầng
def k2():
    P = [(-2712, 3574), (-2394, 3782), (-2293, 3634), (-2424, 3546), (-2307, 3377), (-2189, 3450), (-2167, 3430), (-2146, 3439), (-2098, 3372), (-2302, 3240), (-2170, 3106), (-2256, 2962), (-2475, 3240)]; K = Khu('k2', P, hat=2, ven=190); F = khung((-2712, 3574), 33.2); W = lambda u, w: F(u, -w)
    K.duong([W(88, -5), W(88, 395), W(120, 520), W(168, 640)], 18, phan=4, xe=6); K.duong([W(-5, 60), W(400, 60)], 11); K.duong([W(-5, 116), W(400, 116)], 13); K.duong([W(196, -5), W(196, 175)], 11); K.duong([W(300, -5), W(300, 160)], 11)
    for w in (172, 228, 284, 340): K.duong([W(-5, w), W(205, w)], 10, xe=1)
    K.duong([W(-5, 396), W(420, 396)], 13); K.duong([W(-5, 452), W(190, 452)], 10); K.duong([W(214, 340), W(214, 460)], 10); K.duong([W(318, 340), W(318, 480)], 10); K.duong([W(0, 514), W(260, 514)], 11); K.duong([W(0, 580), W(300, 580)], 10); K.duong([W(0, 640), W(300, 640)], 10)
    K.ngoai = [LineString([(-2712, 3574), (-2475, 3240), (-2250, 2950)]), LineString([(-2712, 3574), (-2394, 3782)])]; K.chia(); K.cam = []
    for o in K.O:
        o['loai'] = 'lk' if o['nho'].area > 900 else 'cv'
        if o['loai'] == 'cv': o['k'] = {'ho': False}
    for (u, w), l, k in (((40, 30), 'sh', {'tang': 5}), ((140, 30), 'sh', {'tang': 5}), ((250, 30), 'sh', {'tang': 5}), ((345, 30), 'tm', {}), ((40, 88), 'sh', {'tang': 4}), ((250, 88), 'cv', {}), ((140, 88), 'cv', {'ho': False}), ((345, 88), 'noxh', {}), ((250, 140), 'noxh', {}), ((345, 140), 'noxh', {}), ((140, 312), 'truong', {}), ((140, 256), 'tt', {}), ((265, 368), 'bt', {}), ((370, 368), 'bt', {}), ((265, 425), 'bt', {}), ((370, 425), 'bt', {}), ((150, 425), 'bt', {})): K.loai(*W(u, w), l, **k)
    lap(K); K.ve(); nha_sau(K)
    K.dat('mall', *W(340, 31), 33.2, 54, 32, 4); [K.dat('noxh', *W(u, w), 33.2, L, 14, 5) for u, w, L in ((248, 140, 62), (345, 88, 60), (344, 134, 58))]; K.dat('truong', *W(142, 305), 33.2, 60, 14); K.san(*W(142, 256), 33.2, 'ro'); K.san(*W(176, 256), 33.2, 'ro') if 0 else None
    K.diem = {'giua': W(170, 230), 'sh': W(140, 20), 'mall': W(347, 30), 'truong': W(142, 305), 'cv': W(250, 88), 'bt': W(300, 400), 'lk': W(40, 300), 'noxh': W(300, 120)}; return K
# ============ 3 · LÀNG VĂN HÓA (Lô 10): 46 ha quanh hồ Ea Nao, 3–6 tầng — bám ảnh phối cảnh của tỉnh
def k3():
    P = [(-2618, 2372), (-2420, 2528), (-2312, 2622), (-2236, 2722), (-2212, 2764), (-2018, 2742), (-1885, 2690), (-1832, 2655), (-1778, 2691), (-1754, 2667), (-1746, 2518), (-1781, 2389), (-1809, 2303), (-1814, 2225), (-1907, 2145), (-1919, 2066), (-2043, 2009), (-2151, 2058), (-2206, 2064), (-2279, 1975), (-2340, 1978), (-2475, 2183), (-2350, 2195), (-2350, 2330), (-2561, 2320)]; K = Khu('k3', P, hat=3, ven=190)
    ho = Polygon(cong([(-1800, 2660), (-1772, 2600), (-1785, 2520), (-1800, 2430), (-1812, 2330), (-1850, 2250), (-1905, 2180), (-1958, 2110)]) + cong([(-1958, 2110), (-2010, 2140), (-2068, 2190)], 6) + cong([(-2068, 2190), (-2030, 2225), (-1965, 2245), (-1920, 2300), (-1880, 2370), (-1862, 2450), (-1850, 2540), (-1830, 2620), (-1800, 2660)])).buffer(0).buffer(-3); K.ho = ho
    T = (-2195, 2512); K.tron(T, 66, 12); K.duong([(-2425, 2502), (-2262, 2510)], 20, phan=5, xe=4); K.duong(cong([(-2195, 2578), (-2198, 2640), (-2206, 2770)]), 13); K.duong(cong([(-2130, 2512), (-2060, 2513), (-2010, 2515), (-1905, 2520)]), 12); K.duong([(-2190, 2446), (-2188, 2300), (-2186, 2195), (-2208, 2030)], 13)
    K.duong(cong([(-2012, 2745), (-2010, 2640), (-2004, 2520), (-2040, 2395), (-2100, 2335), (-2186, 2308)]), 12); K.duong([(-2206, 2706), (-2010, 2712)], 11); K.duong([(-2198, 2612), (-2008, 2618), (-1890, 2622)], 11)
    ven = cong([(-1885, 2688), (-1900, 2600), (-1912, 2500), (-1935, 2400), (-1985, 2310), (-2060, 2262), (-2140, 2220), (-2186, 2195)]); K.duong(ven, 11); K.duong(cong([(-2186, 2195), (-2120, 2170), (-2090, 2160), (-2020, 2110), (-1965, 2075), (-1925, 2085), (-1890, 2092)]), 10)
    K.duong([(-2530, 2405), (-2188, 2412)], 11); K.duong([(-2350, 2330), (-2350, 2412)], 11); K.duong([(-2350, 2310), (-2188, 2308)], 11); K.duong([(-2350, 2225), (-2188, 2222)], 11); K.duong([(-2420, 2140), (-2192, 2146)], 10); K.duong([(-2350, 2190), (-2350, 2145)], 9); K.duong([(-2270, 2412), (-2270, 2146)], 10)
    K.ngoai = [LineString([(-2618, 2372), (-2420, 2528), (-2312, 2622), (-2236, 2722), (-2212, 2764)]), LineString([(-2475, 2183), (-2340, 1978)]), LineString([(-2350, 2195), (-2350, 2330)])]; K.chia(); K.cam = []
    for o in K.O:
        c = kc(o); g = o['nho']; o['loai'] = 'lk'
        if g.area < 1500: o['loai'] = 'cv'; o['k'] = {'ho': False}
        if g.intersects(ho): o['loai'] = 'ho'
        elif c.x > -2005 and c.y > 2300: o['loai'] = 'bt'
        elif c.y > 2530 and c.x < -2210: o['loai'] = 'sh'; o['k'] = {'tang': 5}
        elif c.x < -2200 and c.y > 2412 and c.x < -2262: o['loai'] = 'sh'; o['k'] = {'tang': 5}
    for (x, y), l, k in ((T, 'rong', {}), ((-2105, 2460), 'vh', {}), ((-2130, 2270), 'vh', {}), ((-2150, 2140), 'cv', {}), ((-2105, 2080), 'non', {}), ((-2230, 2060), 'bt', {}), ((-2105, 2565), 'sh', {'tang': 4}), ((-2100, 2660), 'lk', {}), ((-2120, 2365), 'vh', {})): K.loai(x, y, l, **k)
    lap(K); [K.xep(o['nho'], 'bt', bo=ho.buffer(20), cach=2) for o in K.O if o['loai'] == 'ho']; K.ve(); nha_sau(K); chi = unary_union([o['nho'] for o in K.O if o['loai'] == 'ho']); g = chi.difference(ho.buffer(5)); K.to(g, (104, 138, 62), nh=1.3); K.nuoc(ho, 1.6); K.loi(LineString(ho.exterior.coords).buffer(9).exterior.intersection(chi), 3.); K.rung(g.buffer(-3), .42, (2., 4.2), 'x', unary_union([ho.buffer(12)] + [c[0].buffer(1) for c in K.CO])); K.hang(LineString(ho.buffer(13).exterior.coords).intersection(chi) if 0 else LineString(ho.buffer(5.5).exterior.coords), 11, 2.2)
    K.to(Point(T).buffer(57), (204, 186, 156), nh=.4); K.to(Point(T).buffer(40), (110, 146, 66), nh=1.2); K.to(Point(T).buffer(24), (196, 164, 126), nh=.4); [K.loi([(T[0] + 24 * math.cos(a), T[1] + 24 * math.sin(a)), (T[0] + 57 * math.cos(a), T[1] + 57 * math.sin(a))], 6) for a in np.arange(4) * math.pi / 2]; K.dat('nharong', *T, 0, 1.5); [K.dat('nhadai', T[0] + 33 * math.cos(a), T[1] + 33 * math.sin(a), math.degrees(a) + 90, .8) for a in np.arange(4) * math.pi / 2 + math.pi / 4]; [K.cay(T[0] + 50 * math.cos(a), T[1] + 50 * math.sin(a), 3., 'c') for a in np.arange(0, 6.28, .26)]
    for o in K.O:
        if o['loai'] == 'vh': c = kc(o); K.to(o['tron'].buffer(-3), (190, 176, 154), nh=.6); K.to(o['tron'].buffer(-9), (108, 142, 64), nh=1.2)
        if o['loai'] == 'non': K.to(o['tron'].buffer(-3), (96, 130, 58), nh=1.4)
    K.dat('lamcong', -2118, 2470, 20, 74); K.dat('lamcong', -2120, 2362, 28, 62); K.dat('nhadai', -2130, 2262, 28, 1.3); K.dat('nhadai', -2090, 2290, 40, 1.1); K.dat('non', -2060, 2075, 15, 1.); K.to(Point(-2060, 2075).buffer(27), (196, 180, 150)); t = unary_union([Point(-2118, 2470).buffer(44), Point(-2120, 2362).buffer(38), Point(-2060, 2075).buffer(29), Point(-2130, 2262).buffer(24), Point(-2090, 2290).buffer(22)])
    for o in K.O:
        if o['loai'] in ('vh', 'non'): K.rung(o['tron'].buffer(-5), .75, (2.4, 4.6), 'x', t)
    K.diem = {'giua': (-2150, 2370), 'rong': T, 'lk': (-2270, 2265), 'bt': (-1955, 2560), 'sh': (-2330, 2560), 'ho': (-1920, 2300), 'vh': (-2118, 2470), 'non': (-2060, 2075)}; return K
# ============ 4 · LÔ 12: 4,46 ha, 217 căn liền kề 2–3 tầng, theo sơ đồ khu đất
def k4():
    P = [(-60, -853), (150, -750), (240, -902), (42, -1028)]; K = Khu('k4', P, hat=4, ven=230, r=.2); F = khung((-60, -853), 28); W = lambda u, w: F(u, -w)
    K.duong([W(44, 41.8), W(44, 190)], 9, xe=1); K.duong([W(194, 0), W(194, 200)], 9, xe=1); [K.duong([W(44, w), W(194, w)], 9, xe=1) for w in (88.4, 135)]; K.duong([W(-30, 41.8), W(260, 41.8)], 9, xe=1); K.duong([W(92, 88.4), W(92, 135)], 8, xe=0)
    K.ngoai = [LineString([P[i], P[(i + 1) % 4]]) for i in range(4)]; K.chia(); K.cam = []
    for o in K.O: o['loai'] = 'lk' if o['nho'].area > 700 else 'cv'; o['k'] = {'he': 1.5} if o['loai'] == 'lk' else {'ho': False}
    K.loai(*W(68, 112), 'cv', ho=False); q = QC['lk']; QC['lk'] = (6.1, 16.9, 1.2, 13.6); lap(K); QC['lk'] = q; K.ve(); nha_sau(K); K.diem = {'giua': W(112, 92), 'cv': W(68, 112), 'mat': W(110, 178)}; return K
# ============ 5 · HỒ EA KAO: sân golf 18 lỗ + biệt thự gần hồ (bám phối cảnh của tỉnh: dải biệt thự ven hồ, đường cong, golf phía trong, nhà câu lạc bộ phía nam)
def k5():
    P = cong([(-5476, -8246), (-5410, -8040), (-5220, -7982), (-5039, -7941), (-4956, -7776), (-4750, -7809), (-4584, -7677), (-4452, -7743), (-4394, -7858), (-4221, -7941), (-4064, -8040), (-3973, -8263), (-4039, -8552), (-4221, -8717), (-4576, -8800), (-4865, -8808), (-5072, -8701), (-5187, -8503), (-5295, -8370), (-5476, -8246)], 6); K = Khu('k5', P, hat=5, r=.45, ven=140)
    chinh = cong([(-4997, -8899), (-5047, -8800), (-5138, -8618), (-5187, -8436), (-5154, -8288), (-5030, -8180), (-4865, -8106), (-4700, -8023), (-4518, -7941), (-4328, -7933), (-4188, -7891)], 12); K.duong(chinh, 20, phan=5, xe=8); L = LineString(chinh); K.chia(); K.cam = [ho_osm(161021638)]
    tr = [g for g in dg(K.P.difference(L.buffer(13)))]; bac = max((g for g in tr if g.centroid.y > -8180), key=lambda g: g.area); nam = max((g for g in tr if g is not bac), key=lambda g: g.area)
    K.O = []; K.duong(cong([(-5377, -8189), (-5278, -8123), (-5121, -8090), (-4997, -8023), (-4890, -7933), (-4750, -7891), (-4617, -7809), (-4513, -7798)], 10), 9, xe=2); K.duong(cong([(-5361, -8246), (-5262, -8213), (-5146, -8164), (-5039, -8106), (-4931, -8023), (-4807, -7970), (-4659, -7908), (-4518, -7867)], 10), 9, xe=2)
    for a, b in (((-5187, -8370), (-5278, -8123)), ((-5055, -8205), (-5121, -8090)), ((-4865, -8106), (-4915, -7916)), ((-4692, -8023), (-4683, -7850)), ((-4518, -7941), (-4527, -7792))): K.duong([a, b], 9, xe=1)
    K.chia(); K.O = [o for o in K.O if o['nho'].centroid.within(bac.buffer(20)) and o['nho'].area < 1.2e5]
    for o in K.O: o['loai'] = 'bt' if o['nho'].area > 1500 else 'cv'; o['k'] = {'cach': 2.5} if o['loai'] == 'bt' else {'ho': False}
    lap(K); K.ve(); nha_sau(K); V = nam
    ho = [Polygon(cong([(-4931, -8436), (-4865, -8470), (-4783, -8552), (-4700, -8569), (-4692, -8536), (-4774, -8494), (-4849, -8412), (-4906, -8387), (-4931, -8436)])), Polygon(cong([(-4518, -8436), (-4436, -8412), (-4345, -8461), (-4328, -8527), (-4419, -8544), (-4494, -8511), (-4518, -8436)])), Polygon(cong([(-4270, -8123), (-4188, -8114), (-4155, -8180), (-4213, -8230), (-4279, -8197), (-4270, -8123)])), Polygon(cong([(-4650, -8222), (-4584, -8189), (-4535, -8246), (-4601, -8296), (-4650, -8222)]))]
    FW = [[(-4915, -8668), (-5014, -8552), (-5072, -8370)], [(-5014, -8321), (-4948, -8246), (-4807, -8205)], [(-4783, -8156), (-4650, -8114), (-4518, -8065)], [(-4452, -8023), (-4337, -8032), (-4196, -8040)], [(-4122, -8098), (-4064, -8222), (-4056, -8370)], [(-4089, -8453), (-4147, -8552), (-4229, -8635)], [(-4304, -8659), (-4452, -8676), (-4584, -8693)], [(-4634, -8717), (-4750, -8742), (-4849, -8742)], [(-4865, -8602), (-4915, -8552), (-4964, -8486)], [(-4799, -8370), (-4865, -8337), (-4956, -8329)], [(-4766, -8288), (-4700, -8255), (-4683, -8180)], [(-4477, -8156), (-4386, -8123), (-4320, -8081)], [(-4337, -8246), (-4270, -8296), (-4171, -8296)], [(-4171, -8387), (-4221, -8461), (-4287, -8569)], [(-4386, -8610), (-4485, -8602), (-4617, -8626)], [(-4650, -8511), (-4617, -8420), (-4650, -8346)], [(-4568, -8362), (-4477, -8321), (-4394, -8313)], [(-4717, -8651), (-4692, -8610), (-4601, -8536)]]
    clb = Point(-4807, -8676).buffer(1); nha = box(-5120, -8990, -5060, -8900); C = (-5022, -8709); vc_ = Point(-4943, -8676).buffer(56); K.golf(V, FW, ho, vc_); K.to(vc_.buffer(-14), (196, 186, 168), nh=.4); K.dat('clb', -4939, -8672, 60, 62); K.bai(affinity.rotate(box(-5150, -8965, -5095, -8935), 60), 60) if 0 else None
    K.dat('khachsan', -5324, -8213, 40, 70, 16, 9); K.to(Point(-5324, -8213).buffer(48).intersection(K.P), (190, 178, 156)); 
    K.rung(unary_union([o['tron'] for o in K.O if o['loai'] == 'bt']).buffer(-9), .12, (2, 3.4)); ria = bac.difference(unary_union([o['nho'].buffer(2) for o in K.O] + [K.nhua0.buffer(3)])); K.to(ria, (98, 134, 60), nh=1.3); K.rung(ria.buffer(-3), .3, (2.6, 5), 'x', Point(-5324, -8213).buffer(50))
    K.diem = {'giua': (-4700, -8222), 'golf': (-4535, -8370), 'bt': (-5030, -8073), 'clb': (-5014, -8717), 'ho': (-5196, -7809)}; return K
# ============ 6 · HỒ EA TAM: 62,34 ha phía nam và đông hồ, bám phối cảnh của tỉnh (nhà phố dọc Võ Nguyên Giáp, biệt thự bậc thang, vòng cung, công viên lõi)
def k6():
    P = [(-5560, -1010), (-5440, -1105), (-5290, -1112), (-5020, -1092), (-4880, -1040), (-4790, -960), (-4740, -880), (-4730, -760), (-4660, -640), (-4590, -500), (-4510, -425), (-4400, -440), (-4290, -480), (-4210, -620), (-4190, -800), (-4210, -1000), (-4260, -1200), (-4300, -1370), (-4330, -1470), (-4500, -1455), (-4800, -1400), (-5140, -1325), (-5450, -1265), (-5560, -1250)]; K = Khu('k6', P, hat=6, r=.32, ven=160, cx=-4860, cy=-860, R=980)
    K.duong(cong([(-5560, -1090), (-5440, -1168), (-5280, -1180), (-5040, -1165), (-4860, -1120), (-4720, -1040), (-4650, -950)]), 12, xe=4); K.duong([(-5560, -1218), (-5450, -1230), (-5140, -1286), (-4800, -1360), (-4520, -1412)], 10, xe=3)
    for a, b in (((-5400, -1172), (-5385, -1240)), ((-5200, -1175), (-5185, -1278)), ((-5010, -1160), (-4985, -1320)), ((-4830, -1108), (-4800, -1360))): K.duong([a, b], 10, xe=1)
    K.duong(cong([(-5185, -1228), (-5010, -1244), (-4815, -1244)]), 9, xe=1)
    C = (-4310, -760); cu = lambda r, a0, a1, n=40: [(C[0] + r * math.cos(D2(a)), C[1] + r * .92 * math.sin(D2(a))) for a in np.linspace(a0, a1, n)]
    K.duong(cu(300, 100, 268), 13, xe=4); K.duong(cu(236, 88, 280), 10, xe=2); K.duong(cu(172, 80, 300), 10, xe=2)
    for a in (108, 140, 180, 222, 258): K.duong([(C[0] + 118 * math.cos(D2(a)), C[1] + 108 * math.sin(D2(a))), (C[0] + 318 * math.cos(D2(a)), C[1] + 292 * math.sin(D2(a)))], 10, xe=1)
    K.duong([(-4612, -1075), (-4590, -1396)], 10, xe=1); K.duong([(-4815, -1244), (-4600, -1262)], 9, xe=1); K.duong(cong([(-4650, -950), (-4600, -1060), (-4480, -1200), (-4390, -1330), (-4340, -1440)]), 16, phan=4, xe=5)
    K.ngoai = [LineString([(-5560, -1250), (-5450, -1265), (-5140, -1325), (-4800, -1400), (-4330, -1470)])]; K.chia(); K.cam = [Polygon([(-5560, -1010), (-5440, -1105), (-5020, -1092), (-4740, -880), (-4590, -500), (-4510, -425), (-4650, -280), (-4760, -300), (-5000, -640), (-5200, -780), (-5580, -850)])]
    for o in K.O:
        c = kc(o); o['loai'] = 'bt'; r = math.hypot(c.x - C[0], (c.y - C[1]) / .92)
        if c.x < -4600 and c.y < -1238 - (c.x + 5450) * .1: o['loai'] = 'lk'
        if r < 172: o['loai'] = 'loi'
        elif r > 305 and c.x > -4600: o['loai'] = 'rung'
        if o['nho'].area < 1300 or o['nho'].distance(LineString([(-5440, -1105), (-5020, -1092), (-4740, -880), (-4590, -500)])) < 1: o['loai'] = 'rung'
    K.loai(-4480, -1080, 'rung')
    lap(K); K.ve(); nha_sau(K); td = []
    for x, y, k in ((-4470, -1190, 'xoan'), (-4560, -1290, 'xoan2')): K.to(Point(x, y).buffer(36), (196, 182, 156)); K.dat('baotang', x, y, 25, 1.); td.append(Point(x, y).buffer(40))
    for o in K.O:
        if o['loai'] == 'loi': g = o['tron']; K.vuon(g.buffer(-2), cay=.8); ss = kc(o); td.append(Point(ss.x, ss.y).buffer(30))
        elif o['loai'] == 'rung': g = o['tron'].buffer(-3); K.to(g, (92, 128, 56), nh=1.6); [K.loi(cong([(c.x + 200 * math.cos(a), c.y + 200 * math.sin(a)), (c.x + 20 * math.cos(a + 1), c.y + 20 * math.sin(a + 1)), (c.x - 200 * math.cos(a + .4), c.y - 200 * math.sin(a + .4))]) and LineString(cong([(c.x + 200 * math.cos(a), c.y + 200 * math.sin(a)), (c.x + 20 * math.cos(a + 1), c.y + 20 * math.sin(a + 1)), (c.x - 200 * math.cos(a + .4), c.y - 200 * math.sin(a + .4))])).intersection(g), 2.6) for c in [kc(o)] for a in (.3, 1.5)]; K.rung(g, .62, (2.6, 5.2), 'x', unary_union(td) if td else None)
    K.ho = Polygon([(-5540, -870), (-5400, -850), (-5290, -805), (-5210, -835), (-5120, -815), (-4990, -700), (-4900, -660), (-4820, -560), (-4790, -430), (-4720, -330), (-4650, -330), (-4560, -400), (-4600, -470), (-4660, -600), (-4750, -720), (-4775, -900), (-4850, -960), (-5000, -985), (-5150, -975), (-5250, -1000), (-5400, -1040), (-5480, -1000)]).buffer(-14).buffer(14); bo = P if 0 else K.ho.buffer(95).intersection(K.P.buffer(110)).difference(K.ho).difference(K.P); bo = max(dg(bo.buffer(-1).buffer(1)), key=lambda g: g.area); K.to(bo.buffer(1.5), (100, 136, 60), nh=1.3); K.loi(LineString(K.ho.buffer(24).exterior.coords).intersection(bo), 4.); K.loi(LineString(K.ho.buffer(46).exterior.coords).intersection(bo), 7., (78, 80, 84)); K.rung(bo.buffer(-3), .4, (2.2, 4.6), 'x', unary_union([K.ho.buffer(12), LineString(K.ho.buffer(24).exterior.coords).buffer(4), LineString(K.ho.buffer(46).exterior.coords).buffer(6)])); K.nuoc(K.ho, 2.); K.hang(LineString(K.ho.buffer(9).exterior.coords), 10, 2.3)
    K.diem = {'giua': (-4720, -900), 'ho': (-5050, -820), 'lk': (-5100, -1300), 'bt': (-4550, -760), 'bt2': (-5080, -1200), 'cv': (-4470, -1190)}; return K
# ============ 7 · NÚT GIAO CT.24 × đường tránh Đông: 103 ha
def k7():
    P = [(6120, -1240), (7010, -1240), (7010, -1880), (6420, -1880), (6290, -1810), (6130, -1610)]; Q = [(6000, -2300), (6330, -2060), (7010, -2090), (7010, -2560), (6010, -2560), (5930, -2420)]; K = Khu('k7', P, hat=7, r=.42, cx=6360, cy=-1900, R=880); K.P = unary_union([Polygon(P), Polygon(Q)])
    for x in (6260, 6420, 6740): K.duong([(x, -1235), (x, -1890)], 13)
    K.duong([(6580, -1235), (6580, -1890)], 24, phan=7, xe=6)
    for y in (-1300, -1372, -1444, -1516, -1588, -1660, -1732, -1804): K.duong([(6110, y), (7015, y)], 11 if y != -1516 else 18, phan=0 if y != -1516 else 4, xe=2)
    K.duong([(6880, -1235), (6880, -1890)], 11); K.duong([(6120, -1235), (6120, -1600)], 11)
    for x in (6100, 6260, 6420, 6740): K.duong([(x, -2070), (x, -2565)], 12)
    K.duong([(6580, -2070), (6580, -2565)], 24, phan=7, xe=6)
    for y in (-2170, -2250, -2330, -2410, -2490): K.duong([(5940, y), (7015, y)], 11)
    K.duong([(6880, -2070), (6880, -2565)], 11); K.chia()
    for o in K.O:
        c = kc(o); o['loai'] = 'lk'; ddx = abs(c.x - 6580)
        if o['nho'].area < 1500 or (c.y > -1950 and c.x < 6250 and c.y < -1590): o['loai'] = 'cv'; o['k'] = {'ho': False}
        elif ddx < 160 and (c.y < -1660 or c.y > -1300) and c.y > -1950: o['loai'] = 'thap'
        elif ddx < 160 and -2250 < c.y < -1950: o['loai'] = 'thap'
        elif c.x > 6740: o['loai'] = 'bt'
        elif c.x < 6260 and c.y < -1950: o['loai'] = 'noxh'
        elif ddx < 100: o['loai'] = 'sh'; o['k'] = {'tang': 5}
    for (x, y), l, k in (((6500, -1480), 'cv', {}), ((6660, -1480), 'cv', {}), ((6500, -1552), 'cv', {}), ((6340, -1552), 'truong', {}), ((6500, -2290), 'cv', {}), ((6660, -2290), 'cv', {}), ((6340, -2290), 'truong', {}), ((6340, -2210), 'bai', {'goc': 0})): K.loai(x, y, l, **k)
    CT = [(5862, -1932), (6060, -1945), (6330, -1962), (6700, -1990), (7060, -2016), (7300, -2034)]; TD = cong([(6150, -960), (6060, -1300), (6000, -1570), (5965, -1780), (5930, -2010), (5895, -2260), (5850, -2500), (5800, -2850)]); LO = cong([(5890, -1933), (5800, -1932), (5742, -1975), (5728, -2050), (5770, -2120), (5840, -2118), (5890, -2060), (5918, -1980), (5945, -1850)]); R1 = cong([(5729, -2060), (5770, -2170), (5840, -2260), (5872, -2360)]); R2 = cong([(5888, -2310), (5960, -2230), (6120, -2125), (6280, -2000), (6420, -1982)]); R3 = cong([(6022, -1540), (6110, -1670), (6210, -1810), (6300, -1920), (6460, -1954)])
    NG = [(LineString(CT), 24, 3), (LineString(TD), 21, 2), (LineString(LO), 9, 0), (LineString(R1), 9, 0), (LineString(R2), 9, 0), (LineString(R3), 9, 0)]; K.cam = [L.buffer(w / 2 + 9) for L, w, _ in NG] + [unary_union([Polygon(LO), Polygon([(5990, -1600), (6300, -1935), (5945, -1935)]), Polygon([(5925, -1985), (6270, -1995), (5895, -2280)])]).buffer(4)]
    lap(K); K.ve(); nha_sau(K); n = 0
    K.to(K.cam[-1], (106, 140, 64), nh=1.4); [K.to(L.buffer(w / 2 + 6), (128, 134, 84), nh=1., mem=1.5) for L, w, _ in NG]; [K.to(L.buffer(w / 2), (66, 68, 72), nh=.5) for L, w, _ in NG]
    for L, w, p in NG:
        [K.net(L.parallel_offset(k * (w / 2 - .7), 'left'), .2, (238, 238, 232)) for k in (-1, 1)]
        if p: K.to(L.buffer(p / 2, cap_style=2), (112, 140, 70)); [K.net(L.parallel_offset(k * (p / 2 + (w - p) / 4), 'left'), .2, (238, 238, 232), dut=(6, 9)) for k in (-1, 1)]
    for a, b, c in ((6090, -1780, 55), (6060, -2070, 45), (5820, -2030, 40)): K.nuoc(affinity.scale(Point(a, b).buffer(c), 1.2, .6), 1.) if c == 55 else None; K.rung(Point(a, b).buffer(c + 25).intersection(K.cam[-1]).difference(unary_union([L.buffer(w / 2 + 6) for L, w, _ in NG])), .45, (2.2, 4.4), 'x', affinity.scale(Point(a, b).buffer(c + 6), 1.2, .65) if c == 55 else None)
    K.them_lan = [dict(L=CT, w=24, ph=3, n=16, v=24, cau=[88, 7.2, 170]), dict(L=TD, w=21, ph=2, n=22, v=17), dict(L=LO, w=9, ph=0, n=3, v=11, mot=1), dict(L=R2, w=9, ph=0, n=4, v=13, mot=1), dict(L=R3, w=9, ph=0, n=4, v=13, mot=1)]
    for o in K.O:
        c = kc(o); x0, y0, x1, y1 = o['nho'].bounds
        if o['loai'] == 'thap': K.to(o['tron'].buffer(-3), (190, 182, 168), nh=.4); [K.dat('thap' if (n + i) % 3 else 'khachsan', x, c.y, 0, 34 if (n + i) % 3 else 58, 24 if (n + i) % 3 else 18, (24, 18, 21)[(n + i) % 3]) for i, x in enumerate((x0 + 40, x1 - 40))]; n += 1; [K.hang(g.exterior, 9, 2.4) for g in dg(o['tron'].buffer(-5))]
        if o['loai'] == 'noxh': [K.dat('noxh', c.x, y, 0, min(90, x1 - x0 - 26), 15, 9) for y in ((c.y,) if y1 - y0 < 90 else (c.y - 20, c.y + 20))]
        if o['loai'] == 'truong': K.dat('truong', c.x - 30, c.y, 0, 60, 14); K.san(c.x + 38, c.y, 90, 'ro')
    K.diem = {'giua': (6480, -1700), 'nut': (6000, -1960), 'thap': (6580, -1770), 'ks': (6540, -1840), 'lk': (6340, -1480)}; return K
# ============ 8 · KHU DÂN CƯ SINH THÁI, NGHỈ DƯỠNG TÂY NGUYÊN: 50 ha (vị trí minh hoạ vùng giáp ranh Tân Lập – Ea Knuếc)
def k8(o=(4300, 900)):
    X, Y = o; T = lambda L: [(X + a, Y + b) for a, b in L]; P = cong(T([(-400, -300), (-120, -350), (180, -330), (400, -250), (450, 20), (380, 280), (120, 360), (-160, 340), (-390, 230), (-440, -40), (-400, -300)]), 8); K = Khu('k8', P, hat=8, r=.3, ven=150)
    ho = Polygon(T(cong([(-120, -60), (-20, -110), (110, -90), (170, -10), (130, 70), (20, 60), (-60, 100), (-150, 60), (-120, -60)]))); K.duong(T(cong([(-60, -345), (-50, -240), (-60, -180)])), 16, phan=4, xe=3); v = T(cong([(-60, -180), (120, -190), (250, -110), (270, 40), (190, 170), (30, 190), (-130, 200), (-240, 110), (-250, -40), (-180, -150), (-60, -180)])); K.duong(v, 11, xe=6)
    for L in ([(-240, 110), (-330, 160), (-390, 60), (-370, -120), (-300, -210), (-180, -150)], [(250, -110), (330, -190), (240, -270), (90, -270), (-50, -240)], [(270, 40), (380, 40), (340, 200), (230, 270), (110, 290), (30, 190)], [(-130, 200), (-170, 280), (-40, 300), (110, 290)]): K.duong(T(cong(L)), 9, xe=2)
    K.chia(); K.cam = []; vo = Polygon(v)
    for o_ in K.O: c = kc(o_); o_['loai'] = 'loi' if vo.buffer(4).contains(o_['tron']) and o_['nho'].area > 30000 else 'btn' if o_['nho'].area > 3000 else 'cv'; o_['k'] = {'ho': False} if o_['loai'] == 'cv' else {'cach': 4}
    lap(K); K.ve(); nha_sau(K); g = max((o_['tron'] for o_ in K.O if o_['loai'] == 'loi' and vo.buffer(4).contains(o_['tron'])), key=lambda g: g.area); K.to(g.buffer(-3), (100, 136, 60), nh=1.4); K.nuoc(ho, 1.4); KS = (X + 60, Y + 125); R_ = (X - 175, Y - 40); td = [ho.buffer(8), Point(KS).buffer(52), Point(R_).buffer(34)]
    K.to(Point(KS).buffer(44), (192, 178, 154)); K.dat('khachsan', *KS, 4, 78, 17, 8); K.to(Point(R_).buffer(30), (188, 158, 122)); K.dat('nharong', *R_, 90, 1.35)
    for i, a in enumerate(np.linspace(-2.6, .5, 8)): p = (X + 25 + 205 * math.cos(a), Y - 5 + 135 * math.sin(a)); K.dat('nhadai', *p, math.degrees(a) + 90, .62); td.append(Point(p).buffer(13)); K.loi([p, (X + 25 + 160 * math.cos(a), Y - 5 + 100 * math.sin(a))], 2.2)
    K.rung(g.buffer(-5), .7, (2.6, 5.4), 'x', unary_union(td)); K.diem = {'giua': (X, Y), 'ks': KS, 'rong': R_, 'btn': (X + 330, Y + 100)}; return K
# ============ 9 · HỒ EA NHÁI: 191 ha phía tây hồ: du lịch sinh thái, vui chơi, sân golf 18 lỗ
def k9():
    P = cong([(9860, 8720), (9790, 8400), (9790, 8050), (9800, 7830), (9990, 7790), (9990, 7600), (9900, 7520), (10060, 7330), (10090, 7130), (10230, 6960), (10040, 6900), (10000, 6700), (10060, 6480), (10200, 6420), (10380, 6300), (10470, 6050), (10420, 5740), (10000, 5720), (9750, 5950), (9500, 6350), (9280, 6600), (9380, 6900), (9470, 7250), (9430, 7600), (9330, 7950), (9290, 8200), (9260, 8500), (9500, 8750), (9860, 8720)], 6); K = Khu('k9', P, hat=9, r=.55, ven=130)
    tr = cong([(9860, 5600), (9780, 6050), (9640, 6330), (9560, 6700), (9560, 7000), (9640, 7250), (9640, 7550), (9560, 7850), (9560, 8150), (9640, 8440), (9650, 8900)], 12); K.duong(tr, 18, phan=4, xe=8); K.chia(); dong = max(dg(K.P.difference(LineString(tr).buffer(12))), key=lambda g: g.centroid.x if g.area > 2e5 else -1); tay = max((g for g in dg(K.P.difference(LineString(tr).buffer(12))) if g.centroid.x < dong.centroid.x - 50), key=lambda g: g.area); K.O = []
    K.duong(cong([(9560, 8150), (9660, 8200), (9760, 8160), (9740, 8000), (9560, 7900)]), 9, xe=2); K.duong(cong([(9750, 8110), (9790, 8300), (9720, 8480), (9640, 8480)]), 9, xe=1); K.chia(); K.cam = [ho_osm(141724673)]; K.O = [o for o in K.O if o['nho'].centroid.within(dong.buffer(5)) and o['nho'].centroid.y > 7950 and o['nho'].area < 1.3e5]
    for o in K.O: o['loai'] = 'btn' if o['nho'].area > 2500 else 'cv'; o['k'] = {'cach': 4} if o['loai'] == 'btn' else {'ho': False}
    lap(K); K.ve(); nha_sau(K); ve_ = unary_union([o['nho'] for o in K.O] + [K.nhua0.buffer(3)]); VC = box(9640, 7480, 9990, 7790).intersection(dong); V = dg(dong.difference(ve_.buffer(1)).difference(box(9000, 7790, 10400, 8600)).difference(VC.buffer(6))); G1 = [g for g in V if g.area > 2e4]
    ho = [Polygon(cong([(10040, 5960), (10130, 5920), (10260, 5960), (10250, 6040), (10140, 6080), (10040, 5960)])), Polygon(cong([(9800, 7180), (9870, 7230), (9950, 7170), (9900, 7110), (9820, 7100), (9800, 7180)])), Polygon(cong([(9690, 6720), (9740, 6640), (9700, 6560), (9640, 6640), (9690, 6720)]))]
    hoT = [Polygon(cong([(9440, 7560), (9500, 7600), (9540, 7520), (9480, 7440), (9430, 7490), (9440, 7560)]))]
    FW = [[(9700, 7430), (9800, 7400), (9960, 7380)], [(10000, 7290), (9900, 7300), (9760, 7290)], [(9690, 7200), (9720, 7090), (9790, 7020)], [(9860, 7030), (9980, 7040), (10100, 7010)], [(10060, 6930), (9940, 6930), (9800, 6930)], [(9720, 6990), (9660, 6900), (9640, 6780)], [(9700, 6830), (9680, 6780), (9790, 6700)] if 0 else [(9620, 6720), (9600, 6600), (9640, 6470)], [(9700, 6400), (9800, 6300), (9950, 6260)], [(9870, 5880), (10020, 5820), (10220, 5820)], [(10380, 5850), (10390, 6000), (10300, 6200)], [(10180, 6330), (10080, 6200), (9900, 6100)]]
    FT = [[(9500, 6600), (9460, 6720), (9470, 6900)], [(9400, 6600), (9400, 6720), (9420, 6850)], [(9580, 7330), (9560, 7420), (9590, 7520)], [(9560, 6370), (9640, 6200), (9740, 6040)], [(9540, 7680), (9500, 7740), (9460, 7830)], [(9370, 7860), (9350, 8000), (9350, 8130)], [(9420, 8040), (9470, 7960), (9500, 7850)], [(9500, 8060), (9510, 8180), (9540, 8300)], [(9450, 8300), (9420, 8200), (9400, 8110)]]
    CLB = (9700, 7560); vc_ = Point(9690, 7440).buffer(1); [K.golf(g, FW, ho) for g in [max(G1, key=lambda g: g.area)]] ; [K.golf(g, FT, hoT) for g in [tay]]; 
    K.to(VC, (112, 142, 68), nh=1.2); K.to(affinity.scale(Point(9850, 7640).buffer(70), 1.5, 1.), (200, 184, 156), nh=.4); K.dat('duquay', 9900, 7670, 40, 46); K.dat('laudai', 9800, 7620, 0, 1.); K.dat('cavoi', 9850, 7720, 0, 1.) if 0 else None; K.dat('khachsan', 9930, 7580, 95, 90, 18, 12); K.dat('clb', 9690, 7600, 90, 56); td = unary_union([affinity.scale(Point(9850, 7640).buffer(74), 1.5, 1.), Point(9930, 7580).buffer(60), Point(9690, 7600).buffer(40)]); K.rung(VC.buffer(-4), .5, (2.6, 5.2), 'x', td); K.hang(LineString(affinity.scale(Point(9850, 7640).buffer(66), 1.5, 1.).exterior.coords), 10, 2.4, 'c')
    K.diem = {'giua': (9720, 7500), 'golf': (9850, 7150), 'bt': (9680, 8180), 'vc': (9870, 7640), 'ks': (9930, 7580), 'ho': (10500, 7400)}; return K
if __name__ == '__main__':
    import time
    for n in (sys.argv[1:] or '123456789'):
        t = time.time(); K = globals()['k' + n](); K.cay_pho(10) if n in '1234679' else None; ngoai_cay(K); K.xuat('/root/p2'); K.soat(f'/tmp/k{n}.jpg'); json.dump({k: [float(z) for z in v] for k, v in K.diem.items()}, open(f'/root/p2/k{n}_diem.json', 'w')); print(f'{time.time() - t:.0f} s')
