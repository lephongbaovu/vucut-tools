"""vc.py · vucut gọn: setup | go VIDEO DA [thu] | cut DA ["sai=>đúng"…] [--keep a-b] [--drop a-b] | sb DA [--read FILE] | build DA | out DA | wait DA | grid DA [video.mp4] [giây…] | ranh [tên…] | speakers DA
Trong build.py (tự sinh): import vc as P → P.sub / P.skip / P.kinetic / P.hook / P.hide / P.speaker · cảnh mẫu P.mat / P.hinh / P.sat / P.cta (đã bỏ P.so / P.ds / P.vanban 29/11/2026)"""
import base64, glob, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
HOME = os.path.expanduser('~/.vucut'); T_DIR = os.path.join(HOME, 'tools'); FONT = os.path.join(T_DIR, 'vsub_font.css')
VCP = os.path.join(HOME, 'vc_path')
def VC(): return open(VCP).read().strip()
def sh(cmd, keep=None, tail=None, cwd=None):
    r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    L = (r.stdout + r.stderr).splitlines()
    if keep: L = [l for l in L if re.search(keep, l)]
    if tail: L = L[-tail:]
    if L: print('\n'.join(L))
    m = re.search(r'✓ ảnh soát: .*', r.stdout + r.stderr)   # P.flycam(thu=[…]): chỉ chụp ảnh soát góc máy rồi dừng
    if m: print(m[0]); sys.exit(0)
    if r.returncode: print('\n'.join((r.stdout + r.stderr).splitlines()[-15:])); sys.exit(f'✖ lỗi lệnh (mã {r.returncode}): {cmd[:120]}')
def PY(): return f'python3 -X utf8 {VC()}/scripts/vucut.py'

CSS = r"""#pip{left:426px!important;top:650px!important;width:200px!important;height:250px!important;border:0!important;border-radius:0!important;box-shadow:none!important;background:transparent!important;-webkit-mask-image:url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyMDAiIGhlaWdodD0iMjUwIiB2aWV3Qm94PSIwIDAgMjAwIDI1MCI+PHBhdGggZD0iTTI0IDEwIEgxNzYgUTE5MiAxMCAxOTIgMjYgVjIyMiBRMTkyIDIzOCAxNzYgMjM4IEgyNCBROCAyMzggOCAyMjIgVjI2IFE4IDEwIDI0IDEwIFoiIGZpbGw9IiNmZmYiLz48L3N2Zz4=)!important;-webkit-mask-size:100% 100%!important;mask-image:url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyMDAiIGhlaWdodD0iMjUwIiB2aWV3Qm94PSIwIDAgMjAwIDI1MCI+PHBhdGggZD0iTTI0IDEwIEgxNzYgUTE5MiAxMCAxOTIgMjYgVjIyMiBRMTkyIDIzOCAxNzYgMjM4IEgyNCBROCAyMzggOCAyMjIgVjI2IFE4IDEwIDI0IDEwIFoiIGZpbGw9IiNmZmYiLz48L3N2Zz4=)!important;mask-size:100% 100%!important}#pip:after{content:""!important;position:absolute!important;left:0!important;top:0!important;width:200px!important;height:250px!important;bottom:auto!important;border-radius:0!important;opacity:1!important;z-index:3!important;background:url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyMDAiIGhlaWdodD0iMjUwIiB2aWV3Qm94PSIwIDAgMjAwIDI1MCI+PGRlZnM+CjxsaW5lYXJHcmFkaWVudCBpZD0iZmQiIHgxPSIwIiB5MT0iMCIgeDI9IjAiIHkyPSIxIj48c3RvcCBvZmZzZXQ9IjAiIHN0b3AtY29sb3I9IiMwYjBjMTAiIHN0b3Atb3BhY2l0eT0iMCIvPjxzdG9wIG9mZnNldD0iLjQ1IiBzdG9wLWNvbG9yPSIjMGIwYzEwIiBzdG9wLW9wYWNpdHk9Ii4zOCIvPjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzBiMGMxMCIgc3RvcC1vcGFjaXR5PSIuNzIiLz48L2xpbmVhckdyYWRpZW50Pgo8bGluZWFyR3JhZGllbnQgaWQ9ImdiIiB4MT0iMCIgeTE9IjAiIHgyPSIxIiB5Mj0iMCI+PHN0b3Agb2Zmc2V0PSIwIiBzdG9wLWNvbG9yPSIjOEU2NDIwIiBzdG9wLW9wYWNpdHk9IjAiLz48c3RvcCBvZmZzZXQ9Ii4xOCIgc3RvcC1jb2xvcj0iI0Q5QTg0RSIvPjxzdG9wIG9mZnNldD0iLjQyIiBzdG9wLWNvbG9yPSIjRkZGMUM0Ii8+PHN0b3Agb2Zmc2V0PSIuNiIgc3RvcC1jb2xvcj0iI0YyQ0M3NCIvPjxzdG9wIG9mZnNldD0iLjgyIiBzdG9wLWNvbG9yPSIjQjg4NjJGIi8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjOEU2NDIwIiBzdG9wLW9wYWNpdHk9IjAiLz48L2xpbmVhckdyYWRpZW50Pgo8Y2xpcFBhdGggaWQ9ImMiPjxwYXRoIGQ9Ik0yNCAxMCBIMTc2IFExOTIgMTAgMTkyIDI2IFYyMjIgUTE5MiAyMzggMTc2IDIzOCBIMjQgUTggMjM4IDggMjIyIFYyNiBROCAxMCAyNCAxMCBaIi8+PC9jbGlwUGF0aD48L2RlZnM+CjxwYXRoIGQ9Ik0yNCAxMCBIMTc2IFExOTIgMTAgMTkyIDI2IFYyMjIgUTE5MiAyMzggMTc2IDIzOCBIMjQgUTggMjM4IDggMjIyIFYyNiBROCAxMCAyNCAxMCBaIiBmaWxsPSJub25lIiBzdHJva2U9IiNmZmYiIHN0cm9rZS1vcGFjaXR5PSIuMTIiIHN0cm9rZS13aWR0aD0iNSIvPgo8cGF0aCBkPSJNMjQgMTAgSDE3NiBRMTkyIDEwIDE5MiAyNiBWMjIyIFExOTIgMjM4IDE3NiAyMzggSDI0IFE4IDIzOCA4IDIyMiBWMjYgUTggMTAgMjQgMTAgWiIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utb3BhY2l0eT0iLjYiIHN0cm9rZS13aWR0aD0iMS40Ii8+PC9zdmc+) 0 0/100% 100% no-repeat!important}#pipImg{transform:translate(10px,26px)}
.mix{row-gap:2px!important;column-gap:9px!important}.mix:not(.cardmix){width:600px!important}
.mix .w{font-family:VSUB,sans-serif!important;font-weight:600!important;font-size:30px!important;line-height:1.24!important;letter-spacing:.005em;color:#F6F1E7!important;text-shadow:0 1px 2px rgba(0,0,0,.55),0 2px 10px rgba(0,0,0,.45),0 0 22px rgba(0,0,0,.25)!important}
.mix .w.sm{font-size:24px!important;font-weight:500!important}
.mix .s{font-size:68px!important;line-height:1.08!important;padding:.24em .1em .22em!important;margin:-.24em -.04em -.22em!important}.mix .s.xl{font-size:80px!important}
.mix.cardmix{padding-left:10px}.mix.cardmix .w{font-size:27px!important}.mix.cardmix .s{font-size:50px!important}.mix.cardmix .s.xl{font-size:56px!important}
"""
KCSS = r"""#K{row-gap:10px;padding-bottom:300px!important}#K>div{line-height:1.22!important;letter-spacing:.01em!important}
#K .k0{font-family:VSUB,sans-serif!important;font-weight:600!important;font-size:34px!important;color:#F6F1E7!important;text-shadow:0 2px 10px rgba(0,0,0,.5)}
#K .k1{font-family:VCS,serif!important;font-style:italic;font-weight:700!important;font-size:78px!important;line-height:1.08!important;letter-spacing:0!important;padding:.24em .1em .22em!important;margin:-.24em 0 -.22em!important;background-image:var(--vc-grad-gold);-webkit-background-clip:text;background-clip:text;color:transparent!important;-webkit-text-fill-color:transparent;filter:drop-shadow(0 2px 4px rgba(0,0,0,.6)) drop-shadow(0 0 14px rgba(201,164,92,.45))}
"""
def font_css():
    if os.path.exists(FONT): return open(FONT, encoding='utf-8').read()
    tmp = tempfile.mkdtemp()
    subprocess.run(['npm', 'pack', '@fontsource/be-vietnam-pro@5', '--silent'], cwd=tmp, check=True, capture_output=True)
    faces = []
    with tarfile.open(glob.glob(tmp + '/*.tgz')[0]) as tf:
        for wt in ('500', '600'):
            for blk in re.findall(r'@font-face\s*{[^}]*}', tf.extractfile(f'package/{wt}.css').read().decode()):
                f = re.search(r'url\(\./files/([^)]+\.woff2)\)', blk).group(1)
                if not re.search(r'-(latin|vietnamese)-', f): continue
                b64 = base64.b64encode(tf.extractfile('package/files/' + f).read()).decode()
                faces.append("@font-face{font-family:VSUB;font-weight:%s;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2');%s}"
                             % (wt, b64, re.search(r'unicode-range:[^;]+;', blk).group(0)))
    open(FONT, 'w', encoding='utf-8').write('\n'.join(faces))
    return open(FONT, encoding='utf-8').read()

LPV_URL = 'https://raw.githubusercontent.com/lephongbaovu/realcut-tools/main/assets/fonts/LPVDisplay-Black.ttf'
def lpv_css():   # FONT CHỮ NHẤN cố định của anh Vũ: LPV Display (bản dày) thay Playfair cho họ VCS + chữ hook; màu giữ nguyên luật vucut
    fp = os.path.join(T_DIR, 'LPVDisplay-Black.ttf')
    if not os.path.exists(fp) or os.path.getsize(fp) < 50000:
        os.makedirs(T_DIR, exist_ok=True); subprocess.run(['curl', '-sL', '-m', '120', '-o', fp, LPV_URL])
    if not os.path.exists(fp) or os.path.getsize(fp) < 50000: print('  ⚠ không tải được font LPV — giữ font cũ'); return ''
    b64 = base64.b64encode(open(fp, 'rb').read()).decode()
    face = "@font-face{font-family:%s;font-style:%s;font-weight:100 900;font-display:block;src:url(data:font/ttf;base64,%s) format('truetype')}"
    return (face % ('VCS', 'italic', b64) + face % ('VCS', 'normal', b64) + face % ('VLPV', 'normal', b64)
            + '.hook{font-family:VLPV,sans-serif!important;font-style:normal!important}')

WM_URL = 'https://raw.githubusercontent.com/lephongbaovu/realcut-tools/main/assets/fonts/Cinzel-SemiBold.ttf'
WM = {'text': 'LE PHONG VU', 'on': True, 'dohoa': True}
def watermark(text='LE PHONG VU', on=True): WM.update(text=text, on=on)   # P.watermark(on=False) = tắt cho video này
def _wm_html():   # watermark chung với realcut: tên anh Vũ, Cinzel, trôi chậm. z 7 + gắn cuối DOM: trên người nói, panel, nền đồ hoạ, bản đồ (vẫn thấy ở cảnh đồ hoạ toàn khung); dưới nội dung đồ hoạ (z 8), phụ đề/chữ (z ≥ 10), khung người nói nhỏ (z 30)
    if not WM['on']: return
    fp = os.path.join(T_DIR, 'Cinzel-SemiBold.ttf')
    if not os.path.exists(fp) or os.path.getsize(fp) < 30000:
        os.makedirs(T_DIR, exist_ok=True); subprocess.run(['curl', '-sL', '-m', '120', '-o', fp, WM_URL])
    if not os.path.exists(fp) or os.path.getsize(fp) < 30000: print('  ⚠ không tải được font watermark — bỏ watermark'); return
    b64 = base64.b64encode(open(fp, 'rb').read()).decode()
    V.H.append("<style>@font-face{font-family:VWM;font-weight:600;font-display:block;src:url(data:font/ttf;base64,%s) format('truetype')}</style>" % b64
               + '<div id="wmk" style="position:absolute;left:360px;top:512px;z-index:7;pointer-events:none;white-space:nowrap;font-family:VWM,serif;'
               'font-weight:600;font-size:25px;letter-spacing:.32em;color:rgba(247,241,231,.50);text-shadow:0 1px 3px rgba(0,0,0,.3)">' + WM['text'] + '</div>')
    T = float(V.T); rx = max(1, int(T / 13) + 1); ry = max(1, int(T / 18.5) + 1)   # x chu kỳ 26 s, y 37 s (như realcut)
    if NHANDIEN['on']:   # dải trống dưới phụ đề: thấy suốt video, không chạm mặt · biển tên · tiêu đề
        V.H.append('<style>#wmk{z-index:9!important;font-size:22px!important;color:rgba(250,245,236,.60)!important;text-shadow:0 1px 5px rgba(0,0,0,.55)!important}</style>')
        V.J.append("tl.set('#wmk',{top:918,xPercent:-50,yPercent:-50,x:0,y:0},0);"
                   f"tl.fromTo('#wmk',{{x:-120}},{{x:120,duration:13,ease:'sine.inOut',repeat:{rx},yoyo:true}},0);tl.fromTo('#wmk',{{y:-8}},{{y:8,duration:18.5,ease:'sine.inOut',repeat:{ry},yoyo:true}},0);"); return
    V.J.append("tl.set('#wmk',{xPercent:-50,yPercent:-50,x:0,y:0},0);"
               f"tl.fromTo('#wmk',{{x:-194}},{{x:194,duration:13,ease:'sine.inOut',repeat:{rx},yoyo:true}},0);"
               f"tl.fromTo('#wmk',{{y:-218}},{{y:218,duration:18.5,ease:'sine.inOut',repeat:{ry},yoyo:true}},0);")
    if WM.get('dohoa', False) is False:   # anh 03/12/2026: cảnh đồ hoạ (nền thương hiệu, R.NBD) KHÔNG hiện watermark
        mg = []
        for a, b in sorted(R().NBD):
            if mg and a <= mg[-1][1] + .02: mg[-1][1] = max(mg[-1][1], b)
            else: mg.append([a, b])
        for a, b in mg: V.J.append(f"tl.set('#wmk',{{autoAlpha:0}},{a:.2f});tl.set('#wmk',{{autoAlpha:1}},{b:.2f});")

# ---------- NỀN THƯƠNG HIỆU: bản đồ Đắk Lắk dập chìm (anh Vũ duyệt 28/11/2026 — mặc định mọi cảnh đồ hoạ) ----------
NEN_BD = {'on': False, 'vetinh': True}
NEN_XA = []   # (giây, thư mục bản đồ) của mọi P.sat/P.bay có địa phương → nền đồ hoạ dùng đúng ảnh vệ tinh nơi đó (17/12/2026)
def _nen_xa(jd, out):
    from PIL import Image, ImageEnhance; Image.MAX_IMAGE_PIXELS = None
    f = os.path.join(jd, 'sat.jpg'); im = Image.open(f).convert('RGB'); W, H = im.size; h = H * .62; w = h * 9 / 16
    im = im.crop((int(W / 2 - w / 2), int(H / 2 - h / 2), int(W / 2 + w / 2), int(H / 2 + h / 2))).resize((1188, 2112), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(.62); L = sum(im.resize((1, 1), Image.BOX).getpixel((0, 0))) / 3; ImageEnhance.Brightness(im).enhance(min(.8, 46 / max(8, L))).save(out, quality=90)
def _nen_bd():   # 1 lớp SVG chung (z 7, sau mọi nền cảnh, trước watermark); bật đúng các khoảng cảnh đồ hoạ (R.NBD)
    iv = sorted(R().NBD); mg = []
    for a, b in iv:
        if mg and a <= mg[-1][1] + .02: mg[-1][1] = max(mg[-1][1], b)
        else: mg.append([a, b])
    if NEN_BD.get('vetinh') and mg:
        bd = os.path.join(DA_, 'build'); shutil.copy(os.path.join(ENGINE, 'assets', 'nen_vetinh.jpg'), os.path.join(bd, 'nen_vetinh.jpg'))
        XA = sorted(NEN_XA); dem = {}; anh = []; T = float(V.T)
        for k, (a, b) in enumerate(mg):   # bản đồ gần nhất TRƯỚC cảnh (không có thì bản đồ đầu tiên sau đó) → cùng vùng đất đang nói
            jd = ([j for t, j in XA if t <= a + .05] or [XA[0][1] if XA else None])[-1]
            if jd and jd not in dem: dem[jd] = f'nen_xa{len(dem)}.jpg'; _nen_xa(jd, os.path.join(bd, dem[jd]))
            anh.append(dem.get(jd, 'nen_vetinh.jpg'))
        V.H.append('<div id="nenbd" style="position:absolute;left:0;top:0;width:720px;height:1280px;z-index:7;opacity:0;overflow:hidden;background:#0b1118;pointer-events:none">'
                   + ''.join(f'<img class="nenvt nv{k}" src="{f}" style="position:absolute;left:-36px;top:-64px;width:792px;height:1408px;opacity:0"/>' for k, f in enumerate(anh))
                   + '<div style="position:absolute;inset:0;background:radial-gradient(75% 46% at 50% 40%,rgba(9,14,20,.34),rgba(9,14,20,.04) 75%),linear-gradient(180deg,rgba(6,10,15,.62),rgba(6,10,15,.05) 26%,rgba(6,10,15,.22) 60%,rgba(6,10,15,.40))"></div></div>')
        V.J.append(''.join(f"tl.set('#nenbd,.nv{k}',{{opacity:1}},{a:.2f});tl.set('#nenbd,.nv{k}',{{opacity:0}},{b:.2f});" for k, (a, b) in enumerate(mg)) + f"tl.fromTo('.nenvt',{{x:-22,y:-30}},{{x:22,y:30,duration:18,ease:'sine.inOut',repeat:{int(T / 18) + 1},yoyo:true}},0);"); return
    if not NEN_BD['on'] or not mg: V.H.append('<div id="nenbd" style="display:none"></div>'); return
    D = json.load(open(os.path.join(VC(), 'assets', 'daklak', 'daklak.json'), encoding='utf-8'))
    CX, CY, GOLD = (215, 1154, '#E8C27A') if REELS[0] else (345, 830, '#E8C27A')
    x0, y0, x1, y1 = D['bbox']['tinh']; k = 216 / (y1 - y0) if REELS[0] else 700 / (x1 - x0)
    tx, ty = CX - (x0 + x1) / 2 * k, CY - (y0 + y1) / 2 * k
    P = D['paths']; xf = f'translate({tx:.1f} {ty:.1f}) scale({k:.4f})'; sw = lambda w: f'{w / k:.2f}'
    pt = lambda key: (D['pts'][key]['xy'][0] * k + tx, D['pts'][key]['xy'][1] * k + ty)
    core = (f'<g transform="{xf}">'
            f'<g transform="translate({sw(2)} {sw(2.4)})" fill="none" stroke="#000" stroke-opacity=".7" stroke-width="{sw(3.6)}"><path d="{P["tinh"]}"/></g>'
            f'<g transform="translate({sw(-1)} {sw(-1.2)})" fill="none" stroke="#ff9a8a" stroke-opacity="{.55 if REELS[0] else .28}" stroke-width="{sw(1.6)}"><path d="{P["tinh"]}"/></g>'
            f'<path d="{P["tinh"]}" fill="#000" fill-opacity=".22" stroke="#3a0508" stroke-width="{sw(2.4)}"/>'
            f'<g fill="none" stroke="#ff9a8a" stroke-opacity=".12" stroke-width="{sw(1.2)}" stroke-dasharray="{sw(3)} {sw(5)}"><path d="{P["dl_cu"]}"/></g>'
            f'<g fill="none" stroke="#000" stroke-opacity=".4" stroke-width="{sw(1.1)}"><path d="{P["song"]}"/></g>'
            f'<g fill="none" stroke="#ff9a8a" stroke-opacity=".10" stroke-width="{sw(1)}" stroke-dasharray="{sw(6)} {sw(4)}"><path d="{P["duong"]}"/></g>'
            f'<g fill="none" stroke="#000" stroke-opacity=".28" stroke-width="{sw(1)}"><path d="{P["lang_gieng"]}"/></g>'
            f'<path id="nbtr" d="{P["tinh"]}" fill="none" stroke="{GOLD}" stroke-width="{sw(2.2)}" stroke-opacity=".8" pathLength="1000" stroke-dasharray="140 860" stroke-linecap="round"/></g>')
    dots = ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{GOLD}" fill-opacity=".85"/><circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{GOLD}" fill-opacity=".12"/>'
                   f'<circle class="nbp{n}" cx="{x:.1f}" cy="{y:.1f}" r="10" fill="none" stroke="{GOLD}" stroke-width="1.3"/>'
                   for n, (x, y) in enumerate([pt('buonmathuot'), pt('tuyhoa')]))
    nx, ny = (520, 1158) if REELS[0] else (528, 916)   # tên khắc chìm ngay dưới khung người nói (x 434–618, đáy y 888), phải cột phụ đề — vùng không bị che
    nt = f'<text x="{nx}" y="{ny}" font-family="VWM,serif" font-weight="600" font-size="21" letter-spacing="6" text-anchor="middle">{WM["text"]}</text>'
    name = (f'<g transform="translate(1.2 1.5)" fill="#000" fill-opacity=".75">{nt}</g><g transform="translate(-.6 -.7)" fill="#ffb3a6" fill-opacity="{.7 if REELS[0] else .4}">{nt}</g>'
            f'<g fill="#3a0508">{nt}</g><path d="M{nx-96} {ny+13} H{nx+96}" stroke="#000" stroke-opacity=".5" stroke-width="1.2"/>'
            f'<path d="M{nx-96} {ny+12} H{nx+96}" stroke="#ff9a8a" stroke-opacity=".18" stroke-width=".8"/>')
    if NHANDIEN['on'] and not NHANDIEN['khung']: name = ''   # không khung người nói → không khắc tên dưới khung
    fade = ('<radialGradient id="nbfd" cx=".78" cy=".46" r=".85"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".6"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity=".22"/></radialGradient><mask id="nbm"><rect width="720" height="1280" fill="url(#nbfd)"/></mask>')
    if REELS[0]: fade = '<mask id="nbm"><rect y="1036" width="400" height="244" fill="#fff"/></mask>'; name = name.replace('font-size="21"', 'font-size="27"')
    fp = os.path.join(T_DIR, 'Cinzel-SemiBold.ttf')   # font watermark: _wm_html nhúng VWM; tắt watermark thì tự nhúng
    if not WM['on'] and (not os.path.exists(fp) or os.path.getsize(fp) < 30000):
        os.makedirs(T_DIR, exist_ok=True); subprocess.run(['curl', '-sL', '-m', '120', '-o', fp, WM_URL])
    ff = ("<style>@font-face{font-family:VWM;font-weight:600;font-display:block;src:url(data:font/ttf;base64,%s) format('truetype')}</style>"
          % base64.b64encode(open(fp, 'rb').read()).decode()) if not WM['on'] and os.path.exists(fp) else ''
    V.H.append(ff + '<svg id="nenbd" width="720" height="1280" viewBox="0 0 720 1280" style="position:absolute;left:0;top:0;z-index:7;opacity:0;pointer-events:none">'
               f'<defs>{fade}</defs><g mask="url(#nbm)"><g id="nbmp">{core}{dots}</g></g>{name}</svg>')
    T = float(V.T)
    J = [f"tl.set('#nenbd',{{opacity:1}},{a:.2f});tl.set('#nenbd',{{opacity:0}},{b:.2f});" for a, b in mg]
    J += [f"tl.fromTo('#nbmp',{{scale:1,svgOrigin:'{CX} {CY}'}},{{scale:1.06,svgOrigin:'{CX} {CY}',duration:16,ease:'sine.inOut',repeat:{int(T / 16) + 1},yoyo:true}},0);",
          f"tl.fromTo('#nbtr',{{attr:{{'stroke-dashoffset':0}}}},{{attr:{{'stroke-dashoffset':{-2000 * (T + 2) / 12:.0f}}},duration:{T + 2:.1f},ease:'none'}},0);"]
    J += [f"tl.fromTo('.nbp{n}',{{attr:{{r:8}},opacity:.9}},{{attr:{{r:{22 if REELS[0] else 40}}},opacity:0,duration:1.8,ease:'sine.out',repeat:{int(T / 2.1) + 1},repeatDelay:.3}},{.2 + n * .9});" for n in range(2)]
    V.J.append(''.join(J))

# ---------- PHIM TRÀN KHUNG + BỘ NHẬN DIỆN (anh Vũ duyệt 17/12/2026, video quy hoạch Buôn Đôn bản 9) ----------
def phim(thu_muc, a, b, nguon='', sfx=(), nen=False):
    """P.phim('qh_A', a, b, nguon='Google · …', sfx=[(giây, 'thud')]) — chuỗi khung dựng sẵn $DA/s3d/<thu_muc>/0000.webp… (30 hình/giây, 1080×1920) tràn khung, không khung người nói.
    nen=True: chỉ làm nền cho P.cta cùng khoảng giây (gọi trước P.cta)"""
    d = os.path.join(DA_, 's3d', thu_muc); co = len([x for x in os.listdir(d) if re.fullmatch(r'\d{4}\.webp', x)]) if os.path.isdir(d) else 0; can = int(round((b - a) * 30)) + 1
    assert co, f'P.phim: chưa có khung nào trong {d}'
    if co < can - 1: print(f'  ⚠ P.phim {thu_muc}: có {co} khung, cảnh cần {can} → cuối cảnh đứng hình')
    n = min(co, can); rel = f'../s3d/{thu_muc}'; i = _id('ph')
    img = (f'<img class="t3" data-seq="{rel}/%04d.webp" data-f="0" src="{rel}/0000.webp" style="position:absolute;left:0;top:0;width:720px;height:1280px"/>'
           '<div style="position:absolute;left:0;top:700px;width:720px;height:330px;background:linear-gradient(180deg,rgba(4,4,5,0),rgba(4,4,5,.42) 32%,rgba(4,4,5,.42) 70%,rgba(4,4,5,0))"></div>')
    if nguon: img += f'<div style="position:absolute;left:50px;top:970px;font-family:VCB6,sans-serif;font-weight:600;font-size:14px;color:rgba(255,255,255,.55)">{nguon.replace("&", "&amp;")}</div>'
    chay_ = f"(function(){{var o={{f:0}},el=document.querySelector('#{i} .t3');tl.fromTo(o,{{f:0}},{{f:{n - 1},duration:{(n - 1) / 30:.3f},ease:'none',onUpdate:function(){{el.dataset.f=Math.round(o.f)}}}},{a:.3f});}})();"
    if nen: img = img[:img.index('<div ')] + '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,5,6,.35),rgba(5,5,6,.12) 45%,rgba(5,5,6,.35))"></div>'
    V.H.append(f'<div class="vc" id="{i}" style="left:0;top:0;width:720px;height:1280px;z-index:8;opacity:0">{img}</div>')   # không qua V.full: khỏi tính vào bảng đa dạng hình
    V.J += [f"tl.set('#{i}',{{opacity:1}},{a});tl.set('#{i}',{{opacity:0}},{b});", chay_]
    for t, s_ in sfx: V.cue(t, s_)
    if not nen: V.LAYOUT.append(('SAT', a, b))
LOGO_V = 'M78 107H392V133H302L488 617L642 133H562V107H756V133H669L460 797H432L172 133H78Z'   # logo chữ V có chân + © của anh Vũ
NHANDIEN = {'on': True, 'logo': True, 'khung': False}
def nhandien(logo=True, khung=False):   # 17/12/2026: TỰ BẬT cho mọi video, chỉ gọi khi muốn đổi (khung=True) · P.nhandien() — bộ nhận diện: logo V© góc phải trên + watermark chạy SUỐT video ở dải trống dưới phụ đề + bỏ khung người nói nhỏ (khung=True: giữ khung)
    NHANDIEN.update(on=True, logo=logo, khung=khung); WM['dohoa'] = True
