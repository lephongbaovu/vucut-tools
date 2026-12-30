KIND = 'quyhoach'
# A: 9 khu sắp làm chỉ là tên trên giấy → B: thấy từng khu nằm đâu, sau này trông ra sao, to cỡ nào.
# Câu đắt / wow 63.0 s: Làng văn hóa bên hồ Ea Nao. Kết: bay quanh cụm Làng văn hóa – Tổ dân phố 8 – Era City.
import json as _j, sys as _s
_s.path[:0] = ['/root/p2']; import ban_do as B, xuat2 as X2; import importlib; importlib.reload(X2)
T_ = 130.99; D = {n: _j.load(open(f'/root/p2/k{n}_diem.json')) for n in range(1, 10)}; RG = {n: [[B.ll(*p) for p in r] for r in _j.load(open(f'/root/p2/k{n}.json'))['ranh']] for n in range(1, 10)}
L = lambda n, d, dx=0, dy=0: B.ll(D[n][d][0] + dx, D[n][d][1] + dy); XY = lambda x, y: B.ll(x, y); G0 = B.G; ERA = XY(-2215, 3215); ECO = XY(-2060, 3800)
TEN = [(1, 'HÒA THẮNG', -58, 70), (2, 'TỔ DÂN PHỐ 8', 130, -80), (3, 'LÀNG VĂN HÓA', 78, 150), (4, 'NHÀ Ở HÒA THẮNG', -22, 215), (5, 'HỒ EA KAO', 175, 70), (6, 'HỒ EA TAM', 30, -170), (7, 'NÚT GIAO', -20, 150), (8, 'TÂY NGUYÊN', 50, 190), (9, 'HỒ EA NHÁI', -70, 60)]
LOP = [(46000, (0, 0)), (17000, (1500, -500)), (6000, (-4600, -5200)), (5400, (-1800, 1200)), (6000, (8200, 3400)), (3000, (-4700, -8100)), (2700, (9900, 7200)), (1700, (-4900, -850)), (1700, (6500, -1950)), (1500, (-2580, -2600)), (1500, (-2200, 2950)), (1000, (4300, 900)), (900, (100, -890)), (520, (-2150, 2370)), (520, (-2330, 3400)), (330, (100, -890))]
C = lambda x, y, t, d, h, p, bay, nang=0, xoay=3.2, tien=.012: (B.ll(x, y), t, {'d': d, 'huong': h, 'nghieng': p, 'bay': bay, 'xoay': xoay, 'nang': nang, 'tien': tien})
q = lambda n, d: D[n][d]
P.flycam(0, T_, chang=[
    (XY(-2150, 2500), .3, {'km': .8, 'huong': 14, 'nghieng': 32}),
    (XY(1500, -300), 7.2, {'km': 8.8, 'huong': 22, 'nghieng': 60, 'bay': 5.2, 'fit': [640, 560, 560, 350]}),
    C(*q(1, 'giua'), 12.0, 980, 22, 44, 3.4, 20), C(*q(1, 'giua'), 18.4, 720, 48, 38, 5.6, 20, 2.), C(-2335, -2560, 23.4, 205, 34, 29, 3.2, 6), C(*q(1, 'lk'), 26.9, 175, 26, 28, 2.4, 6), C(*q(1, 'bt'), 28.7, 165, 6, 30, 1.7, 5), C(*q(1, 'noxh'), 30.3, 215, 18, 26, 1.6, 12), C(*q(1, 'mamnon'), 32.0, 112, 10, 30, 1.7, 4), C(*q(1, 'nhatd'), 33.3, 150, 32, 32, 1.4, 4), C(*q(1, 'giua'), 36.1, 860, 30, 41, 2.5, 20),
    C(-2390, 3420, 39.0, 720, 66, 34, 2.6, 30), C(-2330, 3330, 41.5, 520, 92, 28, 2.4, 20), C(*q(2, 'giua'), 45.2, 470, 58, 34, 3.2, 16), C(*q(2, 'cv'), 48.4, 190, 40, 28, 2.8, 8), C(*q(2, 'giua'), 51.2, 420, 24, 32, 2.6, 16),
    C(*q(3, 'giua'), 54.4, 820, 44, 38, 2.8, 26), C(*q(3, 'giua'), 58.6, 610, 72, 33, 3.6, 20), C(*q(3, 'lk'), 61.2, 170, 48, 26, 2.3, 8), C(-1885, 2430, 62.6, 200, 26, 27, 1.5, 6), C(*q(3, 'rong'), 64.6, 128, 74, 29, 2.0, 5), C(*q(3, 'ho'), 67.0, 300, 24, 24, 2.3, 10), C(*q(3, 'giua'), 69.9, 760, 20, 34, 2.8, 26),
    C(*q(4, 'giua'), 72.7, 330, 30, 38, 2.5, 10), C(*q(4, 'giua'), 77.4, 270, 62, 34, 4.4, 8), C(*q(4, 'giua'), 80.6, 300, 64, 58, 2.8, 6), C(132, -819, 85.6, 138, 62, 27, 3.0, 5), C(146, -874, 88.0, 150, 44, 29, 2.2, 5), C(*q(4, 'giua'), 90.3, 640, 34, 40, 2.1, 10, 3., -.12),
    C(*q(5, 'giua'), 93.3, 1350, 22, 36, 2.8, 50, 4.), C(*q(5, 'golf'), 97.6, 430, 8, 25, 3.0, 16, 4.), C(*q(5, 'bt'), 99.2, 330, 10, 24, 1.5, 12),
    C(*q(6, 'giua'), 101.9, 1150, 30, 36, 2.5, 40, 4.), C(-4590, -770, 105.4, 520, 60, 26, 2.7, 16, 4., -.05),
    C(*q(7, 'giua'), 108.8, 1150, 62, 33, 2.4, 40, 5.), C(*q(7, 'thap'), 111.2, 420, 42, 21, 2.0, 40, 4.),
    C(*q(8, 'giua'), 114.0, 620, 28, 34, 2.2, 20, 5.), C(D[8]['ks'][0], D[8]['ks'][1] - 18, 116.4, 235, 14, 25, 2.0, 4, 4., -.12),
    C(*q(9, 'giua'), 119.5, 1500, 64, 32, 2.4, 60, 5.), C(*q(9, 'vc'), 121.8, 330, 58, 22, 2.0, 16, 5.),
    (XY(1500, -300), 124.5, {'km': 8.8, 'huong': 24, 'nghieng': 60, 'bay': 2.5, 'fit': [640, 560, 560, 350]}),
    C(-2190, 2640, 128.0, 1080, 2, 31, 3.0, 40, 6.),
    (G0, 190.0, {'km': 4.0, 'huong': 24, 'nghieng': 58, 'bay': 3.0})],
    ex=1.25, blender={'cua': [(8.9, 199)], 'xuat': X2.xuat}, lop_co=[(h, p) for h, p in LOP], noi=[(5.35, 8.3), (125.05, 127.3)],
    pins=[(f'^{h},{dx}|{n} · {t}', L(n, 'giua'), 5.1 + n * .33, 8.95) for n, t, h, dx in TEN] + [(f'^{h},{dx}|{n} · {t}', L(n, 'giua'), 122.75 + n * .05, 125.0) for n, t, h, dx in TEN] + [
        ('TRƯỜNG MẦM NON', L(1, 'mamnon'), 31.5, 32.75), ('TRUNG TÂM THỂ THAO', L(1, 'nhatd'), 32.8, 34.1), ('CÔNG VIÊN', L(1, 'cv'), 33.3, 34.4), ('BÃI ĐỖ XE', L(1, 'bai'), 33.8, 34.6),
        ('ECO CITY PREMIA', ECO, 39.15, 43.4), ('ERA CITY', ERA, 39.85, 43.4), ('DU LỊCH VĂN HÓA', L(3, 'rong'), 63.0, 65.2), ('HỒ EA NAO', L(3, 'ho'), 64.3, 67.6),
        ('HỒ EA KAO', XY(-4900, -7620), 91.9, 95.7), ('HỒ EA TAM', L(6, 'ho'), 99.9, 102.8), ('NÚT GIAO CAO TỐC', XY(5950, -1940), 107.9, 108.75), ('HỒ EA NHÁI', L(9, 'ho'), 119.3, 121.3)],
    nguon='Phối cảnh 3D minh hoạ', thu=[float(x) for x in __import__('os').environ['THU'].split(',')] if __import__('os').environ.get('THU') else None)
