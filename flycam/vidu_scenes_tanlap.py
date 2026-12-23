KIND = 'quyhoach'
# A: Tân Lập chỉ là một phường ven trung tâm → B: đô thị động lực phía đông, nơi sân bay, đường bộ, đường sắt, logistics cộng hưởng.
# Mở đầu: bản vẽ quy hoạch chung BMT (đồ án enCity–UDI, trang 118 "Định hướng phát triển không gian tổng thể") khớp toạ độ, phủ lên vệ tinh; "phường Tân Lập" → mờ hết, máy lao vào Tân Lập.
# Câu đắt / wow 152.3 s: "Ea Cuôr Kăp … cực phát triển … cửa ngõ phía đông" → máy nhấc lên, các tuyến màu hội tụ quanh trung tâm đa chức năng. Khu hiện lâu: Tân Lập + trung tâm phía nam hồ.
import json as _j
import numpy as np
G = _j.load(open(P.DA_ + '/tainguyen/geo.json', encoding='utf-8')); Ln = G['lines']; Pt = G['pts']
BV = _j.load(open(P.DA_ + '/tainguyen/qhc_bmt.json'))
T_ = 201.51
QL, CT, VD, SAT = (255, 72, 40), (196, 92, 255), (40, 206, 255), (255, 255, 255)
SB = tuple(G['airport']); HO = tuple(G['lake']); GHH = tuple(Pt['GA_HANGHOA']); GHK = tuple(Pt['GA_HANHKHACH'])
DUONGSAT = {'line': [tuple(p) for p in Ln['SAT']]}
BVT = _j.load(open(P.DA_ + '/tainguyen/qh_tanlap.json'))
R1 = [(51.5, 75.2), (187.4, 193)]; R2 = [(57.3, 75.2), (111.8, 121.0), (130.6, 140.2), (187.4, 193)]
ICON = {'plane': '<path d="M10.5 21l1.5-6.5 7.5-4a1.6 1.6 0 0 0-1-3L11 9.5 6 3.5H4l2.6 7-4.1 2 1 2 4.1-1 1.4 7.5z"/>',
        'box': '<path d="M3 7l9-4 9 4-9 4-9-4z"/><path d="M3 7v10l9 4 9-4V7"/><path d="M12 11v10"/>',
        'train': '<rect x="5" y="3" width="14" height="13" rx="3"/><path d="M5 10h14M8 21l2-5M16 21l-2-5"/>',
        'ring': '<circle cx="12" cy="12" r="8" stroke-dasharray="3 2.4"/><circle cx="12" cy="12" r="2.5"/>',
        'city': '<path d="M3 21h18M5 21V9l5-3v15M10 21V4l6 3v14M16 21v-9l4 2v7"/>',
        'grid': '<rect x="4" y="4" width="7" height="7"/><rect x="13" y="4" width="7" height="7"/><rect x="4" y="13" width="7" height="7"/><rect x="13" y="13" width="7" height="7"/>',
        'leaf': '<path d="M5 19c0-8 6-14 15-14 0 9-6 15-14 15"/><path d="M5 19l8-8"/>',
        'tree': '<path d="M12 3l6 8h-3l4 6H5l4-6H6z"/><path d="M12 17v4"/>',
        'chip': '<rect x="7" y="7" width="10" height="10" rx="1.5"/><path d="M10 3v4M14 3v4M10 17v4M14 17v4M3 10h4M3 14h4M17 10h4M17 14h4"/>',
        'shop': '<path d="M4 9l2-5h12l2 5"/><path d="M4 9h16v11H4z"/><path d="M10 20v-6h4v6"/>',
        'bell': '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>',
        'home': '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-5h4v5"/>',
        'node': '<circle cx="12" cy="12" r="3"/><path d="M12 3v6M12 15v6M3 12h6M15 12h6"/>'}
