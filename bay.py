"""bay.py — PHIM BAY QUY HOẠCH (17/12/2026), gọi qua vc.py: P.bay · P.quyhoach · P.tacdong. Máy dựng: engine/assets/bay/index.html (three.js, đơn vị km)
P.bay(a, b, [(đích, giây tới nơi, {tuỳ chọn}), …])          một cú bay liền: tỉnh → xã → trục đường → khu đất
P.quyhoach(a, b, 'Xã', moc=[('HIỆN TRẠNG', t), ('2030', t), ('2050', t)], …)   cùng góc máy, quy hoạch mọc lên theo mốc năm
P.tacdong(a, b, điểm, 'TÊN', phut=[(5, t), (10, t), (15, t)], …)   vùng phút di chuyển bằng ô tô theo đường thật OSM
Dùng chung: routes=[(NHÃN, tuyến, t, {'du': True = dự kiến, nét đứt})] · phanvung=[(NHÃN, 'xã'|[ring], 'do'|'vang'|'xanh'|'lam', t)] · pins=[(TÊN, điểm, t)]
            dothi=[(NHÃN, (lon,lat)|[ring], bán kính km, t)] khối công trình mọc lên (minh hoạ) · so=(số, đơn vị, t, nhãn, so sánh)"""
import sys, os, math, json, hashlib, subprocess, shutil, random
MAU = {'do': '#F2502E', 'vang': '#F5A81C', 'xanh': '#2FB45A', 'lam': '#3A8DE0'}
MAU_PHUT = {0: '#43D17A', 1: '#F6C026', 2: '#F2683A', 3: '#C23B5A'}
def P(): return sys.modules.get('vc') or __import__('vc')

def _iso(diem, phut):   # vùng đi ô tô trong n phút (Valhalla, đường thật OSM) → {phút: [ring (lon, lat)…]}; đệm trong ~/.vucut
    v = P(); cd = os.path.join(v.HOME, 'iso'); os.makedirs(cd, exist_ok=True); f = os.path.join(cd, f"{diem[0]:.4f}_{diem[1]:.4f}_{'-'.join(map(str, phut))}.json")
    if not os.path.exists(f):
        q = json.dumps({'locations': [{'lon': diem[0], 'lat': diem[1]}], 'costing': 'auto', 'contours': [{'time': n} for n in phut], 'polygons': True, 'denoise': .35, 'generalize': 60})
        o = subprocess.run(['curl', '-s', '--max-time', '60', '--retry', '3', '--retry-delay', '4', 'https://valhalla1.openstreetmap.de/isochrone', '-d', q], capture_output=True, text=True).stdout
        try: F = json.loads(o)['features']
        except Exception: sys.exit('✖ không lấy được vùng thời gian di chuyển (máy chủ Valhalla/OSM): ' + o[:200])
        R = {}
        for x in F:
            g = x['geometry']; ps = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
            R[str(int(x['properties']['contour']))] = [p[0] for p in ps]
        json.dump(R, open(f, 'w'))
    return {int(k): x for k, x in json.load(open(f)).items()}