P.hud(tang=9, chuong=[(5.4, 8.98, 0, 'PHẦN 2 · SẮP TRIỂN KHAI', '9 KHU', ''), (9.1, 36.6, 1, 'PHƯỜNG TÂN LẬP', 'HÒA THẮNG', ''), (36.75, 51.5, 2, 'PHƯỜNG TÂN AN', 'TỔ DÂN PHỐ 8', ''), (51.65, 70.4, 3, 'KM 6 · NGUYỄN CHÍ THANH', 'LÀNG VĂN HÓA', ''), (70.55, 90.9, 4, 'ĐƯỜNG NGUYỄN LƯƠNG BẰNG', 'NHÀ Ở HÒA THẮNG', ''),
    (91.0, 99.3, 5, 'KHU ĐÔ THỊ SÂN GOLF', 'HỒ EA KAO', ''), (99.4, 106.75, 6, 'ĐƯỜNG VÕ NGUYÊN GIÁP', 'HỒ EA TAM', ''), (106.85, 111.9, 7, 'CAO TỐC × TRÁNH ĐÔNG', 'NÚT GIAO', ''), (112.0, 117.5, 8, 'SINH THÁI · NGHỈ DƯỠNG', 'TÂY NGUYÊN', ''), (117.62, 122.6, 9, 'RỘNG NHẤT DANH SÁCH', 'HỒ EA NHÁI', ''),
    (122.7, 125.0, 0, 'MONG KHU NÀO', 'KHỞI CÔNG TRƯỚC?', ''), (125.1, 127.3, 0, 'ANH CHỊ QUAN TÂM', 'DỰ ÁN NÀO?', '')],
  so=[(5.6, 6.95, 'TỔNG CỘNG HƠN', '600', 'ha', 6.1), (15.85, 17.1, 'KÝ HỢP ĐỒNG', '5/2026', '', None), (17.2, 18.62, 'QUY MÔ GẦN', '27', 'ha', 17.7), (18.7, 20.26, 'TỔNG MỨC ĐẦU TƯ GẦN', '2.000', 'tỷ đồng', 19.3), (20.34, 21.5, 'DỰ KIẾN GẦN', '5.000', 'dân', 20.7),
    (22.85, 24.2, 'ĐẤT NỀN', '528', 'lô', 23.2), (24.28, 25.95, 'BÌNH QUÂN KHOẢNG', '124', 'm²', 24.7), (26.02, 27.86, 'NHÀ LIỀN KỀ', '184', 'căn', 26.3), (27.94, 28.98, 'BIỆT THỰ', '27', 'căn', None), (29.05, 30.55, 'NHÀ XÃ HỘI KHOẢNG', '800', 'căn', 29.3),
    (44.05, 45.12, 'QUY MÔ HƠN', '19', 'ha', None), (45.2, 47.02, 'GIÁ KHỞI ĐIỂM HƠN', '1.800', 'tỷ đồng', 45.85), (47.1, 48.68, 'MẬT ĐỘ XÂY DỰNG', '60 – 90', '%', None), (48.76, 49.6, 'TỐI ĐA', '5', 'tầng', None), (49.7, 51.5, 'HỆ SỐ SỬ DỤNG ĐẤT', '2 – 3', 'lần', None),
    (54.8, 56.1, 'ĐÃ CHỜ HƠN', '20', 'năm', None), (57.4, 58.8, 'QUY MÔ', '46', 'ha', 57.8), (58.9, 60.6, 'GIÁ KHỞI ĐIỂM HƠN', '2.300', 'tỷ đồng', 59.5), (64.85, 66.66, 'MẬT ĐỘ XÂY DỰNG', '40 – 80', '%', None), (66.74, 67.84, 'CAO TỐI ĐA', '6', 'tầng', None), (67.92, 70.4, 'HỆ SỐ SỬ DỤNG ĐẤT', '1,8 – 3,4', 'lần', None),
    (77.1, 78.65, 'QUY MÔ GẦN', '4,5', 'ha', 77.6), (79.8, 80.98, 'GIÁP CẢ', '4', 'mặt đường', None), (81.06, 82.85, 'TỔNG MỨC ĐẦU TƯ HƠN', '530', 'tỷ đồng', 81.7), (82.94, 85.3, 'GIÁ KHỞI ĐIỂM DỰ KIẾN', '124,4', 'tỷ đồng', 83.8), (85.4, 87.12, 'NHÀ LIỀN KỀ', '217', 'căn', 85.8), (87.2, 88.28, 'CAO', '2 – 3', 'tầng', None), (88.36, 90.85, 'HỆ SỐ SỬ DỤNG ĐẤT', '1,2 – 2,4', 'lần', None),
    (95.92, 97.32, 'QUY MÔ HƠN', '113', 'ha', 96.3), (97.4, 98.8, 'SÂN GOLF', '18', 'lỗ', None), (101.52, 102.8, 'CÁCH NGÃ SÁU KHOẢNG', '2,5', 'km', None), (102.88, 103.98, 'QUY MÔ HƠN', '62', 'ha', None), (104.05, 105.32, 'TỔNG VỐN GẦN', '9.800', 'tỷ đồng', 104.35), (105.4, 106.72, 'DỰ KIẾN GẦN', '8.000', 'dân', 105.7),
    (109.2, 110.0, 'QUY MÔ', '103', 'ha', None), (110.06, 111.8, 'TỔNG VỐN', '10.000', 'tỷ đồng', 110.3), (115.75, 116.42, 'QUY MÔ', '50', 'ha', None), (116.5, 117.5, 'TỔNG VỐN HƠN', '5.000', 'tỷ đồng', None), (119.62, 120.75, 'QUY MÔ', '191', 'ha', 119.9), (121.5, 122.62, 'SÂN GOLF', '18', 'lỗ', None)])
