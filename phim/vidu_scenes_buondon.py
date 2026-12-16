KIND = 'phantich'
# A: Buôn Đôn chỉ là chỗ du lịch voi → B: đã có quy hoạch 2050 với trung tâm, trục, vùng và 3 động lực. Cao trào: "giá trị kinh tế dài hạn" 64.6 s.
# Phá luật mềm: mặt ít hơn 50 % vì anh yêu cầu 3D hoành tráng bám sát nội dung; khung người nói nhỏ vẫn có ở cảnh đồ hoạ.
import sys, os
sys.path.insert(0, os.path.expanduser('~/vucut/buondon'))
import maps
from hinh3d import MC, MD, BC, BD3
P.khungnho(k=1.04, phude=775)   # khung nhân vật rộng bằng dòng chữ LE PHONG VU khắc phía dưới
P.ranh(tuong=0, toi=.5, do=0, chay=3.6, huong=55); P.diahinh(nghieng=42)
def bando(k, **kw):   # bản đồ điện ảnh tràn khung, không khung người nói
    a, b = BD3[k]; P.hinh(a, b, R.t3d, 'bd', BC, **kw)
    if (a, b) in P.V.PIPS: P.V.PIPS.remove((a, b))
    P.V.LAYOUT[-1] = ('SAT', a, b); R.NBD[:] = [q for q in R.NBD if q != (a, b)]
def may(k, **kw): a, b = MD[k]; P.hinh(a, b, R.t3d, 'mot', MC, **kw)   # phương án 2: một sa bàn thật, một cú máy liền mạch
def bang(i, a, b, html, js, cues=()):
    P.V.full((f'<div class="vc" id="{i}" style="left:0;top:0;width:720px;height:1280px;z-index:12;opacity:0">{html}</div>',
              [f"tl.set('#{i}',{{opacity:1}},{a});tl.set('#{i}',{{opacity:0}},{b});"] + js, list(cues)))
# ==== PHIM SA BÀN (Blender Cycles, ~/phim): khung đã hậu kỳ ở s3d/phim_<X>/NNNN.webp
def _ph(i, a, b, ten, ta, tb, sfx=()):
    N = int(round((tb - ta) * 30)) + 1; j = R._vis(i, a, b); h = R._out(i, a, b, 'r_t3d', R._defs(i) + '</defs><!--H-->', j); rel = f'../s3d/phim_{ten}'
    img = f'<img class="t3" data-seq="{rel}/%04d.webp" data-f="0" src="{rel}/0000.webp" style="position:absolute;left:0;top:0;width:720px;height:1280px"/><div style="position:absolute;left:0;top:700px;width:720px;height:330px;background:linear-gradient(180deg,rgba(4,4,5,0),rgba(4,4,5,.42) 32%,rgba(4,4,5,.42) 70%,rgba(4,4,5,0))"></div>'
    h = h.replace('<svg viewBox="0 0 720 1280"', img + '<svg viewBox="0 0 720 1280"', 1)
    j.append(f"(function(){{var o={{f:0}},el=document.querySelector('#{i} .t3');tl.fromTo(o,{{f:0}},{{f:{N - 1},duration:{(N - 1) / 30:.3f},ease:'none',onUpdate:function(){{el.dataset.f=Math.round(o.f)}}}},{ta:.3f});}})();")
    if ten == 'A': h = h.replace('rgba(4,4,5,.42) 32%,rgba(4,4,5,.42) 70%', 'rgba(4,4,5,.12) 32%,rgba(4,4,5,.12) 70%'); j.append("tl.set('#sb1 .br',{display:'none'},0);tl.set('#sb1,#sb2',{marginTop:176},0);tl.set('#sb0',{marginTop:138},0);tl.set('#ngb',{opacity:0},.01);tl.to('#ngb',{opacity:1,duration:.3},2.7);")   # chữ đồng BUÔN ĐÔN chiếm giữa khung → phụ đề hạ xuống dưới
    return h, j, list(sfx)
def phim(ten, a, b, khung=True, sfx=()):
    P.hinh(a, b, _ph, ten, a, b, sfx=sfx)
    if not khung:
        if (a, b) in P.V.PIPS: P.V.PIPS.remove((a, b))
        P.V.LAYOUT[-1] = ('SAT', a, b)
    R.NBD[:] = [q for q in R.NBD if q != (a, b)]