P.flycam(0, T_, [
    ((108.035, 12.655), .4, {'km': 12.5, 'nghieng': 52}),           # toàn đô thị BMT + bản vẽ quy hoạch chung
    ('Tân Lập', 7.2, {'bay': 1.9}),                                   # "phường Tân Lập": bản vẽ chung tan, bản vẽ Tân Lập phủ lên
    ((108.105, 12.664), 11.4, {'km': 4.5, 'huong': 35, 'nghieng': 46}),
    ('Tân Lập', 18.5, {'huong': -25}),
    ((108.100, 12.658), 27.5, {'km': 3.6, 'huong': 10, 'nghieng': 45}),
    ((108.090, 12.668), 34.5, {'km': 3.0, 'huong': 60, 'nghieng': 38}),
    ((108.110, 12.664), 42.8, {'km': 4.2, 'huong': 95, 'nghieng': 40}),
    ((108.090, 12.660), 50.4, {'km': 7.5, 'huong': 15, 'nghieng': 50}),  # đường bộ
    ((108.090, 12.645), 57.6, {'km': 12, 'huong': 10, 'nghieng': 52}),   # cao tốc
    ((108.085, 12.660), 64.2, {'km': 9.5, 'huong': -10, 'nghieng': 52}), # vành đai
    ('Tân Lập', 70.5, {'huong': 30}),
    ((108.120, 12.668), 79.5, {'km': 3.2, 'huong': 20, 'nghieng': 42}),
    (SB, 83.0, {'km': 1.6, 'huong': 15, 'nghieng': 34}),
    ((108.1245, 12.6655), 88.5, {'km': .75, 'huong': 15, 'nghieng': 30}),   # nhà ga mở rộng
    ((108.1203, 12.6705), 93.7, {'km': 1.6, 'huong': 80, 'nghieng': 28}),  # đường cất hạ cánh số 2
    ((108.140, 12.668), 97.8, {'km': 2.2, 'huong': 60, 'nghieng': 36}),
    ('TRUNG TÂM LOGISTICS', 101.6, {'huong': 30}),
    ((108.150, 12.665), 108.5, {'km': 3.0, 'huong': 30, 'nghieng': 40}),
    ((108.140, 12.655), 113.6, {'km': 6.5, 'huong': 15, 'nghieng': 48}),  # đường sắt dọc CT02
    ((108.15958, 12.67415), 122.4, {'km': 0.6, 'huong': 20, 'nghieng': 34}),
    ((108.13654, 12.63404), 126.2, {'km': 0.5, 'huong': -10, 'nghieng': 34}),
    ((108.130, 12.652), 131.8, {'km': 5.5, 'huong': -10, 'nghieng': 46}),
    ((108.135, 12.648), 137.8, {'km': 1.8, 'huong': 25, 'nghieng': 34}),  # tới hồ Ea Cuôr Kăp → phối cảnh
    ((108.134, 12.652), 141.6, {'km': 1.25, 'huong': 45, 'nghieng': 32}),  # bay chậm vào: golf, hội nghị bờ Tây
    ((108.134, 12.652), 145.2, {'km': 1.5, 'huong': 80, 'nghieng': 31}),
    ((108.135, 12.650), 148.6, {'km': 1.5, 'huong': 125, 'nghieng': 33}),   # bay vòng quanh đô thị cửa ngõ
    ((108.135, 12.650), 151.6, {'km': 1.3, 'huong': 170, 'nghieng': 31}),
    ((108.135, 12.650), 154.6, {'km': 1.5, 'huong': 215, 'nghieng': 33}),
    ((108.135, 12.650), 157.6, {'km': 1.9, 'huong': 262, 'nghieng': 36}),   # hướng nhìn như phối cảnh (từ phía Đông)
    ((108.120, 12.662), 160.8, {'km': 5.5, 'huong': 300, 'nghieng': 46}),
    ('Tân Lập', 165.0, {'huong': 370}),
    ((108.075, 12.670), 169.4, {'km': 2.8, 'huong': -20, 'nghieng': 40}),  # hiện hữu phía Tây: chỉnh trang
    ((108.122, 12.684), 173.2, {'km': 2.6, 'huong': 30, 'nghieng': 40}),   # khu ở mới phía Đông Bắc
    ((108.082, 12.632), 179.8, {'km': 3.2, 'huong': 0, 'nghieng': 42}),    # nông nghiệp, hành lang xanh phía Nam
    ((108.118, 12.660), 187.8, {'km': 7.0, 'huong': 20, 'nghieng': 50}),  # kết: các tuyến hội tụ
],
    noi=[(38.09, 41.9), (75.17, 78.7), (104.26, 107.7), (184.73, 188.6)],
    banve=[{'anh': P.DA_ + '/tainguyen/qhc_bmt.png', 'wm': BV['wm'], 'z': 15, 'lan': [(1.2, 3.8, 5.6, 6.7)]},
           {'anh': P.DA_ + '/tainguyen/qh_tanlap.png', 'wm': BVT['wm'], 'z': 15, 'lan': [(6.9, 8.9, 45.3, 46.6), (163.9, 166.0, 186.2, 187.4)]}],
    routes=[('ĐƯỜNG HỒ CHÍ MINH', P.tuyen('QL.14'), 51.5, {'mau': QL, 'het': 56.6, 'lan': R1}), ('QL.27', P.tuyen('QL.27'), 52.3, {'mau': QL, 'het': 56.6, 'lan': R1}), ('QL.26', P.tuyen('QL.26'), 52.85, {'mau': QL, 'het': 56.6, 'lan': R1}),
            ('CT02', {'line': Ln['CT02']}, 57.3, {'du': True, 'mau': CT, 'het': 62.7, 'lan': R2}), ('CT24', {'line': Ln['CT24']}, 59.25, {'du': True, 'mau': CT, 'het': 62.7, 'lan': [(59.25, 75.2)]}), ('CT27', {'line': Ln['CT27']}, 61.4, {'du': True, 'mau': CT, 'het': 62.7, 'lan': [(61.4, 75.2)]}),
            ('VÀNH ĐAI 1', {'line': Ln['VD1']}, 63.6, {'du': True, 'mau': VD, 'het': 69, 'lan': [(63.6, 75.2)]}), ('VÀNH ĐAI 2', {'line': Ln['VD2']}, 64.3, {'du': True, 'mau': VD, 'het': 69, 'lan': [(64.3, 75.2)]}), ('VÀNH ĐAI 2.5', {'line': Ln['VD25']}, 11.92, {'nhan': 20, 'du': True, 'mau': VD, 'het': 69, 'lan': [(11.92, 15.0), (65.7, 75.2)]}),
            ('ĐƯỜNG SẮT', DUONGSAT, 11.18, {'du': True, 'mau': SAT, 'rong': 7, 'het': 121, 'nhan': 20, 'lan': [(11.18, 15.0), (112.6, 121.0), (130.6, 140.2), (187.4, 193)]})],
    pins=[('SÂN BAY BUÔN MA THUỘT', SB, 82.2, 84.0), ('HỒ EA CUÔR KĂP', HO, 138.6, 142.6)],
    dothi=[('NHÀ GA MỞ RỘNG', (108.1245, 12.6650), .5, 84.2, {'kieu': 'nhaga', 'goc': -0.96, 'het': 92.0}),
           ('ĐƯỜNG CẤT HẠ CÁNH SỐ 2', (108.12027, 12.67177), 1.6, 92.3, {'kieu': 'chc', 'goc': -0.96, 'het': 98.5}),
           ('TRUNG TÂM LOGISTICS', [tuple(p) for p in G['logi']], .45, 100.9, {'kieu': 'kho', 'het': 111.0}),
           ('GA HÀNG HOÁ', (108.15958, 12.67415), .5, 121.6, {'kieu': 'gahang', 'goc': 74.3, 'het': 129.8}),
           ('GA HÀNH KHÁCH', (108.13654, 12.63404), .4, 124.9, {'kieu': 'gakhach', 'goc': 38.7, 'het': 131.2}),
           ('TRUNG TÂM ĐA CHỨC NĂNG', [tuple(p) for p in G['cuango']], .6, 139.0, {'kieu': 'cuango2', 'goc': 0, 'ho': [tuple(p) for p in G['ho']], 'golf': [tuple(p) for p in G['ttdcn']], 'het': 159.6})],
    blender={'cua': [(84.0, 98.6), (100.6, 111.2), (121.4, 131.3), (138.8, 160.4)], 'bay': [{'kieu': 'ha', 'a': (108.10649, 12.66853), 'b': (108.13411, 12.66807), 't': 88.6}, {'kieu': 'cat', 'a': (108.10646, 12.67200), 'b': (108.14408, 12.67154), 't': 91.6}]}, sang=[(68.6, 75.2), (187.6, 193.0)], lop_co=_j.load(open(P.DA_ + '/tainguyen/lop_co.json')))
