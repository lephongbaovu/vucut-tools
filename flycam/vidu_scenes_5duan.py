KIND = 'quyhoach'
# A: 5 khu đô thị BMT chỉ là 5 cái tên → B: thấy từng khu nằm đâu, bán gì, to cỡ nào, ngay trên bản đồ thật.
# Câu đắt / wow 127.4 s: 152 căn nhà phố thương mại Era City mọc lên từ sơ đồ. Khu hiện lâu nhất: Era City (116.7 → hết).
import json as _j
K = _j.load(open(P.DA_ + '/sodo/kh/kh.json')); T_ = 146.78; T0_ = 145.53; D_ = lambda k, d: tuple(K[k]['d'][d]); Z_ = P.DA_ + '/sodo/kh/'
BV = lambda k, *lan: {'anh': K[k]['anh'], 'wm': K[k]['wm'], 'z': K[k]['z'], 'lan': list(lan)}
SD = lambda k, t, nt, bl=False: ('', [tuple(p) for p in K[k]['ring']], .5, t, {'kieu': 'sodo', 'goc': 0, 'khoi': Z_ + k + '_khoi.npz', 'wm': K[k]['wm'], 'z': K[k]['z'], 'nt': nt, 'bl': bl})
S = lambda t: None if t is None else round(t + (0 if t < 10.375 else .15 if t < 33.62 else .34 if t < 76.95 else .77 if t < 79.9 else 1.10 if t < 109.59 else 1.25), 2)   # giờ bản cắt cũ → giờ lời đủ (không cắt chỗ nào)
import sys as _s; _s.path.insert(0, '/root/era'); import xuat_era as XR
def EP(px, py):
    x, y = XR.mb_xy(px, py); q = 2 ** 14 * 256; wx, wy = _w0[0] + x / _k0, _w0[1] - y / _k0; return wx / q * 360 - 180, _m0.degrees(_m0.atan(_m0.sinh(_m0.pi * (1 - 2 * wy / q))))
import math as _m0
_w0 = P._wm(108.0600, 12.7045, 14); _k0 = 156543.03392 * _m0.cos(_m0.radians(12.7045)) / 2 ** 14
X = 999   # nhóm không dùng
G5 = (108.0600, 12.7045)
import math as _m
_w = P._wm(*G5, 14)
# gốc mét của phim = tâm chặng cuối (G5)
_k = 156543.03392 * _m.cos(_m.radians(G5[1])) / 2 ** 14; _x = lambda p: ((P._wm(*p, 14)[0] - _w[0]) * _k, -(P._wm(*p, 14)[1] - _w[1]) * _k)
LOP = [(46000, G5), (15000, G5), (5600, (108.0610, 12.6960)), (2700, (108.0800, 12.7150)), (2700, (108.0430, 12.6830)), (1300, (108.0440, 12.6800)), (1250, D_('eco', 'giua')), (1000, D_('cf', 'giua')), (900, D_('pal', 'giua')), (700, D_('ap', 'giua')),
       (620, (108.0790, 12.7110)), (520, D_('cf', 'zen')), (420, D_('pal', 'giua')), (400, D_('era', 'giua')), (400, D_('ap', 'shop'))]