# ---- 0 bản đồ Buôn Đôn, line vàng kim chạy quanh ranh
phim('A', 0, 5.45, False, [(.05, 'sub'), (.6, 'shimmer'), (2.2, 'whoosh'), (2.9, 'sub'), (4.1, 'shimmer')])
VANG = "background:linear-gradient(90deg,#FFE27A,#FF9F1C);-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;filter:drop-shadow(0 3px 5px rgba(0,0,0,.6))"
#
P.mat(5.45, 10.50, push=True)
phim('B', 10.50, 20.40, True, [(10.8, 'thud'), (12.6, 'riser'), (12.95, 'hit'), (14.7, 'whoosh'), (15.6, 'thud'), (18.4, 'thud'), (18.6, 'shimmer')])
P.mat(20.40, 21.80, push=True)
phim('D', 21.80, 36.65, True, [(22.1, 'thud'), (22.8, 'riser'), (23.6, 'hit'), (25.2, 'whoosh'), (26.5, 'shimmer'), (27.15, 'whoosh'), (28.0, 'pop'), (28.17, 'pop'), (28.34, 'pop'), (28.5, 'pop'), (28.95, 'shimmer'), (30.2, 'whoosh'), (32.6, 'whoosh'), (34.95, 'pop'), (35.5, 'pop'), (35.98, 'pop'), (36.35, 'whoosh')])
O = [('1', 'TRUNG TÂM', 26.5, 27.1), ('3', 'TRỤC PHÁT TRIỂN', 27.1, 27.95), ('4', 'VÙNG CHỨC NĂNG', 27.95, 28.87), ('ĐA', 'ĐIỂM ĐỘNG LỰC', 28.87, 30.2)]
bang('mhb', 24.5, 32.45, ''.join(f'<div class="o{k}" style="position:absolute;left:48px;top:142px;display:flex;align-items:center;gap:18px"><div style="font-family:VCS,serif;font-weight:700;font-size:116px;line-height:120px;padding-right:10px;{VANG}">{n}</div><div style="width:4px;height:74px;border-radius:2px;background:linear-gradient(#FFE27A,#FF9F1C)"></div><div style="font-family:VCB,sans-serif;font-weight:800;font-size:34px;line-height:38px;color:#fff;letter-spacing:1px;text-shadow:0 2px 8px rgba(0,0,0,.7)">{t.replace(" ", "<br>", 1)}</div></div>' for k, (n, t, *_) in enumerate(O))
     + '<div class="gc" style="position:absolute;left:52px;top:268px;font-family:VSUB,sans-serif;font-style:italic;font-size:17px;color:rgba(255,255,255,.75)">* Vị trí trục, vùng trên sa bàn: minh hoạ</div>',
     [f"tl.set('#mhb .o{k}',{{opacity:0,x:-26}},0);tl.to('#mhb .o{k}',{{opacity:1,x:0,duration:.32,ease:'expo.out'}},{t:.2f});tl.to('#mhb .o{k}',{{opacity:0,x:18,duration:.14}},{e - .12:.2f});" for k, (_, _, t, e) in enumerate(O)] + ["tl.set('#mhb .gc',{opacity:0},0);tl.to('#mhb .gc',{opacity:1,duration:.3},27.4);tl.to('#mhb .gc',{opacity:0,duration:.2},30.0);"])