P.noi(0, 3.0, mo=1.2)
P.hud(chuong=[(3.00, 6.55, 0, 'QUY HOẠCH CHUNG', 'BUÔN MA THUỘT 2050', ''),
              (6.60, 9.40, 0, 'KHU VỰC CẦN QUAN TÂM', 'PHƯỜNG TÂN LẬP', ''),
              (9.42, 14.40, 0, 'PHƯỜNG TÂN LẬP', 'ĐỘNG LỰC PHÍA ĐÔNG', ''),
              (14.45, 18.70, 0, 'ĐỊNH HƯỚNG', 'VAI TRÒ PHÍA ĐÔNG', ''),
              (18.80, 32.05, 0, 'QUYẾT ĐỊNH 3499', 'PHÂN KHU SỐ 3', ''),
              (32.10, 38.05, 0, 'TÍNH CHẤT', 'ĐÔ THỊ HỖN HỢP · TOD', ''),
              (41.95, 46.35, 0, 'TÂN LẬP TRỞ THÀNH', 'TRUNG TÂM PHÍA ĐÔNG', ''),
              (46.47, 69.00, 1, 'ĐẦU TIÊN', 'HẠ TẦNG ĐƯỜNG BỘ', ''),
              (81.45, 98.70, 2, 'ĐIỂM NHẤN THỨ 2', 'SÂN BAY BUÔN MA THUỘT', ''),
              (110.92, 130.20, 3, 'YẾU TỐ DÀI HẠN', 'ĐƯỜNG SẮT TÂY NGUYÊN', ''),
              (137.67, 151.10, 4, 'PHÍA NAM HỒ EA CUÔR KĂP', 'TRUNG TÂM ĐA CHỨC NĂNG', ''),
              (151.20, 157.90, 4, 'QUY HOẠCH CHUNG 2050', 'ĐÔ THỊ CỬA NGÕ PHÍA ĐÔNG', ''),
              (164.23, 184.50, 5, 'MỘT ĐIỂM NỮA', 'CHỈNH TRANG & KHU Ở MỚI', '')],
      so=[(25.40, 27.50, 'DIỆN TÍCH', '4.711', 'ha', 26.28),
          (84.45, 86.10, 'CẤP SÂN BAY', '4C', '', None), (86.10, 87.12, 'HÀNH KHÁCH · 2030', '3', 'triệu', None), (87.12, 89.85, 'HÀNG HOÁ · 2030', '10.000', 'tấn', None),
          (95.30, 96.25, 'HÀNH KHÁCH · 2050', '7', 'triệu', None), (96.25, 98.70, 'HÀNG HOÁ · 2050', '15.000', 'tấn', None),
          (115.00, 117.60, 'KHỔ ĐƯỜNG', '1435', 'mm', None)], tang=5)
