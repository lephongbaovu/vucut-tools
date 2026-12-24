KIND = 'quyhoach'
# A: lô đất Buôn Jung A chỉ là đất trong buôn → B: nằm giữa vùng hạ tầng khu Đông BMT, cạnh Tránh Đông, nút giao cao tốc, sân bay, 2 khu đô thị.
# Chỉ lấy tiếng anh Vũ, không hiện người. Câu đắt / wow 52.9 s: khu đô thị nút giao mọc lên, máy vòng lại thấy cả lô đất.
import json as _j, sys as _s
G = _j.load(open(P.DA_ + '/tainguyen/mang.json')); L_ = lambda k: {'line': [tuple(p) for p in G[k]]}; T_ = 56.4
_s.path.insert(0, P.DA_); import xuat3d
LOT = (108.15, 12.63); NUT = tuple(G['NUT']); SB = (108.1203, 12.6683)
QL, TD, CT, NO, VD, SAT = (255, 72, 40), (255, 190, 40), (206, 92, 255), (60, 235, 150), (40, 206, 255), (240, 244, 255)
R = lambda n, k, mau, lan, **kw: (n, L_(k), lan[0][0], dict({'mau': mau, 'lan': lan, 'bl': True}, **kw))
ROUTES = [
    R('ĐƯỜNG TRÁNH ĐÔNG', 'TRANH', TD, [(6.7, 60)], het=32),
    R('CAO TỐC KHÁNH HÒA – BMT', 'CT24', CT, [(15.3, 60)], het=36),
    R('ĐƯỜNG NỐI CAO TỐC', 'NOI', NO, [(18.3, 60)], du=True, het=21),
    R('ĐẠI LỘ ĐÔNG TÂY', 'VNG', VD, [(20.0, 60)], het=25),
    R('QL.26', 'QL26', QL, [(28.9, 60)], het=32), R('QL.27', 'QL27', QL, [(29.7, 60)], het=32),
    R('CAO TỐC LIÊN KHƯƠNG – BMT', 'CT27', CT, [(35.9, 41.6)], du=True, het=39),
    R('VÀNH ĐAI 2', 'VD2', VD, [(38.5, 41.8)], du=True, het=41.4), R('VÀNH ĐAI 2.5', 'VD25', NO, [(39.5, 41.8)], du=True, het=41.4),
    R('ĐƯỜNG SẮT TÂY NGUYÊN', 'SAT', SAT, [(45.0, 60)], du=True, het=48.6)]
RING = [p for l in G['NG'] for p in l]
import math as _m
_o = (108.1562, 12.6560); _w = P._wm(*_o, 14); _k = 156543.03392 * _m.cos(_m.radians(_o[1])) / 2 ** 14
_x = lambda p: ((P._wm(*p, 14)[0] - _w[0]) * _k, -(P._wm(*p, 14)[1] - _w[1]) * _k)
LOP = [(60000, (108.11, 12.65)), (22000, (108.11, 12.65)), (9500, (108.125, 12.652)), (4600, (108.135, 12.650)), (2900, (108.075, 12.666)), (2600, (108.182, 12.661)),
       (2300, (108.1455, 12.660)), (2300, (108.1480, 12.633)), (1500, (108.1200, 12.6665)), (1300, (108.1550, 12.6625)), (1100, (108.1465, 12.6425)), (900, (108.1490, 12.6300)), (900, (108.1390, 12.6370)), (560, LOT), (230, LOT)]