def _nhandien():
    if not NHANDIEN['on']: return
    if not NHANDIEN['khung']: V.PIPS.clear()
    if NHANDIEN['logo']:
        V.H.append('<div id="logov" style="position:absolute;left:620px;top:143px;width:66px;height:68px;z-index:40;opacity:.88;pointer-events:none;filter:drop-shadow(0 1px 2px rgba(0,0,0,.45)) drop-shadow(0 2px 9px rgba(0,0,0,.35))">'
                   f'<svg width="66" height="68" viewBox="74 103 686 706"><path d="{LOGO_V}" fill="#F4F1EA"/><circle cx="560" cy="757" r="44" fill="none" stroke="#F4F1EA" stroke-width="13"/>'
                   '<path d="M577 741A23 23 0 1 0 577 773" fill="none" stroke="#F4F1EA" stroke-width="13"/></svg></div>')

# ---------- lời ----------
def _norm(s): return s.strip(',.?!:;"“”').replace('_', ' ').lower()
def _p(DA, cut=True): return os.path.join(DA, 'cut', 'words_cut.json') if cut else os.path.join(DA, 'words.json')
def _load(DA, cut=True): return json.load(open(_p(DA, cut), encoding='utf-8'))
NOI = {'thì', 'để', 'nhưng', 'vì', 'nên', 'mà', 'hay', 'hoặc', 'khi', 'nếu'}
def _chunks(W, maxn=8):
    out, cur = [], []
    for i, w in enumerate(W):
        if len(cur) >= 3 and _norm(w['word']) in NOI: out.append(cur); cur = []
        cur.append(w)
        nxt = W[i + 1] if i + 1 < len(W) else None
        gap = nxt['start'] - w.get('end', w['start']) if nxt else 9
        if not nxt or gap >= .3 or w['word'][-1:] in '.?!,' or len(cur) >= maxn: out.append(cur); cur = []
    res = []
    for c in out:
        if res and len(res[-1]) < 3 and res[-1][-1]['word'][-1:] not in '.?!' and len(res[-1]) + len(c) <= maxn + 1 and c[0]['start'] - res[-1][-1].get('end', 0) < .5: res[-1] += c
        else: res.append(c)
    return res
def _fix(DA, rules):
    W, n = _load(DA, False), 0
    for r in rules:
        a, b = r.split('=>'); a = a.split(); i = 0
        while i <= len(W) - len(a):
            if [_norm(w['word']) for w in W[i:i + len(a)]] == [_norm(x) for x in a]:
                last = W[i + len(a) - 1]['word']; pun = last[len(last.rstrip(',.?!:;')):]; bb = b.split()
                if len(bb) == len(a) > 1: W[i:i + len(a)] = [dict(w, word=x + (pun if k == len(a) - 1 else '')) for k, (w, x) in enumerate(zip(W[i:i + len(a)], bb))]
                else: W[i:i + len(a)] = [{'word': b + pun, 'start': W[i]['start'], 'end': W[i + len(a) - 1].get('end', W[i]['start'])}]
                n += 1
            i += 1
    json.dump(W, open(_p(DA, False), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'✓ sửa lời {n} chỗ')

# ---------- lệnh ----------
def setup(vc):
    os.makedirs(T_DIR, exist_ok=True); vc = _skill_copy(os.path.abspath(vc)); open(VCP, 'w').write(vc)   # bản chép đã vá preview.mjs (bản đồ 3D)
    sh(f'cp {vc}/tools/* {T_DIR}/')
    font_css()
    sh(f'python3 -c "import faster_whisper,rembg" 2>/dev/null && node {vc}/scripts/preview.mjs --check | grep -q ok && echo "✅ sẵn sàng" || python3 -X utf8 {vc}/scripts/vucut.py setup --rembg', keep='✅|✖|lỗi|SẴN')

# lỗi Whisper hay gặp ở kênh (thêm dòng mỗi khi sửa tay 1 lỗi mới) — ghi vào DA/sua_chinh_ta.tsv trước phiên âm, transcribe tự áp
SUA = """bó đồng sản	bất động sản
bóng đồng sản	bất động sản
bất đồng sản	bất động sản
bong sản	bất động sản
đắt lắc	Đắk Lắk
đắc lắt	Đắk Lắk
quy hạch	quy hoạch
quy hoặc	quy hoạch
tích lĩ	tích lũy
tích lủy	tích lũy
bình vững	bền vững
điểm nghẻng	điểm nghẽn
sinh họt	sinh hoạt
tổ án riêng	tổ ấm riêng
ngay càng	ngày càng
bay vốn	vay vốn
gia bán	giá bán
tuyền thế nha	tiền thuê nhà
tiền thế nhà	tiền thuê nhà
hòn thành	hoàn thành
bài tỏa	bài toán
đại nhân tiến độ	đẩy nhanh tiến độ
nhà ở xả hội	nhà ở xã hội
theo vũ	Theo Vũ
vũ cho rằng	Vũ cho rằng
follow vũ	Follow Vũ
phồ lâu vũ	Follow Vũ
hạ tần	hạ tầng
cao tốt	cao tốc
giải phóng mặt bằn	giải phóng mặt bằng
"""
def _sua(DA):
    os.makedirs(DA, exist_ok=True); f = os.path.join(DA, 'sua_chinh_ta.tsv')
    old = open(f, encoding='utf-8').read() if os.path.exists(f) else ''
    open(f, 'w', encoding='utf-8').write(old + ''.join(l + '\n' for l in SUA.strip().splitlines() if l not in old))
def _gop(video, DA):   # nhiều clip ('a.mp4+b.mp4' hoặc thư mục) → nối theo thứ tự tên thành DA/goc.mp4
    v = os.path.expanduser(video)
    if os.path.isdir(v):
        fs = sorted([f for f in glob.glob(os.path.join(v, '*')) if f.lower().endswith(('.mp4', '.mov', '.m4v', '.mkv'))],
                    key=lambda f: [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', os.path.basename(f))])
    else: fs = v.split('+')
    if len(fs) == 1: return fs[0]
    os.makedirs(DA, exist_ok=True); out = os.path.join(DA, 'goc.mp4'); lst = os.path.join(DA, 'goc.txt')
    open(lst, 'w', encoding='utf-8').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in fs))
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out])
    if r.returncode: subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'libx264', '-crf', '16', '-c:a', 'aac', out], check=True)
    print(f'✓ nối {len(fs)} clip: ' + ' + '.join(os.path.basename(f) for f in fs)); return out
def go(video, DA, *a):   # video = 1 file | 'a.mp4+b.mp4' | thư mục chứa các clip (nối theo thứ tự tên 1,2,3…)
    DA = os.path.abspath(os.path.expanduser(DA)); _sua(DA); video = _gop(video, DA)
    sh(f'{PY()} prep "{video}" {DA}' + (' --clip 0-30' if 'thu' in a else ''), keep='✅|tự sửa|✖')
    for c in _chunks(_load(DA, False), 14): print(f"{c[0]['start']:6.2f}  " + ' '.join(w['word'] for w in c))

def cut(DA, *a):
    DA = os.path.abspath(os.path.expanduser(DA)); rules = [x for x in a if '=>' in x]
    opt = ' '.join(x for x in a if '=>' not in x)
    if rules: _fix(DA, rules)
    sh(f'{PY()} cut {DA} --no-tighten {opt}', keep=r'^Gốc|Mối nối cần phủ|^\s+\d+\.\d+–\d+\.\d+ ·|✖')
    sh(f'{PY()} beats {DA}', keep=r'^\s+\d+\.\d+–|Câu lửa')
    speakers(DA)
    keo(DA)   # tự giữ kết 0,5 s sau lời cuối (17/12/2026)
    st = json.load(open(os.path.join(DA, 'state.json')))
    print(f"T = {st['T']} · mặt {st.get('face')}  — nháp phụ đề (lời chính xác để viết subs.py):")
    for c in _chunks(_load(DA)):
        tk = [f"[g:{w['word']}]" if re.search(r'\d', w['word']) else w['word'] for w in c]
        print(f"  {c[0]['start']:6.2f}  {' '.join(tk)}")
    diadanh(DA)

# địa danh cấp xã/phường KHÔNG trùng nghĩa thường (lọc khi dò tự động)
DD_BO = set()
def diadanh(DA):   # vc.py diadanh DA — dò tên xã/phường Đắk Lắk (102 đơn vị 2025) trong lời → giây nhắc + dòng P.sat gợi ý
    DA = os.path.abspath(os.path.expanduser(DA)); W = _load(DA); D = _ranh_data()['xa']
    tok = [(_plain(x).strip(',.?!:;"“”'), w['start']) for w in W for x in w['word'].split()]
    hits = {}
    for k, v in D.items():
        n = _plain(v['ten']).split()
        if len(n) < 2 or v['ten'] in DD_BO: continue
        for q in range(len(tok) - len(n) + 1):
            if [t for t, _ in tok[q:q + len(n)]] == n: hits.setdefault(v['ten'], []).append(tok[q][1])
    tinh = [tok[q][1] for q in range(len(tok) - 1) if [t for t, _ in tok[q:q + 2]] == ['dak', 'lak'] and not (q > 1 and [t for t, _ in tok[q - 2:q]] == ['lien', 'son'])]
    if tinh: hits.setdefault('Đắk Lắk', tinh)   # nói chung cả tỉnh → bản đồ ranh giới tỉnh (anh duyệt 20/11/2026)
    if not hits:
        print('ĐỊA DANH: không nhắc địa phương nào của Đắk Lắk'); return
    print('ĐỊA DANH được nhắc (mỗi nơi 1 bản đồ vệ tinh ở lần nhắc đầu hoặc đoạn nói kỹ về nơi đó; Đắk Lắk = ranh giới cả tỉnh; cảnh bắt đầu ≥ 1.2 s trước giây nhắc):')
    for ten, ts in sorted(hits.items(), key=lambda x: x[1][0]):
        t = ts[0]; print(f"  {t:6.2f}  {ten}  (nhắc {len(ts)} lần: {', '.join(f'{x:.1f}' for x in ts[:6])})  →  P.sat({max(0, t - 1.4):.2f}, {max(t + 1.8, max(0, t - 1.4) + 2.8):.2f}, '{ten}', t_draw={max(t, max(0, t - 1.4) + 1.2):.2f})")

def _assemble(DA):
    st = json.load(open(os.path.join(DA, 'state.json'))); sc = open(os.path.join(DA, 'scenes.py'), encoding='utf-8').read()
    kind = (re.search(r"KIND\s*=\s*'(\w+)'", sc) or [0, 'phantich'])[1]; vc = VC()
    head = os.path.join(DA, 'facetrack.json'); face = tuple(st.get('face') or (.5, .38))
    src = (f"import sys, os; sys.path[:0] = [r'{vc}/scripts', r'{T_DIR}']\n"
           "import vc_build as V, vc_patch, cine as C, vc as P\n"
           "import mg_real as R\n"
           f"V.init(T={st['T']}, face={face}, head=r'{head}', kind='{kind}')\n"
           f"C.init(r'{DA}'); P.init(V, r'{DA}')\n# ---- scenes.py ----\n{sc}\n# ---- hết scenes ----\n"
           f"exec(open(r'{DA}/subs.py', encoding='utf-8').read())\nP.finish()\n"
           f"V.finish(r'{DA}/build/master.html', r'{DA}/cues.json', shell=r'{vc}/assets/template/vucut_9x16_v4.html')\n")
    open(os.path.join(DA, 'build.py'), 'w', encoding='utf-8').write(src)

def build(DA):
    DA = os.path.abspath(os.path.expanduser(DA)); _assemble(DA)
    sh(f'python3 -X utf8 {DA}/build.py', keep=r'⚠|✖|TỶ LỆ:|mặt vắng|phụ đề|flycam|khung \d+/|phong cách|Error|Traceback|line \d+|^\w+Error', tail=30)
    lay = json.load(open(os.path.join(DA, 'layout.json')))   # mốc của cảnh mẫu (P.mat/P.ds/…) → chú thích cho cổng đọc
    fn = {'P': 'person', 'SPLIT': 'split'}
    open(os.path.join(DA, 'build.py'), 'a', encoding='utf-8').write(''.join(f"# V.L_{fn.get(n, 'full')}({a}, {b})\n" for n, a, b in lay))
    _gate_wm()
    sh(f'node {T_DIR}/qc_gate.cjs {DA}', keep=r'⚠|✖|✅|TỰ CĂN')
    for f in glob.glob(os.path.join(DA, 'qc', 't_*.png')): os.remove(f)
    r = subprocess.run(f'{PY()} probe {DA} --scan --cuts', shell=True, capture_output=True, text=True, encoding='utf-8', errors='replace')
    L = (r.stdout + r.stderr).splitlines(); wrap = sorted(set(re.findall(r'#(sb\d+) từ to xuống dòng', '\n'.join(L))), key=lambda x: int(x[2:]))
    print('\n'.join(dict.fromkeys(l for l in L if re.search(r'⚠|KHUNG TRỐNG|✅ không|✖', l) and 'xuống dòng' not in l)))
    if wrap: print('⚠ từ khoá xuống dòng (xem ảnh, chỉ sửa nếu gãy xấu):', ' '.join(wrap))
    grid(DA)

def _cuts(DA):
    src = open(os.path.join(DA, 'build.py'), encoding='utf-8').read()
    return sorted({float(x) for m in re.finditer(r'V\.L_(?:person|full|split|card)\(\s*([\d.]+)\s*,\s*([\d.]+)', src) for x in m.groups()})

# ---------- nhạc nền theo MOOD nội dung (tự tổng hợp, không bản quyền) ----------
MOODS = {   # anh Vũ chốt 27/11/2026: CHỈ GIỮ 1 bài nhạc nền cho mọi video (đã xoá sang/hung/phantich/toi/hung_tin)
    'tin':  dict(ch=[[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], root=[45, 41, 38, 40], bpm=96, gain=-8,
                 desc='đưa tin – phân tích, kịch tính (La thứ Am–F–Dm–E), -8 dB như video M\'Drắk anh duyệt'),
}
# ---------- MỨC ÂM ANH VŨ ĐÃ DUYỆT (22/11/2026) — mặc định cho mọi video ----------
NHAC_MACDINH = 'tin'   # nhạc nền mặc định (anh Vũ chốt 27/11/2026, video M'Drắk): đưa tin – phân tích, kịch tính (La thứ, 96 BPM), gain -8 dB như bản anh duyệt · trước: 'hung_tin'
SFX_DB = -9            # hiệu ứng trong lời (whoosh, pop, chuyển cảnh…) — nhỏ, không gây khó chịu
CINE_DB = dict(impact=-17, reverse=-22, braam=-19, tape=-20, heart=-18, shimmer=-23, camera=-21, rumble=-23, ranh=-20, countup=-22, paper=-20)   # âm điện ảnh / máy đếm / vẽ viền
CINE_DB_KHAC = -22
LUFS, TP = -11, -1.0   # độ to tổng chuẩn TikTok/Facebook
# giọng: lọc 80 Hz + nén 3:1 (ngưỡng -22 dB, +3 dB) + sáng 3 kHz +2 dB · nhạc: gain theo mood (tin -8 dB), khoét 2.2 kHz -5 dB, nhường giọng 2.5:1
def nhac(mood=NHAC_MACDINH):   # P.nhac() — nhạc nền duy nhất anh duyệt ('tin', -8 dB); tên mood cũ bị bỏ qua
    if mood not in MOODS: print(f"  · nhạc '{mood}' đã xoá (anh chốt 27/11/2026) → dùng nhạc mặc định '{NHAC_MACDINH}'"); mood = NHAC_MACDINH
    json.dump({'mood': mood}, open(os.path.join(DA_, 'nhac.json'), 'w'))
def _music_tin(dur, impacts, path):   # nền tin tức: drone trầm + ostinato móc 16 + tiếng tích tắc đồng hồ + nhịp trống thưa, căng dần tới cao trào
    import numpy as np, wave
    from scipy.signal import butter, sosfilt
    M = MOODS['tin']; sr = 48000; N = int(sr * dur); L = np.zeros(N); Rr = np.zeros(N); rng = np.random.default_rng(7)
    BEAT = 60 / M['bpm']; BAR = 4 * BEAT; nb = int(dur / BAR) + 1; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    lpf = lambda x, f: sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x); hpf = lambda x, f: sosfilt(butter(2, f, 'high', fs=sr, output='sos'), x)
    def add(x, t, gl, gr=None):
        a = int(t * sr)
        if a >= N or a < 0: return
        x = x[:N - a]; L[a:a + len(x)] += gl * x; Rr[a:a + len(x)] += (gl if gr is None else gr) * x
    imp = sorted(impacts); peak = max([t for t in imp if t > dur * .6] or [dur * .8])
    energy = lambda t: .4 + .3 * min(1, t / 10) + .3 * math.exp(-((t - peak) / 10) ** 2)
    saw = lambda f, m: 2 * ((f * m) % 1) - 1
    for b in range(nb):   # DRONE: hợp âm thứ trầm, lọc tối, phồng chậm
        t0 = b * BAR; d = BAR + 1.0; m = np.arange(int(sr * d)) / sr; e = np.minimum(1, m / 1.2) * np.minimum(1, (d - m) / 1.0)
        for k, q in enumerate(M['ch'][b % 4]):
            f = hz(q - 12); x = lpf((saw(f * 1.003, m) + saw(f * .997, m)) * .5, 650) * .06 + np.sin(2 * np.pi * f * m) * .03
            add(x * e, t0, .75 if k % 2 else .55, .55 if k % 2 else .75)
    for b in range(nb):   # OSTINATO móc 16 (kiểu dây pizz/staccato) — gốc + quãng 8 xen kẽ, sáng dần theo năng lượng
        for st in range(16):
            t0 = b * BAR + st * BEAT / 4; e = energy(t0); q = M['root'][b % 4] + (12 if st % 4 == 2 else 24 if st % 8 == 6 else 12 * 0)
            m = np.arange(int(sr * .16)) / sr; f = hz(q + 12)
            x = lpf(saw(f, m), 900 + 900 * e) * np.exp(-m * 26); acc = 1.0 if st % 4 == 0 else .6
            add(x, t0, .085 * acc * e, .07 * acc * e)
    TK = hpf(rng.standard_normal(int(sr * .012)), 6500) * np.exp(-np.arange(int(sr * .012)) / sr * 400)
    for b in range(1, nb):   # TÍCH TẮC đồng hồ tin tức (móc 8), rất nhỏ
        for st in range(8): add(TK, b * BAR + st * BEAT / 2, .035 if st % 2 == 0 else .021, .021 if st % 2 == 0 else .035)   # tích tắc: = 70% mức gốc (anh duyệt)
    def kick():
        m = np.arange(int(sr * .4)) / sr; return np.sin(2 * np.pi * np.cumsum(44 + 70 * np.exp(-m * 30)) / sr) * np.exp(-m * 8)
    K = kick()
    for b in range(2, nb):   # TRỐNG thưa: phách 1 (+ phách 3 khi căng); mỗi 4 ô nhịp một tiếng "boom" trầm
        e = energy(b * BAR); add(K, b * BAR, .32)
        if e > .65: add(K, b * BAR + 2 * BEAT, .22)
        if b % 4 == 0:
            m = np.arange(int(sr * 2.0)) / sr; bm = np.sin(2 * np.pi * np.cumsum(40 + 25 * np.exp(-m * 5)) / sr) * np.exp(-m * 2); add(bm, b * BAR, .22)
    for b in range(0, nb, 2):   # chuông cao thưa (nốt chủ âm hợp âm), tạo cảm giác "bản tin"
        m = np.arange(int(sr * 1.6)) / sr; f = hz(M['ch'][b % 4][0] + 24)
        x = (np.sin(2 * np.pi * f * m) + .3 * np.sin(2 * np.pi * 2.76 * f * m) * np.exp(-m * 6)) * np.exp(-m * 2.8); add(x, b * BAR + BEAT * 3.5, .035, .05)
    for t in imp:   # mốc lớn: riser 1.5 s + hit trầm + cymbal
        m = np.arange(int(sr * 1.5)) / sr; rs = hpf(rng.standard_normal(len(m)), 2000) * (m / 1.5) ** 3; add(rs, t - 1.5, .05)
        m = np.arange(int(sr * 2.6)) / sr; cy = hpf(rng.standard_normal(len(m)), 5000) * np.exp(-m * 2.0)
        sb = np.sin(2 * np.pi * np.cumsum(50 + 35 * np.exp(-m * 9)) / sr) * np.exp(-m * 2.2); add(cy * .05 + sb * .28, t, 1.0)
    x = np.stack([L, Rr], 1); fi = np.minimum(1, np.arange(N) / (sr * 1.0)); fo = np.minimum(1, (N - np.arange(N)) / (sr * 1.5))
    x *= (fi * fo)[:, None]; x = hpf(x.T, 30).T; x = x / (np.abs(x).max() + 1e-9) * 10 ** (-1 / 20)
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
def _music(dur, impacts, mood, path):   # 1 bài duy nhất: nền tin tức kịch tính
    return _music_tin(dur, impacts, path)