P.flycam(0, T_, gian=[(9.0, 12.0, 5), (31.6, 34.6, 5), (74.8, 82.8, 23), (108.4, 111.0, 4)], chang=[
    ((108.0440, 12.6800), .3, {'km': .5, 'huong': -14, 'nghieng': 30}),
    ((108.0580, 12.6930), 6.8, {'km': 3.0, 'huong': 14, 'nghieng': 48, 'bay': 5.6}),
    ((108.0600, 12.7045), 11.2, {'km': 4.75, 'huong': 24, 'nghieng': 58, 'bay': 2.6}),
    # 1 · Thành phố Cà phê
    (D_('cf', 'giua'), 21.0, {'km': 0.434, 'huong': 34, 'nghieng': 46, 'bay': 3.6}),
    (D_('cf', 'lk'), 27.3, {'km': .19, 'huong': -28, 'nghieng': 31, 'bay': 2.8}),
    (D_('cf', 'baotang'), 34.2, {'km': 0.150, 'huong': 18, 'nghieng': 27, 'bay': 2.4}),
    (D_('cf', 'mamnon'), 37.4, {'km': .15, 'huong': -14, 'nghieng': 33, 'bay': 2.0}),
    # 2 · Ân Phú
    (D_('ap', 'giua'), 41.7, {'km': 0.252, 'huong': 24, 'nghieng': 46, 'bay': 3.1}),
    (D_('ap', 'nen'), 48.3, {'km': 0.129, 'huong': 48, 'nghieng': 29, 'bay': 2.6}),
    (D_('ap', 'noxh'), 53.4, {'km': 0.150, 'huong': 62, 'nghieng': 27, 'bay': 2.2}),
    (D_('ap', 'cv'), 57.2, {'km': 0.136, 'huong': 30, 'nghieng': 33, 'bay': 2.0}),
    # 3 · Eco City Premia
    (D_('eco', 'giua'), 63.4, {'km': 0.518, 'huong': 26, 'nghieng': 45, 'bay': 3.0}),
    (D_('eco', 'shop'), 72.3, {'km': .19, 'huong': 46, 'nghieng': 29, 'bay': 3.0}),
    (D_('eco', 'lk'), 76.9, {'km': 0.170, 'huong': 40, 'nghieng': 30, 'bay': 2.0}),
    (D_('eco', 'bt'), 80.4, {'km': 0.170, 'huong': 8, 'nghieng': 30, 'bay': 1.9}),
    (D_('eco', 'qt'), 85.6, {'km': .19, 'huong': 16, 'nghieng': 34, 'bay': 2.4}),
    # 4 · Eco Palace
    (D_('pal', 'giua'), 91.5, {'km': 0.163, 'huong': 30, 'nghieng': 44, 'bay': 3.4}),
    (D_('pal', 'thap'), 98.4, {'km': 0.102, 'huong': 28, 'nghieng': 29, 'bay': 2.6}),
    (D_('pal', 'ch'), 103.9, {'km': .125, 'huong': 8, 'nghieng': 27, 'bay': 2.2, 'fit': [620, 560, 660, 360]}),
    (D_('pal', 'tttm'), 111.2, {'km': .105, 'huong': -24, 'nghieng': 27, 'bay': 2.8, 'fit': [620, 560, 670, 360]}),
    # 5 · Era City — Blender dựng theo phối cảnh studioMilou; EP = điểm trên TMB (rộng 1500)
    (EP(830, 440), 120.6, {'d': 400, 'huong': -74, 'nghieng': 38, 'bay': 4.2, 'xoay': -2.5, 'nang': 36}),
    (EP(800, 392), 127.0, {'d': 214, 'huong': -91, 'nghieng': 19, 'bay': 5.2, 'xoay': -4, 'nang': 28}),
    (EP(640, 250), 130.5, {'d': 66, 'huong': -97, 'nghieng': 17, 'bay': 2.7, 'xoay': 5, 'nang': 5}),
    (EP(690, 640), 133.4, {'d': 108, 'huong': -118, 'nghieng': 25, 'bay': 2.3, 'xoay': -4, 'nang': 10}),
    (EP(900, 415), 135.9, {'d': 116, 'huong': -74, 'nghieng': 16, 'bay': 2.2, 'xoay': -5, 'nang': 18}),
    (EP(836, 498), 138.2, {'d': 94, 'huong': -142, 'nghieng': 24, 'bay': 2.1, 'xoay': -5, 'nang': 12}),
    (EP(850, 430), 141.2, {'d': 262, 'huong': -118, 'nghieng': 21, 'bay': 2.7, 'xoay': 17, 'tien': 0, 'nang': 46}),
    (G5, 190.0, {'km': 4.000, 'huong': 24, 'nghieng': 58, 'bay': 3.0}),   # không bay tới — chỉ giữ gốc toạ độ phim ở G5 để dùng lại khung thô cũ
],
    ex=1.25, blender={'cua': [(118.7, 199)], 'xuat': XR.xuat}, lop_co=[(h, _x(p)) for h, p in LOP], noi=[(7.24, 10.15), (17.34, 19.55), (139.5, 141.65)],
    banve=[BV('cf', (10.6, 11.4, 17.6, 18.6), (20.0, 21.8, T_ + 2, T_ + 3)), BV('ap', (11.1, 11.9, 17.6, 18.6), (40.8, 42.4, T_ + 2, T_ + 3)), BV('eco', (11.6, 12.4, 17.6, 18.6), (62.4, 64.4, T_ + 2, T_ + 3)),
           BV('pal', (12.1, 12.9, 17.6, 18.6), (90.6, 92.2, T_ + 2, T_ + 3)), BV('era', (12.6, 13.4, 17.6, 18.6))],
    dothi=[SD('cf', 19.4, [28.0, 29.3, 34.0, 31.0, 36.8, X, X, 21.6]), SD('ap', 40.4, [X, 50.3, 53.2, X, 59.3, X, X, 42.4]), SD('eco', 61.8, [72.6, 77.0, 80.0, 83.0, 87.2, X, X, 64.4]),
           SD('pal', 90.2, [99.4, 101.0, 102.1, 103.4, 109.7, 111.2, X, 92.0]), SD('era', 118.4, [127.4, 132.5, 134.8, 137.2, X, X, X, X], bl=True)],
    pins=[('THÀNH PHỐ CÀ PHÊ', D_('cf', 'giua'), 10.9, 17.2), ('^-34,-150|ÂN PHÚ', D_('ap', 'cv'), 11.4, 17.2), ('^40,215|ECO CITY PREMIA', D_('eco', 'giua'), 11.9, 17.2), ('^54,1|ECO PALACE', D_('pal', 'giua'), 12.4, 17.2), ('^-30,-150|ERA CITY', D_('era', 'giua'), 12.9, 17.2),
          ('BẢO TÀNG THẾ GIỚI CÀ PHÊ', D_('cf', 'baotang'), 34.4, 36.7), ('HỒ NƯỚC', D_('cf', 'ho'), 35.8, 36.9), ('TRƯỜNG MẦM NON', D_('cf', 'mamnon'), 37.0, 39.0), ('TRƯỜNG TIỂU HỌC', D_('cf', 'tieuhoc'), 37.8, 39.0),
          ('ĐẤT NỀN', D_('ap', 'nen'), 48.6, 50.2), ('NHÀ XÃ HỘI', D_('ap', 'noxh'), 53.4, 56.4), ('CÔNG VIÊN', D_('ap', 'cv'), 57.3, 59.3), ('TRƯỜNG MẦM NON', D_('ap', 'mamnon'), 59.5, 60.8),
          ('HỒ ĐIỀU HÒA', D_('eco', 'ho'), 85.5, 86.25), ('QUẢNG TRƯỜNG', D_('eco', 'qt'), 86.3, 88.0), ('BỂ BƠI', D_('eco', 'be'), 86.8, 88.0),
          ('KHÁCH SẠN 5 SAO', D_('pal', 'ks'), 111.6, 113.25), ('TRUNG TÂM THƯƠNG MẠI', D_('pal', 'tttm'), 113.4, 116.0), ('PHỐ ĐI BỘ', D_('pal', 'pho'), 115.6, 116.5),
          ('TRUNG TÂM THƯƠNG MẠI', D_('era', 'mall'), 134.9, 136.75), ('TRƯỜNG MẦM NON', D_('era', 'mamnon'), 137.6, 138.4)],
    nguon='Khối nhà dựng minh hoạ theo sơ đồ mặt bằng dự án')