P.flycam(0, T_, [
    (LOT, .3, {'km': 1.0, 'huong': -34, 'nghieng': 42}),
    (LOT, 1.8, {'km': .20, 'huong': 6, 'nghieng': 33, 'bay': 1.75}),
    ((108.153, 12.6335), 3.8, {'km': 1.75, 'huong': 30, 'nghieng': 45, 'bay': 1.6}),
    ((108.1452, 12.6272), 6.0, {'km': .27, 'huong': -48, 'nghieng': 34}),
    ((108.1482, 12.6433), 7.75, {'km': .30, 'huong': 40, 'nghieng': 22, 'bay': 1.5}),
    ((108.1360, 12.6210), 11.3, {'km': 1.75, 'huong': -14, 'nghieng': 44, 'bay': 2.0}),
    ((108.1490, 12.6443), 14.3, {'bay': 2.1, 'km': .42, 'huong': 32, 'nghieng': 21}),
    (NUT, 16.1, {'km': .42, 'huong': 22, 'nghieng': 30}),
    ((108.1330, 12.6630), 19.4, {'km': 1.5, 'huong': -82, 'nghieng': 26}),
    ((108.082, 12.6655), 21.6, {'km': 1.9, 'huong': -76, 'nghieng': 30}),
    ((108.143, 12.6550), 24.9, {'km': 3.4, 'huong': 14, 'nghieng': 36}),
    ((108.122, 12.6600), 29.0, {'km': 7.6, 'huong': 18, 'nghieng': 50}),
    ((108.142, 12.6520), 31.2, {'km': 4.2, 'huong': 45, 'nghieng': 38}),
    ((108.174, 12.6612), 33.7, {'km': 1.2, 'huong': 86, 'nghieng': 23}),
    ((108.045, 12.5650), 37.0, {'bay': 2.1, 'km': 5.4, 'huong': 136, 'nghieng': 40}),
    ((108.110, 12.6500), 39.6, {'km': 12.4, 'huong': 48, 'nghieng': 57}),
    ((108.1435, 12.6690), 42.3, {'bay': 1.8, 'km': .78, 'huong': 56, 'nghieng': 25}),
    ((108.1225, 12.6664), 44.3, {'km': .62, 'huong': 64, 'nghieng': 19}),
    ((108.1383, 12.6382), 46.9, {'km': .27, 'huong': 38, 'nghieng': 17}),
    ((108.1418, 12.6545), 50.1, {'km': .56, 'huong': 54, 'nghieng': 23}),
    ((108.1558, 12.6630), 53.3, {'km': .62, 'huong': 86, 'nghieng': 23, 'bay': 2.0}),
    ((108.1580, 12.6612), 56.1, {'km': .82, 'huong': 183, 'nghieng': 27, 'bay': 2.7, 'fit': [620, 560, 640, 360]}),
],
    routes=ROUTES, ex=1.6, lop_co=[(h, _x(p)) for h, p in LOP],
    pins=[('ĐẤT BUÔN JUNG A', LOT, .7, 7.0), ('ĐẤT BUÔN JUNG A', LOT, 23.6, 27.6), ('SÂN BAY', SB, 25.0, 27.6), ('NÚT GIAO CAO TỐC', NUT, 25.5, 27.6), ('ĐẤT BUÔN JUNG A', LOT, 54.6),
          ('UBND XÃ EA KTUR', (108.14516, 12.62764), 5.3, 12.8), ('TRƯỜNG THCS', (108.14938, 12.62995), 10.95, 12.8), ('TRƯỜNG THPT', (108.12255, 12.63134), 11.25, 12.8),
          ('CHỢ', (108.13231, 12.60767), 11.7, 12.8), ('TRUNG TÂM Y TẾ', (108.12690, 12.62653), 12.05, 12.85),
          ('NÚT GIAO CAO TỐC', NUT, 15.1, 18.2), ('SÂN BAY BUÔN MA THUỘT', (108.1187, 12.6650), 43.5, 45.4), ('HỒ EA CUÔR KĂP', (108.1385, 12.6545), 51.1, 52.4)],
    dothi=[('', (108.1190, 12.66505), .5, 0, {'kieu': 'nhaga', 'goc': -0.96}),
           ('TRUNG TÂM LOGISTICS', [tuple(p) for p in G['KHO']], .5, 40.7, {'kieu': 'kho', 'goc': -1, 'het': 43.4}),
           ('CẢNG CẠN ICD', tuple(np.mean(G['ICD'], 0)) if (np := __import__('numpy')) else 0, .5, 40.75, {'kieu': 'gahang', 'goc': -1, 'het': 43.6}),
           ('ĐÔ THỊ CỬA NGÕ PHÍA ĐÔNG', [tuple(p) for p in G['CUANGO']], .6, 48.9, {'kieu': 'cuango2', 'goc': 0, 'ho': [tuple(p) for p in G['HO']], 'golf': [tuple(p) for p in G['GOLF']], 'het': 51.9}),
           ('ĐÔ THỊ NÚT GIAO CAO TỐC', RING, .6, 52.2, {'kieu': 'nutgiao', 'goc': -9, 'lo': G['NG'], 'nut': NUT})],
    blender={'cua': [(0, T_ + 1)], 'xuat': xuat3d.xuat})
P.hud(chuong=[(4.95, 7.10, 0, 'TIẾP CẬN DỄ DÀNG', 'UBND XÃ EA KTUR', ''),
              (7.15, 9.70, 0, 'MẶT TIỀN', 'ĐƯỜNG TRÁNH ĐÔNG', ''),
              (9.75, 13.10, 0, 'KẾT NỐI', 'TIỆN ÍCH XUNG QUANH', ''),
              (13.20, 16.90, 0, 'TỪ ĐƯỜNG TRÁNH ĐÔNG', 'NÚT DẪN CAO TỐC', ''),
              (17.00, 22.30, 0, 'TUYẾN ĐƯỜNG NỐI CAO TỐC', 'VỀ ĐẠI LỘ ĐÔNG TÂY', ''),
              (22.50, 27.20, 0, 'NHIỀU DỰ ÁN TRIỂN KHAI', 'KHU ĐÔNG BUÔN MA THUỘT', ''),
              (27.30, 31.45, 0, 'ĐƯỜNG BỘ', 'HẠ TẦNG KHU ĐÔNG', ''),
              (31.55, 35.85, 0, 'CAO TỐC', 'KHÁNH HÒA – BMT', ''),
              (35.92, 37.75, 0, 'CAO TỐC', 'LIÊN KHƯƠNG – BMT', ''),
              (37.80, 40.60, 0, 'HỆ THỐNG', 'VÀNH ĐAI 2 & 2.5', ''),
              (40.90, 44.80, 0, 'GẦN SÂN BAY', 'LOGISTICS & CẢNG ICD', ''),
              (44.88, 48.15, 0, 'NGHIÊN CỨU · SAU 2030', 'ĐƯỜNG SẮT TÂY NGUYÊN', ''),
              (49.10, 51.95, 0, 'NGAY HỒ EA CUÔR KĂP', 'CỬA NGÕ PHÍA ĐÔNG', ''),
              (52.05, 56.90, 0, 'NGAY NÚT GIAO CAO TỐC', 'KHU ĐÔ THỊ MỚI', '')],
      so=[(2.75, 4.90, 'TRONG BÁN KÍNH', '1,5', 'km', None), (33.45, 35.85, 'THÔNG XE', '30/4/2027', '', None)])
P.hook('BUÔN JUNG A', gold=True, out=2.6, size=64)
V.audio(impacts=[.1, 52.9], duck=[52.1])
