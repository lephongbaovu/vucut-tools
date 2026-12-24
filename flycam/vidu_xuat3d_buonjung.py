"""Xuất tuyến đường, địa hình, điểm nhấn (toạ độ mét của phim) cho bl_phim.py"""
import json, os, numpy as np
G = json.load(open(os.path.join(os.path.dirname(__file__), 'tainguyen/mang.json')))
RONG = dict(TRANH=22, CT24=25, NOI=25, VNG=30, QL26=16, QL27=14, CT27=25, VD2=22, VD25=22, SAT=12)
def deu(p, b, lan=2):
    p = np.array(p, float); p = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .5]]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = np.linspace(0, d[-1], max(8, int(d[-1] / b))); q = np.c_[np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1])]
    k = np.ones(5) / 5
    for _ in range(lan): e = np.pad(q, ((2, 2), (0, 0)), 'edge'); q[1:-1] = np.c_[np.convolve(e[:, 0], k, 'valid'), np.convolve(e[:, 1], k, 'valid')][1:-1]
    return q
def xuat(F, bd):
    def cz(x, y):   # cao nền cuối (mét chưa nhân): địa hình + nền khu đã san
        z = F.cao(x, y)
        for K, A in zip(F.BLK, F.ALP):
            R = K['R']; t = K['tam']; u = ((x - t[0]) / R + 1) * .5; v = (1 - (y - t[1]) / R) * .5; m = (u > 0) & (u < 1) & (v > 0) & (v < 1)
            n = A.shape[0]; a = np.where(m, A[np.clip((v * n).astype(int), 0, n - 1), np.clip((u * n).astype(int), 0, n - 1)], 0.); k = K['kz']; kn = k.shape[0]; U = np.clip(u * kn - .5, 0, kn - 1.01); W = np.clip(v * kn - .5, 0, kn - 1.01); i, j = U.astype(int), W.astype(int); p, q = U - i, W - j
            z = z * (1 - a) + a * ((k[j, i] * (1 - p) + k[j, i + 1] * p) * (1 - q) + (k[j + 1, i] * (1 - p) + k[j + 1, i + 1] * p) * q)
        return z
    D = {}
    luoi = lambda c, h, n: (np.linspace(c[0] - h, c[0] + h, n), np.linspace(c[1] - h, c[1] + h, n))
    c = F.xy((108.137, 12.652)); 
    for t, h, n in (('gan', 6500, 900), ('xa', 32000, 420)): X, Y = np.meshgrid(*luoi(c, h, n)); D['z_' + t] = cz(X, Y).astype(np.float32); D['b_' + t] = np.array([c[0], c[1], h, n])
    J = {'tuyen': []}
    from importlib import import_module; sc = F.TUYEN_
    ten = {'ĐƯỜNG TRÁNH ĐÔNG': 'TRANH', 'CAO TỐC KHÁNH HÒA – BMT': 'CT24', 'ĐƯỜNG NỐI CAO TỐC': 'NOI', 'ĐẠI LỘ ĐÔNG TÂY': 'VNG', 'QL.26': 'QL26', 'QL.27': 'QL27', 'CAO TỐC LIÊN KHƯƠNG – BMT': 'CT27', 'VÀNH ĐAI 2': 'VD2', 'VÀNH ĐAI 2.5': 'VD25', 'ĐƯỜNG SẮT TÂY NGUYÊN': 'SAT'}
    nut = np.array(F.xy(G['NUT']))
    def cao_muot(q, w):
        z = cz(q[:, 0], q[:, 1]) * 1.6; k = np.ones(w) / w; return np.convolve(np.pad(z, (w // 2, w // 2), 'edge'), k, 'valid')
    for lb, ln, t, kw in sc:
        k = ten[lb]; q = deu([F.xy(p) for p in ln], 24., 26 if k in ('QL26', 'QL27', 'CT27') else 3); z = cao_muot(q, 9)
        if k in ('CT24', 'NOI'): z = z + 9.5 * np.exp(-(np.hypot(*(q - nut).T) / 230) ** 2)   # cầu vượt tại nút giao
        if k in ('NOI', 'SAT', 'TRANH'):   # cầu qua nhánh hồ Ea Cuôr Kăp
            import cv2; hp = np.array([F.xy(p) for p in G['HOFULL']], np.float32); a = np.array([1. if cv2.pointPolygonTest(hp, (float(x), float(y)), True) > -45 else 0. for x, y in q]); a = np.convolve(np.pad(a, 3, 'edge'), np.ones(7) / 7, 'valid'); kn = next(i for i, b in enumerate(F.BLK) if b['kieu'] == 'cuango2'); B = F.BLK[kn]; kk = B['kz'].shape[0]; U = np.clip(((q[:, 0] - B['tam'][0]) / B['R'] + 1) * .5 * (kk - 1), 0, kk - 1).astype(int); W_ = np.clip(((B['tam'][1] - q[:, 1]) / B['R'] + 1) * .5 * (kk - 1), 0, kk - 1).astype(int); zn = B['kz'][W_, U] * 1.6 + 5.
            z = np.where(a > 0, np.maximum(z, z + (zn - z) * np.minimum(1, a * 1.6)), z); z = np.convolve(np.pad(z, 2, 'edge'), np.ones(5) / 5, 'valid')
        J['tuyen'].append({'k': k, 'p': np.c_[q, z].tolist(), 'rong': RONG[k], 'mau': kw['mau'], 'du': bool(kw.get('du')), 'lan': kw['lan'], 't': t})
    ho = np.array([F.xy(p) for p in G['HOFULL']], np.float32)
    # nhánh nút giao: 4 vòng xoay + 4 nhánh ngoài
    for p in G['RAMP2']:
        q = deu([F.xy(a) for a in p], 9.); z = cao_muot(q, 7); d = np.hypot(*(q - nut).T); J['tuyen'].append({'k': 'NHANH', 'p': np.c_[q, z + 1.0].tolist(), 'rong': 11, 'mau': (206, 92, 255), 'du': False, 'lan': [(15.3, 60)], 't': 15.3})
    o = lambda p: [*F.xy(p), float(cz(*[np.array([v]) for v in F.xy(p)])[0]) * 1.6]
    J['lot'] = o(G['LOT']); J['tienich'] = [[k, *o(p), t] for k, p, t in (('ubnd', (108.14516, 12.62764), 5.2), ('truong', (108.14938, 12.62995), 10.8), ('truong', (108.12255, 12.63134), 11.1), ('cho', (108.13231, 12.60767), 11.55), ('yte', (108.12690, 12.62653), 12.0))]
    J['bang'] = [o((108.10649, 12.66853)), o((108.13411, 12.66807))]
    J['d'] = [float(np.exp(F.trang_thai(i / 30)[2])) for i in range(F.N)]
    json.dump(J, open(os.path.join(bd, 'them.json'), 'w'), default=lambda x: np.asarray(x).tolist()); np.savez_compressed(os.path.join(bd, 'dat.npz'), **D)
