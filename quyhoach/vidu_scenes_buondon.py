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
    N = int(round((tb - ta) * 30)) + 1; j = R._vis(i, a, b); h = R._out(i, a, b, 'r_t3d', R._defs(i) + '</defs><!--H-->', j); rel = f'../s3d/qh_{ten}'
    img = f'<img class="t3" data-seq="{rel}/%04d.webp" data-f="0" src="{rel}/0000.webp" style="position:absolute;left:0;top:0;width:720px;height:1280px"/><div style="position:absolute;left:0;top:700px;width:720px;height:330px;background:linear-gradient(180deg,rgba(4,4,5,0),rgba(4,4,5,.42) 32%,rgba(4,4,5,.42) 70%,rgba(4,4,5,0))"></div>'
    h = h.replace('<svg viewBox="0 0 720 1280"', img + '<svg viewBox="0 0 720 1280"', 1)
    j.append(f"(function(){{var o={{f:0}},el=document.querySelector('#{i} .t3');tl.fromTo(o,{{f:0}},{{f:{N - 1},duration:{(N - 1) / 30:.3f},ease:'none',onUpdate:function(){{el.dataset.f=Math.round(o.f)}}}},{ta:.3f});}})();")
    return h, j, list(sfx)
def phim(ten, a, b, khung=True, sfx=()):
    P.hinh(a, b, _ph, ten, a, b, sfx=sfx)
    if not khung:
        if (a, b) in P.V.PIPS: P.V.PIPS.remove((a, b))
        P.V.LAYOUT[-1] = ('SAT', a, b)
    R.NBD[:] = [q for q in R.NBD if q != (a, b)]
# ---- 0 bản đồ Buôn Đôn, line vàng kim chạy quanh ranh
phim('A', 0, 5.45, False, [(.05, 'sub'), (.6, 'shimmer'), (2.05, 'whoosh'), (2.95, 'sub'), (4.1, 'shimmer')])
VANG = "background:linear-gradient(90deg,#FFE27A,#FF9F1C);-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;filter:drop-shadow(0 3px 5px rgba(0,0,0,.6))"
#
P.mat(5.45, 10.50, push=True)
phim('B', 10.50, 20.40, False, [(10.8, 'thud'), (12.6, 'riser'), (12.95, 'whoosh'), (14.65, 'thud'), (16.3, 'shimmer'), (18.3, 'thud')])
P.mat(20.40, 21.80, push=True)
phim('D', 21.80, 36.65, False, [(22.1, 'thud'), (22.8, 'riser'), (23.5, 'thud'), (24.6, 'whoosh'), (26.5, 'shimmer'), (28.0, 'pop'), (28.17, 'pop'), (28.34, 'pop'), (28.5, 'pop'), (28.95, 'shimmer'), (30.2, 'whoosh'), (32.6, 'whoosh'), (34.95, 'pop'), (35.5, 'pop'), (35.98, 'pop'), (36.35, 'whoosh')])
# ---- hạ tầng: 6 tuyến động lực
phim('GG', 36.65, 46.30, False, [(36.7, 'sub')])
bang('tdb', 36.65, 46.30, '<div class="gc" style="position:absolute;left:50px;top:970px;font-family:VCB6,sans-serif;font-weight:600;font-size:14px;color:rgba(255,255,255,.6)">Google · AWS Terrain · OSM · CT.23, ĐT.696C: hướng tuyến minh hoạ</div>', [])
phim('H', 46.30, 50.91, False, [(49.15, 'whoosh'), (50.05, 'hit')])
bang('bgb', 46.30, 50.91, '<div style="position:absolute;left:50px;top:970px;font-family:VCB6,sans-serif;font-weight:600;font-size:14px;color:rgba(255,255,255,.6)">Google · AWS Terrain · OSM · Hướng tuyến cao tốc, mô hình cửa khẩu: minh hoạ</div>', [])
P.mat(50.91, 53.85, nhan=52.17)
phim('I', 53.85, 66.65, False, [(54.0, 'thud'), (56.3, 'whoosh'), (56.45, 'thud'), (57.65, 'pop'), (59.1, 'whoosh'), (59.35, 'thud'), (60.35, 'pop'), (62.7, 'whoosh'), (64.1, 'riser'), (65.1, 'hit')])
P.mat(66.65, 69.15, push=True)
P.V.full((f'<div class="vc" id="nenket" style="left:0;top:0;width:720px;height:1280px;z-index:8;opacity:0"><img class="t3" data-seq="../s3d/qh_C/%04d.webp" data-f="0" src="../s3d/qh_C/0000.webp" style="position:absolute;left:0;top:0;width:720px;height:1280px"/><div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,5,6,.35),rgba(5,5,6,.12) 45%,rgba(5,5,6,.35))"></div></div>',
    ["tl.set('#nenket',{opacity:1},69.15);tl.set('#nenket',{opacity:0},74.12);", "(function(){var o={f:0},el=document.querySelector('#nenket .t3');tl.fromTo(o,{f:0},{f:148,duration:4.933,ease:'none',onUpdate:function(){el.dataset.f=Math.round(o.f)}},69.15);})();"], []))