P.hook('BMT 2050?', gold=True, out=2.9)
P.cta(191.45, 201.75, follow=197.93, hoi=191.55, chu=[('QUY HOẠCH', 199.63), ('HẠ TẦNG', 200.15), ('BĐS ĐẮK LẮK', 200.65)])
V.audio(impacts=[.1, 46.5, 152.3], duck=[151.9])
# ---- đồ hoạ đoạn mở (0–46 s): thẻ động lực, biểu đồ dân số, thẻ tính chất ----
def the_dong(gid, b, items, top=262, left=46, cols=1, dx=300):
    h = f'<div class="vc" id="{gid}" style="left:0;top:0;width:720px;height:1280px;z-index:9;pointer-events:none">'; js = f"tl.set('#{gid}',{{opacity:1}},0);"
    for n, (t, ic, tx) in enumerate(items):
        x, y = left + (n % cols) * dx, top + (n // cols) * 60
        h += (f'<div id="{gid}{n}" style="position:absolute;left:{x}px;top:{y}px;opacity:0;display:flex;align-items:center;gap:11px;padding:7px 18px 7px 7px;border-radius:15px;'
              'background:linear-gradient(90deg,rgba(10,18,30,.80),rgba(10,18,30,.56));border:1px solid rgba(255,210,125,.6);box-shadow:0 4px 16px rgba(0,0,0,.35)">'
              '<div style="width:38px;height:38px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#FFE9AE,#E2AA3C 58%,#93651A);display:flex;align-items:center;justify-content:center">'
              f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#2A1C06" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICON[ic]}</svg></div>'
              f'<div style="font-family:BVNT,VCB,sans-serif;font-weight:800;font-size:23px;color:#fff;white-space:nowrap;letter-spacing:.3px">{tx}</div></div>')
        js += f"tl.fromTo('#{gid}{n}',{{opacity:0,x:-40,scale:.84}},{{opacity:1,x:0,scale:1,duration:.45,ease:'back.out(1.8)'}},{t - .05:.2f});"
    js += f"tl.to('#{gid}',{{opacity:0,duration:.4}},{b - .4:.2f});"
    V.full((h + '</div>', [js], [(t, 'pop') for t, _, _ in items]))
the_dong('dl5', 14.45, [(9.70, 'plane', 'SÂN BAY'), (10.24, 'box', 'LOGISTICS'), (11.18, 'train', 'ĐƯỜNG SẮT'), (11.92, 'ring', 'VÀNH ĐAI'), (12.72, 'city', 'TRUNG TÂM ĐA CHỨC NĂNG')])
the_dong('tc6', 38.05, [(33.67, 'grid', 'HỖN HỢP'), (34.59, 'leaf', 'SINH THÁI'), (34.91, 'city', 'ĐA CHỨC NĂNG'), (36.27, 'train', 'TOD'), (36.89, 'tree', 'XANH'), (37.43, 'chip', 'THÔNG MINH')], cols=2, dx=290)
the_dong('tt4', 46.35, [(41.95, 'shop', 'THƯƠNG MẠI'), (42.15, 'bell', 'DỊCH VỤ'), (42.40, 'home', 'DÂN CƯ CHẤT LƯỢNG CAO'), (43.77, 'node', 'ĐẦU MỐI GIAO THÔNG')])
# biểu đồ dân số 2035 → 2050 (thanh lớn dần, số đếm xong trước khi anh đọc xong 0,5 s)
_h = '<div class="vc" id="dsbd" style="left:0;top:0;width:720px;height:1280px;z-index:9;pointer-events:none;opacity:0"><div style="position:absolute;left:46px;top:236px;width:520px;padding:16px 20px 18px;border-radius:16px;background:linear-gradient(90deg,rgba(10,18,30,.82),rgba(10,18,30,.5));border:1px solid rgba(255,210,125,.55)">'
_h += '<div style="font-family:BVNT,VCB,sans-serif;font-weight:800;font-size:20px;letter-spacing:.8px;color:#FFD27D">DÂN SỐ DỰ KIẾN</div>'
for _k, _y in enumerate(('2035', '2050')):
    _h += (f'<div id="dsr{_k}" style="display:flex;align-items:center;margin-top:12px;font-family:BVNT,VCB,sans-serif;font-weight:800"><div style="width:64px;font-size:22px;color:#fff">{_y}</div>'
           f'<div style="position:relative;flex:1;height:34px"><div id="dsb{_k}" style="position:absolute;left:0;top:0;height:34px;width:0;border-radius:8px;background:linear-gradient(90deg,#B87A1E,#FFC94D);box-shadow:0 0 18px rgba(255,190,80,.55)"></div>'
           f'<div id="dsn{_k}" style="position:absolute;left:12px;top:1px;font-size:27px;color:#1C1204;font-variant-numeric:tabular-nums;white-space:nowrap">0</div></div></div>')
_h += '</div></div>'
_js = ("tl.set('#dsbd',{opacity:0},0);tl.to('#dsbd',{opacity:1,duration:.35},27.50);tl.to('#dsbd',{opacity:0,duration:.4},31.65);"
       "var _f=function(v){return Math.round(v).toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.')};"
       "var _o0={v:0},_o1={v:0};tl.to('#dsb0',{width:270,duration:.5,ease:'power2.out'},27.55);tl.to(_o0,{v:100000,duration:.45,ease:'power1.out',onUpdate:function(){document.getElementById('dsn0').textContent=_f(_o0.v)}},27.55);"
       "tl.set('#dsr1',{opacity:0},0);tl.to('#dsr1',{opacity:1,duration:.25},29.55);tl.to('#dsb1',{width:437,duration:.6,ease:'power2.out'},29.70);tl.to(_o1,{v:162000,duration:.6,ease:'power1.out',onUpdate:function(){document.getElementById('dsn1').textContent=_f(_o1.v)}},29.70);")
V.full((_h, [_js], [(27.55, 'pop'), (29.70, 'pop')]))