P.hud(tang=5, chuong=[(S(a), S(b), *r) for a, b, *r in [
    (4.35, 7.10, 0, 'BẤT ĐỘNG SẢN', 'BUÔN MA THUỘT', ''),
    (10.50, 17.05, 0, 'PHẦN 1 · ĐÃ VÀ ĐANG TRIỂN KHAI', '5 DỰ ÁN', ''),
    (17.20, 19.35, 0, 'LẦN LƯỢT THEO', 'MỐC KHỞI CÔNG', ''),
    (19.55, 38.95, 1, 'ĐƯỜNG NGUYỄN ĐÌNH CHIỂU', 'THÀNH PHỐ CÀ PHÊ', ''),
    (39.20, 60.90, 2, 'ĐƯỜNG HÀ HUY TẬP', 'KHU ĐÔ THỊ ÂN PHÚ', ''),
    (61.15, 88.20, 3, 'KM 7 · PHƯỜNG TÂN AN', 'ECO CITY PREMIA', ''),
    (88.50, 116.50, 4, 'SỐ 2 MAI HẮC ĐẾ', 'ECO PALACE', ''),
    (116.80, 138.10, 5, '161 NGUYỄN CHÍ THANH', 'ERA CITY', ''),
    (139.55, 142.00, 0, 'ANH CHỊ QUAN TÂM', 'DỰ ÁN NÀO?', '')]],
  so=[(S(a), S(b), *r, S(x)) for a, b, *r, x in [
    (12.05, 16.95, 'TỔNG MỨC ĐẦU TƯ GẦN', '9.000', 'tỷ đồng', 12.75),
    (21.50, 23.05, 'KHỞI CÔNG', '1/2017', '', None), (24.55, 25.65, 'QUY MÔ HƠN', '45', 'ha', 24.95), (25.72, 27.70, 'TỔNG MỨC ĐẦU TƯ GẦN', '2.800', 'tỷ đồng', 26.45),
    (27.80, 29.15, 'NHÀ LIỀN KỀ', '320', 'căn', 28.2), (29.20, 31.10, 'NHÀ PHỐ THƯƠNG MẠI', '232', 'căn', 29.7), (31.20, 33.55, 'DIỆN TÍCH ĐIỂN HÌNH', '110 – 125', 'm²', None),
    (41.45, 42.80, 'KHỞI CÔNG', '2018', '', None), (44.80, 46.20, 'QUY MÔ', '19,5', 'ha', 45.3), (46.30, 48.25, 'TỔNG MỨC ĐẦU TƯ HƠN', '665', 'tỷ đồng', 47.0),
    (48.40, 50.30, 'ĐẤT NỀN', '360', 'lô', 49.0), (50.36, 52.25, 'NHÀ PHỐ 3 TẦNG', '182', 'căn', 50.7), (52.32, 53.20, 'LÔ ĐIỂN HÌNH', '100', 'm²', 52.6), (53.28, 54.95, 'NHÀ Ở XÃ HỘI', '330', 'căn', 53.5), (55.02, 56.70, 'DIỆN TÍCH', '50 – 70', 'm²', None),
    (57.10, 59.45, '3 CÔNG VIÊN TỔNG CỘNG', '2,6', 'ha', 58.3),
    (63.90, 65.50, 'KHỞI CÔNG', '12/2019', '', None), (68.62, 70.85, 'QUY MÔ HƠN', '49', 'ha', 69.0), (70.95, 72.48, 'TỔNG MỨC ĐẦU TƯ GẦN', '2.000', 'tỷ đồng', 71.6),
    (72.56, 75.10, 'NHÀ PHỐ THƯƠNG MẠI', '528', 'căn', 72.95), (75.16, 77.00, 'DIỆN TÍCH', '120 – 150', 'm²', None), (77.06, 78.28, 'NHÀ LIỀN KỀ', '263', 'căn', 77.4), (78.34, 79.95, 'DIỆN TÍCH', '100 – 125', 'm²', None),
    (80.02, 81.00, 'BIỆT THỰ', '165', 'căn', 80.35), (81.06, 83.00, 'PHỔ BIẾN', '250 – 300', 'm²', None), (83.08, 84.90, 'NHÀ Ở XÃ HỘI GẦN', '800', 'căn', 83.45),
    (91.40, 92.80, 'KHỞI CÔNG', '3/2025', '', None), (94.60, 96.00, 'QUY MÔ', '4,26', 'ha', 95.0), (96.10, 97.80, 'TỔNG MỨC ĐẦU TƯ HƠN', '2.400', 'tỷ đồng', 96.7),
    (97.88, 99.45, 'THẤP TẦNG', '122', 'căn', 98.2), (99.55, 100.95, 'LIỀN KỀ KHOẢNG', '104', 'm²', 99.95), (101.02, 102.05, 'SHOPHOUSE KHOẢNG', '126', 'm²', 101.4), (102.12, 103.20, 'BIỆT THỰ', '200', 'm²', 102.45),
    (103.28, 104.70, 'TÒA CĂN HỘ', '35', 'tầng', 103.7), (104.78, 106.20, 'SHOP KHỐI ĐẾ', '13', 'căn', 105.1), (106.28, 107.60, 'CĂN HỘ', '587', 'căn', 106.6), (107.66, 109.62, 'DIỆN TÍCH TỪ', '41', 'm²', 107.9),
    (109.72, 111.05, 'NHÀ Ở XÃ HỘI', '158', 'căn', 110.0), (111.12, 112.85, 'KHÁCH SẠN 5 SAO', '25', 'tầng', 111.75),
    (119.90, 121.10, 'THI CÔNG TỪ NĂM', '2026', '', None), (121.18, 122.50, 'RA MẮT NGÀY', '12/12', '', None), (124.40, 125.45, 'QUY MÔ GẦN', '5', 'ha', None), (125.55, 127.30, 'TỔNG MỨC ĐẦU TƯ GẦN', '1.100', 'tỷ đồng', 126.2),
    (127.40, 129.15, 'NHÀ PHỐ THƯƠNG MẠI', '152', 'căn', 127.8), (129.22, 130.00, 'CAO', '4', 'tầng', None), (130.06, 131.40, 'DIỆN TÍCH ĐIỂN HÌNH', '108', 'm²', 130.6), (131.46, 132.40, 'KÍCH THƯỚC', '6 × 18', 'm', None), (132.46, 133.95, 'NHÀ Ở XÃ HỘI', '66', 'căn', 132.75)]])