def _remix(DA):   # thay nhạc mặc định bằng nhạc theo mood (P.nhac), trộn lại đúng như vucut.py audio (nghẹt · tắt trước câu đắt · nhường giọng)
    nf = os.path.join(DA, 'nhac.json'); mood = json.load(open(nf))['mood'] if os.path.exists(nf) else NHAC_MACDINH
    mood = mood if mood in MOODS else NHAC_MACDINH
    if mood == 'toi': return
    j = lambda *x: os.path.join(DA, *x); plan = json.load(open(j('audio.json'), encoding='utf-8')) if os.path.exists(j('audio.json')) else {}
    T = json.load(open(j('state.json')))['T']; _music(T, plan.get('impacts', []), mood, j('music.wav'))
    if os.path.exists(j('cues_lite.json')):   # hiệu ứng trong lời nhỏ lại (SFX_DB)
        subprocess.run([*PY().split(' ')[:3][:1], '-X', 'utf8', os.path.join(VC(), 'scripts', 'sfx_mix.py'), j('voice.wav'), j('cues_lite.json'), j('sfx'), j('voice_sfx.m4a'), '--sfx-db', str(SFX_DB)], check=True)
    btw = lambda W: '+'.join(f'between(t,{x},{y})' for x, y in W) or '0'; Wm, Dk = btw(plan.get('muffle', [])), btw(plan.get('duck', []))
    g = MOODS[mood].get('gain', -12)   # nền dưới giọng: nhạc khoét 1–4 kHz (dải rõ lời), nhường giọng khi anh nói
    fc = (f"[1:a]aresample=48000,volume={g}dB,equalizer=f=2200:t=o:w=1.6:g=-5,asplit=2[mA][mB];[mA]volume='if({Wm},0,1)':eval=frame[full];"
          f"[mB]lowpass=f=520,lowpass=f=520,volume=2dB,volume='if({Wm},1,0)':eval=frame[muff];"
          f"[full][muff]amix=inputs=2:normalize=0,volume='if({Dk},0.03,1)':eval=frame[m];"
          f"[2:a]pan=stereo|c0=c0|c1=c0[key];[m][key]sidechaincompress=threshold=0.1:ratio=2.5:attack=60:release=700:knee=6[md];"
          f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=80,acompressor=threshold=-22dB:ratio=3:attack=8:release=150:makeup=3dB,equalizer=f=3000:t=o:w=1.2:g=2[v];[v][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95,loudnorm=I={LUFS}:TP={TP}:LRA=9[out]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', j('voice_sfx.m4a'), '-i', j('music.wav'), '-i', j('voice.wav'), '-filter_complex', fc,
                    '-map', '[out]', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', j('final_audio.m4a')], check=True)
    print(f'xong → nhạc nền mood "{mood}": {MOODS[mood]["desc"]}')

def _layer(DA):   # lớp âm điện ảnh ở mức CINE_DB (thay cine_sfx --layer để giữ mức anh duyệt)
    j = lambda *x: os.path.join(DA, *x); cues = json.load(open(j('cine_cues.json'))) if os.path.exists(j('cine_cues.json')) else []
    base = j('final_audio_base.m4a')
    if not os.path.exists(base): shutil.copy(j('final_audio.m4a'), base)
    if not cues: shutil.copy(base, j('final_audio.m4a')); print('không có âm điện ảnh'); return
    ins, fc = ['-i', base], []
    for k, c in enumerate(cues):
        ins += ['-i', j('sfx', c['s'] + '.wav')]; ms = max(0, int(c['t'] * 1000))
        fc.append(f"[{k + 1}:a]aresample=48000,volume={CINE_DB.get(c['s'], CINE_DB_KHAC)}dB,adelay={ms}|{ms},pan=stereo|c0=c0|c1=c0[c{k}]")
    fc.append('[0:a]' + ''.join(f'[c{k}]' for k in range(len(cues))) + f'amix=inputs={len(cues) + 1}:normalize=0:duration=first,alimiter=limit=0.95,loudnorm=I={LUFS}:TP={TP}:LRA=9[o]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[o]', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', j('final_audio.m4a')], check=True)
    print(f'xong → lớp điện ảnh {len(cues)} âm:', ', '.join(f"{c['s']}@{c['t']}" for c in cues))

def _do_am(f):   # đo độ to: (LUFS, đỉnh thật dBTP)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-map', '0:a:0', '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    e = e[e.rfind('Summary:'):]; return float(re.search(r'I:\s+(-?[\d.]+) LUFS', e).group(1)), float(re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', e).group(1).replace('-inf', '-99'))
def _chot_am(DA):   # 17/12/2026: loudnorm 1 lượt thường hụt 1–2 dB so với mức anh chốt → bù khuếch đại + chặn đỉnh tới khi đo đúng LUFS
    f = os.path.join(DA, 'final_audio.m4a'); src = os.path.join(DA, 'chot_goc.wav'); thu = os.path.join(DA, 'chot_thu.m4a')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-c:a', 'pcm_f32le', src], check=True); g = LUFS - _do_am(src)[0]; tran = TP - .4; I = tp = None
    for _ in range(6):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'volume={g:.2f}dB,aresample=192000,alimiter=limit={10 ** (tran / 20):.4f}:attack=4:release=60:level=0,aresample=48000', '-c:a', 'aac', '-b:a', '256k', thu], check=True)
        I, tp = _do_am(thu); d = LUFS - I
        if tp > TP + .1: tran -= tp - TP
        elif abs(d) <= .25: break
        if abs(d) > .25 and g < 9: g += d * 1.15
    os.replace(thu, f); os.remove(src); print(f'  ✓ độ to chốt: {I:.1f} LUFS (đích {LUFS}) · đỉnh {tp:.1f} dB' + ('' if abs(LUFS - I) < .6 else ' ⚠ chưa đạt đích'))
def kiemxuat(DA, video=None):   # vc.py kiemxuat DA [video] — tự kiểm FILE đã xuất: khung, chuẩn màu, độ to, khung đen, đứng hình, thời lượng (tự chạy sau out/nhap)
    DA = os.path.abspath(os.path.expanduser(DA)); v = video if video and os.path.isabs(video) else os.path.join(DA, video) if video else sorted(glob.glob(os.path.join(DA, 'out_v*.mp4')), key=os.path.getmtime)[-1]
    J = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', v], capture_output=True, text=True).stdout); S = next(x for x in J['streams'] if x['codec_type'] == 'video'); loi = []
    if S['width'] * 16 != S['height'] * 9: loi.append(f"khung {S['width']}×{S['height']} không phải 9:16")
    if S.get('color_space') != 'bt709' or S.get('color_range') != 'tv': loi.append('thiếu nhãn chuẩn màu HD (BT.709)')
    I, tp = _do_am(v)
    if abs(I - LUFS) > 1: loi.append(f'độ to {I:.1f} LUFS, đích {LUFS}')
    if tp > -.3: loi.append(f'đỉnh âm {tp:.1f} dB dễ rè')
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', v, '-an', '-vf', 'scale=270:-2,blackdetect=d=0.08:pix_th=0.06:pic_th=0.985,freezedetect=n=-62dB:d=2.5', '-f', 'null', '-'], capture_output=True, text=True).stderr
    T = float(J['format']['duration']); loi += [f'khung đen {a}–{b} s' for a, b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', e)]
    loi += [f'hình đứng yên từ {a} s' for a in re.findall(r'freeze_start: ([\d.]+)', e) if float(a) < T - 3.2]
    print(f"KIỂM FILE {os.path.basename(v)}: {S['width']}×{S['height']} · {T:.1f} s · {I:.1f} LUFS · đỉnh {tp:.1f} dB" + (' · ✅ đạt' if not loi else '')); [print('  ⚠', x) for x in loi]; return not loi
def _gate_wm():   # cổng không kiểm watermark trôi (lớp chìm) — tránh báo nhầm "ngoài vùng an toàn" làm chặn xuất
    g = os.path.join(T_DIR, 'qc_gate.cjs')
    if not os.path.exists(g): return
    x = open(g, encoding='utf-8').read(); old = "      if (o.own === '#pip') continue;\n"
    if old in x: open(g, 'w', encoding='utf-8').write(x.replace(old, "      if (o.own === '#pip' || o.tx === WM_TEXT) continue;\n".replace('WM_TEXT', json.dumps(WM['text'])), 1))
    x = open(g, encoding='utf-8').read()   # khung người nói mới 200×250 tại x426 y650 (anh duyệt 26/11/2026: kính mờ, đáy mờ dần + chỉ vàng, LE PHONG VU vàng xước căn giữa) — cổng kiểm chữ đè theo khung mới
    y = x.replace("const P = { l: 446, t: 700, r: 626, b: 895 };", "const P = { l: 426, t: 650, r: 626, b: 900 };").replace("r: [446, 700, 626, 895]", "r: [426, 650, 626, 900]")
    if y != x: open(g, 'w', encoding='utf-8').write(y)

def out(DA, scale=None):   # scale=0.75 → bản nháp 540p (vc.py nhap DA)
    DA = os.path.abspath(os.path.expanduser(DA))
    for f in ('final_audio_base.m4a', 'final_audio.m4a'):
        if os.path.exists(os.path.join(DA, f)): os.remove(os.path.join(DA, f))
    sh(f'python3 {T_DIR}/cine_sfx.py sfx', cwd=DA, tail=1)
    sh(f'{PY()} audio {DA} --no-music', keep='LUFS|✖')
    _remix(DA)
    _layer(DA); _chot_am(DA)
    sp, dn = os.path.join(DA, 'splits.json'), os.path.join(DA, 'splits.done.json')
    s = open(sp).read() if os.path.exists(sp) else ''
    if s != (open(dn).read() if os.path.exists(dn) else None):
        subprocess.run(['rm', '-rf', os.path.join(DA, 'build', 'cut')]); open(dn, 'w').write(s)
    subprocess.Popen(f'nohup {PY()} render {DA}' + (f' --scale {scale}' if scale else '') + f' > {DA}/render.log 2>&1 &', shell=True)
    time.sleep(3); wait(DA)

def nhap(DA): out(DA, 0.75)   # bản nháp 540p: âm + render nhẹ (~9 phút)
def wait(DA):
    DA = os.path.abspath(os.path.expanduser(DA)); log = os.path.join(DA, 'render.log'); t0 = time.time()
    while time.time() - t0 < 540:
        L = open(log, encoding='utf-8', errors='replace').read() if os.path.exists(log) else ''
        m = re.search(r'✅ (\S+\.mp4)', L)
        if m:
            v = m.group(1); st = json.load(open(os.path.join(DA, 'state.json')))
            d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
            print(f"✅ {v} · {d:.2f} s (T {st['T']})" + ('' if abs(d - st['T']) < .15 else ' ⚠ LỆCH THỜI LƯỢNG'))
            kiemxuat(DA, v)
            cs = [c for c in _cuts(DA) if .3 < c < st['T'] - .3][:4]
            grid(DA, os.path.basename(v), *[f'{c + .15:.2f}' for c in cs]); return
        if re.search(r'Traceback|✖', L): print(L[-1500:]); sys.exit('✖ render lỗi')
        time.sleep(15)
    print('… chưa xong, chạy: vc.py wait DA  ·', (L.strip().splitlines() or [''])[-1][-80:])

def xem(DA, *ts):   # vc.py xem DA 14.2 42 71.9 — chụp ĐÚNG giây từ bản dựng (trước khi xuất) → qc/grid.jpg
    DA = os.path.abspath(os.path.expanduser(DA)); sh(f'{PY()} probe {DA} ' + ','.join(ts), keep='✖|⚠'); grid(DA, *ts)

def grid(DA, *a):
    from PIL import Image
    DA = os.path.abspath(os.path.expanduser(DA))
    src = next((x for x in a if x.endswith('.mp4')), None); ts = [float(x) for x in a if not x.endswith('.mp4')]
    if src:
        fs = []
        for t in ts:
            f = os.path.join(DA, 'qc', f'x_{t}.jpg'); fs.append((t, f))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', os.path.join(DA, src), '-frames:v', '1', f], check=True)
    else:
        fs = sorted((float(f.rsplit('t_', 1)[1][:-4]), f) for f in glob.glob(os.path.join(DA, 'qc', 't_*.png')))
        if ts: fs = [min(fs, key=lambda x: abs(x[0] - t)) for t in ts]
        elif len(fs) > 24: fs = [fs[round(k * (len(fs) - 1) / 23)] for k in range(24)]
    ims = [Image.open(f).convert('RGB') for _, f in fs]; w = 240; h = round(w * ims[0].height / ims[0].width); n = min(6, len(ims))
    o = Image.new('RGB', (w * n, h * ((len(ims) + n - 1) // n)))
    for k, im in enumerate(ims): o.paste(im.resize((w, h)), (w * (k % n), h * (k // n)))
    o.save(os.path.join(DA, 'qc', 'grid.jpg'), quality=85); print(f'→ Read {DA}/qc/grid.jpg ·', ' '.join(f'{t:g}' for t, _ in fs))

# ---------- phỏng vấn: ai đang nói (dò mặt + chuyển động miệng) ----------
def _voice(DA, ch, k):   # MFCC từng cụm → k cụm giọng (bỏ cụm < 1 s khi học, làm mượt lượt lẻ)
    import numpy as np; from scipy.fft import dct; from sklearn.cluster import KMeans
    sr = 16000; raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(DA, 'cut', 'cut.mp4'), '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; n, h = 400, 160; nf = 1 + (len(x) - n) // h
    S = np.abs(np.fft.rfft(np.lib.stride_tricks.as_strided(x, (nf, n), (x.strides[0] * h, x.strides[0])) * np.hamming(n), 512)) ** 2
    mel = lambda f: 2595 * np.log10(1 + f / 700); pts = 700 * (10 ** (np.linspace(mel(60), mel(7600), 42) / 2595) - 1); bins = np.floor(513 * pts / sr).astype(int)
    fb = np.zeros((40, 257))
    for i in range(40):
        p, q, r = bins[i], bins[i + 1], bins[i + 2]; fb[i, p:q] = (np.arange(p, q) - p) / max(1, q - p); fb[i, q:r] = (r - np.arange(q, r)) / max(1, r - q)
    E = S @ fb.T; mf = dct(np.log(E + 1e-9), norm='ortho')[:, 1:20]; en = np.log(E.sum(1) + 1e-9); X = []
    for c in ch:
        p, q = int(c[0]['start'] * 100), max(int(c[-1].get('end', c[-1]['start'] + .3) * 100), int(c[0]['start'] * 100) + 5)
        sg, e = mf[p:q], en[p:q]; sg = sg[e > np.percentile(e, 40)] if len(e) > 5 else sg
        X.append(np.r_[sg.mean(0), sg.std(0)])
    X = np.array(X); X = (X - X.mean(0)) / (X.std(0) + 1e-9)
    dur = np.array([c[-1].get('end', c[-1]['start'] + .3) - c[0]['start'] for c in ch]); ok = dur >= 1.0
    lab = KMeans(k, n_init=20, random_state=0).fit(X[ok] if ok.sum() >= k * 2 else X).predict(X)
    for i in range(1, len(lab) - 1):
        if lab[i - 1] == lab[i + 1] != lab[i] and dur[i] < 1.5: lab[i] = lab[i - 1]
    return lab

def speakers(DA, *a):   # vc.py speakers DA → DA/speakers.json (tự chạy trong `cut`): giọng chia lượt, hình gán mặt
    import cv2, numpy as np, itertools
    DA = os.path.abspath(os.path.expanduser(DA)); cap = cv2.VideoCapture(os.path.join(DA, 'cut', 'cut.mp4'))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30; W_, H_ = int(cap.get(3)), int(cap.get(4)); sw = 480 / W_; hs = int(H_ * sw)
    det = cv2.FaceDetectorYN.create(os.path.join(VC(), 'assets', 'models', 'face_yunet.onnx'), '', (480, hs), .7, .3, 50)
    step = max(1, round(fps / 8)); boxes, frames, k = [], [], 0
    while True:
        ok, f = cap.read()
        if not ok: break
        if k % step == 0:
            frames.append((k / fps, cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)))
            if len(frames) % 8 == 1:
                _, fc = det.detect(cv2.resize(f, (480, hs)))
                if fc is not None: boxes += [[v / sw for v in b[:4]] for b in fc if b[2] > 20]
        k += 1
    cl = []
    for bx in sorted(boxes, key=lambda b: b[0]):
        c = (bx[0] + bx[2] / 2, bx[1] + bx[3] / 2)
        for g in cl:
            if abs(g['c'][0] - c[0]) < g['w'] * .8 and abs(g['c'][1] - c[1]) < g['w'] * .8: g['b'].append(bx); g['c'] = c; break
        else: cl.append({'c': c, 'w': bx[2], 'b': [bx]})
    cl = [g for g in cl if len(g['b']) >= max(2, len(frames) // 32)]
    F = [tuple(float(np.median([b[j] for b in g['b']])) for j in range(4)) for g in sorted(cl, key=lambda g: np.median([b[0] for b in g['b']]))][:3]
    out = {'faces': [[round((x + w / 2) / W_, 3), round((y + h / 2) / H_, 3)] for x, y, w, h in F], 'seg': []}
    nm = ['trái', 'giữa', 'phải'] if len(F) == 3 else ['trái', 'phải']
    if len(F) >= 2:
        ch = _chunks(_load(DA)); lab = _voice(DA, ch, len(F))
        M = np.zeros((len(frames), len(F)))
        for t in range(1, len(frames)):
            d = cv2.absdiff(frames[t][1], frames[t - 1][1])
            for j, (x, y, w, h) in enumerate(F): M[t, j] = d[int(y):int(y + h * 1.1), int(x):int(x + w)].mean()
        M = M / (np.median(M[1:], axis=0) + 1e-6); ts = np.array([t for t, _ in frames])
        sc = np.zeros((len(F), len(F)))   # điểm cử động: cụm giọng × mặt
        for c, l in zip(ch, lab):
            m = (ts >= c[0]['start']) & (ts <= c[-1].get('end', c[-1]['start'] + .3))
            if m.sum(): sc[l] += M[m].mean(axis=0) - M[m].mean()
        pm = max(itertools.permutations(range(len(F))), key=lambda p: sum(sc[i, p[i]] for i in range(len(F))))
        for c, l in zip(ch, lab):
            s_ = [round(c[0]['start'], 2), round(c[-1].get('end', c[-1]['start'] + .3), 2), int(pm[l])]
            if out['seg'] and out['seg'][-1][2] == s_[2]: out['seg'][-1][1] = s_[1]
            else: out['seg'].append(s_)
        print(f'{len(F)} người · lượt nói theo giọng (khung nhỏ tự bám):', ' · '.join(f'{x:g}–{y:g} {nm[j]}' for x, y, j in out['seg']),
              '— soát ảnh lưới; sai người → P.speaker(giây, "trái"|"phải")')
    else: print('1 người — khung nhỏ bám mặt mặc định')
    json.dump(out, open(os.path.join(DA, 'speakers.json'), 'w'))

# ---------- ranh giới xã/phường (dữ liệu 2025: Bộ NN&MT qua vietnamese-provinces-database) ----------
import math, unicodedata
RANH = os.path.join(HOME, 'ranh_66.json')
def _plain(s): return ''.join(c for c in unicodedata.normalize('NFD', s.replace('đ', 'd').replace('Đ', 'D')) if unicodedata.category(c) != 'Mn').lower().strip()
def _rdp(P, eps):
    if len(P) < 4: return P
    if P[0] == P[-1]:
        k = max(range(len(P)), key=lambda n: math.dist(P[0], P[n])); return _rdp(P[:k + 1], eps) + _rdp(P[k:], eps)[1:]
    keep = [0, len(P) - 1]; st = [(0, len(P) - 1)]
    while st:
        i, j = st.pop(); (x1, y1), (x2, y2) = P[i], P[j]; dx, dy = x2 - x1, y2 - y1; n = math.hypot(dx, dy) or 1e-12; bi, bd = 0, 0
        for k in range(i + 1, j):
            d = abs(dy * (P[k][0] - x1) - dx * (P[k][1] - y1)) / n
            if d > bd: bi, bd = k, d
        if bd > eps: keep.append(bi); st += [(i, bi), (bi, j)]
    return [P[k] for k in sorted(set(keep))]
def _rings(geom, eps):
    polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    return [[[round(x, 5), round(y, 5)] for x, y in _rdp(p[0], eps)] for p in polys if len(p[0]) > 3]
def _ranh_data():
    if os.path.exists(RANH): return json.load(open(RANH, encoding='utf-8'))
    repo = os.path.join(HOME, 'vpd'); base = os.path.join(repo, 'json', 'geojson', '66_dak_lak')
    if not os.path.isdir(os.path.join(repo, '.git')):
        sh(f'GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 --filter=blob:none --sparse https://github.com/ThangLeQuoc/vietnamese-provinces-database {repo}')
    sh(f'git -C {repo} sparse-checkout set json/geojson/66_dak_lak')
    pv = json.load(open(os.path.join(base, '66_dak_lak.geojson'), encoding='utf-8'))['features'][0]
    D = {'tinh': _rings(pv['geometry'], .004), 'xa': {}}
    for f in sorted(glob.glob(os.path.join(base, 'wards', '*.geojson'))):
        ft = json.load(open(f, encoding='utf-8'))['features'][0]; pr = ft['properties']
        D['xa'][pr['codeName']] = {'ten': pr['name'], 'full': pr['fullName'], 'km2': pr.get('areaKm2'), 'r': _rings(ft['geometry'], .0005)}
    json.dump(D, open(RANH, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return D
def ranh_tra(*q):   # vc.py ranh [tên…] → tải dữ liệu (lần đầu ~1–2 phút) + tra tên đúng
    D = _ranh_data()['xa']
    if not q: print(' · '.join(f"{v['full']}" for v in D.values())); return
    for s in q:
        m = [v['full'] for k, v in D.items() if _plain(s) in (_plain(v['ten']), _plain(v['full']), k.replace('_', ' '))] or \
            [v['full'] for k, v in D.items() if _plain(s) in _plain(v['full'])]
        print(f'{s} → ' + (' | '.join(m) if m else 'KHÔNG CÓ (xem: vc.py ranh)'))
TINH_ALIAS = ('dak lak', 'tinh dak lak', 'tinh', 'ca tinh', 'toan tinh')
VUNG = {}   # vùng tự khai báo (khu kinh tế, khu quy hoạch…) dùng như 1 xã trong P.sat — P.vung(...)
S3D_PAR = max(1, min(3, os.cpu_count() or 1)); S3D_Q = []
DIAHINH = {'ex': 3.0, 'bong': .7, 'nghieng': 50}
PHONG = {'k': 'qh'}   # PHONG CÁCH DUY NHẤT từ 17/12/2026: 'qh' = phim quy hoạch (anh Vũ duyệt video Buôn Đôn) · 'cu' = kiểu đỏ/tường vàng trước đó
VIEN_CU = {'tuong': .1, 'bong': 8, 'sau': 1, 'toi': 0, 'do': 1, 'chay': 0, 'huong': None, 'qh': 0}
VIEN = {'tuong': 0, 'bong': 6, 'sau': 1, 'toi': .42, 'do': 0, 'chay': 3.6, 'huong': None, 'qh': 1}   # anh chọn C 03/12/2026: tường sáng vàng 3D mọc dần theo nét vẽ + bóng đổ nổi khối   # kiểu viền ranh: tuong = bức tường sáng vàng dựng từ ranh (tỉ lệ cao/đường chéo vùng), bong = bóng đổ đen mềm dưới viền (độ rộng px)
def phong(k='qh'):   # P.phong('cu') đầu scenes.py — dùng lại kiểu cũ cho 1 video (nền đỏ, ranh phủ đỏ + tường vàng, chữ vàng giữa vùng)
    PHONG['k'] = k; VIEN.update(VIEN_CU if k == 'cu' else {**VIEN_CU, 'tuong': 0, 'bong': 6, 'toi': .42, 'do': 0, 'chay': 3.6, 'qh': 1}); nen('do' if k == 'cu' else 'vetinh')
def ranh(tuong=None, bong=None, sau=None, toi=None, do=None, chay=None, huong=None):   # 16/12/2026: toi=0–1 làm tối ngoài ranh · do=0–1 độ phủ đỏ trong ranh · chay=giây/vòng → vệt sáng vàng kim chạy liên tục quanh ranh (dùng kèm tuong=0) · huong=độ: hướng nhìn của camera (0 = Bắc ở trên, 90 = Đông ở trên)
    for k_, v_ in (('toi', toi), ('do', do), ('chay', chay), ('huong', huong)):
        if v_ is not None: VIEN[k_] = v_
    if sau is not None: VIEN['sau'] = sau
    if tuong is not None: VIEN['tuong'] = tuong
    if bong is not None: VIEN['bong'] = bong   # anh 03/12/2026: địa hình 3D rõ cao độ — ex = phóng đại độ cao, bong = bóng đổ sườn núi 0–1, nghieng = độ nghiêng camera cuối (89 - x độ)
def diahinh(ex=None, bong=None, nghieng=None):   # P.diahinh(ex=, bong=, nghieng=) đổi cho 1 video
    for k, v in (('ex', ex), ('bong', bong), ('nghieng', nghieng)):
        if v is not None: DIAHINH[k] = v
def _s3d_html(): return S3D_HTML.replace('__RANH__', json.dumps(VIEN)).replace('__EX__', str(DIAHINH['ex'])).replace('__BONG__', str(DIAHINH['bong'])).replace('__NGHIENG__', str(DIAHINH['nghieng']))
def _tpl_v():   # khoá bộ đệm bản đồ tự đổi khi mẫu dựng 3D đổi — không cần tăng số phiên bản tay (03/12/2026)
    import hashlib; return 't' + hashlib.md5((_s3d_html() + S3D_MJS + SUB_SM).encode()).hexdigest()[:8]
def _s3d_run(jd, N):
    while len([p for p, _ in S3D_Q if p.poll() is None]) >= S3D_PAR: time.sleep(.5)
    S3D_Q.append((subprocess.Popen(['node', os.path.join(T_DIR, 's3d.mjs'), jd, str(N)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), jd))
def _s3d_wait():
    for p, jd in S3D_Q:
        o = p.communicate()[0] or ''
        if not os.path.exists(os.path.join(jd, 'done')): sys.exit('✖ dựng bản đồ 3D lỗi: ' + o[-600:])
    S3D_Q.clear()
def mo_biendong(where, ten, sub='ĐẮK LẮK', km=None, dur=2.78):   # P.mo_biendong('Hòa Hiệp'|'kdtnth'|(lon,lat), 'KĐT NAM TUY HÒA') — mở đầu bản đồ lớn Biển Đông (Hoàng Sa, Trường Sa) zoom vào đích, 0 → dur (anh 01–03/12/2026)
    if isinstance(where, (tuple, list)): lon, lat = where; ext = 3
    else:
        D = _dtinh(); r = max(D[_pick(D, where)]['r'], key=len); xs = [p[0] for p in r]; ys = [p[1] for p in r]
        lon, lat = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; ext = max((max(xs) - min(xs)) * 108, (max(ys) - min(ys)) * 111)
    km = km or max(6, min(40, ext * 2.4)); out = os.path.join(DA_, 'intro')
    prm = dict(MB_LON=f'{lon:.5f}', MB_LAT=f'{lat:.5f}', MB_KM=f'{km:.2f}', MB_TEN=ten, MB_SUB=sub)
    pf = os.path.join(out, 'params.json')
    if not (os.path.exists(os.path.join(out, 'done')) and os.path.exists(pf) and json.load(open(pf)) == prm):
        shutil.rmtree(out, ignore_errors=True); print(f'  … dựng mở đầu Biển Đông → {ten}')
        subprocess.run([sys.executable, '-I', os.path.join(T_DIR, 'mo_biendong.py'), out], env={**os.environ, **prm}, check=True)
        json.dump(prm, open(pf, 'w'))
    n = int(open(os.path.join(out, 'done')).read())
    h = ('<div class="vc" id="intro0" style="left:0;top:0;width:720px;height:1280px;z-index:9;overflow:hidden;background:#0b1016">'
         '<img class="s3" data-seq="../intro/%04d.jpg" data-f="0" src="../intro/0000.jpg" style="position:absolute;left:0;top:0;width:720px;height:1280px"/></div>')
    j = ["tl.set('#intro0',{autoAlpha:1},0);",
         "(function(){var o={f:0},el=document.querySelector('#intro0 .s3');tl.fromTo(o,{f:0},{f:%d,duration:%.3f,ease:'none',onUpdate:function(){el.dataset.f=Math.round(o.f)}},0);})();" % (n - 1, (n - 1) / 30),
         "tl.to('#intro0',{autoAlpha:0,duration:.08},%.2f);" % (dur - .08)]
    V.full((h, j, [])); V.L_full(0, dur, 'SAT')
    if (0, dur) in V.PIPS: V.PIPS.remove((0, dur))
    import cine
    for t, k in ((.05, 'heart'), (.2, 'riser'), (dur - .23, 'whoosh'), (dur + .02, 'sub')): cine.sfx(t, k)
def vung(key, ten, rings, full=None, km2=None):   # P.vung('kktnpy', 'KKT Nam Phú Yên', [ring (lon,lat)…]) rồi P.sat(a, b, 'kktnpy', …)
    VUNG[key] = {'ten': ten, 'full': full or ten, 'km2': km2, 'r': rings}
def _dtinh():   # các xã/phường + ranh giới CẢ TỈNH Đắk Lắk (sau sáp nhập 2025, gồm Phú Yên cũ) dưới khoá '__tinh'
    R_ = _ranh_data(); D = dict(R_['xa']); D['__tinh'] = {'ten': 'Đắk Lắk', 'full': 'Đắk Lắk', 'km2': None, 'r': R_['tinh']}; D.update(VUNG); return D
def _pick(D, s):
    if '__tinh' in D and _plain(s) in TINH_ALIAS: return '__tinh'
    for k, v in D.items():
        if _plain(s) in (_plain(v['ten']), _plain(v['full']), k.replace('_', ' ')): return k
    sys.exit(f'✖ không có xã/phường "{s}" — tra: vc.py ranh {s}')
def _tiles(z, x0, y0, x1, y1):   # ảnh vệ tinh GOOGLE MAPS (anh chốt 26/11/2026; Bing chỉ dự phòng khi Google lỗi; cache ~/.vucut/tiles_g) → PIL mosaic từ pixel (x0,y0) tới (x1,y1) ở zoom z
    from PIL import Image; from concurrent.futures import ThreadPoolExecutor
    cd = os.path.join(HOME, 'tiles_g'); os.makedirs(cd, exist_ok=True); tx = range(int(x0 // 256), int(x1 // 256) + 1); ty = range(int(y0 // 256), int(y1 // 256) + 1)
    def qk(x, y): return ''.join(str((((x >> i) & 1) | (((y >> i) & 1) << 1))) for i in range(z - 1, -1, -1))
    def get(xy):
        x, y = xy; f = os.path.join(cd, f'{z}_{x}_{y}.jpg')
        if not os.path.exists(f) or os.path.getsize(f) < 1000:
            subprocess.run(['curl', '-s', '--max-time', '20', '-A', 'Mozilla/5.0', '-o', f, f'https://mt{(x + y) % 4}.google.com/vt/lyrs=s&hl=vi&x={x}&y={y}&z={z}'])
            if not os.path.exists(f) or os.path.getsize(f) < 1000:   # Google lỗi → Bing dự phòng
                subprocess.run(['curl', '-s', '--max-time', '20', '-o', f, f'https://ecn.t{(x + y) % 4}.tiles.virtualearth.net/tiles/a{qk(x, y)}.jpeg?g=1'])
        return xy, f
    with ThreadPoolExecutor(12) as ex: fs = list(ex.map(get, [(x, y) for x in tx for y in ty]))
    for xy, f in fs:   # tải lại ô hỏng (mép đen)
        if not os.path.exists(f) or os.path.getsize(f) < 1000: os.path.exists(f) and os.remove(f); get(xy)
        if os.path.exists(f) and os.path.getsize(f) < 1000:
            try: Image.open(f).verify()
            except Exception: os.remove(f)
    im = Image.new('RGB', (len(tx) * 256, len(ty) * 256))
    def parent(x, y):   # 01/12: ô thiếu (biển xa ở zoom cao) → lấy ô cha zoom thấp hơn cắt + phóng (trước để đen → mép đen trên bản đồ)
        for d in range(1, 7):
            zp = z - d; xp, yp = x >> d, y >> d; fp = os.path.join(cd, f'{zp}_{xp}_{yp}.jpg')
            if not os.path.exists(fp) or os.path.getsize(fp) < 100:
                subprocess.run(['curl', '-s', '--max-time', '20', '-A', 'Mozilla/5.0', '-o', fp, f'https://mt{(xp + yp) % 4}.google.com/vt/lyrs=s&hl=vi&x={xp}&y={yp}&z={zp}'])
            try:
                P_ = Image.open(fp).convert('RGB'); k = 256 >> d; ox, oy = (x - (xp << d)) * k, (y - (yp << d)) * k
                return P_.crop((ox, oy, ox + k, oy + k)).resize((256, 256), Image.BICUBIC)
            except Exception: continue
        return None
    for (x, y), f in fs:
        try: t_ = Image.open(f).convert('RGB')
        except Exception: t_ = parent(x, y)
        if t_ is not None: im.paste(t_, ((x - tx[0]) * 256, (y - ty[0]) * 256))
    return im.crop((int(x0 - tx[0] * 256), int(y0 - ty[0] * 256), int(x1 - tx[0] * 256), int(y1 - ty[0] * 256)))
def _wm(lon, lat, z):   # Web Mercator → pixel
    n = 256 * 2 ** z; s = math.sin(math.radians(lat)); return (lon + 180) / 360 * n, (.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n
def _sfx_ranh(path, d=1.0):   # "vút" quét 0.1 s (0.9→14.6 kHz) + lấp lánh 4 nốt cao rung ~37 Hz trong lúc viền vẽ (đo từ video mẫu)
    import numpy as np, wave; sr = 48000
    t = np.arange(int(sr * .1)) / sr; f = 900 * (14600 / 900) ** (t / .1); sw = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.sin(np.pi * t / .1) ** .5
    t2 = np.arange(int(sr * d)) / sr; P = [(5286, -18.4), (7048, 0), (9984, -3.9), (10573, -26.7), (11160, -21.6), (11747, -3.6), (13509, -6.1)]
    sh = sum(10 ** (g / 20) * np.sin(2 * np.pi * fr * t2 + k) for k, (fr, g) in enumerate(P)) * (.25 + .75 * (.5 + .5 * np.cos(2 * np.pi * 36.7 * t2)))
    env = np.minimum(1, t2 / .01) * np.minimum(1, (d - t2) / .04); sh *= env
    x = np.concatenate([sw / np.abs(sw).max() * .8, sh / np.abs(sh).max()]); x = x / np.abs(x).max() * .89
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()

def _sfx_count(path, d=1.2, n=26):   # tiếng đếm số: n tiếng tách cơ khí đặt theo đều giá trị của đường expo.out (dày lúc đầu, thưa dần) + chốt "ting" sáng + đệm trầm
    import numpy as np, wave; sr = 48000; rng = np.random.default_rng(7); L = int(sr * (d + 1.1)); x = np.zeros(L)
    ts = [-d / 10 * math.log2(1 - k / (n + 1)) for k in range(1, n + 1)]
    for k, t in enumerate(ts):
        m = np.arange(int(sr * .018)) / sr; f = 2600 + 1400 * k / n
        c = (np.sin(2 * np.pi * f * m) * .6 + rng.standard_normal(len(m)) * .4) * np.exp(-m * 380)
        a = int(t * sr); x[a:a + len(c)] += c * (.55 + .25 * k / n)
    te = min(d, ts[-1] + .06); m = np.arange(int(sr * 1.0)) / sr
    bell = sum(g * np.sin(2 * np.pi * f * m) * np.exp(-m * dk) for f, g, dk in [(1568, 1, 4.5), (2352, .55, 6), (3136, .35, 8), (4704, .18, 11)])
    th = np.sin(2 * np.pi * np.cumsum(90 + 60 * np.exp(-m * 40)) / sr) * np.exp(-m * 14) * .9
    a = int(te * sr); seg = (bell * .7 + th)[:L - a]; x[a:a + len(seg)] += seg
    x = x / np.abs(x).max() * .89
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()

# ---------- địa điểm & tuyến đường (OSRM đi theo đường thật · Nominatim tra tên) ----------
GEO = os.path.join(HOME, 'geo.json')
def _geo_cache():
    return json.load(open(GEO, encoding='utf-8')) if os.path.exists(GEO) else {}
def _geo_save(c): json.dump(c, open(GEO, 'w', encoding='utf-8'), ensure_ascii=False)
def _pt(p):   # (lon,lat) | khoá điểm có sẵn ('buonmathuot'…) | tên xã/phường | tên địa điểm (tra Nominatim)
    if isinstance(p, (list, tuple)): return float(p[0]), float(p[1])
    pts = json.load(open(os.path.join(VC(), 'assets', 'daklak', 'daklak.json'), encoding='utf-8'))['pts']
    if p in pts: return tuple(pts[p]['lonlat'])
    D = _ranh_data()['xa']
    for k, v in D.items():
        if _plain(p) in (_plain(v['ten']), _plain(v['full'])):
            r = max(v['r'], key=len); return sum(x for x, _ in r) / len(r), sum(y for _, y in r) / len(r)
    c = _geo_cache(); key = 'n:' + _plain(p)
    if key not in c:
        import urllib.parse
        q = urllib.parse.quote(p + ', Đắk Lắk, Việt Nam')
        r = subprocess.run(['curl', '-s', '--max-time', '20', '-A', 'vucut/1.0', f'https://nominatim.openstreetmap.org/search?q={q}&format=json&limit=1'], capture_output=True, text=True).stdout
        js = json.loads(r or '[]')
        if not js: sys.exit(f'✖ không tìm thấy địa điểm "{p}" — đưa (lon, lat)')
        c[key] = [float(js[0]['lon']), float(js[0]['lat'])]; _geo_save(c)
    return tuple(c[key])
def _road(wps):   # tuyến theo đường thật qua các điểm · {'line': [(lon, lat)…]} = vẽ đúng hình học cho sẵn (vd cao tốc lấy từ OSM)
    if isinstance(wps, dict): return [list(p) for p in wps['line']]
    P = [_pt(w) for w in wps]; c = _geo_cache(); key = 'r:' + ';'.join(f'{x:.4f},{y:.4f}' for x, y in P)
    if key not in c:
        r = subprocess.run(['curl', '-s', '--max-time', '30', 'https://router.project-osrm.org/route/v1/driving/' + ';'.join(f'{x},{y}' for x, y in P) + '?overview=full&geometries=geojson'], capture_output=True, text=True).stdout
        try: g = json.loads(r)['routes'][0]['geometry']['coordinates']
        except Exception: g = [list(p) for p in P]
        c[key] = [[round(x, 5), round(y, 5)] for x, y in _rdp([tuple(p) for p in g], .0002)]; _geo_save(c)
    return c[key]

def map_ranh(i, a, b, names=(), t_draw=None, label='', sub='', km2=False, routes=(), pins=(), center=None, km=6, d3=True, areas=(), border=(), focus=None, t_focus=None, rise=None, focus_sub='', fit=None, orbit=None, fade=None, dash=(), phanvung=(), nho=None, tieude=True, so=None, sang=None, kyhieu=True):
    """bản đồ vệ tinh: fit=(rộng, cao) khung vừa (mặc định 640×520; to nhất ≈ (700, 580)) · zoom từ xa vào · xã/phường (names) viền vàng tự vẽ + vệt trắng chạy · tuyến đường (routes) xanh sáng tự vẽ · ghim (pins)
    routes=[('QUỐC LỘ 14', ['buonmathuot', 'Ea Kao'], t)] · pins=[('SÂN BAY', 'sanbaybmt', t)] · center=(điểm) km= bán kính khi không có xã"""
    D = _dtinh(); names = [names] if isinstance(names, str) else list(names); ks = [_pick(D, s) for s in names]
    t_draw = max(a + (.12 if VIEN['chay'] else .3 if a < .1 else 1.2), a + .35 if t_draw is None else t_draw)   # bản đồ mở đầu video: cho vẽ ranh sớm (15/12/2026)
    DR = 1.0
    RT = [(lb, _road(w), (t if t is not None else t_draw + .3 + .4 * n)) for n, (lb, w, *t_) in enumerate(routes) for t in [t_[0] if t_ else None]]
    PN = [(lb, _pt(p), (t_[0] if t_ else t_draw + .5 + .3 * n)) for n, (lb, p, *t_) in enumerate(pins)]
    if km2 and len(ks) == 1 and D[ks[0]].get('km2'): sub = sub or f"{D[ks[0]]['km2']:g} km²"
    RTO = [({'lp': list(_pt(w['lab_at'])) if w.get('lab_at') else None, 'gold': bool(w.get('gold')), 'nofit': bool(w.get('nofit'))} if isinstance(w, dict) else {'lp': None, 'gold': False, 'nofit': False}) for _, w, *_ in routes]   # nofit=True: tuyến kéo dài ra ngoài khung, không tính khi căn camera   # lab_at=(lon,lat) chỗ đặt thẻ · gold=nhánh nút giao vàng, không thẻ
    return _sat3d(i, a, b, D, ks, t_draw, label, sub, RT, PN, center, km, [((lb, (p if (isinstance(p, tuple) and p and p[0] == 'scr') else _pt(p)), _pt(q[0])) if q else (lb, (p if (isinstance(p, tuple) and p and p[0] == 'scr') else _pt(p)))) for lb, p, *q in areas], [_pick(D, x) for x in ([border] if isinstance(border, str) else border)], RTO=RTO,
                          FK=_pick(D, focus) if focus else None, TF=t_focus, RISE=rise, FSUB=focus_sub, FIT=fit, ORB=orbit, FADE=fade, DASH=[_pick(D, x) for x in ([dash] if isinstance(dash, str) else dash)], PV=phanvung, NHO=nho, TDE=tieude, SO=so, SANG=sang, KH=kyhieu)

# ---------- BẢN ĐỒ VỆ TINH 3D (P.sat(..., d3=True)) — anh duyệt mẫu Liên Sơn Lắk 26/11/2026 · 28/11: vùng to hơn (khung vừa 640×520, trước 570×470) ----------
# Ảnh Google + độ cao AWS Terrain (phóng ×1.8) dựng bằng three.js → chuỗi khung DA/s3d/<mã>/NNNN.jpg (đệm theo mã, build lại không dựng lại)
# → trình dựng (preview.mjs đã vá ở setup) lắp khung theo giây qua <img data-seq>. Mọi bản đồ đều 3D (bản 2D đã bỏ 27/11/2026); d3= chỉ giữ cho tương thích.
def _phuve():
    for d in (os.path.join(HOME, 'repo'), os.path.dirname(os.path.abspath(__file__))):
        if os.path.exists(os.path.join(d, 'phuve.js')): return open(os.path.join(d, 'phuve.js'), encoding='utf-8').read()
    raise SystemExit('✖ thiếu phuve.js — chạy lại lệnh Cài')
S3D_HTML = r"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:LPV;src:url(LPV.ttf)}@font-face{font-family:BVN;src:url(BVN.ttf)}.pq{border-color:rgba(255,255,255,.85)!important;color:#fff!important}.arq{font:800 21px BVN,sans-serif;letter-spacing:.3px!important;font-size:21px!important;color:#fff;background:rgba(12,11,10,.86);border:2.5px solid var(--c,#FFC45C);border-radius:10px;padding:6px 14px 7px;box-shadow:0 5px 14px rgba(0,0,0,.6)}html,body{margin:0;width:720px;height:1280px;overflow:hidden;background:#0b1016}canvas{position:absolute;left:0;top:0}
#vig{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 45%,rgba(0,0,0,0) 45%,rgba(0,0,0,.55) 100%),linear-gradient(180deg,rgba(0,0,0,.5) 0%,rgba(0,0,0,0) 18%,rgba(0,0,0,0) 70%,rgba(0,0,0,.6) 100%)}
#lab{position:absolute;left:0;top:0;text-align:center;opacity:0;white-space:nowrap}
#lab .n,#lab .k,#lab .s,.foil{font-family:LPV,serif;font-style:italic;letter-spacing:1px;background:linear-gradient(100deg,#7a5a24 0%,#c9a25a 14%,#f6e2a2 24%,#fff6d6 28%,#d9b468 38%,#8c6a2c 52%,#e8c983 64%,#fff1c2 70%,#b88f45 82%,#6e5020 100%);background-size:240% 100%;background-position:100% 0;-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;padding:.22em .06em .26em;margin:-.22em -.06em -.26em;filter:drop-shadow(0 1.5px 0 rgba(70,48,12,.95)) drop-shadow(0 8px 18px rgba(0,0,0,.7))}
#lab .k{letter-spacing:4px}#lab .k:empty,#lab .s:empty{display:none}
</style></head><body><div id="vig"></div><div id="lab"><div class="k" id="kk"></div><div class="n" id="nm"></div><div class="s" id="ss"></div></div>
<script type="importmap">{"imports":{"three":"./node_modules/three/build/three.module.js","three/addons/":"./node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';import {Line2} from 'three/addons/lines/Line2.js';import {LineGeometry} from 'three/addons/lines/LineGeometry.js';import {LineMaterial} from 'three/addons/lines/LineMaterial.js';
const D=await (await fetch('data.json')).json();const nm=document.getElementById('nm');nm.textContent=D.name;nm.style.fontSize=Math.min(58,600/(D.name.length*.62))+'px';
document.getElementById('kk').textContent=D.kicker;{const ss=document.getElementById('ss');if(D.sub&&D.sub[0]==='*'){ss.classList.add('sm');ss.textContent=D.sub}else ss.textContent=D.sub}
const RANH=__RANH__;const W=720,H=1280,S=D.size/1000,G=D.G,EX=__EX__,BONG=__BONG__,emin=D.emin;
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H);r.setPixelRatio(devicePixelRatio);document.body.prepend(r.domElement);r.outputColorSpace=THREE.SRGBColorSpace;
const sc=new THREE.Scene();sc.background=new THREE.Color(0x0b1016);sc.fog=new THREE.Fog(0x0b1016,60,140);const cam=new THREE.PerspectiveCamera(38,W/H,S*.001,S*10);
function mkH(E,G){return (u,v)=>{const x=Math.min(G-1.001,Math.max(0,u*(G-1))),y=Math.min(G-1.001,Math.max(0,v*(G-1)));const i=Math.floor(x),j=Math.floor(y),fx=x-i,fy=y-j,e=(a,b)=>Math.max(emin,E[b*G+a]);
 return ((e(i,j)*(1-fx)+e(i+1,j)*fx)*(1-fy)+(e(i,j+1)*(1-fx)+e(i+1,j+1)*fx)*fy-emin)/1000*EX}}
const hAt=mkH(D.elev,G),h2=mkH(D.elev2,D.G2);
function plane(Sz,Gn,hf,dz){const g=new THREE.PlaneGeometry(Sz,Sz,Gn-1,Gn-1);g.rotateX(-Math.PI/2);const p=g.attributes.position;const sh=new Float32Array(p.count);const du=1/(Gn-1),Lx=-.5,Ly=.62,Lz=-.6,Ln=Math.hypot(Lx,Ly,Lz);for(let k=0;k<p.count;k++){const u=p.getX(k)/Sz+.5,v=p.getZ(k)/Sz+.5;p.setY(k,hf(u,v)+dz);const dx=(hf(u+du,v)-hf(u-du,v))/(2*du*Sz),dz_=(hf(u,v+du)-hf(u,v-du))/(2*du*Sz);const nl=Math.hypot(dx,1,dz_);const l=(-dx*Lx+Ly-dz_*Lz)/(nl*Ln)/(Ly/Ln);sh[k]=Math.min(1.35,Math.max(.45,1+BONG*(l-1)))}g.setAttribute('sh',new THREE.BufferAttribute(sh,1));return g}   // bóng đổ địa hình (hillshade) — anh 03/12/2026
const L=new THREE.TextureLoader();const ld=async f=>{const t=await L.loadAsync(f);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
const VS=`varying vec2 vUv;attribute float sh;varying float vSh;
#include <fog_pars_vertex>
void main(){vUv=uv;vSh=sh;vec4 mvPosition=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mvPosition;
#include <fog_vertex>
}`;
const U={vung:{value:await (async()=>{if(!(D.zones||[]).length)return new THREE.DataTexture(new Uint8Array(4),1,1);const g=await Promise.all([0,1,2,3].map(k=>D.zones.some(z=>z.c===k)?new Promise(o=>{const i=new Image();i.onload=()=>o(i);i.src='vung'+k+'.png'}):null));const c=document.createElement('canvas');c.width=c.height=2048;const x=c.getContext('2d',{willReadFrequently:true});const A=new Uint8Array(2048*2048*4);for(let k=0;k<4;k++)if(g[k]){x.clearRect(0,0,2048,2048);x.drawImage(g[k],0,0);const p=x.getImageData(0,0,2048,2048).data;for(let n=0;n<2048*2048;n++){const r=2047-(n>>11);A[(r*2048+(n&2047))*4+k]=p[n*4]}}const t=new THREE.DataTexture(A,2048,2048,THREE.RGBAFormat);t.magFilter=t.minFilter=THREE.LinearFilter;t.needsUpdate=true;return t})()},vt:{value:new THREE.Vector4()},vf:{value:new THREE.Vector4(1,1,1,1)},soq:{value:new THREE.Vector3(0,0,1)},qh:{value:RANH.qh||0},toi:{value:RANH.toi||0},phu:{value:RANH.do??1},tex:{value:await ld('sat.jpg')},mask:{value:await L.loadAsync('mask.png')},mask2:{value:await L.loadAsync(D.frings&&D.frings.length?'mask2.png':'mask.png')},sw:{value:1},dim:{value:0},fogColor:{value:sc.fog.color},fogNear:{value:1},fogFar:{value:2}};
const mat=new THREE.ShaderMaterial({uniforms:U,fog:true,transparent:true,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-4,vertexShader:VS,fragmentShader:`const ivec4 ORD=ivec4(${[0,1,2,3].map(k=>[k,Math.min(...(D.zones||[]).filter(z=>z.c===k).map(z=>z.td),999)]).sort((a,b)=>a[1]-b[1]).map(q=>q[0]).join(',')});uniform sampler2D tex,mask,mask2;uniform sampler2D vung;uniform vec4 vt,vf;uniform vec3 soq;uniform float qh;uniform float dim,sw,toi,phu;varying vec2 vUv;varying float vSh;
#include <fog_pars_fragment>
void main(){vec3 c=texture2D(tex,vUv).rgb*vSh;float m=mix(texture2D(mask2,vUv).r,texture2D(mask,vUv).r,sw);c=mix(c,c*vec3(1.,.48,.42)+vec3(.17,.0,.0),m*dim*.58*phu);{float o=(1.-m)*dim*toi;c=mix(c,vec3(dot(c,vec3(.3,.59,.11)))*vec3(.82,.92,1.08),o*.45)*(1.-o*.72);c*=1.+m*dim*toi*.7;}if(qh>.5){c=mix(c,c*vec3(.86,1.16,.80)+vec3(.0,.018,.0),m*dim*.75);vec4 z0=texture2D(vung,vUv);float lu=dot(c,vec3(.3,.59,.11));mat4 K_=mat4(vec4(.98,.16,.05,0.),vec4(1.,.56,.03,0.),vec4(.10,.80,.20,0.),vec4(.07,.42,1.,0.));float oc=0.;for(int n=0;n<4;n++){int k=n==0?ORD.x:n==1?ORD.y:n==2?ORD.z:ORD.w;float q=k==0?z0.r:k==1?z0.g:k==2?z0.b:z0.a;float v=k==0?vt.x:k==1?vt.y:k==2?vt.z:vt.w;float f=k==0?vf.x:k==1?vf.y:k==2?vf.z:vf.w;vec3 C=k==0?K_[0].rgb:k==1?K_[1].rgb:k==2?K_[2].rgb:K_[3].rgb;c=mix(c,C*(.018+2.1*lu),q*v*mix(.46,.66,f));float ed=4.*q*(1.-q)*(1.-oc);oc=max(oc,smoothstep(.2,.6,4.*q*(1.-q))*v);c=mix(c,C*.9+vec3(.06),smoothstep(.25,.8,ed)*v*mix(.55,1.,f));}if(soq.x>0.){float y=(vUv.y-soq.y)/max(.0001,soq.z-soq.y);float in_=m*smoothstep(0.,.02,soq.x*1.03-y);c=mix(c,vec3(1.,.66,.16)*(.02+2.*lu),in_*.42);c+=vec3(1.,.72,.25)*m*exp(-pow((y-soq.x*1.03)*38.,2.))*.55*step(soq.x,.995);}}
vec2 e=min(vUv,1.-vUv);gl_FragColor=vec4(c,smoothstep(0.,.12,min(e.x,e.y)));
#include <colorspace_fragment>
#include <fog_fragment>
}`});const md=new THREE.Mesh(plane(S,G,hAt,0),mat);md.renderOrder=2;sc.add(md);
const S2=D.size2/1000;const UW={toi:{value:RANH.toi||0},tex:{value:await ld('satw.jpg')},dim:{value:0},fogColor:{value:sc.fog.color},fogNear:{value:1},fogFar:{value:2}};
const matw=new THREE.ShaderMaterial({uniforms:UW,fog:true,vertexShader:VS,fragmentShader:`uniform sampler2D tex;uniform float dim,toi;varying vec2 vUv;varying float vSh;
#include <fog_pars_fragment>
void main(){vec3 c=texture2D(tex,vUv).rgb*vSh;float o=dim*toi;c=mix(c,vec3(dot(c,vec3(.3,.59,.11)))*vec3(.82,.92,1.08),o*.45)*(1.-o*.72);gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
#include <fog_fragment>
}`});const mw=new THREE.Mesh(plane(S2,D.G2,(u,v)=>h2(u,v),-S*.0037),matw);mw.renderOrder=1;sc.add(mw);
const lines=[];let NS=0;for(const[ri,R]of D.rings.entries()){const RD=(D.rdash||[])[ri];const pts=[];{const Q=[...R,R[0]];const cl=[0];for(let k=1;k<Q.length;k++)cl.push(cl[k-1]+Math.hypot(Q[k][0]-Q[k-1][0],Q[k][1]-Q[k-1][1]));const L=cl[cl.length-1],NN=Math.max(240,Math.min(900,Q.length*6));let j=0;for(let k=0;k<=NN;k++){const s_=L*k/NN;while(j<Q.length-2&&cl[j+1]<s_)j++;const f=(s_-cl[j])/Math.max(1e-12,cl[j+1]-cl[j]);const a=Q[j][0]+(Q[j+1][0]-Q[j][0])*f,b=Q[j][1]+(Q[j+1][1]-Q[j][1])*f;pts.push((a-.5)*S,hAt(a,b)+S*.0013,(b-.5)*S)}}
 const mk=(w,col,op)=>{const lg=new LineGeometry();lg.setPositions(pts);const lm=new LineMaterial({color:col,linewidth:w,transparent:true,opacity:op,depthTest:false});lm.resolution.set(W,H);const l=new Line2(lg,lm);l.renderOrder=5;sc.add(l);return l};
 const n=pts.length/3-1;const core=mk(5,0xffffff,1);{const cols=[];let acc=0;for(let k=0;k<pts.length/3;k++){if(k)acc+=Math.hypot(pts[3*k]-pts[3*k-3],pts[3*k+2]-pts[3*k-1]);const f=.5+.5*Math.sin(acc/(S*.025));const c0=[.50,.35,.13],c1=[1,.93,.70];cols.push(c0[0]+(c1[0]-c0[0])*f,c0[1]+(c1[1]-c0[1])*f,c0[2]+(c1[2]-c0[2])*f)}core.geometry.setColors(cols);core.material.vertexColors=true;core.material.needsUpdate=true}
 if(RD){core.material.dashed=true;core.material.dashSize=S*.0007;core.material.gapSize=S*.0005;core.computeLineDistances();core.material.linewidth=3.2;core.renderOrder=8;core.material.needsUpdate=true}
 let shd=null;if(RANH.bong){shd=mk(RANH.bong,0x000000,.55);shd.renderOrder=3}
 let wall=null;if(RANH.tuong&&!RD){let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let k=0;k<pts.length;k+=3){x0=Math.min(x0,pts[k]);x1=Math.max(x1,pts[k]);z0=Math.min(z0,pts[k+2]);z1=Math.max(z1,pts[k+2])}const Hw=Math.hypot(x1-x0,z1-z0)*RANH.tuong;const P=[],A=[],SI=[];const nseg=pts.length/3-1;for(let k=0;k+3<pts.length;k+=3){const a=[pts[k],pts[k+1],pts[k+2]],b=[pts[k+3],pts[k+4],pts[k+5]];const sa=k/3/nseg,sb=(k/3+1)/nseg;P.push(...a,...b,...a,...b,...b,...a);A.push(0,0,1,0,1,1);SI.push(sa,sb,sa,sb,sb,sa)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('aa',new THREE.Float32BufferAttribute(A,1));g.setAttribute('si',new THREE.Float32BufferAttribute(SI,1));const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,depthTest:false,side:THREE.DoubleSide,uniforms:{op:{value:1},head:{value:0},hw:{value:Hw},tm:{value:0},sw:{value:-1},nl:{value:Math.max(20,nseg/3)}},vertexShader:'attribute float aa,si;uniform float head,hw;varying float vA,vS;void main(){vA=aa;vS=si;float gr=clamp((head-si)/.12,0.,1.);gr=gr*gr*(3.-2.*gr);vec3 p=position;p.y+=hw*aa*gr;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',fragmentShader:'uniform float op,tm,sw,nl;varying float vA,vS;void main(){float f=pow(1.-vA,1.5);float rib=.85+.15*pow(abs(sin(vS*nl*3.1416)),8.);float band=smoothstep(.0,.08,fract(vA*2.2-tm*.55))*smoothstep(.22,.08,fract(vA*2.2-tm*.55));float top=smoothstep(.965,.99,vA)*smoothstep(1.,.99,vA);float d=abs(vS-sw);d=min(d,1.-d);float swp=exp(-d*d*900.)*step(0.,sw);vec3 c=mix(vec3(1.,.95,.74),vec3(1.,.74,.28),vA);float a=(.34*f*rib+.14*band*f+.45*top+.12*step(vA,.025)+.32*swp*(1.-vA*.7))*op;gl_FragColor=vec4(c*(1.+.35*swp),min(a,1.));}',blending:THREE.AdditiveBlending});wall=new THREE.Mesh(g,m);wall.renderOrder=4;wall.frustumCulled=false;g.setDrawRange(0,0);sc.add(wall)}
 lines.push(RD?{pts,n,glow:mk(5,0x2A1C08,.35),core,hot:mk(3,0xFFF1C2,.6),wall,shd}:{pts,n,glow:mk(16,0xC9A25A,.35),core,hot:mk(8,0xFFF1C2,.85),wall,shd});NS+=n;if(RANH.chay&&!RD){const o=lines[lines.length-1];const mc=(w,op,ro)=>{const lm=new LineMaterial({color:new THREE.Color(op,op,op),linewidth:w,transparent:true,depthTest:false,vertexColors:true,blending:THREE.CustomBlending,blendEquation:THREE.MaxEquation});lm.resolution.set(W,H);const l=new Line2(new LineGeometry(),lm);l.renderOrder=ro;sc.add(l);return l};o.cm=[mc(26,.07,6),mc(20,.13,6),mc(15,.22,6),mc(11,.36,6),mc(7.5,.6,6),mc(4.2,1,7)]}}   // RD: vàng xước nét đứt (anh 02/12)
const FL=[];for(const R of (D.frings||[])){const pts=[];for(let n=0;n<=R.length;n++){const[a,b]=R[n%R.length];pts.push((a-.5)*S,hAt(a,b)+S*.0013,(b-.5)*S)}
 const mk=(w,col,op)=>{const lg=new LineGeometry();lg.setPositions(pts);const lm=new LineMaterial({color:col,linewidth:w,transparent:true,opacity:op,depthTest:false});lm.resolution.set(W,H);const l=new Line2(lg,lm);l.renderOrder=5;sc.add(l);return l};
 FL.push({pts,n:pts.length/3-1,glow:mk(14,0xC9A25A,.35),core:mk(4.5,0xF6E2A2,1),hot:mk(7,0xFFF1C2,.85)})}
const RTS=[];for(const Q of (D.routes||[])){const pts=[];for(const[a,b]of Q.pts)pts.push((a-.5)*S,hAt(a,b)+S*.0018,(b-.5)*S);
 const mk=(w,col,op)=>{const lg=new LineGeometry();lg.setPositions(pts);const lm=new LineMaterial({color:col,linewidth:w,transparent:true,opacity:op,depthTest:false});lm.resolution.set(W,H);const l=new Line2(lg,lm);l.renderOrder=6;sc.add(l);return l};
 const n=pts.length/3-1,NR=(D.routes||[]).length,fr=NR>1?.58-.16*RTS.length/(NR-1):.5,m=Q.lp||Q.pts[Math.min(Q.pts.length-1,Math.floor(Q.pts.length*fr))];RTS.push({n,td:Q.td,glow:Q.gold?mk(14,0xC9A25A,.55):RANH.qh?mk(9.5,0xFFF4E6,.92):mk(18,0xFF1A1A,.6),core:Q.gold?mk(4,0xFFE7A0,1):RANH.qh?mk(6,ctMau(Q.lab||'')==='#6A2C91'?0xA94BD6:0xE5301F,1):mk(5.5,0xFF5A4A,1),hot:Q.gold?mk(1.4,0xFFFFFF,.9):RANH.qh?mk(1.2,0xFFC9B8,.75):mk(1.6,0xFFE0D8,.95),mid:new THREE.Vector3((m[0]-.5)*S,hAt(m[0],m[1]),(m[1]-.5)*S),el:Q.lab?(RANH.qh?bienso(Q.lab):chip(Q.lab,'#FF7A6B')):null})}
for(const B of (D.borders||[])){const pts=[];for(const[u,v]of B)pts.push((u-.5)*S,hAt(u,v)+S*.0012,(v-.5)*S);const lg=new LineGeometry();lg.setPositions(pts);
 const lm=new LineMaterial({color:0xffffff,linewidth:2.2,transparent:true,opacity:.75,depthTest:false,dashed:true,dashSize:S*.006,gapSize:S*.004});lm.resolution.set(W,H);const l=new Line2(lg,lm);l.computeLineDistances();l.renderOrder=4;sc.add(l)}
/*PHUVE*/
const ARS=[];for(const Q of (D.areas||[])){const[u,v]=Q.p||[.5,.5];const e=document.createElement('div');e.className='foil';e.style.cssText='position:absolute;left:0;top:0;opacity:0;white-space:nowrap;font-size:30px;letter-spacing:2px';
 e.textContent=Q.lab;if(RANH.qh){e.className='arq';if(Q.c)e.style.setProperty('--c',Q.c)}document.body.appendChild(e);let to=null,ln=null,dt=null;if(Q.to){const[a2,b2]=Q.to;to=new THREE.Vector3((a2-.5)*S,hAt(a2,b2),(b2-.5)*S);if(!window.OV){const o=document.createElementNS('http://www.w3.org/2000/svg','svg');o.setAttribute('width',W);o.setAttribute('height',H);o.style.cssText='position:absolute;left:0;top:0;pointer-events:none;overflow:visible';document.body.appendChild(o);window.OV=o}ln=document.createElementNS('http://www.w3.org/2000/svg','path');ln.setAttribute('fill','none');ln.setAttribute('stroke','#FFE08A');ln.setAttribute('stroke-width','2.4');ln.setAttribute('stroke-linecap','round');ln.style.filter='drop-shadow(0 0 2px rgba(0,0,0,.9)) drop-shadow(0 0 6px rgba(255,200,90,.6))';OV.appendChild(ln);dt=document.createElementNS('http://www.w3.org/2000/svg','g');dt.innerHTML='<circle r="26" fill="rgba(255,224,138,.08)" stroke="#FFE08A" stroke-width="2.2"/><circle r="31" fill="none" stroke="#FFE08A" stroke-width="1" stroke-dasharray="3 4" opacity=".8"/>';OV.appendChild(dt)}ARS.push({el:e,v:new THREE.Vector3((u-.5)*S,hAt(u,v),(v-.5)*S),scr:Q.scr,td:Q.td,to,ln,dt})}
const PNS=[];for(const Q of (D.pins||[])){const[a,b]=Q.p;PNS.push({td:Q.td,v:new THREE.Vector3((a-.5)*S,hAt(a,b),(b-.5)*S),el:(()=>{const L_=(Q.lab||'').startsWith('<');const el=chip(L_?Q.lab.slice(1):(Q.lab||''),'#F2CC74',true);el.__L=L_;return el})()})}
function ctMau(t){return /CAO TỐC|^CT[ .]?\d/i.test(t)?'#6A2C91':/^(QL|QUỐC LỘ)/i.test(t)?'#104AA8':/^(ĐT|TL|HL|ĐƯỜNG TỈNH|TỈNH LỘ)/i.test(t)?'#08703E':''}
function bienso(t){const c=ctMau(t),e=document.createElement('div');e.style.cssText='position:absolute;left:0;top:0;opacity:0;white-space:nowrap;text-align:center';const s=t.replace(/^QUỐC LỘ\s*/i,'QL.').replace(/^(ĐƯỜNG TỈNH|TỈNH LỘ)\s*/i,'ĐT.');
 e.innerHTML=c?`<div style="display:inline-block;padding:5px 14px 6px;border-radius:9px;background:${c};border:3px solid #fafaf8;color:#fff;font:800 25px BVN,sans-serif;box-shadow:0 5px 14px rgba(0,0,0,.6)">${s}</div>`:`<div style="display:inline-block;padding:7px 16px 8px 14px;border-radius:8px;background:rgba(12,11,10,.88);border-left:4px solid #FFC45C;color:#FFF6E4;font:800 20px BVN,sans-serif;box-shadow:0 5px 14px rgba(0,0,0,.6)">${s}</div>`;document.body.appendChild(e);return e}
function chip(t,col,dot){const e=document.createElement('div');e.style.cssText='position:absolute;left:0;top:0;opacity:0;white-space:nowrap;text-align:center';
 e.innerHTML=dot?`<div style="display:flex;align-items:center;gap:8px"><div style="position:relative;flex:none;width:18px;height:18px;border-radius:50%;background:#E8282F;border:3px solid #fff;box-shadow:0 0 12px rgba(232,40,47,.95)"><i class="rd" style="position:absolute;left:50%;top:50%;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;border:2px solid #FF5A5A;opacity:0"></i><i class="rd" style="position:absolute;left:50%;top:50%;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;border:2px solid #FF5A5A;opacity:0"></i></div>${t?`<div style="padding:6px 14px;border-radius:8px;background:rgba(8,20,14,.72);border:2px solid ${col};color:${col};font:800 19px ${RANH.qh?'BVN':'LPV'},sans-serif;letter-spacing:.5px" class="${RANH.qh?'pq':'pc'}">${t}</div>`:''}</div>`:(t?`<div style="display:inline-block;padding:6px 14px;border-radius:8px;background:rgba(8,20,14,.72);border:2px solid ${col};color:${col};font:800 19px LPV,sans-serif;letter-spacing:.5px">${t}</div>`:'');document.body.appendChild(e);return e}
function declutter(){const L=[...RTS.filter(o=>o.el).map(o=>o.el),...PNS.map(o=>o.el)].filter(e=>+e.style.opacity>.05);const R=L.map(e=>{const b=(e.firstElementChild||e).getBoundingClientRect();return{e,l:b.left,r:b.right,t:b.top,b:b.bottom,dy:0}}).filter(q=>q.r>q.l);R.sort((a,b)=>a.t-b.t);for(let i=0;i<R.length;i++)for(let n=0;n<4;n++){let mv=0;for(let j=0;j<R.length;j++){if(j===i)continue;const A=R[j],B=R[i];if(j>i&&!A.dy)continue;if(B.l<A.r+8&&B.r>A.l-8&&B.t+B.dy<A.b+A.dy+6&&B.b+B.dy>A.t+A.dy-6){B.dy=A.b+A.dy+6-B.t;mv=1}}if(!mv)break}for(const q of R)if(q.dy)q.e.style.transform+=` translateY(${q.dy}px)`}
function place(e,v,op,dot){const p=v.clone().project(cam);const hw=dot?12:Math.max(100,e.offsetWidth/2);const x=Math.min(dot?684:706-hw,Math.max(dot?36:hw+14,(p.x+1)/2*W)),y=Math.min(RANH.qh?722:(D.fit&&D.fit[3])?880:640,Math.max(220,(1-p.y)/2*H));e.style.opacity=op;if(dot){const T_=window.__T||0;e.querySelectorAll('.rd').forEach((r,k)=>{const ph=(T_*.75+k*.5)%1;r.style.transform=`scale(${1+ph*2.4})`;r.style.opacity=((1-ph)*.7).toFixed(3)})}const fl=dot&&(e.__L||x+e.offsetWidth>690);if(dot&&e.firstChild)e.firstChild.style.flexDirection=fl?'row-reverse':'row';e.style.transform=dot?(()=>{const w_=e.offsetWidth;const lx=Math.max(14,Math.min(706-w_,fl?x-w_+12:x-12));return `translate(${lx}px,${y}px) translate(0,-50%)`})():`translate(${x}px,${y}px) translate(-50%,-130%)`}
const ctr=new THREE.Vector3((D.ctr[0]-.5)*S,hAt(D.ctr[0],D.ctr[1]),(D.ctr[1]-.5)*S);const lab=document.getElementById('lab');
const E=x=>x<0?0:x>1?1:x*x*(3-2*x),io=x=>x<0?0:x>1?1:1-Math.pow(1-x,3);const TD=D.td,TZ=Math.max(1.,Math.min(2.2,TD+.4));
// anh 26/11: bản đồ hiện HẾT vùng/tuyến trong khung đồ hoạ (x 60–600, y 200–620), né khung tivi góc phải dưới
const FP=[];for(const o of lines)for(let k=0;k<o.pts.length;k+=3)FP.push(new THREE.Vector3(o.pts[k],o.pts[k+1],o.pts[k+2]));
for(const Q of (D.routes||[]))if(!Q.nofit)for(const[u,v]of Q.pts)FP.push(new THREE.Vector3((u-.5)*S,hAt(u,v),(v-.5)*S));for(const o of PNS)FP.push(o.v);
let FM=1,OX=0,OY=0;const DUR=D.dur||6;
function setCam(t,m,ox,oy,c=ctr,tz=TZ){const a=io(t/tz);const dist=S*m*(1.75-.45*a);const pitch=(89-__NGHIENG__*a)*Math.PI/180;const yaw=D.yaw+(t-DUR/2)*(D.orbit||1.2)*Math.PI/180;
 sc.fog.near=dist*1.15;sc.fog.far=dist*2.8;cam.far=dist*4;cam.clearViewOffset();if(ox||oy)cam.setViewOffset(W,H,ox*a,oy*a,W,H);cam.updateProjectionMatrix();
 cam.position.set(c.x+dist*Math.cos(pitch)*Math.sin(yaw),c.y+dist*Math.sin(pitch),c.z+dist*Math.cos(pitch)*Math.cos(yaw));cam.lookAt(c);cam.updateMatrixWorld();return a}
function bb(t,m,c=ctr,PP=FP,tz=TZ){setCam(t,m,0,0,c,tz);let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(const v of PP){const p=v.clone().project(cam);const x=(p.x+1)/2*W,y=(1-p.y)/2*H;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}return[x0,y0,x1,y1]}
if(FP.length){const ts=D.rise?[D.rise[1],(D.rise[1]+DUR)/2,DUR-.1]:(D.fit&&D.fit[3]?[.2,.5,.8,1,1.3,1.6,1.9].map(f=>Math.min(DUR-.05,Math.max(TZ*.6,DUR*f/1.9))):[Math.max(TZ,DUR*.35),Math.max(TZ,DUR*.65),Math.max(TZ,DUR-.1)]);const U_=m=>{let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(const t of ts){const q=bb(t,m);x0=Math.min(x0,q[0]);y0=Math.min(y0,q[1]);x1=Math.max(x1,q[2]);y1=Math.max(y1,q[3])}return[x0,y0,x1,y1]};const big=m=>{const q=U_(m);return Math.max((q[2]-q[0])/D.fit[0],(q[3]-q[1])/D.fit[1])};
 for(let it=0;it<40;it++){const k=big(FM);if(Math.abs(k-1)<.015)break;FM*=Math.pow(k,.85)}
 const q_=U_(FM);OX=(q_[0]+q_[2])/2-(D.fit[3]||335);OY=(q_[1]+q_[3])/2-(D.fit[2]||405)}
const TZf=Math.max(1.,Math.min(2.2,(D.tf||0)+.4));const ctrF=new THREE.Vector3((D.fctr[0]-.5)*S,hAt(D.fctr[0],D.fctr[1]),(D.fctr[1]-.5)*S);let FMf=1,OXf=0,OYf=0;
if(D.rise&&FL.length){const FPf=[];for(const o of FL)for(let k=0;k<o.pts.length;k+=3)FPf.push(new THREE.Vector3(o.pts[k],o.pts[k+1],o.pts[k+2]));for(const o of PNS)FPf.push(o.v);const ts=[TZf,(TZf+D.rise[0])/2,D.rise[0]];
 const big=m=>{let w=0,h=0;for(const t of ts){const q=bb(t,m,ctrF,FPf,TZf);w=Math.max(w,q[2]-q[0]);h=Math.max(h,q[3]-q[1])}return Math.max(w/600,h/500)};
 for(let it=0;it<40;it++){const k=big(FMf);if(Math.abs(k-1)<.015)break;FMf*=Math.pow(k,.85)}
 let cx=0,cy=0;for(const t of ts){const q=bb(t,FMf,ctrF,FPf,TZf);cx+=(q[0]+q[2])/6;cy+=(q[1]+q[3])/6}OXf=cx-335;OYf=cy-410}
const SS5=x=>{x=x<0?0:x>1?1:x;return x*x*x*(x*(6*x-15)+10)};
function camAt(t){if(!D.rise)return setCam(t,FM,OX,OY);const[R0,R1]=D.rise;if(t<=R0)return setCam(t,FMf,OXf,OYf,ctrF,TZf);const k=SS5((t-R0)/(R1-R0));if(k>=1)return setCam(t,FM,OX,OY);
 setCam(R0,FMf,OXf,OYf,ctrF,TZf);const p1=cam.position.clone(),c1=ctrF.clone();setCam(t,FM,OX,OY);const p2=cam.position.clone(),c2=ctr.clone();
 const d1=p1.clone().sub(c1),d2=p2.clone().sub(c2);const L1=d1.length(),L2=d2.length();const Lk=L1*Math.pow(L2/L1,k);const dir=d1.normalize().lerp(d2.normalize(),k).normalize();const c=c1.lerp(c2,k);
 const ox=OXf+(OX-OXf)*k,oy=OYf+(OY-OYf)*k;sc.fog.near=Lk*1.15;sc.fog.far=Lk*2.8;cam.far=Lk*4;cam.clearViewOffset();cam.setViewOffset(W,H,ox,oy,W,H);cam.updateProjectionMatrix();
 cam.position.copy(c.clone().add(dir.multiplyScalar(Lk)));cam.lookAt(c);cam.updateMatrixWorld();return 1}
const FLB=document.createElement('div');FLB.style.cssText='position:absolute;left:0;top:0;opacity:0;white-space:nowrap;text-align:center';
FLB.innerHTML=D.fname?(D.fkick?`<div class="foil" style="font-size:17px;letter-spacing:5px">${D.fkick}</div>`:'')+`<div class="foil" style="font-size:58px">${D.fname}</div>`+(D.fsub?`<div class="foil" style="font-size:20px;letter-spacing:2px;margin-top:4px">${D.fsub}</div>`:''):'';document.body.appendChild(FLB);
// anh 26/11: tên + chú thích nằm GỌN trong ranh giới, đặt ở tâm thị giác vùng, cỡ chữ tự vừa
const KK=document.getElementById('kk'),SS=document.getElementById('ss');
function setFS(f){nm.style.fontSize=f+'px';KK.style.fontSize=Math.max(11,f*.3)+'px';SS.style.fontSize=Math.max(12,f*.4)+'px'}
function inPoly(x,y,P){let c=false;for(const R of P)for(let i=0,j=R.length-1;i<R.length;j=i++){const[xi,yi]=R[i],[xj,yj]=R[j];if((yi>y)!=(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)c=!c}return c}
function dEdge(x,y,P){let m=1e9;for(const R of P)for(let i=0,j=R.length-1;i<R.length;j=i++){const[ax,ay]=R[j],[bx,by]=R[i];const dx=bx-ax,dy=by-ay;const u=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy||1)));m=Math.min(m,Math.hypot(x-ax-u*dx,y-ay-u*dy))}return m}
let LP=null;await Promise.all(['800 20px BVN','20px LPV'].map(f=>document.fonts.load(f,'Đ')));await document.fonts.ready;
if(D.rings.length){const tr=Math.min(DUR-.2,TD+1.4);setCam(tr,FM,OX,OY);
 const P=lines.map(o=>{const q=[];for(let k=0;k<o.pts.length;k+=3){const p=new THREE.Vector3(o.pts[k],o.pts[k+1],o.pts[k+2]).project(cam);q.push([(p.x+1)/2*W,(1-p.y)/2*H])}return q});
 const F=P.flat(),X0=Math.max(40,Math.min(...F.map(p=>p[0]))),X1=Math.min(620,Math.max(...F.map(p=>p[0]))),Y0=Math.max(170,Math.min(...F.map(p=>p[1]))),Y1=Math.min(640,Math.max(...F.map(p=>p[1])));
 let best=null;
 for(let fs=64;fs>=16&&!best;fs-=2){setFS(fs);const w=lab.offsetWidth+18,h=lab.offsetHeight+10;let bd=-1;
  for(let y=Y0+h/2;y<=Y1-h/2;y+=5)for(let x=X0+w/2;x<=X1-w/2;x+=5){let ok=true;
   for(let q=0;q<=10&&ok;q++){const f=q/10;for(const[px,py]of[[x-w/2+w*f,y-h/2],[x-w/2+w*f,y+h/2],[x-w/2,y-h/2+h*f],[x+w/2,y-h/2+h*f]])if(!inPoly(px,py,P)){ok=false;break}}
   if(!ok)continue;const d=dEdge(x,y,P);if(d>bd){bd=d;best={x,y,fs}}}}
 if(!best){setFS(16);let bd=-1;for(let y=Y0;y<=Y1;y+=5)for(let x=X0;x<=X1;x+=5)if(inPoly(x,y,P)){const d=dEdge(x,y,P);if(d>bd){bd=d;best={x,y,fs:16}}}}
 if(best){setFS(best.fs);const rc=new THREE.Raycaster();rc.setFromCamera(new THREE.Vector2(best.x/W*2-1,1-best.y/H*2),cam);const hit=rc.intersectObject(md);LP=hit.length?hit[0].point:null}}
window.renderAt=t=>{const a=camAt(t);{const z=[0,0,0,0];for(const q of (D.zones||[]))z[q.c]=Math.max(z[q.c],E((t-q.td)/.7));U.vt.value.set(...z);const f=[1,1,1,1],Z=[...(D.zones||[])].sort((x,y)=>x.td-y.td);for(let i=1;i<Z.length;i++){const k=E((t-Z[i].td)/.6);for(const q of Z)if(q.td<Z[i].td&&q.c!==Z[i].c)f[q.c]=Math.min(f[q.c],1-k);f[Z[i].c]=Math.max(k,0)}if(D.sang!=null&&t>D.sang){const k=E((t-D.sang)/.6);for(let i=0;i<4;i++)f[i]+=(1-f[i])*k}U.vf.value.set(...f);if(D.so)U.soq.value.set(io((t-D.so.td)/D.so.d),D.so.v0,D.so.v1)}const dist=S*FM*(1.75-.45*a);
 if(FL.length){U.dim.value=UW.dim.value=E((t-D.tf+.1)/.9);U.sw.value=E((t-TD+.1)/.9)}else U.dim.value=UW.dim.value=D.rings.length?E((t-TD+.1)/.9):E((t-TD+.1)/.9)*.25;
 phuve(cam,D,t);const FD=o=>(D.fade!=null&&o.td<D.fade)?E((t-D.fade)/.7):0;for(const o of RTS){const d2=io((t-o.td)/1.1);const ns=Math.floor(d2*o.n);o.core.geometry.instanceCount=ns;o.glow.geometry.instanceCount=ns;o.hot.geometry.instanceCount=ns;const fd=FD(o);if(o.c0==null)o.c0=o.core.material.color.getHex();o.core.material.color.setHex(o.c0).multiplyScalar(1-.62*fd);o.core.material.linewidth=(o.lw0??=o.core.material.linewidth)*(1-.45*fd);o.glow.visible=o.hot.visible=fd<.5;o.glow.material.opacity=RANH.qh?.92:.5+.15*Math.sin(t*5)}const DV=RANH.chay?1.5:1.0,d=io((t-TD)/DV);
 for(const o of lines){const ns=Math.floor(d*o.n);o.core.geometry.instanceCount=ns;o.glow.geometry.instanceCount=ns;if(o.wall){const U_=o.wall.material.uniforms;if(RANH.sau){const dw=io((t-TD-1.05)/1.1);o.wall.geometry.setDrawRange(0,Math.floor(dw*o.n)*6);U_.head.value=dw<1?dw:1+(t-TD)}else{o.wall.geometry.setDrawRange(0,ns*6);U_.head.value=d<1?d:1+(t-TD)}U_.tm.value=t;U_.sw.value=d<1?d:(((t-TD-1)%4)<1.6?((t-TD-1)%4)/1.6:-1)}if(o.shd)o.shd.geometry.instanceCount=ns;let hs,he;
  if(d<1){he=ns;hs=Math.max(0,ns-Math.max(6,Math.round(o.n*.035)))}else{{const ph=(t-TD-1)%4;if(ph<1.6){hs=Math.floor(ph/1.6*o.n);he=hs+Math.max(10,Math.round(o.n*.05))}else{hs=0;he=-1}}}
  const seg=[];for(let k=hs;k<=he;k++){const q=d<1?Math.min(k,o.n):k%o.n;seg.push(o.pts[3*q],o.pts[3*q+1],o.pts[3*q+2])}
  if(seg.length>=6){o.hot.visible=!o.cm;o.hot.geometry.dispose();o.hot.geometry=new LineGeometry();o.hot.geometry.setPositions(seg)}else o.hot.visible=false;o.glow.material.opacity=.28+.12*Math.sin(t*5);if(o.cm){const he2=d<1?d*o.n:o.n+((t-TD-DV)/RANH.chay)*o.n,TL_=o.n*.26,M_=70;const ps=[],cs=[];for(let q=0;q<=M_;q++){const f=q/M_,k=he2-TL_*(1-f);if(k<0)continue;const kk=((k%o.n)+o.n)%o.n,i0=Math.floor(kk),fr=kk-i0,i1=Math.min(o.n,i0+1);for(let z=0;z<3;z++)ps.push(o.pts[3*i0+z]+(o.pts[3*i1+z]-o.pts[3*i0+z])*fr);const b=Math.pow(f,2.2);cs.push(b,b*(.55+.33*Math.pow(f,5)),b*(.08+.62*Math.pow(f,16)))}for(const l of o.cm){l.visible=ps.length>=6&&t>TD;if(l.visible){l.geometry.dispose();l.geometry=new LineGeometry();l.geometry.setPositions(ps);l.geometry.setColors(cs)}}}}
 {const df=io((t-D.tf)/1.0);for(const o of FL){const ns=Math.floor(df*o.n);o.core.geometry.instanceCount=ns;o.glow.geometry.instanceCount=ns;let hs,he;if(df<1){he=ns;hs=Math.max(0,ns-6)}else{{const ph=(t-D.tf-1)%4;if(ph<1.6){hs=Math.floor(ph/1.6*o.n);he=hs+Math.max(10,Math.round(o.n*.05))}else{hs=0;he=-1}}}
  const seg=[];for(let k=hs;k<=he;k++){const q=df<1?Math.min(k,o.n):k%o.n;seg.push(o.pts[3*q],o.pts[3*q+1],o.pts[3*q+2])}if(seg.length>=6){o.hot.visible=true;o.hot.geometry.dispose();o.hot.geometry=new LineGeometry();o.hot.geometry.setPositions(seg)}else o.hot.visible=false;o.glow.material.opacity=.28+.12*Math.sin(t*5)}}
 r.render(sc,cam);window.__dc=1;window.__T=t;for(const o of RTS)if(o.el)place(o.el,o.mid,E((t-o.td-.6)/.3)*(1-FD(o)));for(const o of PNS)place(o.el,o.v,E((t-o.td)/.25)*(1-FD(o)),true);const OCC=[];for(const q of [...RTS,...PNS])if(q.el&&+q.el.style.opacity>.05){const r=q.el.getBoundingClientRect();OCC.push([r.left,r.top,r.right,r.bottom])}for(const o of ARS)if(o.to){const q=o.to.clone().project(cam);const tx=(q.x+1)/2*W,ty=(1-q.y)/2*H;OCC.push([tx-34,ty-34,tx+34,ty+34])}for(const o of ARS){const p=o.v.clone().project(cam);const hw=Math.max(60,o.el.offsetWidth/2+14),hh=o.el.offsetHeight/2+6,YM=RANH.qh?700:(D.fit&&D.fit[3])?880:620;const cl=(x0,y0)=>[Math.min(706-hw,Math.max(hw+14,x0)),Math.min(YM,Math.max(230,y0))];let x,y;if(o.scr){x=o.scr[0];y=o.scr[1]}else{const px=(p.x+1)/2*W,py=(1-p.y)/2*H;if(!o.off&&t>TD-.2){const C=[[0,0],[0,-70],[0,70],[-150,0],[150,0],[-130,-70],[130,70],[-130,70],[130,-70],[0,-140],[0,140]];o.off=C[0];for(const c of C){const[q1,q2]=cl(px+c[0],py+c[1]);const R=[q1-hw,q2-hh,q1+hw,q2+hh];if(!OCC.some(z=>R[0]<z[2]&&R[2]>z[0]&&R[1]<z[3]&&R[3]>z[1])){o.off=c;break}}}const f_=o.off||[0,0];[x,y]=cl(px+f_[0],py+f_[1])}OCC.push([x-hw,y-hh,x+hw,y+hh]);o.el.style.opacity=E((t-(o.td??(TD-.2)))/.5)*(RANH.qh?1:.92);o.el.style.transform=`translate(${x}px,${y}px) translate(-50%,-50%)`;if(o.to){const q=o.to.clone().project(cam);const tx=(q.x+1)/2*W,ty=(1-q.y)/2*H;const hh=o.el.offsetHeight/2-4,hw2=o.el.offsetWidth/2;const x1=Math.max(x-hw2+20,Math.min(x+hw2-20,tx)),y1=ty>y?y+hh:y-hh;const k=E((t-TD-.1)/.6);const dd=Math.hypot(tx-x1,ty-y1)||1,txe=tx-(tx-x1)/dd*27,tye=ty-(ty-y1)/dd*27;const ex=x1+(txe-x1)*k,ey=y1+(tye-y1)*k;const mx=x1,my=y1+(ey-y1)*.5;o.ln.setAttribute('d',`M${x1} ${y1} Q${mx} ${ey} ${ex} ${ey}`);o.ln.style.opacity=k>0?.95:0;o.dt.setAttribute('transform',`translate(${tx},${ty}) scale(${E((t-TD-.6)/.3)})`)}}declutter();const sp=ctr.clone().add(new THREE.Vector3(0,S*.016,0)).project(cam);
 if(LP){const q=LP.clone().project(cam);lab.style.left=((q.x+1)/2*W)+'px';lab.style.top=((1-q.y)/2*H)+'px'}else if(D.rings.length){lab.style.left=Math.min(560,Math.max(160,(sp.x+1)/2*W))+'px';lab.style.top=Math.min(560,Math.max(280,(1-sp.y)/2*H))+'px'}else{lab.style.left='360px';lab.style.top='168px'}
 const la=E((t-TD-.8)/.5);lab.style.opacity=D.an?0:la;{const bp=(100-100*E((t-TD-.6)/1.8))+'% 0';for(const el of [nm,KK,SS])el.style.backgroundPosition=bp;for(const o of ARS)o.el.style.backgroundPosition=bp}lab.style.transform=`translate(-50%,-50%) translateY(${(1-la)*20}px) scale(${.92+.08*la})`;
 if(D.fname){const q=ctrF.clone().project(cam);FLB.style.opacity=E((t-D.tf-.8)/.5)*(D.rise?1-E((t-D.rise[0])/.5):1);FLB.style.transform=`translate(${Math.min(560,Math.max(160,(q.x+1)/2*W))}px,${Math.min(600,Math.max(240,(1-q.y)/2*H))}px) translate(-50%,-50%)`;const bp=(100-100*E((t-D.tf-.6)/1.8))+'% 0';for(const el of FLB.children)el.style.backgroundPosition=bp}};
window.ready=true;
</script></body></html>""".replace('/*PHUVE*/', _phuve())
S3D_MJS = r"""import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import os from 'os'; import http from 'http'; import { execSync } from 'child_process';
function loadPlaywright() { const bases = [path.join(os.homedir(), '.vucut', 'node') + '/', import.meta.url, process.cwd() + '/'];
  try { bases.push(path.dirname(execSync('npm root -g', { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim()) + '/'); } catch {}
  for (const b of bases) { try { return createRequire(b)('playwright'); } catch {} } console.error('✖ thiếu playwright'); process.exit(2); }
const { chromium } = loadPlaywright(); const [dir, nS] = process.argv.slice(2); const N = +nS;
const MT = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png', '.ttf': 'font/ttf' };
const srv = http.createServer((q, s) => { const f = path.join(dir, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); s.end(); } else { s.writeHead(200, { 'Content-Type': MT[path.extname(f)] || 'application/octet-stream' }); s.end(d); } }); });
await new Promise(r => srv.listen(0, r)); const port = srv.address().port;
const args = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--use-gl=angle'];
let b; try { b = await chromium.launch({ args }); } catch { b = await chromium.launch({ args, executablePath: '/usr/bin/google-chrome' }); }
const pg = await b.newPage({ viewport: { width: 720, height: 1280 }, deviceScaleFactor: +(process.env.S3D_DPR || 1.5) }); pg.on('pageerror', e => console.error('✖ 3D:', String(e)));
await pg.goto(`http://localhost:${port}/index.html`); await pg.waitForFunction('window.ready===true', null, { timeout: 180000 }); await pg.waitForTimeout(400);
for (let k = 0; k < N; k++) { await pg.evaluate(t => renderAt(t), k / 30); await pg.screenshot({ path: path.join(dir, String(k).padStart(4, '0') + '.jpg'), type: 'jpeg', quality: 90 }); }
await b.close(); srv.close(); fs.writeFileSync(path.join(dir, 'done'), String(N)); console.log('✓ 3D', N, 'khung');"""
PREVIEW_PATCH = ("    window.__timelines.master.seek(t, false);\n  }, [frameFile",
                 "    window.__timelines.master.seek(t, false);\n"
                 "    for (const el of document.querySelectorAll('img[data-seq]')) {   // vucut-tools: chuỗi khung dựng sẵn (bản đồ 3D)\n"
                 "      const src = el.dataset.seq.replace('%04d', String(+el.dataset.f || 0).padStart(4, '0'));\n"
                 "      if (el.getAttribute('src') !== src) { el.setAttribute('src', src); await el.decode().catch(() => {}); } }\n"
                 "  }, [frameFile")
ENGINE = os.path.join(HOME, 'repo', 'engine')   # 27/11/2026: toàn bộ mã dựng nằm trong kho vucut-tools/engine; skill chỉ còn SKILL.md
def _skill_copy(vc):   # chép skill sang ~/.vucut/skill + vá preview.mjs (lắp chuỗi khung 3D) — skill gốc chỉ đọc
    dst = os.path.join(HOME, 'skill')
    if not os.path.isdir(os.path.join(ENGINE, 'scripts')): raise SystemExit('✖ thiếu ~/.vucut/repo/engine — chạy lại lệnh Cài (git clone vucut-tools); không dùng mã cũ trong thư mục skill')
    vc = ENGINE
    if os.path.abspath(vc) != dst: subprocess.run(['rm', '-rf', dst]); shutil.copytree(vc, dst)
    pm = os.path.join(dst, 'scripts', 'preview.mjs'); s = open(pm, encoding='utf-8').read()
    if PREVIEW_PATCH[0] in s: open(pm, 'w', encoding='utf-8').write(s.replace(PREVIEW_PATCH[0], PREVIEW_PATCH[1], 1))
    elif PREVIEW_PATCH[1] not in s: print('  ⚠ không vá được preview.mjs — bản đồ 3D sẽ đứng hình')
    return dst
def _three():
    d = os.path.join(HOME, 'three')
    if not os.path.exists(os.path.join(d, 'node_modules', 'three', 'build', 'three.module.js')):
        os.makedirs(d, exist_ok=True); subprocess.run('npm i -s three@0.160.0', shell=True, cwd=d, capture_output=True)
    return os.path.join(d, 'node_modules')
def _zfor(span14, target):   # zoom sao cho bề ngang vùng ≈ target px
    return int(max(6, min(18, 14 + math.floor(math.log2(target / max(1, span14))))))
def _elev(z, x0, y0, x1, y1):   # độ cao AWS Terrain (terrarium) → mảng mét
    import numpy as np; from PIL import Image
    cd = os.path.join(HOME, 'dem'); os.makedirs(cd, exist_ok=True); tx = range(int(x0 // 256), int(x1 // 256) + 1); ty = range(int(y0 // 256), int(y1 // 256) + 1)
    from concurrent.futures import ThreadPoolExecutor
    def get(xy):
        f = os.path.join(cd, f'{z}_{xy[0]}_{xy[1]}.png')
        if not os.path.exists(f) or os.path.getsize(f) < 100: subprocess.run(['curl', '-s', '--max-time', '20', '-o', f, f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{xy[0]}/{xy[1]}.png'])
        return xy, f
    with ThreadPoolExecutor(12) as ex: fs = list(ex.map(get, [(x, y) for x in tx for y in ty]))
    A = np.zeros((len(ty) * 256, len(tx) * 256))
    for (x, y), f in fs:
        try: a = np.asarray(Image.open(f).convert('RGB')).astype(float); A[(y - ty[0]) * 256:(y - ty[0] + 1) * 256, (x - tx[0]) * 256:(x - tx[0] + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        except Exception: pass
    return A[int(y0 - ty[0] * 256):int(y1 - ty[0] * 256), int(x0 - tx[0] * 256):int(x1 - tx[0] * 256)]
def _khoi_td(i, nho, to, phu=''):   # khối tiêu đề kiểu bản vẽ quy hoạch, góc trái trên (chừa góc phải cho logo)
    e = lambda x: str(x).replace('&', '&amp;').replace('<', '&lt;'); n = len(to); fs = min(58, int(530 / max(1, n * .66))); dai = fs < 34
    if dai: fs = 34
    sh = 'text-shadow:0 2px 3px rgba(0,0,0,.75),0 4px 18px rgba(0,0,0,.7)'
    return ('<div style="position:absolute;left:0;top:0;width:720px;height:330px;background:linear-gradient(180deg,rgba(8,13,20,.62),rgba(8,13,20,0))"></div>'
            f'<div class="td" style="position:absolute;left:50px;top:148px;width:546px;padding-left:15px;font-family:BVNT,VCB,sans-serif;font-weight:800;line-height:1.16;{sh}"><i class="vach" style="position:absolute;left:0;top:5px;bottom:5px;width:5px;background:#FFBE46;transform-origin:0 0"></i>'
            + (f'<div style="font-size:20px;letter-spacing:.6px;color:#FFCE70">{e(nho)}</div>' if nho else '')
            + f'<div style="font-size:{fs}px;color:#fff;{"" if dai else "white-space:nowrap"}">{e(to)}</div>'
            + (f'<div style="font-size:21px;color:rgba(255,255,255,.92);margin-top:2px">{e(phu.lstrip("* "))}</div>' if phu else '') + '</div>')
def _khoi_td_js(i, t, b): return (f"tl.fromTo('#{i} .td',{{opacity:0,x:-22}},{{opacity:1,x:0,duration:.5,ease:'expo.out'}},{t:.2f});tl.fromTo('#{i} .vach',{{scaleY:0}},{{scaleY:1,duration:.55,ease:'expo.out'}},{t:.2f});")
def _so_ranh(i, so, b):   # so=(giá trị, đơn vị, giây, nhãn='', dòng so sánh='') — con số lớn mọc ngay trên ranh (17/12/2026)
    v, dv, t, nh, ss = (list(so) + ['', ''])[:5]; e = lambda x: str(x).replace('&', '&amp;').replace('<', '&lt;'); n = len(v) + (len(dv) * .42 + .3 if dv else 0); fs = min(132, int(585 / max(1, n * .60)))
    sh = 'text-shadow:0 3px 4px rgba(0,0,0,.65),0 8px 30px rgba(0,0,0,.6)'; x = re.sub(r'\D', '', v); le = len(v.split(',')[1]) if ',' in v else 0
    h = (f'<div class="sr" style="position:absolute;left:0;top:505px;width:720px;transform:translateY(-50%);text-align:center;font-family:BVNT,VCB,sans-serif;font-weight:800;{sh}">'
         + (f'<div class="s1" style="font-size:24px;letter-spacing:1.2px;color:#fff;margin-bottom:2px">{e(nh)}</div>' if nh else '')
         + f'<div class="s2" style="font-size:{fs}px;line-height:1.06;letter-spacing:-2px;color:#FFC94D;white-space:nowrap;font-variant-numeric:tabular-nums"><span class="sv">{e(v)}</span>' + (f'<span style="font-size:{int(fs * .42)}px;letter-spacing:0;color:#fff;margin-left:.28em">{e(dv)}</span>' if dv else '') + '</div>'
         + (f'<div class="s3x" style="display:inline-block;margin-top:12px;padding:7px 20px 9px;border-radius:999px;background:rgba(10,14,18,.78);text-shadow:none;font-size:25px;color:#fff">{e(ss)}</div>' if ss else '') + '</div>')
    q = f"tl.fromTo('#{i} .s2',{{opacity:0,y:34,scale:.8}},{{opacity:1,y:0,scale:1,duration:.55,ease:'back.out(1.5)'}},{t - .1:.2f});"
    if nh: q += f"tl.fromTo('#{i} .s1',{{opacity:0,y:14}},{{opacity:1,y:0,duration:.4,ease:'expo.out'}},{t - .25:.2f});"
    if ss: q += f"tl.fromTo('#{i} .s3x',{{opacity:0,y:16}},{{opacity:1,y:0,duration:.45,ease:'expo.out'}},{t + 1.25:.2f});"
    RX = r"replace(/\B(?=(\d{3})+(?!\d))/g,'.')"; noi = f"s.slice(0,-{le}).{RX}+','+s.slice(-{le})" if le else f"s.{RX}"
    if x and re.fullmatch(r'[\d.,]+', v): q += (f"(function(){{var o={{v:0}},el=document.querySelector('#{i} .sv');tl.fromTo(o,{{v:0}},{{v:{int(x)},duration:1.25,ease:'expo.out',onUpdate:function(){{var n=Math.round(o.v),s=String(n).padStart({le + 1},'0');"
                                           f"el.textContent={noi}}}}},{t:.2f});}})();")
    return h, [q]
def _sat3d(i, a, b, D, ks, t_draw, label, sub, RT=(), PN=(), center=None, km=6, AR=(), BK=(), FK=None, TF=None, RISE=None, FSUB='', RTO=(), FIT=None, ORB=None, FADE=None, DASH=(), PV=(), NHO=None, TDE=True, SO=None, SANG=None, KH=True):   # FK: xã mở đầu cận cảnh, TF giây vẽ viền xã, RISE=(t0,t1) camera bay lên toàn cảnh rồi vẽ viền chính ở t_draw (anh 27/11)
    import numpy as np, hashlib; from PIL import Image, ImageDraw, ImageFilter
    Image.MAX_IMAGE_PIXELS = None
    R = [r for k in ks for r in D[k]['r']]; DF = [k in DASH for k in ks for r in D[k]['r']]
    P = [p for r in R for p in r] + [p for n_, (_, ln, _) in enumerate(RT) for p in ln if not (n_ < len(RTO) and RTO[n_].get('nofit'))] + [p for _, p, _ in PN]
    if center is not None or not P:
        cx_, cy_ = _pt(center) if center is not None else (108.038, 12.667); dl = km / 111; P = P + [(cx_ - dl, cy_ - dl), (cx_ + dl, cy_ + dl)]
    xs = [p[0] for p in P]; ys = [p[1] for p in P]; lat = (min(ys) + max(ys)) / 2
    one = len(ks) == 1; full = D[ks[0]]['full'] if one else ''
    kick = '' if not one or ks[0] == '__tinh' else (full.split()[0].upper() if full and _plain(full) != _plain(D[ks[0]]['ten']) else '')
    if ks: name = label or (('TỈNH ' if ks[0] == '__tinh' else '') + D[ks[0]]['ten'].upper() if one else ' · '.join(D[k]['ten'].upper() for k in ks))
    else: name, sub = (label or sub or ''), ''
    if label == ' ': kick = ''
    qh = PHONG['k'] == 'qh'; hud = qh and TDE and bool(name.strip()); kick0 = kick
    MAUV = {'do': (0, '#F2502E'), 'vang': (1, '#F5A81C'), 'xanh': (2, '#2FB45A'), 'lam': (3, '#3A8DE0')}   # phân vùng: trung tâm/lõi · thương mại, cửa khẩu · rừng, nông nghiệp · hạ tầng, du lịch
    PVR = [(lb, (D[_pick(D, v)]['r'] if isinstance(v, str) else [v]), MAUV[m_], t_) for lb, v, m_, t_ in PV]
    if PVR: assert qh, 'phanvung= chỉ có ở phong cách quy hoạch'
    dur = b - a; td = t_draw - a; N = int(math.ceil(dur * 30)) + 1
    key = hashlib.md5(json.dumps([ks, round(dur, 2), round(td, 2), name, kick, sub, [(lb, ln, round(t - a, 2)) for lb, ln, t in RT], [(lb, p, round(t - a, 2)) for lb, p, t in PN], AR, BK, list(RTO), list(DASH), _tpl_v() + MAU['k'] + NHAN['k'] + json.dumps(PAL[MAU['k']], sort_keys=True), FK, TF and round(TF - a, 2), RISE and [round(x - a, 2) for x in RISE], FSUB] + ([list(FIT)] if FIT else []) + ([ORB] if ORB else []) + ([round(FADE - a, 2)] if FADE else []) + [hud] + [[l_, r_, m_[0], round(t_ - a, 2)] for l_, r_, m_, t_ in PVR] + [SO and round(SO[2] - a, 2), SANG and round(SANG - a, 2), KH]).encode()).hexdigest()[:10]
    root = DA_ or HOME; jd = os.path.join(root, 's3d', key)
    if not os.path.exists(os.path.join(jd, 'done')):
        os.makedirs(jd, exist_ok=True); print(f'  · dựng bản đồ 3D {name} ({N} khung, ~{N * .45:.0f} s)…')
        ax, ay = _wm(min(xs), max(ys), 14); bx, by = _wm(max(xs), min(ys), 14); cx, cy = (ax + bx) / 2, (ay + by) / 2; half = max(bx - ax, by - ay) * 1.25
        mpp = 156543.03 * math.cos(math.radians(lat)) / 2 ** 14; size = 2 * half * mpp
        def layer(K, target, N_):
            z = _zfor(2 * half * K, target); f = 2 ** (14 - z); h = half * K / f
            im = _tiles(z, cx / f - h, cy / f - h, cx / f + h, cy / f + h).resize((N_, N_), Image.LANCZOS)
            ze = min(13, _zfor(2 * half * K, 900)); fe = 2 ** (14 - ze); he = half * K / fe
            E = _elev(ze, cx / fe - he, cy / fe - he, cx / fe + he, cy / fe + he)
            return np.asarray(im).astype(float) / 255, np.clip(np.array(Image.fromarray(E.astype(np.float32)).resize((256, 256), Image.BILINEAR)), 0, None)   # biển phẳng
        def shade(s, Eg, sz):
            gy, gx = np.gradient(Eg, sz / 256); az, al = math.radians(315), math.radians(40); sl = np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
            hs = np.clip(np.sin(al) * np.cos(sl) + np.cos(al) * np.sin(sl) * np.cos(az - asp), 0, 1)
            h = np.asarray(Image.fromarray((hs * 255).astype(np.uint8)).resize(s.shape[:2][::-1], Image.BILINEAR)).astype(float)[..., None] / 255
            return Image.fromarray((np.clip(((s * (.55 + .65 * h)) * 1.08 - .5) * 1.12 + .5, 0, 1) * 255).astype(np.uint8))
        s1, E1 = layer(1, 8000, 6144) if FK else layer(1, 5000, 4096); s2, E2 = layer(16, 4096, 4096)   # 01/12: mặt nền ngoài ×8 (×4 lộ mép đen khi camera lùi xa / khung lệch lên)
        shade(s1, E1, size).save(os.path.join(jd, 'sat.jpg'), quality=90); shade(s2, E2, size * 16).save(os.path.join(jd, 'satw.jpg'), quality=88)
        def tp(lon, la): px, py = _wm(lon, la, 14); return ((px - cx + half) / (2 * half), (py - cy + half) / (2 * half))
        m = Image.new('L', (4096, 4096), 0); dr = ImageDraw.Draw(m)
        for r in R: dr.polygon([(u * 4096, v * 4096) for u, v in (tp(*p) for p in r)], fill=255)
        m.filter(ImageFilter.GaussianBlur(6)).save(os.path.join(jd, 'mask.png'))
        frings, fctr, fname, fkick = [], [0, 0], '', ''
        if FK:
            frings = [[tp(*p) for p in r] for r in D[FK]['r'] if len(r) > 8]; fq = [q for r in frings for q in r]
            fctr = [sum(q[0] for q in fq) / len(fq), sum(q[1] for q in fq) / len(fq)]; fname = D[FK]['ten'].upper(); fkick = (D[FK]['full'].split()[0].upper() if _plain(D[FK]['full']) != _plain(D[FK]['ten']) else '')
            m2 = Image.new('L', (4096, 4096), 0); dr2 = ImageDraw.Draw(m2)
            for r in D[FK]['r']: dr2.polygon([(u * 4096, v * 4096) for u, v in (tp(*p) for p in r)], fill=255)
            m2.filter(ImageFilter.GaussianBlur(4)).save(os.path.join(jd, 'mask2.png'))
        rings = [[tp(*p) for p in r] for r in R if len(r) > 8]; rdash = [f for r, f in zip(R, DF) if len(r) > 8]
        RTO_ = list(RTO) + [{}] * (len(RT) - len(RTO))
        rts = [{'pts': [tp(*p) for p in ln], 'td': t - a, 'lab': lb, 'lp': (list(tp(*o['lp'])) if o.get('lp') else None), 'gold': o.get('gold', False), 'nofit': o.get('nofit', False)} for (lb, ln, t), o in zip(RT, RTO_)]
        ars = [{'p': (None if q[0][0] == 'scr' else tp(*q[0])), 'scr': (list(q[0][1:]) if q[0][0] == 'scr' else None), 'lab': q_[0], 'to': (tp(*q[1]) if len(q) > 1 else None)} for q_ in AR for q in [q_[1:]]]
        zn = []; import cv2
        if PVR:
            T_ = 2048; mk_ = np.asarray(m.resize((T_, T_))) > 127 if R else np.ones((T_, T_), bool); G_ = []
            for lb, rs, (c_, mau), t_ in PVR:
                dm = Image.new('L', (T_, T_), 0); dd_ = ImageDraw.Draw(dm)
                for r in rs: dd_.polygon([(u * T_, v * T_) for u, v in (tp(*p) for p in r)], fill=255)
                g0 = np.asarray(dm) > 127; g = g0 & mk_; tl_ = g.sum() / max(1, g0.sum())
                if tl_ < .02: print(f'  ⚠ phân vùng "{lb}" nằm NGOÀI ranh {name} → đã bỏ cả màu lẫn nhãn, kiểm tra lại toạ độ'); continue
                if tl_ < .6: print(f'  ⚠ phân vùng "{lb}" chỉ {tl_ * 100:.0f}% nằm trong ranh {name} — kiểm tra lại toạ độ')
                G_.append([lb, g.copy(), c_, mau, t_])
            for n_, q in sorted(enumerate(G_), key=lambda x: x[1][1].sum()):   # vùng nhỏ nằm trên: khoét khỏi các vùng lớn hơn
                for k_, w in enumerate(G_):
                    if k_ != n_ and q[4] <= w[4] + .05 and (w[1].sum(), k_) > (q[1].sum(), n_): w[1] &= ~q[1]
            CH = {}
            for lb, g, c_, mau, t_ in G_:
                CH[c_] = CH.get(c_, 0) | g; zn.append({'c': c_, 'td': t_ - a, 'lab': lb, 'mau': mau})
                dt_ = cv2.distanceTransform(g.astype(np.uint8), cv2.DIST_L2, 5); iy, ix = np.unravel_index(int(dt_.argmax()), dt_.shape)   # tâm thị giác
                if lb: ars.append({'p': ((ix + .5) / T_, (iy + .5) / T_), 'scr': None, 'lab': lb, 'to': None, 'c': mau, 'td': t_ - a + .25})
            for c_, g in CH.items(): Image.fromarray(g.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(2.2)).save(os.path.join(jd, f'vung{c_}.png'))
        bds = []   # ranh giới tỉnh mảnh (bối cảnh), chỉ phần nằm trong mặt bản đồ
        for k in BK:
            for r in D[k]['r']:
                cur = []
                for q in [tp(*p) for p in r] + [tp(*r[0])]:
                    if .01 < q[0] < .99 and .01 < q[1] < .99: cur.append(q)
                    elif len(cur) > 1: bds.append(cur); cur = []
                    else: cur = []
                if len(cur) > 1: bds.append(cur)
        pns = [{'p': tp(*p), 'td': t - a, 'lab': lb} for lb, p, t in PN]
        uv = [q for r in rings for q in r] or ([q for r_ in rts for q in r_['pts']] + [q['p'] for q in pns]) or [tp(*p) for p in P]
        u0 = sum(q[0] for q in uv) / len(uv); v0 = sum(q[1] for q in uv) / len(uv)
        C = np.cov(np.array([[q[0] - u0, q[1] - v0] for q in uv]).T); w_, V_ = np.linalg.eigh(C); ax_ = V_[:, -1]
        yaw = math.atan2(ax_[0], ax_[1]); yaw = yaw if math.cos(yaw) >= 0 else yaw + math.pi   # nhìn dọc chiều dài vùng, camera phía nam
        if not math.isfinite(yaw): yaw = 0.0   # 03/12/2026: bản đồ chỉ có 1 ghim (center=) → không có trục dài
        if VIEN['huong'] is not None: yaw = -math.radians(VIEN['huong'])
        if os.environ.get('VC_YAW'): print('yaw', math.degrees(yaw))
        emin = float(max(0, np.percentile(E1, 1)))
        vv_ = [1 - q[1] for r in rings for q in r] or [0, 1]
        json.dump({'so': {'td': SO[2] - a, 'd': 1.3, 'v0': min(vv_), 'v1': max(vv_)} if SO else None, 'sang': (SANG - a) if SANG else None, 'kyhieu': bool(KH and qh), 'zones': zn, 'an': hud, 'G': 256, 'size': size, 'elev': E1.round(1).flatten().tolist(), 'G2': 256, 'size2': size * 16, 'elev2': E2.round(1).flatten().tolist(),
                   'rings': rings, 'rdash': rdash, 'routes': rts, 'pins': pns, 'areas': ars, 'borders': bds, 'dur': dur, 'ctr': [u0, v0], 'name': name, 'kicker': kick, 'sub': sub or '', 'emin': emin, 'yaw': yaw, 'td': td, 'frings': frings, 'fctr': fctr, 'fname': fname, 'fkick': fkick, 'fsub': FSUB or '', 'tf': (TF - a) if FK else 0, 'rise': [x - a for x in RISE] if (FK and RISE) else None, 'fit': list(FIT) if FIT else [640, 520], 'orbit': ORB, 'fade': (FADE - a) if FADE else None}, open(os.path.join(jd, 'data.json'), 'w'))
        open(os.path.join(jd, 'index.html'), 'w', encoding='utf-8').write(_pal(_s3d_html()).replace('</head>', NHAN_CSS.get(NHAN['k'], '') + SUB_SM + '</head>', 1)); open(os.path.join(T_DIR, 's3d.mjs'), 'w').write(S3D_MJS)
        nm = os.path.join(jd, 'node_modules'); os.path.exists(nm) or os.symlink(_three(), nm)
        fp = os.path.join(T_DIR, 'LPVDisplay-Black.ttf')
        if not os.path.exists(fp): lpv_css()
        if os.path.exists(fp): shutil.copy(fp, os.path.join(jd, 'LPV.ttf'))
        shutil.copy(os.path.join(ENGINE, 'assets', 'fonts', 'BeVietnamPro-ExtraBold.ttf'), os.path.join(jd, 'BVN.ttf'))
        _s3d_run(jd, N)   # 03/12/2026: dựng song song (tối đa S3D_PAR bản đồ một lúc), chờ xong trước bước phụ đề
    if ks: NEN_XA.append((a, jd))
    rel = os.path.relpath(jd, os.path.join(root, 'build')) if DA_ else jd
    html = (f'<div class="vc" data-mg="ranh3d" id="{i}" style="left:0;top:0;width:720px;height:1280px;z-index:7;overflow:hidden;background:#0b1016">'
            f'<img class="s3" data-seq="{rel}/%04d.jpg" data-f="0" src="{rel}/0000.jpg" style="position:absolute;left:0;top:0;width:720px;height:1280px"/>'
            f'<svg viewBox="0 0 720 1280" width="720" height="1280" style="position:absolute;left:0;top:0"><text x="50" y="{162 if REELS[0] else 985}" font-family="VCB6,sans-serif" font-weight="600" font-size="14" fill="rgba(255,255,255,.55)">'
            + (f'Google · AWS Terrain' + (' · Bộ NN&amp;MT' if ks else '') + ' · OSM' if RT else f'Ảnh vệ tinh: Google · Độ cao: AWS Terrain' + (' · Ranh giới 2025: Bộ NN&amp;MT' if ks else '')) + '</text></svg>' + (_khoi_td(i, NHO if NHO is not None else kick0, name, sub) if hud else '') + '</div>')
    js = [f"tl.set('#{i}',{{autoAlpha:0}},0);", f"tl.set('#{i}',{{autoAlpha:1}},{a});",
          f"(function(){{var o={{f:0}},el=document.querySelector('#{i} .s3');tl.fromTo(o,{{f:0}},{{f:{N - 1},duration:{(N - 1) / 30:.3f},ease:'none',onUpdate:function(){{el.dataset.f=Math.round(o.f)}}}},{a});}})();",
          f"tl.set('#{i}',{{autoAlpha:0}},{b});"]
    if SO:
        h_, j_ = _so_ranh(i, SO, b); html = html[:-6] + h_ + '</div>'; js += j_
        if DA_: import cine; os.makedirs(os.path.join(DA_, 'sfx'), exist_ok=True); _sfx_count(os.path.join(DA_, 'sfx', 'countup.wav')); cine.sfx(SO[2], 'countup')
    if hud: js.append(_khoi_td_js(i, max(a + .1, (t_draw if not RISE else RISE[1]) - .15), b))
    if DA_:
        import cine; os.makedirs(os.path.join(DA_, 'sfx'), exist_ok=True); _sfx_ranh(os.path.join(DA_, 'sfx', 'ranh.wav'), 1.0)
        if ks: cine.sfx(t_draw - .05, 'ranh')
        if FK: cine.sfx(TF - .05, 'ranh')
        for (_, _, t), o in zip(RT, list(RTO) + [{}] * len(RT)):
            if not o.get('gold'): cine.sfx(t - .05, 'ranh')
    return html, js, [(a, 'whoosh')] + [(t, 'pop') for _, _, t in PN]

def sb(DA, *a):   # ĐÃ BỎ 29/11/2026 — anh thay storyboard bằng bản nháp 540p
    sys.exit('✖ storyboard đã bỏ (anh 29/11/2026) — dựng rồi gửi nháp: vc.py build DA → vc.py nhap DA')
# ---------- MÀU NHŨ cho tên địa danh + viền bản đồ + chữ kêu gọi cuối (anh 27/11: so vàng nhũ / sâm panh / vàng hồng) ----------
GOLD_BASE = dict(grad="linear-gradient(100deg,#7a5a24 0%,#c9a25a 14%,#f6e2a2 24%,#fff6d6 28%,#d9b468 38%,#8c6a2c 52%,#e8c983 64%,#fff1c2 70%,#b88f45 82%,#6e5020 100%)", sh="rgba(70,48,12,.95)", c0="c0=[.50,.35,.13],c1=[1,.93,.70]", glow="0xC9A25A", hot="0xFFF1C2", fcore="0xF6E2A2", f="const f=.5+.5*Math.sin(acc/(S*.025));",
                 k1="glow:mk(16,0xC9A25A,.35),core,hot:mk(8,0xFFF1C2,.85)", k2="const core=mk(5,0xffffff,1);",
                 k3="glow:mk(14,0xC9A25A,.35),core:mk(4.5,0xF6E2A2,1),hot:mk(7,0xFFF1C2,.85)", k4="o.glow.material.opacity=.28+.12*Math.sin(t*5)")
PAL = {
    'nhu': GOLD_BASE,
    'xuoc': dict(GOLD_BASE, c0="c0=[.50,.35,.13],c1=[.98,.85,.56]",   # chữ vàng nhũ + ranh giới VÀNG XƯỚC: dải kim loại mảnh, mép vàng sẫm, lõi sáng có vân xước mịn
                 f="const f=Math.min(1,Math.max(0,.55+.15*Math.sin(acc/(S*.02))+.3*Math.sin(acc/(S*.0009)+1.3)+.2*Math.sin(acc/(S*.00037)+.4)));",
                 k1="glow:(g=>(g.renderOrder=4,g))(mk(6,0x5E431A,.9)),core,hot:mk(3,0xFFE6B0,.9)", k2="const core=mk(3,0xffffff,1);",
                 k3="glow:(g=>(g.renderOrder=4,g))(mk(7,0x5E431A,.95)),core:mk(3.2,0xE2C27E,1),hot:mk(3.5,0xFFE6B0,.9)", k4="o.glow.material.opacity=.95"),
}
MAU = {'k': 'xuoc'}   # anh chốt 27/11: chữ vàng nhũ + ranh giới VÀNG XƯỚC
def _pal(txt):
    if MAU['k'] == 'nhu': return txt
    b, q = GOLD_BASE, PAL[MAU['k']]
    for k in b: txt = txt.replace(b[k], q.get(k, b[k]))
    return txt
NHAN = {'k': 'nang'}   # anh 01/12/2026: chữ địa danh bản đồ = vàng NẮNG CAO NGUYÊN có vệt sáng (trước: vàng nhũ, chìm trên ảnh vệ tinh)
SUB_SM = ('<style>#lab .s.sm{font-family:"Be Vietnam Pro","Montserrat",Arial,sans-serif!important;font-weight:400!important;font-style:italic!important;font-size:22px!important;letter-spacing:.6px!important;'
          'background:none!important;color:#fff!important;-webkit-text-fill-color:rgba(255,255,255,.9)!important;padding:0!important;margin:6px 0 0!important;text-transform:none!important;'
          'filter:drop-shadow(0 0 1.5px rgba(0,0,0,1)) drop-shadow(0 1px 2px rgba(0,0,0,1)) drop-shadow(0 0 8px rgba(0,0,0,.85))!important;animation:none!important}</style>')   # anh 02/12: sub='* chữ' → chữ nhỏ mảnh nghiêng (ghi chú)
NHAN_CSS = {'nang': '<style>#lab .n,#lab .k,#lab .s,.foil,.pc{background-image:linear-gradient(100deg,rgba(255,255,255,0) 40%,rgba(255,255,255,.95) 50%,rgba(255,255,255,0) 60%),linear-gradient(90deg,#FFE27A,#FF9F1C)!important;background-size:250% 100%,100% 100%!important;background-repeat:no-repeat!important;'
                     '-webkit-background-clip:text!important;background-clip:text!important;color:transparent!important;-webkit-text-fill-color:transparent!important;filter:drop-shadow(0 0 1.4px rgba(40,18,0,1)) drop-shadow(0 2px 0 rgba(30,14,0,.95)) drop-shadow(0 8px 16px rgba(0,0,0,.8))!important}'
                     '.pc{animation:pcs 2.6s ease-in-out infinite}@keyframes pcs{0%{background-position:140% 0,0 0}60%,100%{background-position:-40% 0,0 0}}</style>',
            'trang': '<style>#lab .n,#lab .k,#lab .s,.foil{background:linear-gradient(180deg,#ffffff 0%,#ffffff 58%,#ffe6a6 100%)!important;background-size:100% 100%!important;-webkit-background-clip:text!important;background-clip:text!important;'
                     'filter:drop-shadow(0 0 1.6px rgba(0,0,0,1)) drop-shadow(0 2px 0 rgba(0,0,0,.95)) drop-shadow(0 8px 16px rgba(0,0,0,.85))!important}#lab .k,#lab .s{background:#FFE08A!important;-webkit-background-clip:text!important;background-clip:text!important}</style>'}
def nhan(k='trang'):   # P.nhan('trang'|'nhu') — màu chữ TÊN ĐỊA DANH trên bản đồ 3D (anh 01/12: vàng nhũ chìm trên ảnh vệ tinh → trắng sáng viền tối)
    NHAN['k'] = k
def mau(k='xuoc'):   # P.mau('nhu'|'xuoc') đầu scenes.py (mặc định 'xuoc') — màu nhũ tên địa danh, viền bản đồ, chữ kêu gọi cuối
    global FOIL
    MAU['k'] = k; FOIL = _pal(FOIL0)
# ---------- bộ phong cách (tự xoay theo video) + cảnh mẫu 1 dòng ----------
ST = {'n': 0, 'ds': 0}
PUNCH = 1.15   # punch-in cảnh mặt
def _id(p): ST['n'] += 1; return f'{p}{ST["n"]}'
def _tr(a): pass   # chuyển cảnh do _morph() lo (mặc định CẮT GỌN, anh chốt 27/11/2026) — giữ tên hàm cho tương thích
def mat(a, b, nhan=None, push=False):   # cảnh mặt: tự reset zoom, nhấn ở giây `nhan`, push chậm nếu câu kể
    V.L_person(a, b); s = f"VC.reset({a});"
    if push: s += f"VC.push({a + .1:.2f},1.07,{min(4, b - a - .2):.2f});"
    if nhan is not None: s += f"VC.punch({nhan},{PUNCH});"
    V.J.append(s)
NEN = {   # nền cảnh đồ hoạ (P.nen) — tối giản, sang; chữ trắng/vàng của bộ R. vẫn nổi
    'do':   'url(\'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22300%22 height=%22300%22%3E%3Cfilter id=%22n%22%3E%3CfeTurbulence type=%22fractalNoise%22 baseFrequency=%22.85%22 numOctaves=%222%22 stitchTiles=%22stitch%22/%3E%3CfeColorMatrix values=%220 0 0 0 .95 0 0 0 0 .12 0 0 0 0 .14 0 0 0 9 -4.6%22/%3E%3C/filter%3E%3Crect width=%22100%25%22 height=%22100%25%22 filter=%22url(%23n)%22 opacity=%22.35%22/%3E%3C/svg%3E\') 0 0/300px 300px,radial-gradient(70% 18% at 50% 104%,rgba(160,14,22,.4),rgba(160,14,22,0) 70%),radial-gradient(70% 50% at 100% 60%,#8a0c12 0%,#4a060a 40%,rgba(10,2,3,0) 80%),linear-gradient(160deg,#070203 0%,#110304 60%,#170305 100%)',   # ĐỎ TRẦM hạt nhiễu — MẶC ĐỊNH (anh duyệt 23/11/2026)
    'do_ruc': 'url(\'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22300%22 height=%22300%22%3E%3Cfilter id=%22n%22%3E%3CfeTurbulence type=%22fractalNoise%22 baseFrequency=%22.85%22 numOctaves=%222%22 stitchTiles=%22stitch%22/%3E%3CfeColorMatrix values=%220 0 0 0 .95 0 0 0 0 .12 0 0 0 0 .14 0 0 0 9 -4.6%22/%3E%3C/filter%3E%3Crect width=%22100%25%22 height=%22100%25%22 filter=%22url(%23n)%22 opacity=%22.55%22/%3E%3C/svg%3E\') 0 0/300px 300px,radial-gradient(70% 22% at 50% 104%,rgba(200,20,28,.55),rgba(200,20,28,0) 70%),radial-gradient(85% 60% at 92% 52%,#d0161d 0%,#8e0c12 30%,#3a0508 62%,rgba(10,2,3,0) 88%),linear-gradient(160deg,#060102 0%,#120204 45%,#1c0306 100%)',   # đỏ rực sát ảnh mẫu Black Friday
    'vetinh': '#0b1118',   # VỆ TINH (mặc định 17/12/2026): ảnh vệ tinh + địa hình thật Đắk Lắk làm tối, trôi chậm — cùng thế giới với phim quy hoạch
    'den':  '#0d0d0f',
    'than': 'radial-gradient(120% 75% at 28% 16%,#27221c 0%,#16130f 46%,#0a0907 100%)',
    'dem':  'radial-gradient(120% 75% at 28% 16%,#1a2633 0%,#0f1720 48%,#070a0e 100%)',
    'da':   'radial-gradient(85% 45% at 50% -4%,rgba(232,194,122,.13),rgba(232,194,122,0) 70%),radial-gradient(140% 90% at 50% 40%,#1c1c1f 0%,#121214 55%,#08080a 100%)',
}
def nen(ten='vetinh'):   # P.nen('vetinh' mặc định|'do'|'do_ruc'|'than'|'dem'|'da'|'den') đầu scenes.py — đổi nền mọi hình R. (nền khác 'do' → tắt lớp bản đồ thương hiệu)
    R().BG = NEN.get(ten, ten); NEN_BD['on'] = ten == 'do'; NEN_BD['vetinh'] = ten == 'vetinh'
def nenbd(on=True): NEN_BD['on'] = on   # P.nenbd(False) — tắt lớp bản đồ Đắk Lắk thương hiệu cho 1 video
CTA_TEN, CTA_CHUC = 'Lê Phong Vũ', 'GĐDA · Tây Nguyên Investment'
FOIL = ("background:linear-gradient(100deg,#7a5a24 0%,#c9a25a 14%,#f6e2a2 24%,#fff6d6 28%,#d9b468 38%,#8c6a2c 52%,#e8c983 64%,#fff1c2 70%,#b88f45 82%,#6e5020 100%);"
        "background-size:240% 100%;background-position:100% 0;-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;"
        "padding:.22em .04em .26em;margin:-.22em -.04em -.26em;filter:drop-shadow(0 1.5px 0 rgba(70,48,12,.95)) drop-shadow(0 10px 22px rgba(0,0,0,.55))")   # đệm để dấu tiếng Việt (Ị, Ũ, Ỗ) không bị cắt
FOIL0 = FOIL
FOIL = _pal(FOIL0)
def _foil_js(sel, t, d=1.6): return f"tl.fromTo('{sel}',{{backgroundPosition:'100% 0'}},{{backgroundPosition:'0% 0',duration:{d},ease:'power2.inOut'}},{t:.2f});"
def cta(a, b, follow, hoi=None, chu=(), ten=CTA_TEN, chuc=CTA_CHUC, nut='Follow', xong='Đã follow', hoi_txt=('ANH CHỊ', 'CÓ CÂU HỎI?')):
    """MẪU KÊU GỌI CUỐI VIDEO — cảnh đồ hoạ nền mặc định + khung nhân vật nhỏ, chữ NHŨ VÀNG:
    hoi=giây câu hỏi/bình luận → chữ nhũ "ANH CHỊ / CÓ CÂU HỎI?" + bong bóng bình luận 3D đang gõ + "BÌNH LUẬN BÊN DƯỚI ↓" (hoi_txt chỉ chữ có trong lời)
    follow=giây chữ "Follow" → chữ nhũ "FOLLOW VŨ" + thẻ kính (chữ ký V · tên · chức danh · nút Follow tự bấm → Đã follow)
    chu=[(CHỮ, giây)] ≤3 chủ đề nói ở câu follow → từng dòng tick vàng"""
    i = _id('cta'); R_ = R(); J = []; t1 = follow
    gl = 'background:rgba(255,248,235,.05);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);box-shadow:inset 0 0 0 1px rgba(232,194,122,.28),0 18px 40px rgba(0,0,0,.45)'
    H = [f'<div class="vc" id="{i}bg" style="left:0;top:0;width:720px;height:1280px;z-index:7;opacity:0;background:{R_.BG}"></div>',
         f'<div class="vc" id="{i}" style="left:0;top:0;width:720px;height:1280px;z-index:8;opacity:0">']
    if hoi is not None:
        H.append(f'<div class="pa" style="position:absolute;left:60px;top:150px;width:600px">'
                 f'<div class="k" style="display:flex;align-items:center;gap:12px;font-family:VCB,sans-serif;font-weight:800;font-size:19px;letter-spacing:4px;color:#E8C27A">'
                 f'<span style="width:28px;height:3px;background:#E8C27A;display:inline-block"></span>BÌNH LUẬN</div><div style="height:34px"></div>'   # anh 28/11: chừa chỗ dấu chữ nhũ, không chồng nhãn BÌNH LUẬN
                 + ''.join(f'<div class="h{k}" style="font-family:VCS,serif;font-weight:700;font-size:{(min(82, int(560 / (len(x) * .6))) if len(x) > 9 else 82) if k else 64}px;white-space:nowrap;line-height:1.08;letter-spacing:.01em;margin-top:{14 if not k else 0}px;{FOIL}">{x}</div>' for k, x in enumerate(hoi_txt))
                 + '</div>'
                 f'<div class="bu" style="position:absolute;left:70px;top:430px;width:300px;height:170px;transform:scale(1.25);transform-origin:0 0">'
                 f'<svg width="300" height="170" viewBox="0 0 300 170"><defs><linearGradient id="{i}b1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a332a"/><stop offset="1" stop-color="#1c1814"/></linearGradient>'
                 f'<linearGradient id="{i}b2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6e2a2"/><stop offset=".5" stop-color="#c9a25a"/><stop offset="1" stop-color="#7a5a24"/></linearGradient></defs>'
                 f'<path d="M30 14 H270 a22 22 0 0 1 22 22 V104 a22 22 0 0 1 -22 22 H96 L58 156 L64 126 H30 a22 22 0 0 1 -22 -22 V36 a22 22 0 0 1 22 -22Z" fill="url(#{i}b1)" stroke="url(#{i}b2)" stroke-width="2.5"/>'
                 f'<path d="M34 22 H262" stroke="#fff" stroke-opacity=".18" stroke-width="3" stroke-linecap="round"/>'
                 + ''.join(f'<circle class="d{k}" cx="{110 + k * 40}" cy="70" r="11" fill="url(#{i}b2)"/>' for k in range(3)) + '</svg></div>'
                 f'<div class="ar" style="position:absolute;left:470px;top:480px;font-family:VCB,sans-serif;font-weight:800;font-size:21px;letter-spacing:2.5px;color:rgba(246,241,231,.8);line-height:1.5">BÌNH LUẬN<br>BÊN DƯỚI <span class="aw" style="display:inline-block;color:#E8C27A">↓</span></div>')
        J += [_foil_js(f'#{i} .h0', hoi - .4), _foil_js(f'#{i} .h1', hoi - .25),
              f"tl.set('#{i} .k',{{opacity:0,x:-14}},0);tl.to('#{i} .k',{{opacity:1,x:0,duration:.5,ease:'expo.out'}},{a + .05:.2f});",
              f"tl.set('#{i} .h0,#{i} .h1',{{opacity:0,y:24}},0);tl.to('#{i} .h0',{{opacity:1,y:0,duration:.7,ease:'expo.out'}},{a + .12:.2f});tl.to('#{i} .h1',{{opacity:1,y:0,duration:.7,ease:'expo.out'}},{a + .22:.2f});",
              f"tl.set('#{i} .bu',{{opacity:0,scale:.7,transformOrigin:'20% 100%'}},0);tl.to('#{i} .bu',{{opacity:1,scale:1,duration:.6,ease:'back.out(2)'}},{hoi - .1:.2f});",
              f"tl.set('#{i} .ar',{{opacity:0,y:10}},0);tl.to('#{i} .ar',{{opacity:1,y:0,duration:.5}},{hoi + .2:.2f});tl.to('#{i} .aw',{{y:8,duration:.35,yoyo:true,repeat:{int(max(1, (t1 - hoi) / .35))},ease:'sine.inOut'}},{hoi + .4:.2f});"]
        J += [f"tl.to('#{i} .d{k}',{{y:-10,duration:.22,yoyo:true,repeat:{int(max(1, (t1 - hoi) / .22))},ease:'sine.inOut'}},{hoi + .2 + k * .12:.2f});" for k in range(3)]
        J.append(f"tl.to('#{i} .pa,#{i} .bu,#{i} .ar',{{opacity:0,y:-30,duration:.35,ease:'power2.in'}},{t1 - .35:.2f});")
    btn = (f'<div class="bt" style="position:relative;margin-left:auto;height:48px;min-width:138px;border-radius:999px;overflow:hidden;font-family:VCB,sans-serif;font-weight:800;font-size:19px">'
           f'<div class="b1" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:linear-gradient(180deg,#F6E2A2,#D2A85A 55%,#B38A42);color:#1a140a;box-shadow:inset 0 1px 0 rgba(255,255,255,.6)">{nut}</div>'
           f'<div class="b2" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:6px;box-shadow:inset 0 0 0 1px rgba(232,194,122,.6);color:#F1D08E;opacity:0">'
           f'<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#E8C27A" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>{xong}</div>'
           f'<div class="rp" style="position:absolute;left:50%;top:50%;width:20px;height:20px;margin:-10px;border-radius:50%;background:rgba(255,255,255,.6);opacity:0"></div></div>')
    H.append(f'<div class="pb" style="position:absolute;left:60px;top:150px;width:600px">'
             f'<div class="k2" style="display:flex;align-items:center;gap:12px;font-family:VCB,sans-serif;font-weight:800;font-size:19px;letter-spacing:4px;color:#E8C27A">'
             f'<span style="width:28px;height:3px;background:#E8C27A;display:inline-block"></span>ĐỪNG BỎ LỠ</div>'
             f'<div class="f1" style="font-family:VCS,serif;font-weight:700;font-size:90px;line-height:1.02;letter-spacing:.01em;margin-top:10px;white-space:nowrap;{FOIL}">FOLLOW VŨ</div>'
             f'<div class="cd" style="display:flex;align-items:center;gap:16px;margin-top:22px;padding:16px 16px 16px 18px;border-radius:20px;{gl}">'
             f'<div style="width:56px;height:56px;flex:none;border-radius:50%;display:flex;align-items:center;justify-content:center;box-shadow:inset 0 0 0 1.5px #E8C27A,0 0 0 4px rgba(232,194,122,.08)">'
             f'<span style="font-family:VCS,serif;font-style:italic;font-weight:700;font-size:32px;{FOIL}">V</span></div>'
             f'<div style="line-height:1.15"><div style="font-family:VCB,sans-serif;font-weight:800;font-size:25px;color:#F6F1E7">{ten}</div>'
             f'<div style="font-family:VSUB,sans-serif;font-weight:500;font-size:16px;letter-spacing:.4px;color:rgba(246,241,231,.6);margin-top:4px">{chuc}</div></div>{btn}</div>'
             f'<div style="margin-top:22px;width:360px">'
             + ''.join(f'<div class="c{k}" style="display:flex;align-items:center;gap:14px;padding:12px 0;border-bottom:1px solid rgba(232,194,122,.22);font-family:VCB,sans-serif;font-weight:800;font-size:24px;letter-spacing:2.5px;color:#F6F1E7">'
                       f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#E8C27A" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10" stroke-opacity=".5"/><path d="M7.5 12.5l3 3 6-6.5"/></svg>{c}</div>' for k, (c, _) in enumerate(chu[:3]))
             + '</div></div></div>')
    tap = t1 + .75
    R_.NBD.append((a, b))
    J += [f"tl.set('#{i}bg,#{i}',{{opacity:1}},{a:.2f});tl.set('#{i}bg,#{i}',{{opacity:0}},{b:.2f});",
          f"tl.set('#{i} .pb',{{opacity:0}},0);tl.set('#{i} .pb',{{opacity:1}},{t1 - .05:.2f});",
          f"tl.set('#{i} .k2',{{opacity:0,x:-14}},0);tl.to('#{i} .k2',{{opacity:1,x:0,duration:.5,ease:'expo.out'}},{t1:.2f});",
          f"tl.set('#{i} .f1',{{opacity:0,y:26,letterSpacing:'.05em'}},0);tl.to('#{i} .f1',{{opacity:1,y:0,letterSpacing:'.01em',duration:.9,ease:'expo.out'}},{t1 + .05:.2f});",
          _foil_js(f'#{i} .f1', t1 + .1, 1.8),
          f"tl.set('#{i} .cd',{{opacity:0,y:18}},0);tl.to('#{i} .cd',{{opacity:1,y:0,duration:.6,ease:'expo.out'}},{t1 + .3:.2f});",
          f"tl.to('#{i} .bt',{{scale:.9,duration:.1,ease:'power2.in'}},{tap:.2f});tl.to('#{i} .bt',{{scale:1,duration:.35,ease:'back.out(2.4)'}},{tap + .1:.2f});",
          f"tl.fromTo('#{i} .rp',{{opacity:.6,scale:0}},{{opacity:0,scale:9,duration:.55,ease:'power2.out'}},{tap + .05:.2f});",
          f"tl.to('#{i} .b1',{{opacity:0,duration:.2}},{tap + .12:.2f});tl.to('#{i} .b2',{{opacity:1,duration:.25}},{tap + .12:.2f});"]
    for k, (c, t) in enumerate(chu[:3]):
        J.append(f"tl.set('#{i} .c{k}',{{opacity:0,x:-16}},0);tl.to('#{i} .c{k}',{{opacity:1,x:0,duration:.45,ease:'expo.out'}},{t:.2f});")
    cues = [(t1, 'whoosh'), (tap, 'pop')] + [(t, 'tick') for _, t in chu[:3]] + ([(hoi - .1, 'pop')] if hoi is not None else [])
    V.full((''.join(H), J, cues)); V.L_full(a, b, 'CTA'); _tr(a)
    import cine; cine.sfx(t1 + .1, 'shimmer')
def vanban(*a, **k):   # ĐÃ BỎ 29/11/2026 — anh bỏ đồ hoạ đơn giản
    raise AssertionError('P.vanban đã bỏ (anh 29/11/2026) — dùng P.hinh với hình 3D chi tiết khớp nội dung; chưa có thì TẠO MỚI trong mg_real.py')
def ds(*a, **k):   # ĐÃ BỎ 29/11/2026 — anh bỏ đồ hoạ đơn giản
    raise AssertionError('P.ds đã bỏ (anh 29/11/2026) — dùng P.hinh với hình 3D chi tiết khớp nội dung; chưa có thì TẠO MỚI trong mg_real.py')
def luu(a, b):   # nhãn nhỏ LƯU LẠI góc trên
    i = _id('luu')
    V.H.append(f'<div class="vc" id="{i}" style="left:40px;top:128px;z-index:30;padding:6px 14px;border-radius:999px;background:rgba(217,181,107,.95);color:#141414;font-family:VCB,sans-serif;font-weight:900;font-size:18px;letter-spacing:2px;opacity:0">LƯU LẠI</div>')
    V.J.append(f"tl.set('#{i}',{{opacity:0}},0);tl.to('#{i}',{{opacity:1,duration:.3}},{a:.2f});tl.set('#{i}',{{opacity:0}},{b:.2f});")
def so(*a, **k):   # ĐÃ BỎ 29/11/2026 — anh bỏ đồ hoạ đơn giản
    raise AssertionError('P.so đã bỏ (anh 29/11/2026) — dùng P.hinh với hình 3D chi tiết khớp nội dung; chưa có thì TẠO MỚI trong mg_real.py')
PRE = [.45]   # P.preroll(giây): hình đồ hoạ dựng sẵn trước mốc cắt
def preroll(s=.45): PRE[0] = s
def hinh(a, b, fn, *args, nen=None, **kw):   # bất kỳ hình nào: P.hinh(a, b, R.caotoc, t0, …) — hình bộ chân thực có nền riêng; tự chuyển cảnh + khung người nói
    i = _id('h'); pre = min(PRE[0], a)   # anh 03/12/2026 (nhịp liền mạch): hình dựng trước 0,45 s (ẩn) → lúc cắt vào đã có hình, không bị khoảng nền trống/khựng
    r = fn(i, a - pre, b, *args, **kw)
    if pre and isinstance(r, tuple):
        import mg_real as _m
        fx = lambda js: re.sub(r"(tl\.set\('#%s(?:bg)?',\{opacity:1\},)-?[\d.]+\)" % i, lambda m: m.group(1) + f'{a:.2f})', js)
        r = (fx(r[0]), [fx(x) if isinstance(x, str) else x for x in r[1]], r[2])
        if _m.NBD and _m.NBD[-1] == (a - pre, b): _m.NBD[-1] = (a, b)
    if isinstance(r, tuple) and len(r) == 3 and 'o={v:0' not in ''.join(map(str, r[1])):   # hình không có số chạy → bỏ tiếng máy đếm (anh 29/11: tiếng đếm lạc ở hình không số)
        r = (r[0], r[1], [c for c in r[2] if c[1] != 'count'])
    if isinstance(r, tuple) and len(r) == 3 and DA_ and any(c[1] == 'count' for c in r[2]):   # số đếm → tiếng máy đếm + chốt (như P.so)
        import cine; os.makedirs(os.path.join(DA_, 'sfx'), exist_ok=True); _sfx_count(os.path.join(DA_, 'sfx', 'countup.wav'))
        for t, n_ in r[2]:
            if n_ == 'count': cine.sfx(t, 'countup')
        r = (r[0], r[1], [c for c in r[2] if c[1] != 'count'])
    if isinstance(r, tuple) and re.search(r'o=\{v:0|_numc', ''.join(map(str, r[1]))) and not kw.get('source'): CHUA_NGUON.append(f'{a:g} s ({fn.__name__})')
    V.full(r); V.L_full(a, b, 'H'); _tr(a); return i
CHUA_NGUON = []   # hình có số chạy mà chưa khai source= → nhắc khi dựng
OVERPASS = 'https://maps.mail.ru/osm/tools/overpass/api/interpreter'
def duong(DA, ref, xa, km='5', *refs_khac):   # vc.py duong DA "QL.14" "Pơng Drang" [km ra ngoài ranh] [ref phụ…] → DA/osm/QL.14.json (đường thật OSM, bỏ tuyến tránh, kéo dài km ra ngoài ranh xã)
    import heapq, urllib.parse, urllib.request, collections
    DA = os.path.abspath(os.path.expanduser(DA)); D = _dtinh(); k = _pick(D, xa); P = [p for r in D[k]['r'] for p in r]
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); m = float(km) / 111
    want = {ref, *refs_khac}
    q = f'[out:json][timeout:120][bbox:{y0 - .25},{x0 - .25},{y1 + .25},{x1 + .25}];(' + ''.join(f'way["highway"]["ref"~"{r}"];' for r in want) + ');out tags geom;'
    for n in range(4):
        try:
            d = json.loads(urllib.request.urlopen(OVERPASS, urllib.parse.urlencode({'data': q}).encode(), timeout=170).read()); break
        except Exception as e:
            if n == 3: sys.exit(f'✖ Overpass lỗi: {e}')
            time.sleep(15)
    kk = lambda p: (round(p[0], 5), round(p[1], 5)); G = collections.defaultdict(dict); ends = []
    for e in d['elements']:
        t = e.get('tags', {}); rs = t.get('ref', '').split(';')
        if not want & set(rs) or 'tránh' in t.get('name', '').lower() or ('CT.02' in rs and not ref.startswith('CT')): continue
        pts = [kk((g['lon'], g['lat'])) for g in e['geometry']]; ends += [pts[0], pts[-1]]
        for a_, b_ in zip(pts, pts[1:]): w = math.dist(a_, b_); G[a_][b_] = w; G[b_][a_] = w
    for n, a_ in enumerate(ends):
        for b_ in ends[n + 1:]:
            if 0 < math.dist(a_, b_) < .003: G[a_][b_] = G[b_][a_] = math.dist(a_, b_)
    if not G: sys.exit(f'✖ không thấy tuyến {ref} quanh {xa}')
    def dj(s0):
        dist = {s0: 0}; prev = {}; pq = [(0, s0)]
        while pq:
            dv, u = heapq.heappop(pq)
            if dv > dist[u]: continue
            for v, w in G[u].items():
                if dv + w < dist.get(v, 1e9): dist[v] = dv + w; prev[v] = u; heapq.heappush(pq, (dv + w, v))
        return dist, prev
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; near = min(G, key=lambda p: math.dist(p, (cx, cy)))
    dist, _ = dj(near); s1 = max(dist, key=dist.get); dist, prev = dj(s1); t_ = max(dist, key=dist.get)   # đoạn dài nhất của thành phần chứa điểm gần tâm xã
    path = [t_]
    while path[-1] != s1: path.append(prev[path[-1]])
    ins = [x0 - m <= p[0] <= x1 + m and y0 - m <= p[1] <= y1 + m for p in path]; best = (0, 0); n = 0
    while n < len(path):
        if ins[n]:
            j = n
            while j < len(path) and ins[j]: j += 1
            if j - n > best[1] - best[0]: best = (n, j)
            n = j
        else: n += 1
    line = path[best[0]:best[1]]
    if len(line) < 2: sys.exit(f'✖ tuyến {ref} không đi qua {xa}')
    os.makedirs(os.path.join(DA, 'osm'), exist_ok=True); f = os.path.join(DA, 'osm', ref.replace('/', '_') + '.json')
    json.dump([list(p) for p in line], open(f, 'w')); print(f'✓ {ref} quanh {D[k]["full"]}: {len(line)} điểm → {f} · scenes.py: P.tuyen("{ref}")')
def tuyen(ref, lab_at=None):   # trong scenes.py: routes=[('QUỐC LỘ 14', P.tuyen('QL.14'), t)] — đọc DA/osm/<ref>.json do vc.py duong tạo
    f = os.path.join(DA_, 'osm', ref.replace('/', '_') + '.json'); assert os.path.exists(f), f'chưa có {f} — chạy: vc.py duong $DA "{ref}" "<xã>"'
    r = {'line': [tuple(p) for p in json.load(open(f))]}
    if lab_at: r['lab_at'] = lab_at
    return r
SUBFW = [712]   # y phụ đề trong cảnh đồ hoạ
SUBSAT = [774]   # y phụ đề trong cảnh BẢN ĐỒ: dải riêng dưới bản đồ (bản đồ hết ở y 768), trên watermark (17/12/2026)
def khungnho(k=.66, phude=785):   # P.khungnho() — khung người nói thu nhỏ còn k lần (đáy giữ nguyên y 900), phụ đề hạ theo → đồ hoạ R.t3d cao tới y ~740 (anh 15/12/2026)
    SUBFW[0] = phude; EXTRA.append('#pip{scale:%s!important}' % k)
REELS = [False]
def reels(phude=888):   # P.reels() đầu scenes.py — CHUẨN VÙNG AN TOÀN REELS theo ảnh anh gửi 15/12/2026: x 33–686, y 141–1032, từ y 746 trở xuống x ≤ 614. Bỏ khung người nói; đồ hoạ y 290–880; phụ đề giữa khung; nền bản đồ Đắk Lắk + tên nằm dưới vùng an toàn (y > 1036)
    REELS[0] = True; SUBFW[0] = phude; EXTRA.append("[id^=cta]:not([id$=bg]):not(svg *){translate:0 120px;scale:1.07;transform-origin:360px 150px}.mix{width:532px!important;max-width:532px!important;box-sizing:border-box!important}")
PIPMAP = [False]   # anh 03/12/2026: MẶC ĐỊNH bản đồ không khung người nói, to nhất có thể · P.pipmap(True) hoặc P.sat(..., pip=True) để hiện lại
def pipmap(on=True): PIPMAP[0] = bool(on)
FIT_NOPIP = (620, 490, 522, 360)   # (rộng, cao, y tâm, x tâm): ranh/tuyến/ghim nằm gọn vùng an toàn Reels/TikTok x 50–670, y 200–880 (anh 03/12/2026)
def sat(a, b, names=(), pip=None, **kw):   # bản đồ vệ tinh: xã/phường · routes · pins · pip=False: bỏ khung người nói, bản đồ to nhất
    pip = PIPMAP[0] if pip is None else pip
    if not pip: kw.setdefault('fit', FIT_NOPIP)
    V.full(map_ranh(_id('sat'), a, b, names, **kw)); V.L_full(a, b, 'SAT')
    if not pip and (a, b) in V.PIPS: V.PIPS.remove((a, b))
def bay(a, b, chang, **kw): import bay as m; return m.bay(a, b, chang, **kw)   # P.bay — một cú bay liền tỉnh → xã → tuyến → khu đất (bay.py)
def quyhoach(a, b, xa, moc, **kw): import bay as m; return m.quyhoach(a, b, xa, moc, **kw)   # P.quyhoach — hiện trạng → 2030 → 2050
def tacdong(a, b, diem, ten, phut, **kw): import bay as m; return m.tacdong(a, b, diem, ten, phut, **kw)   # P.tacdong — vùng phút di chuyển
def flycam(a, b, chang, **kw):   # P.flycam — PHIM QUY HOẠCH MỘT CÚ MÁY (flycam/flycam.py, 18/12/2026)
    d = os.path.expanduser('~/.vucut/repo/flycam'); d in sys.path or sys.path.insert(0, d); import flycam as m; return m.flycam(a, b, chang, **kw)
def R():
    import mg_real as m; return m

# ---------- dùng trong build.py ----------
V = DA_ = None; WD = []; K = 0; SUBS = []; KIN = []; EXTRA = []; SPK = []
def init(v, da):
    global V, DA_, WD
    V, DA_, WD = v, da, _load(da); nen()   # nền mặc định: VỆ TINH (17/12/2026; trước: đỏ trầm — P.phong('cu'))
PEND = []   # phần còn lại của 1 từ gộp trong lời ('Đắk Lắk') khi subs.py viết tách ('Đắk Lắk' 2 chữ)
def _take(tok, spec):
    global K
    if PEND:
        w, part = PEND.pop(0)
        assert _norm(part) == _norm(tok), f"lệch từ ({w['start']}s): viết '{tok}' ≠ lời '{part}' (trong '{w['word']}') — {spec}"
        return dict(w, word=part)
    assert K < len(WD), f'hết lời mà còn chữ "{tok}" trong: {spec}'
    w = WD[K]; K += 1; nw, nt = _norm(w['word']), _norm(tok)
    if nw == nt: return w
    wp, tp = w['word'].split(), nt.split()
    if len(wp) > 1 and _norm(wp[0]) == nt:   # lời gộp, viết tách → nhận dần từng chữ
        PEND.extend((w, x) for x in wp[1:]); return dict(w, word=wp[0])
    if len(tp) > 1 and nw == tp[0]:          # lời tách, viết gộp ('Đắk_Lắk' hay 'Đắk Lắk' trong 1 khoá) → gom các từ lời
        ws = [w]
        while len(ws) < len(tp) and K < len(WD): ws.append(WD[K]); K += 1
        if _norm(' '.join(x['word'] for x in ws)) == nt: return dict(w, word=' '.join(x['word'] for x in ws), end=ws[-1].get('end'))
    raise AssertionError(f"lệch từ #{K - 1} ({w['start']}s): viết '{tok}' ≠ lời '{w['word']}' — {spec}")
def sub(spec, top=None):   # 'chữ | dòng 2 [g:từ khoá]' · [s:] đỏ [l:] xanh lá [g:] vàng · [sxl:] [lxl:] [gxl:] to · top None = tự theo cảnh
    spec = re.sub(r'\]([.,?!:;…]+)', r'\1]', spec)   # dấu câu viết sau ] → đưa vào trong từ khoá
    parts, toks, j = [], spec.replace('|', ' | ').split(), 0
    while j < len(toks):
        tk = toks[j]
        if tk == '|': parts.append('br')
        elif tk.startswith('['):
            kind, first = tk[1:].split(':', 1); grp = [first]
            while not grp[-1].endswith(']'): j += 1; grp.append(toks[j])
            grp[-1] = grp[-1][:-1]; ws = [_take(g, spec) for g in grp]
            parts.append(({'sxl': 'xl'}.get(kind, kind), ' '.join(w['word'] for w in ws), ws[0]['start']))
        else:
            w = _take(tk, spec); parts.append(('w', w['word'], w['start']))
        j += 1
    SUBS.append((parts, top))
def skip(spec):
    for tk in spec.split(): _take(tk, spec)
def kinetic(kid): KIN.append(kid)
def hook(text, **kw):
    if len(text) >= 8: kw.setdefault('size', min(100, int(520 / (len(text) * .62))))
    V.hook(text, **kw)
def speaker(t, j): SPK.append((t, {'trai': 0, 'trái': 0, 'phai': -1, 'phải': -1}.get(j, j)))   # ép người nói từ giây t (khung nhỏ)
def hide(css_sel): EXTRA.append(css_sel + '{display:none!important}')
# ---------- TỪ KHOÁ PHỤ ĐỀ (anh Vũ chọn 29/11/2026): màu NẮNG CAO NGUYÊN (gradient ngang) + HIỆN GỌN, VỆT SÁNG lướt 1 lần ----------
KW_GRAD = {'s': 'linear-gradient(90deg,#FF8A5B,#E62E3D)',     # đỏ: cam → đỏ
           'gold': 'linear-gradient(90deg,#FFE27A,#FF9F1C)',  # vàng: vàng → cam
           'green': 'linear-gradient(90deg,#7CF5D3,#21C26B)'} # xanh lá: ngọc → lá
_SHEEN = 'linear-gradient(100deg,rgba(255,255,255,0) 40%,rgba(255,255,255,.92) 50%,rgba(255,255,255,0) 60%)'
KW_CSS = ''.join(f'.mix .s{sel}{{background-image:{_SHEEN},{g}!important;background-size:250% 100%,100% 100%!important;background-repeat:no-repeat!important;'
                 f'background-position:140% 0%,0% 0%;filter:none!important}}' for sel, g in (('', KW_GRAD['s']), ('.gold', KW_GRAD['gold']), ('.green', KW_GRAD['green'])))
KW_CSS += '.mix .s{padding:.36em .1em .3em!important;margin:-.36em -.04em -.3em!important}'   # chừa chỗ dấu chồng (Ấ Ổ Ỷ Ộ) — chữ tô gradient chỉ hiện trong khung nền
KW_JS = ("VC.serif=function(el,t){tl.set(el,{scale:.92,transformOrigin:'50% 60%',backgroundPosition:'140% 0%, 0% 0%'},0);"
         "tl.to(el,{opacity:1,scale:1,duration:.3,ease:'power2.out'},t);"
         "tl.to(el,{backgroundPosition:'-40% 0%, 0% 0%',duration:.7,ease:'power2.inOut'},t+.15);};")
MORPH_JS = ("VC.mcut=function(t){tl.to('#root',{scale:1.055,filter:'blur(2.5px)',duration:.22,ease:'power2.in',transformOrigin:'50% 45%'},t-.22);"
  "tl.set('#root',{scale:1.055,filter:'blur(2.5px)'},t);tl.to('#root',{scale:1,filter:'blur(0px)',duration:.5,ease:'power3.out'},t);"
  "tl.set('#root',{filter:'none'},t+.52);};"
  "VC.shrink=function(a,e){var f=VC._ff||[.5,.38],s=.348,L=Math.max(0,Math.min(220,f[0]*720-250)),T=Math.max(0,Math.min(740,f[1]*1280-250));"
  "var px=436-L*s,py=676-T*s,ct=Math.max(0,T-26/s),cl=Math.max(0,L-10/s),cb=Math.max(0,1280-(T+224/s)),cr=Math.max(0,720-(L+190/s)),D=.55;"
  "gsap.set('#pipImg',{left:-L*s,top:-T*s,width:720*s,height:1280*s});"
  "tl.set('#personWrap',{transformOrigin:'0px 0px',scale:1,x:0,y:0,clipPath:'inset(0px 0px 0px 0px round 0px)',filter:'contrast(1) saturate(1) brightness(1)',zIndex:9,autoAlpha:1},a);"
  "var C1=.25;tl.to('#personWrap',{clipPath:'inset('+ct+'px '+cr+'px '+cb+'px '+cl+'px round '+(18/s)+'px)',filter:'contrast(1.1) saturate(.84) brightness(.97)',duration:C1,ease:'power2.out'},a);"
  "tl.to('#personWrap',{scale:s,x:px,y:py,duration:D,ease:'expo.inOut'},a+C1);"
  "tl.set('#personWrap',{autoAlpha:0,zIndex:1},a+C1+D);tl.set('#pip',{opacity:0,scale:1},a);tl.to('#pip',{opacity:1,duration:.12},a+C1+D-.06);tl.set('#pip',{opacity:0},e);"
  "tl.set('#personWrap',{transformOrigin:VC._fo||'50% 38%',scale:1,x:0,y:0,clipPath:'none',filter:'none',zIndex:1,autoAlpha:1},e);};"
  "VC.ccut=function(t){tl.set('#root',{scale:1.018,transformOrigin:'50% 45%'},t);tl.to('#root',{scale:1,duration:1.1,ease:'sine.out'},t);};"   # anh 03/12/2026: bỏ nảy 1.04/0,4 s (gây khựng) → cắt liền, trôi rất nhẹ 1,1 s
  "VC.scut=function(t,d){tl.to('#root',{x:-90*d,filter:'blur(6px)',duration:.14,ease:'power2.in'},t-.14);tl.set('#root',{x:110*d},t);"
  "tl.to('#root',{x:0,filter:'blur(0px)',duration:.3,ease:'power3.out'},t);tl.set('#root',{filter:'none'},t+.32);};"
  "VC.fcut=function(t){tl.to('#root',{filter:'blur(12px) brightness(.8)',duration:.2,ease:'power2.in'},t-.2);tl.set('#root',{filter:'blur(12px) brightness(.8)'},t);"
  "tl.to('#root',{filter:'blur(0px) brightness(1)',duration:.32,ease:'power2.out'},t);tl.set('#root',{filter:'none'},t+.34);};")
CHUYEN = {'kieu': 'cat', 'thu': set()}   # anh chọn 27/11: B · cắt gọn
def chuyen(kieu='da'):   # P.chuyen('da'|'cat'|'truot'|'net') — kiểu chuyển cảnh: đà đẩy vào · cắt gọn · trượt ngang · lấy nét
    CHUYEN['kieu'] = kieu
def thu(t):   # P.thu(giây) — mốc mặt→đồ hoạ này: người THU MƯỢT vào khung kính nhỏ (anh 27/11, dùng ở mở đầu)
    CHUYEN['thu'].add(round(t, 2))
def _morph():   # anh 27/11 (bản 6): CHUYỂN CẢNH TỰ NHIÊN, LIỀN MẠCH — cắt theo đà chuyển động (momentum cut): cảnh cũ đẩy nhẹ vào 0,22 s → cắt gọn → cảnh mới tiếp đà và chậm lại; không tấm phủ, không chớp, không hoà trộn; mặt ẩn trong cảnh đồ hoạ
    if getattr(V, '_morph_on', False): return
    V._morph_on = True
    face = [(a, b) for n, a, b in V.LAYOUT if n == 'P']; fe = {round(b, 2) for a, b in face}; fs = {round(a, 2) for a, b in face}
    gr = sorted((a, b) for n, a, b in V.LAYOUT if n not in ('P', 'SPLIT'))
    ga = {round(a, 2) for a, b in gr}; gb = {round(b, 2) for a, b in gr}
    cuts = sorted(((fe & ga) | (gb & fs) | (gb & ga)) - {0})
    rx = re.compile(r"VC\.(wipe|whip|zoomThrough|flash|glitch)\(")
    for k, x in enumerate(V.J):
        if isinstance(x, str) and rx.match(x): V.J[k] = ''
    V.J.insert(0, MORPH_JS + KW_JS)
    orig = V.pip_apply
    def pa():
        orig()
        for k, x in enumerate(V.J):
            m = re.fullmatch(r"VC\.pip\(([\d.]+),([\d.]+)\);", x) if isinstance(x, str) else None
            if m and round(float(m.group(1)), 2) in CHUYEN['thu']: V.J[k] = ''
    V.pip_apply = pa
    TH = CHUYEN['thu']
    for n, t in enumerate(cuts):
        if t in TH: continue
        k = CHUYEN['kieu']
        V.J.append({'da': f"VC.mcut({t});", 'cat': f"VC.ccut({t});", 'truot': f"VC.scut({t},{1 if n % 2 == 0 else -1});", 'net': f"VC.fcut({t});"}[k])
        if k != 'cat': V.cue(t - .2, 'whoosh')
    for a_, b_ in gr:   # mặt không lẫn vào đồ hoạ
        if round(a_, 2) in TH and round(a_, 2) in fe:
            e_ = b_
            for a2, b2 in gr:
                if abs(a2 - e_) < .15: e_ = b2
            V.J.append(f"VC.shrink({a_},{e_});"); V.cue(a_, 'whoosh'); continue
        if round(a_, 2) in fe: V.J.append(f"tl.set('#personWrap',{{autoAlpha:0}},{a_ + .01:.2f});")
        if round(b_, 2) in fs: V.J.append(f"tl.set('#personWrap',{{autoAlpha:1}},{b_:.2f});")
def finish():
    if REELS[0]: V.PIPS.clear()
    _nhandien()
    _morph()
    assert K == len(WD), f"còn {len(WD) - K} từ chưa lên phụ đề, từ '{WD[K]['word']}' ({WD[K]['start']}s)"
    T = V.T; cuts = sorted({0, T} | {x for _, a, b in V.LAYOUT for x in (a, b)})
    FW = [(a, b) for n, a, b in V.LAYOUT if n not in ('P', 'SPLIT')]; SW = [(a, b) for n, a, b in V.LAYOUT if n == 'SPLIT']; MW = [(a, b) for n, a, b in V.LAYOUT if n == 'SAT' and (a, b) not in V.PIPS]
    inw = lambda t, ws: any(a - .01 <= t < b for a, b in ws)
    for n, (parts, top) in enumerate(SUBS):
        ts = [p[2] for p in parts if p != 'br']; t0 = ts[0]
        for c in cuts:
            if t0 + .01 < c < min(ts[-1] - .01, T - .05): print(f'  ⚠ cụm sb{n} ({t0}s) vắt qua mốc {c} → tách cụm hoặc dời mốc')
        nxt = next((next(p[2] for p in q if p != 'br') for q, _ in SUBS[n + 1:]), T)
        cut_ = next((c for c in cuts if c > t0 + .01), T)
        if top is None: top = 478 if inw(t0, SW) else (SUBSAT[0] if SUBFW[0] == 712 and inw(t0, MW) else SUBFW[0]) if inw(t0, FW) else 780
        V.mix(f'sb{n}', parts, top, **(dict(left=78, width=532) if REELS[0] else {}), out=round(min(nxt - .1, cut_ - .2, T - .2), 2))
    sp = os.path.join(DA_, 'speakers.json'); SP = json.load(open(sp)) if os.path.exists(sp) else {}
    if len(SP.get('faces', [])) >= 2:
        W = sorted((a, b) for n, a, b in V.LAYOUT if n not in ('P', 'SPLIT'))
        seg = sorted(SP['seg'] + [[t, t, j] for t, j in SPK])
        def who(t): return ([j for a, b, j in seg if a - .05 <= t] or [seg[0][2]])[-1]
        for a, b in W:
            for t in [a] + [s[0] for s in seg if a < s[0] < b]:
                fx, fy = SP['faces'][who(t)]; L = max(0, min(220, fx * 720 - 250)) * .348; Tp = max(0, min(740, fy * 1280 - 250)) * .348
                V.J.append(f"tl.set('#pipImg',{{left:{-L:.1f},top:{-Tp:.1f}}},{max(0, t - .02):.2f});")
    json.dump([[n, a, b] for n, a, b in V.LAYOUT], open(os.path.join(DA_, 'layout.json'), 'w'))
    _s3d_wait()
    shutil.copy(os.path.join(ENGINE, 'assets', 'fonts', 'BeVietnamPro-ExtraBold.ttf'), os.path.join(DA_, 'build', 'BVN.ttf'))
    _nen_bd()
    _wm_html()
    V.H.append('<style>@font-face{font-family:BVNT;font-weight:800;src:url(BVN.ttf)}</style><style id="phude">' + font_css() + lpv_css() + CSS + KW_CSS + ''.join(KCSS.replace('#K', '#' + k) for k in KIN) + ''.join(EXTRA) + '</style>')
    if CHUA_NGUON: print('  · hình có số, chưa khai source= (chỉ ghi nếu biết chắc văn bản/báo):', ', '.join(CHUA_NGUON))
    print(f'  ✓ phụ đề: {len(SUBS)} cụm · {len(WD)} từ')

def kiemtra(DA=None):   # vc.py kiemtra [DA] — soát nhanh sau mỗi lần sửa công cụ (27/11/2026)
    """1) nạp được mọi module + JS không lỗi cú pháp  2) có DA: dựng lại, chụp 16 khung, so với bản chụp mốc DA/qc_mau (lần đầu → lưu làm mốc)"""
    import importlib, numpy as np; from PIL import Image
    vc = VC(); ok = True; sys.path[:0] = [os.path.join(vc, 'scripts'), T_DIR]
    for m in ('vc_build', 'vc_patch', 'cine', 'mg_real', 'theme'):
        try: importlib.import_module(m); print(f'  ✓ {m}')
        except Exception as e: ok = False; print(f'  ✖ {m}: {e}')
    for f in (os.path.join(vc, 'assets', 'vucut.js'), os.path.join(T_DIR, 'qc_gate.cjs'), os.path.join(vc, 'scripts', 'preview.mjs')):
        r = subprocess.run(['node', '--check', f], capture_output=True, text=True)
        ok &= r.returncode == 0; print(('  ✓ ' if r.returncode == 0 else '  ✖ ') + os.path.basename(f) + ('' if r.returncode == 0 else ' ' + r.stderr[-300:]))
    import ast, mg_real as _m   # danh mục khớp mã: tên hình + tên tham số
    F = {n.name: [x.arg for x in n.args.args + n.args.kwonlyargs] for n in ast.parse(open(_m.__file__, encoding='utf-8').read()).body if isinstance(n, ast.FunctionDef)}
    sai = [f"{f}({', '.join(k for k in re.findall(r'(?<![A-Za-z_])([a-z_]+)=', a) if k not in F.get(f, ()))})" for L in _dmuc().values() for l in L for f, a in re.findall(r'`(\w+)\(([^`]*)\)`', l) if f not in F or any(k not in F[f] for k in re.findall(r'(?<![A-Za-z_])([a-z_]+)=', a))]
    ok &= not sai; print('  ✓ danh mục hình khớp mã' if not sai else '  ✖ danh mục lệch mã: ' + ' '.join(sai))
    if DA:
        DA = os.path.abspath(os.path.expanduser(DA)); build(DA)
        T = json.load(open(os.path.join(DA, 'state.json')))['T']; ts = ','.join(f'{T * (k + .5) / 16:.2f}' for k in range(16))
        q = os.path.join(DA, 'qc_moi'); mau = os.path.join(DA, 'qc_mau'); subprocess.run(['rm', '-rf', q])
        subprocess.run(['node', os.path.join(vc, 'scripts', 'preview.mjs'), os.path.join(DA, 'build'), os.path.join(DA, 'frames'), '30', 'probe', ts, q], capture_output=True)
        if not os.path.isdir(mau): shutil.copytree(q, mau); print(f'  · lưu {len(os.listdir(q))} khung làm MỐC ở {mau} — lần sau chạy lại để so')
        else:
            for f in sorted(os.listdir(q), key=lambda x: float(x[2:-4])):
                if not os.path.exists(os.path.join(mau, f)): print(f'  ? {f} không có trong mốc'); continue
                d = np.abs(np.asarray(Image.open(os.path.join(q, f)).convert('RGB')).astype(int) - np.asarray(Image.open(os.path.join(mau, f)).convert('RGB')).astype(int)).max(2)
                pc = (d > 40).mean() * 100; ok &= pc < 1; print(f"  {'✓' if pc < 1 else '⚠'} {f[2:-4]} s · khác {pc:.2f}% điểm ảnh")
    print('✅ KIỂM TRA ĐẠT' if ok else '✖ KIỂM TRA CÓ LỖI — xem dòng ✖/⚠ ở trên'); return ok

def _dmuc():   # danh mục hình theo chủ đề: engine/reference/danh_muc.md → {chủ đề: [dòng]}
    D, k = {}, None
    for l in open(os.path.join(ENGINE, 'reference', 'danh_muc.md'), encoding='utf-8'):
        if l.startswith('## '): k = l[3:].strip(); D[k] = []
        elif k and l.startswith('- '): D[k].append(l.rstrip())
    return D
def danhmuc(*q):   # vc.py hinh [chủ đề | tên hình | từ khoá…] — in hình R. + tham số, chỉ phần cần
    D = _dmuc()
    if not q: print('CHỦ ĐỀ:', ' · '.join(D)); return
    for k, L in D.items():
        hit = L if any(_plain(x) in _plain(k) for x in q) else [l for l in L if any(_plain(x) in _plain(l) for x in q)]
        if hit: print(f'[{k}]'); print('\n'.join(hit))
def keo(DA, giay='0.5'):   # vc.py keo DA [0.5] — video kết thúc đúng n giây sau lời cuối: thiếu thì giữ khung cuối, thừa thì cắt (tự chạy trong cut; anh chốt 0,5 s ngày 17/12/2026, trước 1,7)
    DA = os.path.abspath(os.path.expanduser(DA)); sp = os.path.join(DA, 'state.json'); S = json.load(open(sp)); c = S['video']; tam = c[:-4] + '_keo.mp4'
    cuoi = _load(DA)[-1]['end']; T = round(cuoi + float(giay), 2)
    if abs(T - S['T']) <= .05: print(f"  · đã đủ: lời cuối hết ở {cuoi:.2f} s, video {S['T']} s"); return
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', c, '-vf', f"tpad=stop_mode=clone:stop_duration={max(0, T - S['T']) + .5:.2f}", '-af', 'apad', '-t', str(T), '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', tam], check=True)
    fr = os.path.join(DA, 'frames'); F = sorted(x for x in os.listdir(fr) if x.endswith('.jpg')) if os.path.isdir(fr) else []   # khung người nói: lặp khung cuối
    for k in range(len(F) + 1, int(T * 30) + 3) if F else (): shutil.copy(os.path.join(fr, F[-1]), os.path.join(fr, f'{k:05d}.jpg'))
    os.replace(tam, c); S['T'] = T; json.dump(S, open(sp, 'w'), ensure_ascii=False, indent=1); print(f'  ✓ video dài {T} s (lời cuối hết ở {cuoi:.2f} s)')
def amduong(DA, video='', ra=''):   # vc.py amduong DA [video] [ra.mp4] — âm tuyến đường nương theo giọng, theo DA/amduong.json (xem đầu quyhoach/amduong.py)
    DA = os.path.abspath(os.path.expanduser(DA)); video = os.path.join(DA, video) if video else max((f for f in glob.glob(os.path.join(DA, 'out_v*.mp4')) if not f.endswith('_am.mp4')), key=os.path.getmtime); ra = os.path.join(DA, ra or os.path.basename(video)[:-4] + '_am.mp4')
    subprocess.run([sys.executable, '-X', 'utf8', os.path.expanduser('~/.vucut/repo/quyhoach/amduong.py'), DA, video, ra], check=True); kiemxuat(DA, ra)

if __name__ == '__main__':
    c, *a = sys.argv[1:]
    {'setup': setup, 'go': go, 'cut': cut, 'build': build, 'out': out, 'wait': wait, 'grid': grid, 'ranh': ranh_tra, 'speakers': speakers, 'xem': xem, 'diadanh': diadanh, 'sb': sb, 'kiemtra': kiemtra, 'keo': keo, 'kiemxuat': kiemxuat, 'hinh': danhmuc, 'amduong': amduong, 'nhap': nhap, 'duong': duong}[c](*a)