def _dung(a, b, chang, routes=(), phanvung=(), pins=(), dothi=(), phut=(), so=None, sang=None, moc=None, xoay=1.0, fit=None, kyhieu=True, nguon='', tieude=True, ho='bay'):
    import numpy as np, cv2; from PIL import Image; Image.MAX_IMAGE_PIXELS = None
    v = P(); V = v.V; D = v._dtinh(); i = v._id('bay'); dur = b - a; N = int(math.ceil(dur * 30)) + 1
    # ---- hệ toạ độ km quanh điểm cuối (điểm cần chính xác nhất)
    def ring_cua(o): return [r for r in D[v._pick(D, o)]['r'] if len(r) > 8] if isinstance(o, str) else [list(o)]
    C = []
    for q in chang:
        o, t, kw = (list(q) + [{}])[:3]; c = dict(kw); c['t'] = max(a, t) - a
        la_diem = isinstance(o, tuple) and len(o) == 2 and not isinstance(o[0], (tuple, list))
        if isinstance(o, dict): c.update(loai='tuyen', ll=[tuple(p) for p in o['line']])
        elif c.get('diem_bao'): c.update(loai='diem', ll=[tuple(p) for p in c.pop('diem_bao')])
        elif la_diem or c.get('km'):
            x, y = v._pt(o); k = c.get('km', 3); dl = k / 111.2; c.update(loai='diem', ll=[(x - dl, y - dl), (x + dl, y + dl), (x - dl, y + dl), (x + dl, y - dl)], tam=(x, y))
        elif isinstance(o, str):
            k = v._pick(D, o); c.update(loai='tinh' if k == '__tinh' else 'xa', R=ring_cua(o)); c['ll'] = [p for r in c['R'] for p in r]; c.setdefault('ten', ('TỈNH ' if k == '__tinh' else '') + D[k]['ten'].upper())
            f_ = D[k].get('full', ''); c.setdefault('nho', f_.split()[0].upper() if f_ and k != '__tinh' and v._plain(f_) != v._plain(D[k]['ten']) else '')
        else: c.update(loai='khu', R=[[tuple(p) for p in o]], ll=[tuple(p) for p in o])
        c['lap'] = isinstance(o, str) and any(x.get('_o') == o for x in C); c['_o'] = o if isinstance(o, str) else None   # quay lại nơi đã qua: giữ ranh + tiêu đề cũ
        if c['lap']: c['ten'] = ''
        C.append(c)
    lo = [p[0] for p in C[-1]['ll']]; la = [p[1] for p in C[-1]['ll']]; cx, cy = v._wm((min(lo) + max(lo)) / 2, (min(la) + max(la)) / 2, 14); lat = (min(la) + max(la)) / 2
    km = 156543.03392 * math.cos(math.radians(lat)) / 2 ** 14 / 1000
    tp = lambda p: ((lambda q: ((q[0] - cx) * km, (q[1] - cy) * km))(v._wm(p[0], p[1], 14)))
    R4 = lambda q: [round(x, 5) for x in q]
    # ---- chặng máy quay
    cho = []
    for n, c in enumerate(C):
        p = [tp(q) for q in c['ll']]; xs, zs = [q[0] for q in p], [q[1] for q in p]; w = max(max(xs) - min(xs), max(zs) - min(zs), .05); c['rong'] = w
        if len(p) > 160: p = p[::len(p) // 160]
        bb = [min(xs), min(zs), max(xs), max(zs)]
        cho.append({'bb': R4(bb), 'p': [R4(q) for q in p], 'yaw': c.get('huong', [0, 10, -12, 14, -8][n % 5] if len(C) > 1 else 0), 'pit': c.get('nghieng', 62 if c['loai'] == 'tinh' else 46 if w > 6 else 42),
                    'ex': round(max(1.15, min(3.0, 1.15 + .62 * math.log2(max(1, w / 1.2)))), 2), 'fit': c.get('fit') or fit or ([600, 470, 520, 360] if c['loai'] != 'khu' else [330, 250, 520, 360]), 'toi': c['t']})
    for n in range(1, len(cho)):
        tl = C[n - 1]['rong'] / C[n]['rong']; lau = C[n].get('bay') or max(1.5, min(3.2, 1.2 + .42 * abs(math.log2(tl)))); cho[n]['di'] = round(max(cho[n - 1]['toi'] + .25, cho[n]['toi'] - lau), 2)
        if cho[n]['toi'] - cho[n]['di'] < 1.1: print(f"  ⚠ P.bay: chặng {n + 1} chỉ có {cho[n]['toi'] - cho[n]['di']:.1f} s để bay tới → giật, giãn mốc giây ra")
    cho[0]['di'] = 0; cho[0]['toi'] = 0
    # ---- lớp ảnh: mỗi chặng 1 lớp nét + lớp đệm xen giữa khi chênh cự ly lớn
    LOP = [];
    for n, c in enumerate(C):
        bb = cho[n]['bb']; m = ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2); h = c['rong'] * (.95 if c['loai'] in ('tinh', 'xa') else 1.25)
        if not n: LOP += [(h * 7, m, 2048)]
        h0 = LOP[-1][0]
        while h0 / h > 5: h0 = max(h, h0 / 4); (h0 > h * 1.6) and LOP.append((h0, m, 2048))
        LOP.append((h, m, 4096))
    u = []
    for h, m, px in sorted(LOP, key=lambda x: -x[0]):   # bỏ lớp trùng (2 chặng gần như cùng khung)
        if any(abs(h / q[0] - 1) < .25 and math.dist(m, q[1]) < h * .2 for q in u): continue
        u.append((h, m, px))
    LOP = u
    # ---- hình vẽ
    ranh, vung, tuyen, ghim, nha, mh = [], [], [], [], [], False
    for n, c in enumerate(C):
        if c.get('R') and not c['lap'] and len(ranh) < 5:
            tv = c.get('t_ve'); tv = (tv - a) if tv is not None else (max(.15, c['t'] - .25) if n else max(.15, c['t']))
            ranh.append({'P': [[tp(q) for q in r] for r in c['R']], 't': round(tv, 2), 'het': cho[n + 1]['di'] + .5 if n + 1 < len(C) and not c.get('giu') and not any(x['lap'] and x['_o'] == c['_o'] for x in C[n + 1:]) else None, 'manh': c['loai'] == 'tinh', 'toi': .8 if c['loai'] == 'khu' else 1, 'so': None})
        if c['loai'] == 'khu': c['vg'] = len(vung); vung.append({'ten': '', 'mau': '#FFC23A', 'P': [[tp(q) for q in c['R'][0]]], 't': round(ranh[-1]['t'] + .8, 2), 'het': None})
        if c['loai'] == 'tuyen': tuyen.append({'ten': c.get('ten_duong', c.get('ten', '')), 'p': [tp(q) for q in c['ll']], 't': max(.1, c['t'] - .9), 'het': None, 'lau': 1.6})
    if so and ranh: ranh[-1]['so'] = round(so[2] - a, 2)
    for lb, o, m_, t, *_ in phanvung: vung.append({'ten': lb, 'mau': MAU.get(m_, m_), 'P': [[tp(q) for q in r] for r in ring_cua(o)], 't': round(t - a, 2), 'het': None, 'cat': True}); mh = mh or not isinstance(o, str)
    for lb, o, bk, t, *_ in dothi:
        mh = True; kh = isinstance(o, (list, tuple)) and isinstance(o[0], (list, tuple))
        if kh: pg = [tp(q) for q in o]; c0 = np.mean(pg, 0); bk = max(math.dist(q, c0) for q in pg)
        else: c0 = tp(v._pt(o)); pg = [(c0[0] + bk * math.cos(k / 48 * math.tau), c0[1] + bk * math.sin(k / 48 * math.tau)) for k in range(48)]
        be = C[-1]['rong'] * .085
        if bk < be and not kh: bk = be; pg = [(c0[0] + bk * math.cos(k / 48 * math.tau), c0[1] + bk * math.sin(k / 48 * math.tau)) for k in range(48)]   # khu nhỏ trên khung rộng: phóng ký hiệu cho thấy được (minh hoạ)
        G = random.Random(int(abs(c0[0] * 1000 + c0[1] * 77))); s = bk / 6.2; goc = .28; K = []; poly = np.array(pg, np.float32).reshape(-1, 1, 2)
        for x in range(-7, 8):
            for y in range(-7, 8):
                if x % 4 == 2 or y % 4 == 2: continue   # trục đường chừa trống
                X, Z = x * s, y * s; X, Z = c0[0] + X * math.cos(goc) + Z * math.sin(goc), c0[1] - X * math.sin(goc) + Z * math.cos(goc)
                if cv2.pointPolygonTest(poly, (float(X), float(Z)), True) < s * .62: continue
                d = math.dist((X, Z), c0) / bk; cao = bk * (.10 + .50 * math.exp(-(d / .42) ** 2) * G.uniform(.55, 1.1) + .07 * G.random())
                K.append([round(X, 5), round(Z, 5), round(s * G.uniform(.62, .84), 5), round(s * G.uniform(.62, .84), 5), round(cao, 5), round(G.random(), 2), 1 if d < .12 else 0, round(d, 2)])
        nha.append({'k': K, 't': round(t - a, 2), 'goc': goc}); vung.append({'ten': lb, 'mau': '#FFD27A', 'P': [pg], 't': round(t - a - .25, 2), 'het': None, 'vien': True, 'cao': round(max(q[4] for q in K), 4) if K else 0})
    ISO = None
    if phut:
        dm, ds = phut; ISO = _iso(dm, [n for n, _ in ds])
        for k, (n, t) in enumerate(ds): vung.append({'ten': f'{n} PHÚT', 'mau': MAU_PHUT[min(3, k)], 'P': [[tp(q) for q in r] for r in ISO[n]], 't': round(t - a, 2), 'het': None, 'phut': True, 'tam0': tp(dm)})
    for lb, o, t, *kw in routes:
        kw = kw[0] if kw else {}; ln = v._road(o); mh = mh or bool(kw.get('du')); w = o.get('lab_at') if isinstance(o, dict) else None
        tuyen.append({'ten': lb, 'p': [tp(q) for q in ln], 't': round(t - a, 2), 'het': None, 'du': bool(kw.get('du')), 'tai': R4(tp(v._pt(w))) if w else None})
    for lb, p, t in pins: ghim.append({'ten': lb, 'p': R4(tp(v._pt(p))), 't': round(t - a, 2), 'het': None})
    # ---- ảnh khoảng cách có dấu (nét ở mọi cự ly) + cắt vùng theo ranh, vùng nhỏ khoét vùng lớn nếu hiện trước/cùng lúc
    def rast(Ps, bx, w, h):
        m = np.zeros((h, w), np.uint8)
        for p in Ps: cv2.fillPoly(m, [np.round((np.array(p) - [bx[0], bx[1]]) / [(bx[2] - bx[0]) / w, (bx[3] - bx[1]) / h] * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        return m > 0
    def khung(Ps):
        q = np.concatenate([np.array(p) for p in Ps]); x0, z0 = q.min(0); x1, z1 = q.max(0); m = max(x1 - x0, z1 - z0) * .05; bx = [x0 - m, z0 - m, x1 + m, z1 + m]; W_, H_ = bx[2] - bx[0], bx[3] - bx[1]; k = 1400 / max(W_, H_)
        return bx, max(8, int(W_ * k)), max(8, int(H_ * k))
    def sdf(m, R=26): return np.clip(127.5 + (cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)) * 127.5 / R, 0, 255).astype(np.uint8)
    area = lambda Ps: sum(abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]))) / 2 for p in Ps)
    xa = next((r for r in reversed(ranh) if len(C) == 1 or area(r['P']) > 0), None); AN = []
    for q in list(vung):
        bx, w, h = khung(q['P']); m = rast(q['P'], bx, w, h); tong = m.sum()
        if q.get('phut'): m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 11) > .42; m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) > 0; m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 7) > .5
        if q.pop('cat', None) and C[-1]['loai'] == 'xa':
            m &= rast(ranh[-1]['P'], bx, w, h)
            if m.sum() < .02 * tong: print(f'  ⚠ phân vùng "{q["ten"]}" nằm NGOÀI ranh {C[-1]["ten"]} → đã bỏ, kiểm tra lại toạ độ'); vung.remove(q); continue
            if m.sum() < .6 * tong: print(f'  ⚠ phân vùng "{q["ten"]}" chỉ {100 * m.sum() / tong:.0f}% nằm trong ranh {C[-1]["ten"]} — kiểm tra lại toạ độ')
        q['S'] = area(q['P']); q['_'] = (bx, w, h, m)
    def nan(o, bx, w, h):   # mặt nạ (đã làm mượt) của vùng o trên khung của vùng khác
        b0, w0, h0, m0 = o['_']; kx, ky = w / (bx[2] - bx[0]), h / (bx[3] - bx[1]); sx, sy = (b0[2] - b0[0]) / w0 * kx, (b0[3] - b0[1]) / h0 * ky
        return cv2.warpAffine(m0.astype(np.float32), np.float32([[sx, 0, (b0[0] - bx[0]) * kx], [0, sy, (b0[1] - bx[1]) * ky]]), (w, h)) > .5
    for q in vung:
        bx, w, h, m = q['_']
        for o in vung:
            if o is not q and not o.get('vien') and o['S'] < q['S'] and o['t'] <= q['t'] + .05 and not q.get('vien'): m = m & ~nan(o, bx, w, h)
        q['m'] = m
    BAO = max((q for q in vung if q.get('phut')), key=lambda q: q['S'])['_'] if phut else None
    vung.sort(key=lambda q: (q['t'], -q['S']))   # hiện sau nằm trên
    if len(vung) > 9: sys.exit('✖ P.bay: tối đa 9 vùng (phân vùng + đô thị + vùng phút + khu đất) trong 1 cảnh')
    for k, q in enumerate(vung):
        bx, w, h, _m = q.pop('_'); m = q.pop('m'); AN.append((f'vung{k}.png', sdf(m))); q['b'] = R4(bx); dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
        if q.get('phut'):   # nhãn phút ở mép ngoài, xoè quanh tâm cho khỏi chồng
            g = [-100, -20, 200][k % 3] * math.pi / 180; best = None; c0 = q['tam0']
            for s in range(1, 400):
                x, z = c0[0] + math.cos(g) * s * q['S'] ** .5 / 120, c0[1] + math.sin(g) * s * q['S'] ** .5 / 120; px, pz = int((x - bx[0]) / (bx[2] - bx[0]) * w), int((z - bx[1]) / (bx[3] - bx[1]) * h)
                if 0 <= px < w and 0 <= pz < h and m[pz, px]: best = (x, z)
            q['tam'] = R4(best or c0); q['c'] = R4(c0)
        else: iy, ix = np.unravel_index(int(dt.argmax()), dt.shape); q['tam'] = R4((bx[0] + (ix + .5) / w * (bx[2] - bx[0]), bx[1] + (iy + .5) / h * (bx[3] - bx[1]))); q['c'] = q['tam']
        q['R'] = round(max(math.dist(q['c'], z) for p in q.pop('P') for z in p), 4); q.pop('tam0', None); q.pop('S')
    for k, q in enumerate(ranh): bx, w, h = khung(q['P']); AN.append((f'ranh{k}.png', sdf(rast(q['P'], bx, w, h)))); q['b'] = R4(bx); q['p'] = [[R4(z) for z in p] for p in q.pop('P')]
    if phut:
        q = max((x for x in vung if x.get('phut')), key=lambda x: x['R']); k = len(ranh); bx, w, h, m = BAO; AN.append((f'ranh{k}.png', sdf(m))); ranh.append({'p': [], 'b': R4(bx), 't': min(x['t'] for x in vung if x.get('phut')) + .2, 'het': None, 'toi': .6, 'manh': True, 'so': None})
    for q in tuyen: q['p'] = [R4(z) for z in q['p']]
    html3 = open(os.path.join(v.ENGINE, 'assets', 'bay', 'index.html'), encoding='utf-8').read().replace('/*PHUVE*/', v._phuve())
    dd = {'dur': round(dur, 3), 'cho': cho, 'ranh': ranh, 'vung': vung, 'tuyen': tuyen, 'ghim': ghim, 'nha': nha, 'oy': 120, 'xoay': xoay, 'sang': round(sang - a, 2) if sang else None, 'kyhieu': bool(kyhieu), 'tren': 362 if moc else 0,
          'zones': [{'lab': q['ten'], 'td': q['t'], 'mau': q['mau']} for q in vung if q['ten'] and not q.get('vien')]}
    key = 'bay' + hashlib.md5((json.dumps([dd, LOP, [cx, cy]], sort_keys=True, default=float) + html3 + v.S3D_MJS).encode()).hexdigest()[:10]; jd = os.path.join(v.DA_ or v.HOME, 's3d', key)
    if not os.path.exists(os.path.join(jd, 'done')):
        os.makedirs(jd, exist_ok=True); print(f'  · dựng cảnh bay ({len(LOP)} lớp vệ tinh, {N} khung)…'); lop = []; truoc = []; mi = 1e9
        for n, (h, m, px) in enumerate(LOP):
            z = v._zfor(2 * h / km, px * 1.1); z = min(19, z); f = 2 ** (14 - z); x0, y0, x1, y1 = [(q / km + o) / f for q, o in ((m[0] - h, cx), (m[1] - h, cy), (m[0] + h, cx), (m[1] + h, cy))]
            im = np.asarray(v._tiles(z, x0, y0, x1, y1).convert('RGB').resize((px, px), Image.LANCZOS)); ze = max(5, min(13, v._zfor(2 * h / km, 700))); fe = 2 ** (14 - ze)
            G = 220; e = v._elev(ze, *[(q / km + o) / fe for q, o in ((m[0] - h, cx), (m[1] - h, cy), (m[0] + h, cx), (m[1] + h, cy))]); e = np.clip(cv2.resize(e.astype(np.float32), (G, G), interpolation=cv2.INTER_AREA if min(e.shape) > G else cv2.INTER_CUBIC), 0, None)
            for H_, M_, A_ in reversed(truoc):   # cân sáng/màu theo lớp rộng chứa nó → qua lớp không thấy "nhảy màu"
                if abs(m[0] - M_[0]) + h <= H_ and abs(m[1] - M_[1]) + h <= H_:
                    s = A_.shape[0] / (2 * H_); X, Y = (m[0] - h - M_[0] + H_) * s, (m[1] - h - M_[1] + H_) * s; w = 2 * h * s
                    nh = cv2.getRectSubPix(A_, (max(8, int(w)),) * 2, (X + w / 2, Y + w / 2)); mo = lambda q: cv2.GaussianBlur(cv2.resize(q, (192, 192), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 22)
                    g = np.clip((mo(nh) + 6) / (mo(im) + 6), .55, 1.8) ** .85; im = np.clip(im * cv2.resize(g, (px, px)), 0, 255).astype(np.uint8); break
            truoc.append((h, m, im)); Image.fromarray(im).save(os.path.join(jd, f'lop{n}.jpg'), quality=91); mi = min(mi, float(np.percentile(e, 2))) if n else 1e9
            lop.append({'img': f'lop{n}.jpg', 'b': R4([m[0] - h, m[1] - h, m[0] + h, m[1] + h]), 'G': G, 'e': [round(float(q), 1) for q in e.ravel()]})
        net = max(range(len(LOP)), key=lambda k: (LOP[k][2], LOP[k][0])); shutil.copy(os.path.join(jd, f'lop{net}.jpg'), os.path.join(jd, 'sat.jpg'))
        for f, m in AN: cv2.imwrite(os.path.join(jd, f), m)
        json.dump({**dd, 'lop': lop, 'emin': 0 if mi > 1e8 else max(0, mi)}, open(os.path.join(jd, 'data.json'), 'w'), default=float)
        open(os.path.join(jd, 'index.html'), 'w', encoding='utf-8').write(html3); open(os.path.join(v.T_DIR, 's3d.mjs'), 'w').write(v.S3D_MJS)
        nm = os.path.join(jd, 'node_modules'); os.path.exists(nm) or os.symlink(v._three(), nm); shutil.copy(os.path.join(v.ENGINE, 'assets', 'fonts', 'BeVietnamPro-ExtraBold.ttf'), os.path.join(jd, 'BVN.ttf')); v._s3d_run(jd, N)
    v.NEN_XA.append((a, jd))
    # ---- lớp chữ của trang dựng
    e = lambda x: str(x).replace('&', '&amp;').replace('<', '&lt;'); rel = os.path.relpath(jd, os.path.join(v.DA_, 'build')); src = 'Google · AWS Terrain' + (' · Bộ NN&MT' if any(c.get('loai') in ('xa', 'tinh') for c in C) else '') + (' · OSM' if tuyen or phut else '') + (' · ' + nguon if nguon else '')
    h = (f'<div class="vc" data-mg="{ho}" id="{i}" style="left:0;top:0;width:720px;height:1280px;z-index:7;overflow:hidden;background:#0b1016"><img class="s3" data-seq="{rel}/%04d.jpg" data-f="0" src="{rel}/0000.jpg" style="position:absolute;left:0;top:0;width:720px;height:1280px"/>'
         f'<div style="position:absolute;left:50px;top:974px;font-family:VCB6,sans-serif;font-weight:600;font-size:14px;color:rgba(255,255,255,.6);white-space:nowrap">{e(src)}</div>')
    js = [f"tl.set('#{i}',{{autoAlpha:0}},0);tl.set('#{i}',{{autoAlpha:1}},{a});tl.set('#{i}',{{autoAlpha:0}},{b});",
          f"(function(){{var o={{f:0}},el=document.querySelector('#{i} .s3');tl.fromTo(o,{{f:0}},{{f:{N - 1},duration:{(N - 1) / 30:.3f},ease:'none',onUpdate:function(){{el.dataset.f=Math.round(o.f)}}}},{a});}})();"]
    cuoi = max([n for n, c in enumerate(C) if c.get('ten')] or [0])
    for n, c in enumerate(C):
        if not tieude or not c.get('ten'): continue
        t0 = a + (max(.1, c['t'] - .35) if n else .12); t1 = a + cho[n + 1]['di'] + .25 if n + 1 < len(C) and any(q.get('ten') for q in C[n + 1:n + 2]) else b; k = f'{i}t{n}'; sub = c.get('sub', '')
        if mh and n == cuoi and 'minh ho' not in sub.lower(): sub = (sub + ' · ' if sub else '') + 'Phối cảnh, ranh vùng: minh hoạ'
        if phut and not sub: sub = 'Ô tô, ước tính theo đường OSM'
        h += f'<div id="{k}" style="position:absolute;left:0;top:0;opacity:0">' + v._khoi_td(k, c.get('nho', ''), c['ten'], sub) + '</div>'; js.append(f"tl.set('#{k}',{{opacity:1}},{t0:.2f});" + v._khoi_td_js(k, t0, t1) + (f"tl.to('#{k}',{{opacity:0,duration:.25}},{t1 - .25:.2f});" if t1 < b else ''))
    if moc:   # trục thời gian: hiện trạng → 2030 → 2050
        X = [84 + k * (500 / max(1, len(moc) - 1)) for k in range(len(moc))]; sh = 'text-shadow:0 2px 4px rgba(0,0,0,.85)'
        h += (f'<div class="mocs" style="position:absolute;left:0;top:296px;width:720px;height:70px;font-family:BVNT,VCB,sans-serif;font-weight:800;{sh}"><i style="position:absolute;left:{X[0]}px;top:9px;width:{X[-1] - X[0]}px;height:4px;border-radius:2px;background:rgba(255,255,255,.38)"></i>'
              f'<i class="chay" style="position:absolute;left:{X[0]}px;top:8px;width:{X[-1] - X[0]}px;height:6px;border-radius:3px;background:#FFBE46;transform-origin:0 50%;transform:scaleX(0)"></i>'
              + ''.join(f'<i class="d{k}" style="position:absolute;left:{x - 10}px;top:1px;width:20px;height:20px;box-sizing:border-box;border-radius:50%;background:#10161c;border:4px solid #cfd4d8"></i><span class="c{k}" style="position:absolute;left:{x - 34 if k == 0 else x - 110 if k < len(moc) - 1 else x - 200}px;top:27px;width:{220 if k < len(moc) - 1 else 224}px;text-align:{"left" if k == 0 else "center" if k < len(moc) - 1 else "right"};font-size:25px;line-height:1.1;color:#fff;opacity:.62;transform-origin:{"0" if k == 0 else "50%" if k < len(moc) - 1 else "100%"} 0">{e(x_[0])}</span>' for k, (x, x_) in enumerate(zip(X, moc))) + '</div>')
        js.append(f"tl.fromTo('#{i} .mocs',{{opacity:0,y:-12}},{{opacity:1,y:0,duration:.45,ease:'expo.out'}},{a + .3:.2f});")
        for k, (lb, t) in enumerate(moc):
            js.append(f"tl.to('#{i} .d{k}',{{backgroundColor:'#FFBE46',borderColor:'#fff',scale:1.25,duration:.3,ease:'back.out(2)'}},{t:.2f});tl.to('#{i} .c{k}',{{color:'#FFCE55',opacity:1,scale:1.28,duration:.35,ease:'back.out(1.6)'}},{t:.2f});")
            if k: js.append(f"tl.to('#{i} .chay',{{scaleX:{k / (len(moc) - 1):.4f},duration:.7,ease:'power2.inOut'}},{max(moc[k - 1][1] + .1, t - .7):.2f});tl.to('#{i} .c{k - 1}',{{color:'#fff',opacity:.8,scale:1,duration:.3}},{t:.2f});")
    if so: h_, j_ = v._so_ranh(i, so, b); h += h_; js += j_
    import cine; sf = os.path.join(v.DA_, 'sfx'); os.makedirs(sf, exist_ok=True); v._sfx_ranh(os.path.join(sf, 'ranh.wav'), 1.0); cue = [(a, 'whoosh')]
    if so: v._sfx_count(os.path.join(sf, 'countup.wav')); cine.sfx(so[2], 'countup')
    for n, c in enumerate(cho[1:]): cue.append((a + c['di'] + .15, 'whoosh'))
    for q in (x for x in ranh if x['p']): cine.sfx(a + q['t'], 'ranh')
    for q in nha: cue.append((a + q['t'], 'thud'))
    for q in vung:
        if q.get('phut'): cue.append((a + q['t'], 'pop'))
    cue += [(a + q['t'], 'pop') for q in ghim]
    V.full((h + '</div>', js, cue)); V.L_full(a, b, 'SAT'); (a, b) in V.PIPS and V.PIPS.remove((a, b)); return i

def bay(a, b, chang, **kw): return _dung(a, b, chang, **kw)
def quyhoach(a, b, xa, moc, nho='QUY HOẠCH', sub='', huong=0, **kw):
    """t của routes/phanvung/dothi có thể là tên mốc ('2030') → tự hiện so le sau mốc đó. Mốc đầu ('HIỆN TRẠNG') để đất thật, không phủ gì"""
    M = {lb: t for lb, t in moc}; dem = {}
    def g(t):
        if not isinstance(t, str): return t
        dem[t] = dem.get(t, -1) + 1; return M[t] + .15 + .45 * dem[t]
    pv = [(x[0], x[1], x[2], g(x[3])) for x in kw.pop('phanvung', ())]; rt = [(x[0], x[1], g(x[2]), *x[3:]) for x in kw.pop('routes', ())]; dt = [(x[0], x[1], x[2], g(x[3])) for x in kw.pop('dothi', ())]
    gan = kw.pop('gan', None); fit = kw.pop('fit', [600, 400, 575, 360]); ch = [(xa, a, {'nho': nho, 'sub': sub, 'huong': huong, 'fit': fit})]
    if gan is None and dt:   # tự lượn xuống khu đầu tiên lúc công trình mọc, rồi bay lên lại toàn xã trước mốc sau (tắt: gan=False)
        t0 = dt[0][3]; sau = [t for _, t in moc if t > t0 + 2.6]; t1 = (sau[0] - .1) if sau else b - 1.6
        if t1 - t0 >= 2.6 and not isinstance(dt[0][1], list): gan = [(dt[0][1], max(3.2, dt[0][2] * 1.5), t0 + .5, t1)]
    for d, k, t0, t1 in gan or (): ch += [(v_pt(d), t0, {'km': k, 'huong': huong + 16, 'nghieng': 38, 'fit': [540, 330, 640, 360], 'bay': 1.7}), (xa, t1, {'huong': huong + 4, 'fit': fit, 'bay': 1.9})]
    return _dung(a, b, ch, ho='quyhoach', moc=moc, phanvung=pv, routes=rt, dothi=dt, **kw)
def v_pt(d): return P()._pt(d)
def tacdong(a, b, diem, ten, phut, nho='THỜI GIAN DI CHUYỂN', sub='', ghim='', pins=(), **kw):
    v = P(); p = v._pt(diem); n = [x for x, _ in phut]; kk = [c for r in _iso(p, n)[max(n)] for c in r]
    return _dung(a, b, [(p, a, {'ten': ten, 'nho': nho, 'sub': sub, 'huong': kw.pop('huong', 0), 'diem_bao': kk})], ho='tacdong', phut=(p, phut), pins=[(ghim or ten, p, a + .3), *pins], **kw)