P.noi(0, 4.6, mo=1.9)
V.hook('TẤT TẦN TẬT', t=.05, out=4.3, top=74, step=.03, gold=True, size=56)
V.hook('BUÔN MA THUỘT', t=.7, out=4.3, top=222, step=.03, gold=True, size=53)
V.H.append('<div class="vc" id="hkgiua" style="left:0;top:190px;width:720px;text-align:center;opacity:0;z-index:30;font-family:BVNT,VCB,sans-serif;font-weight:800;font-size:27px;letter-spacing:.4px;color:#fff;text-shadow:0 0 3px rgba(0,0,0,.75),0 2px 3px rgba(0,0,0,.7),0 4px 18px rgba(0,0,0,.55)">9 dự án BĐS sắp triển khai tại</div>')
V.J.append("tl.fromTo('#hkgiua',{opacity:0,y:10},{opacity:1,y:0,duration:.3,ease:'power2.out'},.45);tl.to('#hkgiua',{opacity:0,duration:.16},4.3);")
P.EXTRA.append('[id^="cta"][id$="bg"]{background:linear-gradient(180deg,rgba(8,12,18,.84) 0,rgba(8,12,18,.74) 26%,rgba(8,12,18,.56) 38%,rgba(8,12,18,.16) 48%,rgba(8,12,18,.02) 58%,rgba(8,12,18,.0) 86%,rgba(8,12,18,.5) 100%)!important}')
P.cta(127.38, T_, follow=127.6, chu=[('QUY HOẠCH', 129.0), ('HẠ TẦNG', 129.5), ('BẤT ĐỘNG SẢN', 129.9)]); P.NBD.pop()
V.audio(impacts=[.1, 10.4, 63.0], duck=[62.2])