P.cta(69.15, V.T if hasattr(V, 'T') else 74.12, follow=70.95, hoi=69.61, hoi_txt=('ĐỂ LẠI', 'Ý KIẾN'), chu=[('QUY HOẠCH', 72.42), ('HẠ TẦNG', 72.89), ('BĐS ĐẮK LẮK', 73.36)])
bang('ngb', 0, 5.45, '<div style="position:absolute;left:50px;top:970px;font-family:VCB6,sans-serif;font-weight:600;font-size:14px;color:rgba(255,255,255,.6)">Google · AWS Terrain · Ranh giới: Bộ NN&amp;MT</div>', [])
# chữ LE PHONG VU ngay dưới khung nhân vật + ghi nguồn ảnh, cho các cảnh 3D tràn khung
for n, (a, b) in enumerate([(10.5, 20.4), (21.8, 36.65), (53.85, 66.65)]):
    bang(f'ten{n}', a, b, '<div style="position:absolute;left:50px;top:970px;font-family:VCB6,sans-serif;font-weight:600;font-size:14px;color:rgba(255,255,255,.5)">Google · AWS Terrain · OSM · Ranh vùng, phối cảnh công trình: minh hoạ</div>', [])
# 17/12: bỏ khung người nói nhỏ + chữ dưới khung; watermark chạy suốt video (dưới phụ đề, không đè mặt); logo V góc phải trên
P.V.PIPS.clear(); P.V.LAYOUT[:] = [('SAT', *l[1:]) if l[0] not in ('SAT',) and any(abs(l[1] - a) < .05 for a in (69.15,)) else l for l in P.V.LAYOUT]
P.WM['dohoa'] = True
_wm0 = P._wm_html
def _wm1():      # trôi ngang chậm ở dải trống dưới phụ đề: thấy suốt video mà không chạm mặt, biển tên, tiêu đề
    _wm0(); V = P.V
    V.J[-1] = "tl.set('#wmk',{top:934,xPercent:-50,yPercent:-50,x:0,y:0},0);tl.fromTo('#wmk',{x:-120},{x:120,duration:13,ease:'sine.inOut',repeat:6,yoyo:true},0);tl.fromTo('#wmk',{y:-12},{y:12,duration:18.5,ease:'sine.inOut',repeat:4,yoyo:true},0);"
P._wm_html = _wm1
LOGO = 'M78 107H392V133H302L488 617L642 133H562V107H756V133H669L460 797H432L172 133H78Z'
P.V.full(('<style>#wmk{z-index:9!important;font-size:22px!important;color:rgba(250,245,236,.60)!important;text-shadow:0 1px 5px rgba(0,0,0,.55)!important}</style>'
    '<div id="logov" style="position:absolute;left:620px;top:143px;width:66px;height:68px;z-index:40;opacity:.88;filter:drop-shadow(0 1px 2px rgba(0,0,0,.45)) drop-shadow(0 2px 9px rgba(0,0,0,.35))"><svg width="66" height="68" viewBox="74 103 686 706">'
    f'<path d="{LOGO}" fill="#F4F1EA"/><circle cx="560" cy="757" r="44" fill="none" stroke="#F4F1EA" stroke-width="13"/><path d="M577 741A23 23 0 1 0 577 773" fill="none" stroke="#F4F1EA" stroke-width="13"/></svg></div>', [], []))
V.audio(impacts=[.1, 26.57, 64.6], duck=[64.3])