P.noi(0, 4.25, mo=1.9)
V.hook('TẤT TẦN TẬT', t=.05, out=3.95, top=74, step=.03, gold=True, size=56)
V.hook('BUÔN MA THUỘT', t=.7, out=3.95, top=222, step=.03, gold=True, size=53)
V.H.append('<div class="vc" id="hkgiua" style="left:0;top:190px;width:720px;text-align:center;opacity:0;z-index:30;font-family:BVNT,VCB,sans-serif;font-weight:800;font-size:27px;letter-spacing:.4px;color:#fff;text-shadow:0 0 3px rgba(0,0,0,.75),0 2px 3px rgba(0,0,0,.7),0 4px 18px rgba(0,0,0,.55)">các dự án BĐS tại</div>')
V.J.append("tl.fromTo('#hkgiua',{opacity:0,y:10},{opacity:1,y:0,duration:.3,ease:'power2.out'},.45);tl.to('#hkgiua',{opacity:0,duration:.16},3.95);")
P.EXTRA.append('[id^="cta"][id$="bg"]{background:linear-gradient(180deg,rgba(8,12,18,.84) 0,rgba(8,12,18,.74) 26%,rgba(8,12,18,.56) 38%,rgba(8,12,18,.16) 48%,rgba(8,12,18,.02) 58%,rgba(8,12,18,.0) 86%,rgba(8,12,18,.5) 100%)!important}')   # anh 28/12: kết phim vẫn thấy flycam bay quanh Era City
P.cta(S(142.05), T_, follow=S(142.3), chu=[('QUY HOẠCH', S(143.45)), ('HẠ TẦNG', S(144.05)), ('BẤT ĐỘNG SẢN', S(144.45))]); P.NBD.pop()   # bỏ nền tĩnh, để máy vẫn bay quanh Era City
V.audio(impacts=[.1, S(103.4), S(127.4)], duck=[S(126.6)])