# ---- hạ tầng: 6 tuyến động lực
phim('G', 36.65, 44.30, False, [(36.7, 'sub'), (38.95, 'whoosh'), (39.95, 'pop'), (40.75, 'pop'), (41.6, 'pop'), (42.48, 'pop'), (43.4, 'riser'), (43.55, 'hit')])
bang('tdb', 36.65, 44.30, '<div style="position:absolute;left:48px;top:150px;font-family:VCB,sans-serif;font-weight:800;font-size:26px;letter-spacing:3px;color:#FFD673;text-shadow:0 2px 8px #000">CÁC TUYẾN ĐỘNG LỰC</div><div class="gc" style="position:absolute;left:50px;top:968px;font-family:VCB6,sans-serif;font-weight:600;font-size:14px;color:rgba(255,255,255,.6)">Google · AWS Terrain · OSM · CT.23, ĐT.696C: hướng tuyến minh hoạ</div>', ["tl.set('#tdb>div:first-child',{opacity:0},0);tl.to('#tdb>div:first-child',{opacity:1,duration:.35},38.2);tl.to('#tdb>div:first-child',{opacity:0,duration:.25},42.3);"])
P.mat(44.30, 46.30, push=True)
phim('H', 46.30, 50.91, False, [(46.3, 'whoosh'), (46.85, 'pop'), (47.95, 'whoosh'), (48.6, 'pop'), (49.5, 'riser'), (50.05, 'hit')])
bang('bgb', 46.30, 50.91, '<div style="position:absolute;left:50px;top:968px;font-family:VCB6,sans-serif;font-weight:600;font-size:14px;color:rgba(255,255,255,.6)">Google · AWS Terrain · OSM · Hướng tuyến cao tốc, mô hình cửa khẩu: minh hoạ</div>', [])
P.mat(50.91, 53.85, nhan=52.17)
phim('I', 53.85, 66.65, True, [(53.8, 'whoosh'), (54.3, 'thud'), (55.1, 'whoosh'), (55.9, 'whoosh'), (57.5, 'pop'), (58.35, 'pop'), (58.95, 'whoosh'), (60.4, 'pop'), (62.8, 'whoosh'), (64.1, 'riser'), (65.1, 'hit')])
bang('gtb', 64.2, 66.65, '<div class="k" style="position:absolute;left:0;width:720px;text-align:center;top:306px;font-family:VCB,sans-serif;font-weight:800;font-size:27px;letter-spacing:8px;text-indent:8px;color:#FFE6B8;text-shadow:0 2px 8px rgba(0,0,0,.8)">GIÁ TRỊ KINH TẾ</div>', ["tl.set('#gtb .k',{opacity:0,y:14},0);tl.to('#gtb .k',{opacity:1,y:0,duration:.45,ease:'expo.out'},64.6);"])
P.mat(66.65, 69.15, push=True)
P.V.full((f'<div class="vc" id="nenket" style="left:0;top:0;width:720px;height:1280px;z-index:8;opacity:0"><img class="t3" data-seq="../s3d/phim_C/%04d.webp" data-f="0" src="../s3d/phim_C/0000.webp" style="position:absolute;left:0;top:0;width:720px;height:1280px"/><div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,5,6,.35),rgba(5,5,6,.12) 45%,rgba(5,5,6,.35))"></div></div>',
    ["tl.set('#nenket',{opacity:1},69.15);tl.set('#nenket',{opacity:0},74.12);", "(function(){var o={f:0},el=document.querySelector('#nenket .t3');tl.fromTo(o,{f:0},{f:148,duration:4.933,ease:'none',onUpdate:function(){el.dataset.f=Math.round(o.f)}},69.15);})();"], []))
P.cta(69.15, V.T if hasattr(V, 'T') else 74.12, follow=70.95, hoi=69.61, hoi_txt=('ĐỂ LẠI', 'Ý KIẾN'), chu=[('QUY HOẠCH', 72.42), ('HẠ TẦNG', 72.89), ('BĐS ĐẮK LẮK', 73.36)])
bang('ngb', 0, 5.45, '<div style="position:absolute;left:50px;top:968px;font-family:VCB6,sans-serif;font-weight:600;font-size:14px;color:rgba(255,255,255,.6)">Google · AWS Terrain · Ranh giới: Bộ NN&amp;MT</div>', [])
# chữ LE PHONG VU ngay dưới khung nhân vật + ghi nguồn ảnh, cho các cảnh 3D tràn khung
for n, (a, b) in enumerate([(10.5, 20.4), (21.8, 36.65), (53.85, 66.65)]):
    bang(f'ten{n}', a, b, '<div style="position:absolute;left:396px;top:903px;width:268px;text-align:center;white-space:nowrap;font-family:VWM,serif;font-weight:600;font-size:21px;letter-spacing:.3em;text-indent:.3em;color:rgba(255,232,190,.92);text-shadow:0 1px 4px rgba(0,0,0,.85)">LE PHONG VU</div><div style="position:absolute;left:50px;top:968px;font-family:VCB6,sans-serif;font-weight:600;font-size:14px;color:rgba(255,255,255,.5)">Google · AWS Terrain · OSM · Mô hình 3D minh hoạ</div>', [])
V.audio(impacts=[.1, 26.57, 64.6], duck=[64.3])
