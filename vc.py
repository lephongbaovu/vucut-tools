"""vc.py · vucut: setup | go VIDEO DA [thu] | cut DA ["sai=>đúng"…] [--keep a-b] [--drop a-b] | build DA | xem DA giây… | out DA | wait DA | grid DA [video] [giây…] | kiemxuat DA | kiemtra [DA] | ranh [tên…] | duong DA "QL.14" "xã" | amduong DA | pcnhan KETQUA GOI
Trong build.py (tự sinh): import vc as P → P.flycam / P.noi / P.hud / P.hook / P.cta / P.sub / P.skip / P.tuyen (hồn của cách dựng 21/12/2026)"""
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
        for a, b in sorted(NBD):
            if mg and a <= mg[-1][1] + .02: mg[-1][1] = max(mg[-1][1], b)
            else: mg.append([a, b])
        for a, b in mg: V.J.append(f"tl.set('#wmk',{{autoAlpha:0}},{a:.2f});tl.set('#wmk',{{autoAlpha:1}},{b:.2f});")

# ---------- NỀN THƯƠNG HIỆU: bản đồ Đắk Lắk dập chìm (anh Vũ duyệt 28/11/2026 — mặc định mọi cảnh đồ hoạ) ----------
NEN_BD = {'on': False, 'vetinh': True}
NBD = []   # khoảng có nền vệ tinh (cảnh CTA)
BG = '#0b1118'
NEN_XA = []   # (giây, thư mục phim P.flycam) → nền đồ hoạ dùng đúng ảnh vệ tinh nơi đó (17/12/2026)
def _nen_xa(jd, out):
    from PIL import Image, ImageEnhance; Image.MAX_IMAGE_PIXELS = None
    f = os.path.join(jd, 'sat.jpg'); im = Image.open(f).convert('RGB'); W, H = im.size; h = H * .62; w = h * 9 / 16
    im = im.crop((int(W / 2 - w / 2), int(H / 2 - h / 2), int(W / 2 + w / 2), int(H / 2 + h / 2))).resize((1188, 2112), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(.62); L = sum(im.resize((1, 1), Image.BOX).getpixel((0, 0))) / 3; ImageEnhance.Brightness(im).enhance(min(.8, 46 / max(8, L))).save(out, quality=90)
def _nen_bd():   # 1 lớp SVG chung (z 7, sau mọi nền cảnh, trước watermark); bật đúng các khoảng cảnh đồ hoạ (R.NBD)
    iv = sorted(NBD); mg = []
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
    if not mg: V.H.append('<div id="nenbd" style="display:none"></div>')
LOGO_V = 'M78 107H392V133H302L488 617L642 133H562V107H756V133H669L460 797H432L172 133H78Z'   # logo chữ V có chân + © của anh Vũ
NHANDIEN = {'on': True, 'logo': True}
def _nhandien():
    if not NHANDIEN['on']: return
    V.PIPS.clear()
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

def _skill_copy(vc):   # chép skill sang ~/.vucut/skill + vá preview.mjs (lắp chuỗi khung 3D) — skill gốc chỉ đọc
    dst = os.path.join(HOME, 'skill')
    if not os.path.isdir(os.path.join(ENGINE, 'scripts')): raise SystemExit('✖ thiếu ~/.vucut/repo/engine — chạy lại lệnh Cài (git clone vucut-tools); không dùng mã cũ trong thư mục skill')
    vc = ENGINE
    if os.path.abspath(vc) != dst: subprocess.run(['rm', '-rf', dst]); shutil.copytree(vc, dst)
    pm = os.path.join(dst, 'scripts', 'preview.mjs'); s = open(pm, encoding='utf-8').read()
    if PREVIEW_PATCH[0] in s: open(pm, 'w', encoding='utf-8').write(s.replace(PREVIEW_PATCH[0], PREVIEW_PATCH[1], 1))
    elif PREVIEW_PATCH[1] not in s: print('  ⚠ không vá được preview.mjs — bản đồ 3D sẽ đứng hình')
    return dst

# ---------- lệnh ----------
def setup(vc):
    os.makedirs(T_DIR, exist_ok=True); vc = _skill_copy(os.path.abspath(vc)); open(VCP, 'w').write(vc)   # bản chép đã vá preview.mjs (bản đồ 3D)
    sh(f'cp {vc}/tools/* {T_DIR}/')
    font_css()
    sh('python3 -c "import onnxruntime" 2>/dev/null || pip install -q --break-system-packages onnxruntime')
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
tăng lập	Tân Lập
eco cup	Ea Cuôr Kăp
trục bỏ cây giáp	trục Võ Nguyên Giáp
Câm Leo	Kom Leo
Người Chí Thanh	Nguyễn Chí Thanh
Tăn Lập	Tân Lập
săn góp	sân golf
Hồ E cao	hồ Ea Kao
hồ E tam	hồ Ea Tam
hồ E nhái	hồ Ea Nhái
Eca Nét	Ea Knuếc
mặt độ xây dựng	mật độ xây dựng
nghị dưỡng	nghỉ dưỡng
bãi đồ xe	bãi đỗ xe
bắt đầu sản đã lắc	bất động sản Đắk Lắk
nhà liên kề	nhà liền kề
căn liên kề	căn liền kề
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
    keo(DA)   # tự giữ kết 0,5 s sau lời cuối (17/12/2026)
    st = json.load(open(os.path.join(DA, 'state.json')))
    print(f"T = {st['T']} · mặt {st.get('face')}  — nháp phụ đề (lời chính xác để viết subs.py):")
    for c in _chunks(_load(DA)):
        tk = [f"[g:{w['word']}]" if re.search(r'\d', w['word']) else w['word'] for w in c]
        print(f"  {c[0]['start']:6.2f}  {' '.join(tk)}")

# địa danh cấp xã/phường KHÔNG trùng nghĩa thường (lọc khi dò tự động)
DD_BO = set()

def _assemble(DA):
    st = json.load(open(os.path.join(DA, 'state.json'))); sc = open(os.path.join(DA, 'scenes.py'), encoding='utf-8').read()
    kind = (re.search(r"KIND\s*=\s*'(\w+)'", sc) or [0, 'phantich'])[1]; vc = VC()
    head = os.path.join(DA, 'facetrack.json'); face = tuple(st.get('face') or (.5, .38))
    src = (f"import sys, os; sys.path[:0] = [r'{vc}/scripts', r'{T_DIR}']\n"
           "import vc_build as V, vc_patch, cine as C, vc as P\n"
           f"V.init(T={st['T']}, face={face}, head=r'{head}', kind='{kind}')\n"
           f"C.init(r'{DA}'); P.init(V, r'{DA}')\n# ---- scenes.py ----\n{sc}\n# ---- hết scenes ----\n"
           f"exec(open(r'{DA}/subs.py', encoding='utf-8').read())\nP.finish()\n"
           f"V.finish(r'{DA}/build/master.html', r'{DA}/cues.json', shell=r'{vc}/assets/template/vucut_9x16_v4.html')\n")
    open(os.path.join(DA, 'build.py'), 'w', encoding='utf-8').write(src)

def build(DA):
    DA = os.path.abspath(os.path.expanduser(DA)); _assemble(DA)
    sh(f'python3 -X utf8 {DA}/build.py', keep=r'⚠|✖|TỶ LỆ:|mặt vắng|phụ đề|flycam|khung \d+/|phong cách|Error|Traceback|line \d+|^\w+Error', tail=30)
    lay = json.load(open(os.path.join(DA, 'layout.json')))   # mốc các lớp → chú thích cho cổng đọc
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
        CL = json.load(open(j('cues_lite.json'))); SO_ = [(w['start'] - .12, w['end'] + .1) for w in _load(DA) if re.search(r'\d', w['word'])]; n_ = 0   # anh Vũ 28/12/2026: không tiếng nào che lúc đọc số
        for q in CL:
            if q['s'] not in ('tick', 'hit') and any(q['t'] < y and q['t'] + .55 > x for x, y in SO_): q['db'] = q.get('db', -13) - 9; n_ += 1
        json.dump(CL, open(j('cues_lite.json'), 'w')); print(f'  · {n_} tiếng hiệu ứng rơi vào lúc đọc số → hạ 9 dB')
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
def pcnhan(kq, pcd):   # nhận khung thô dựng trên máy anh Vũ (flycam.exe) vào bộ đệm s3d/raw* rồi build lại là chỉ ghép
    import shutil; kq, pcd = os.path.expanduser(kq), os.path.expanduser(pcd); J = json.load(open(os.path.join(pcd, 'khoa.json'))); rw = J['raw']; n = thieu = 0
    for i, k in J['khoa'].items():
        i = int(i); fa, fd = os.path.join(kq, f'{i:04d}.jpg'), os.path.join(kq, f'{i:04d}d.png')
        if not (os.path.exists(fa) and os.path.exists(fd) and os.path.getsize(fd) > 1000): thieu += 1; continue
        shutil.copy2(fa, os.path.join(rw, f'{i:04d}.jpg')); shutil.copy2(fd, os.path.join(rw, f'{i:04d}d.png')); open(os.path.join(rw, f'{i:04d}.k'), 'w').write(k); n += 1
    print(f'✓ nhận {n} khung thô vào {rw}' + (f' · ⚠ còn thiếu {thieu} khung (chạy lại DUNG_NEN.bat, nó tự làm tiếp)' if thieu else ' · đủ → build lại'))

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
            cs = [c for c in _cuts(DA) if .3 < c < st['T'] - .3][:4] or [st['T'] * k / 5 for k in range(1, 5)]   # phim liền không có mốc cắt → 4 giây rải đều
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
VUNG = {}   # vùng tự khai báo dùng như 1 xã
S3D_PAR = max(1, min(3, os.cpu_count() or 1)); S3D_Q = []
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


# ---------- ảnh vệ tinh Google + độ cao AWS Terrain (dùng cho P.flycam) ----------
# → trình dựng (preview.mjs đã vá ở setup) lắp khung theo giây qua <img data-seq>. Mọi bản đồ đều 3D (bản 2D đã bỏ 27/11/2026); d3= chỉ giữ cho tương thích.
PREVIEW_PATCH = ("    window.__timelines.master.seek(t, false);\n  }, [frameFile",
                 "    window.__timelines.master.seek(t, false);\n"
                 "    for (const el of document.querySelectorAll('img[data-seq]')) {   // vucut-tools: chuỗi khung dựng sẵn (bản đồ 3D)\n"
                 "      const src = el.dataset.seq.replace('%04d', String(+el.dataset.f || 0).padStart(4, '0'));\n"
                 "      if (el.getAttribute('src') !== src) { el.setAttribute('src', src); await el.decode().catch(() => {}); } }\n"
                 "  }, [frameFile")
ENGINE = os.path.join(HOME, 'repo', 'engine')   # 27/11/2026: toàn bộ mã dựng nằm trong kho vucut-tools/engine; skill chỉ còn SKILL.md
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
# ---------- bộ phong cách (tự xoay theo video) + cảnh mẫu 1 dòng ----------
ST = {'n': 0, 'ds': 0}
def _id(p): ST['n'] += 1; return f'{p}{ST["n"]}'
def _tr(a): pass   # chuyển cảnh do _morph() lo (mặc định CẮT GỌN, anh chốt 27/11/2026) — giữ tên hàm cho tương thích
def nen(css='#0b1118'):   # P.nen(css) — nền cảnh CTA khi không có ảnh vệ tinh phim
    global BG; BG = css
CTA_TEN, CTA_CHUC = 'Lê Phong Vũ', 'GĐDA · Tây Nguyên Investment'
FOIL = ("background:linear-gradient(100deg,#7a5a24 0%,#c9a25a 14%,#f6e2a2 24%,#fff6d6 28%,#d9b468 38%,#8c6a2c 52%,#e8c983 64%,#fff1c2 70%,#b88f45 82%,#6e5020 100%);"
        "background-size:240% 100%;background-position:100% 0;-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;"
        "padding:.22em .04em .26em;margin:-.22em -.04em -.26em;filter:drop-shadow(0 1.5px 0 rgba(70,48,12,.95)) drop-shadow(0 10px 22px rgba(0,0,0,.55))")   # đệm để dấu tiếng Việt (Ị, Ũ, Ỗ) không bị cắt
FOIL0 = FOIL
FOIL = _pal(FOIL0)
def _foil_js(sel, t, d=1.6): return f"tl.fromTo('{sel}',{{backgroundPosition:'100% 0'}},{{backgroundPosition:'0% 0',duration:{d},ease:'power2.inOut'}},{t:.2f});"
# ---------- HỒN CỦA CÁCH DỰNG (anh Vũ chốt 21/12/2026, video Khu Đông BMT bản 3) ----------
# Một mạch liền: phim P.flycam chạy suốt; anh Vũ (tách nền) NỔI lên trên phim đang chạy (P.noi) chứ không cắt sang cảnh mặt;
# HUD tiến trình + mỗi lúc 1 số (P.hud); phụ đề không nền đen, viền chữ mảnh; ghi chú 1 dòng.
RVM = os.path.join(HOME, 'rvm_resnet50.onnx'); RVM_URL = 'https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx'
NOI_XUONG = 30   # người hạ thấp 30 px (khung 1080) để đầu không chạm tiêu đề
NOI_DS = []      # (a, b) các nhịp nổi mặt — để báo cáo
def _rvm():
    if not os.path.exists(RVM) or os.path.getsize(RVM) < 1e8:
        print('  · tải mô hình tách nền RVM (~107 MB, 1 lần)…', flush=True); subprocess.run(['curl', '-sL', '-m', '900', '-o', RVM + '.tmp', RVM_URL], check=True); os.replace(RVM + '.tmp', RVM)
    import onnxruntime as ort; so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count() or 2; return ort.InferenceSession(RVM, so)
def _tach(a, b, ra):   # cut.mp4 [a, b] → ra/%04d.png RGBA (người đã khử nền), khung 0 = giây a; chạy trước 0,4 s cho mô hình ổn định
    n = int(round((b - a) * 30)) + 1
    if os.path.isdir(ra) and len([x for x in os.listdir(ra) if x.endswith('.png')]) >= n: return n
    import numpy as np, cv2; S = _rvm(); os.makedirs(ra, exist_ok=True); a0 = max(0, a - .4); k0 = int(round((a - a0) * 30))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a0:.4f}', '-i', os.path.join(DA_, 'cut', 'cut.mp4'), '-frames:v', str(n + k0), '-vf', 'scale=1080:1920', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); r = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    print(f'  · P.noi {a:.1f}–{b:.1f} s: tách nền {n} khung…', flush=True)
    for i in range(n + k0):
        q = p.stdout.read(1080 * 1920 * 3)
        if len(q) < 1080 * 1920 * 3: break
        x = np.frombuffer(q, np.uint8).reshape(1920, 1080, 3); f, al, *r = S.run(None, {'src': x.transpose(2, 0, 1)[None].astype(np.float32) / 255, 'r1i': r[0], 'r2i': r[1], 'r3i': r[2], 'r4i': r[3], 'downsample_ratio': np.array([.3], np.float32)})
        if i >= k0: cv2.imwrite(os.path.join(ra, f'{i - k0:04d}.png'), np.dstack([(f[0].transpose(1, 2, 0)[..., ::-1] * 255).clip(0, 255), al[0, 0] * 255]).astype(np.uint8))
    p.wait(); return n
def noi(a, b, mo=None):
    """P.noi(a, b) — anh Vũ TÁCH NỀN nổi lên từ đáy khung trên phim đang chạy (phim mờ nhẹ phía sau), rồi lùi xuống ở b. Không cắt cảnh.
    mo=giây: nhịp MỞ ĐẦU (a = 0) — video thật trong xe giữ nguyên tới `mo`, rồi nền xe tan dần thành phim, người ở lại, trượt xuống ở b."""
    ra = os.path.join(DA_, 'noi', f'{a:.2f}_{b:.2f}'); n = _tach(a, b + .6, ra); rel = os.path.relpath(ra, os.path.join(DA_, 'build')); i = _id('noi'); dy = NOI_XUONG * 720 / 1080
    V.H.append(f'<div class="vc" id="{i}" style="left:0;top:0;width:720px;height:1280px;z-index:9;pointer-events:none;overflow:hidden;visibility:hidden">'
               f'<div class="mo" style="position:absolute;inset:0;opacity:0;backdrop-filter:blur(5px) saturate(.92);-webkit-backdrop-filter:blur(5px) saturate(.92);background:rgba(8,12,18,.08)"></div>'
               f'<img class="s3" data-seq="{rel}/%04d.png" data-f="0" src="{rel}/0000.png" style="position:absolute;left:0;top:{dy:.0f}px;width:720px;height:1280px;filter:drop-shadow(0 14px 26px rgba(0,0,0,.42))"/></div>')
    j = [f"tl.set('#{i}',{{autoAlpha:1}},{max(0, a - .02):.2f});tl.set('#{i}',{{autoAlpha:0}},{b + .62:.2f});",
         f"(function(){{var o={{f:0}},el=document.querySelector('#{i} .s3');tl.fromTo(o,{{f:0}},{{f:{n - 1},duration:{(n - 1) / 30:.3f},ease:'none',onUpdate:function(){{el.dataset.f=Math.round(o.f)}}}},{a});}})();",
         f"tl.to('#{i} .s3',{{y:1500,duration:.55,ease:'power2.in'}},{b});tl.to('#{i} .mo',{{opacity:0,duration:.5}},{b});"]
    if mo is None:
        j.append(f"tl.fromTo('#{i} .s3',{{y:1500}},{{y:0,duration:.75,ease:'expo.out'}},{a});tl.fromTo('#{i} .mo',{{opacity:0}},{{opacity:1,duration:.5}},{a});"); V.cue(a, 'whoosh')
    else:   # mở đầu: ảnh cắt khớp từng điểm ảnh với video thật → nền xe tan dần, người đứng yên
        j.append(f"tl.set('#{i} .s3',{{y:{-dy:.0f}}},0);tl.to('#{i} .s3',{{y:0,duration:.9,ease:'sine.inOut'}},{mo});tl.set('#personWrap',{{zIndex:8,autoAlpha:1}},0);"
                 f"tl.to('#personWrap',{{autoAlpha:0,duration:1.15,ease:'sine.inOut'}},{mo});tl.set('#personWrap',{{zIndex:1}},{mo + 1.2:.2f});tl.fromTo('#{i} .mo',{{opacity:0}},{{opacity:1,duration:.9}},{mo});"); V.cue(mo, 'whoosh')
    V.cue(b, 'whoosh'); V.J.extend(j); NOI_DS.append((a, b))

def hud(chuong=(), so=(), tang=None):
    """P.hud — tiêu đề + tiến trình + MỘT con số mỗi lúc (thay mọi khối tiêu đề/thẻ số cũ).
    chuong=[(a, b, n, 'NHỎ', 'TIÊU ĐỀ', 'dòng phụ'|'')]: n = phần thứ n trong `tang` phần (biểu tượng tấm xếp tầng, tấm n sáng), n = 0 → cả hệ sáng (giới thiệu/toàn cảnh), tang=None → không biểu tượng.
    so=[(a, b, 'NHÃN', '1.239', 'tỷ đồng'|'', giây_chạy_xong|None)]: 1 số mỗi lúc, nằm dưới tiêu đề; giây_chạy_xong = số đếm lên tới lúc đó (đọc xong số trừ 0,5 s)."""
    e = lambda x: str(x).replace('&', '&amp;').replace('<', '&lt;'); i = _id('hud'); B = 'text-shadow:0 0 3px rgba(0,0,0,.75),0 2px 3px rgba(0,0,0,.7),0 4px 18px rgba(0,0,0,.55)'
    def tam(n):
        o = ''
        for k in range(tang):
            y = 6 + (tang - 1 - k) * (70 / max(1, tang - 1)) + 13 if tang > 1 else 45; on = n in (0, k + 1); qua = 0 < n and k + 1 < n
            o += f'<path class="pl" d="M4 {y:.1f} L30 {y - 13:.1f} L56 {y:.1f} L30 {y + 13:.1f} Z" fill="{"#FFBE46" if on else "rgba(255,255,255,.30)" if qua else "rgba(255,255,255,.12)"}" stroke="{"#FFE3A6" if on else "rgba(255,255,255,.75)"}" stroke-width="1.3"/>'
        return f'<svg width="60" height="92" viewBox="0 0 60 92" style="position:absolute;left:46px;top:136px;filter:drop-shadow(0 2px 4px rgba(0,0,0,.6))">{o}</svg>'
    h = f'<div class="vc" id="{i}" style="left:0;top:0;width:720px;height:1280px;z-index:9;pointer-events:none"><div id="{i}g" style="position:absolute;left:0;top:0;width:720px;height:330px;opacity:0;background:linear-gradient(180deg,rgba(8,16,28,.50),rgba(8,16,28,.34) 55%,rgba(8,16,28,0))"></div>'
    js = []; x0 = 122 if tang else 50; truoc = None
    for m, (a, b, n, nho, to, phu) in enumerate(chuong):
        k = f'{i}t{m}'; fs = min(46, int(462 / max(1, len(to) * .70))); dai = fs < 27; fs = 33 if dai else fs
        h += (f'<div id="{k}" style="position:absolute;left:0;top:0;opacity:0">' + (tam(n) if tang else '') + f'<div class="td" style="position:absolute;left:{x0}px;top:144px;width:{600 - x0}px;font-family:BVNT,VCB,sans-serif;font-weight:800;line-height:1.16;{B}">'
              f'<div style="font-size:20px;letter-spacing:.8px;color:#FFD27D">{e(nho)}</div><div style="font-size:{fs}px;color:#fff;margin-top:3px;{"" if dai else "white-space:nowrap"}">{e(to)}</div>' + (f'<div style="font-size:20px;color:rgba(255,255,255,.95);margin-top:4px">{e(phu)}</div>' if phu else '') + '</div></div>')
        lien = truoc is not None and truoc[0] == n and abs(truoc[1] - a) < .3
        js.append(f"tl.set('#{k}',{{opacity:1}},{a:.2f});tl.fromTo('#{k} .td',{{opacity:0,x:-20}},{{opacity:1,x:0,duration:.5,ease:'expo.out'}},{a:.2f});" + ("" if lien or not tang else f"tl.fromTo('#{k} .pl',{{y:-34,opacity:0}},{{y:0,opacity:1,duration:.45,stagger:.045,ease:'power3.out'}},{a:.2f});") + f"tl.to('#{k}',{{opacity:0,duration:.14}},{b - .14:.2f});"
                  + f"tl.to('#{i}g',{{opacity:1,duration:.4}},{a:.2f});" + (f"tl.to('#{i}g',{{opacity:0,duration:.3}},{b - .3:.2f});" if not (m + 1 < len(chuong) and chuong[m + 1][0] - b < .3) else ''))
        if not lien and tang: V.cue(a, 'pop')
        truoc = (n, b)
    for m, (a, b, nh, sv, dv, xong) in enumerate(so):
        k = f'{i}s{m}'; t = next((x for x in chuong if x[0] - .1 <= a <= x[1]), None); top = 262 if t and (t[5] or len(t[4]) > 24) else 244 if t else 150
        if m and a < so[m - 1][1] - .05: print(f'  ⚠ P.hud: số "{sv}" ({a}) chồng số trước — mỗi lúc 1 số')
        h += (f'<div id="{k}" style="position:absolute;left:50px;top:{top}px;opacity:0;font-family:BVNT,VCB,sans-serif;font-weight:800;white-space:nowrap;{B}"><div style="font-size:20px;letter-spacing:.6px;color:#fff">{e(nh)}</div>'
              f'<div style="font-size:76px;line-height:1.04;letter-spacing:-2px;color:#FFC94D;font-variant-numeric:tabular-nums"><span class="v">{e(sv)}</span>' + (f'<span style="font-size:30px;letter-spacing:0;color:#fff;margin-left:10px">{e(dv)}</span>' if dv else '') + '</div></div>')
        js.append(f"tl.fromTo('#{k}',{{opacity:0,y:20}},{{opacity:1,y:0,duration:.35,ease:'power3.out'}},{a:.2f});tl.to('#{k}',{{opacity:0,y:-10,duration:.16}},{b - .16:.2f});")
        if xong and re.fullmatch(r'[\d.,]+', sv):
            le = len(sv.split(',')[1]) if ',' in sv else 0; z = int(re.sub(r'\D', '', sv)); rx = r"replace(/\B(?=(\d{3})+(?!\d))/g,'.')"; noi_ = f"s.slice(0,-{le}).{rx}+','+s.slice(-{le})" if le else f"s.{rx}"
            js.append(f"(function(){{var o={{v:0}},el=document.querySelector('#{k} .v');tl.fromTo(o,{{v:0}},{{v:{z},duration:{max(.3, xong - a):.2f},ease:'power2.out',onUpdate:function(){{var s=String(Math.round(o.v)).padStart({le + 1},'0');el.textContent={noi_}}}}},{a:.2f});}})();")
    V.H.append(h + '</div>'); V.J.append(f"tl.set('#{i}',{{autoAlpha:1}},0);"); V.J.extend(js)
PHUDE_CSS = ('.vignette{display:none!important}'   # 21/12/2026: phụ đề KHÔNG nền đen, không dải tối — chỉ viền chữ mảnh, sắc
             '.mix .w{text-shadow:0 0 2px rgba(0,0,0,.95),0 0 3px rgba(0,0,0,.9),0 1.5px 2px rgba(0,0,0,.95),0 3px 9px rgba(0,0,0,.6)!important}'
             '.mix .s{filter:drop-shadow(0 0 1px rgba(0,0,0,.95)) drop-shadow(0 1.5px 1.5px rgba(0,0,0,.95)) drop-shadow(0 3px 6px rgba(0,0,0,.5))!important}')

def cta(a, b, follow, hoi=None, chu=(), ten=CTA_TEN, chuc=CTA_CHUC, nut='Follow', xong='Đã follow', hoi_txt=('ANH CHỊ', 'CÓ CÂU HỎI?')):
    """MẪU KÊU GỌI CUỐI VIDEO — cảnh đồ hoạ nền mặc định + khung nhân vật nhỏ, chữ NHŨ VÀNG:
    hoi=giây câu hỏi/bình luận → chữ nhũ "ANH CHỊ / CÓ CÂU HỎI?" + bong bóng bình luận 3D đang gõ + "BÌNH LUẬN BÊN DƯỚI ↓" (hoi_txt chỉ chữ có trong lời)
    follow=giây chữ "Follow" → chữ nhũ "FOLLOW VŨ" + thẻ kính (chữ ký V · tên · chức danh · nút Follow tự bấm → Đã follow)
    chu=[(CHỮ, giây)] ≤3 chủ đề nói ở câu follow → từng dòng tick vàng"""
    i = _id('cta'); J = []; t1 = follow
    gl = 'background:rgba(255,248,235,.05);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);box-shadow:inset 0 0 0 1px rgba(232,194,122,.28),0 18px 40px rgba(0,0,0,.45)'
    H = [f'<div class="vc" id="{i}bg" style="left:0;top:0;width:720px;height:1280px;z-index:7;opacity:0;background:{BG}"></div>',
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
    NBD.append((a, b))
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
def flycam(a, b, chang, **kw):   # P.flycam — PHIM QUY HOẠCH MỘT CÚ MÁY (flycam/flycam.py, 18/12/2026)
    d = os.path.expanduser('~/.vucut/repo/flycam'); d in sys.path or sys.path.insert(0, d); import flycam as m; return m.flycam(a, b, chang, **kw)

# ---------- dùng trong build.py ----------
V = DA_ = None; WD = []; K = 0; SUBS = []; EXTRA = []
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
def hook(text, **kw):
    if len(text) >= 8: kw.setdefault('size', min(100, int(520 / (len(text) * .62))))
    V.hook(text, **kw)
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
def finish():
    _nhandien()
    V.J.insert(0, KW_JS)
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
        V.mix(f'sb{n}', parts, top, out=round(min(nxt - .1, cut_ - .2, T - .2), 2))
    json.dump([[n, a, b] for n, a, b in V.LAYOUT], open(os.path.join(DA_, 'layout.json'), 'w'))
    shutil.copy(os.path.join(ENGINE, 'assets', 'fonts', 'BeVietnamPro-ExtraBold.ttf'), os.path.join(DA_, 'build', 'BVN.ttf'))
    _nen_bd()
    _wm_html()
    V.H.append('<style>@font-face{font-family:BVNT;font-weight:800;src:url(BVN.ttf)}</style><style id="phude">' + font_css() + lpv_css() + CSS + KW_CSS + PHUDE_CSS + ''.join(EXTRA) + '</style>')
    print(f'  ✓ phụ đề: {len(SUBS)} cụm · {len(WD)} từ · anh nổi mặt {len(NOI_DS)} nhịp, {sum(b - a for a, b in NOI_DS):.1f} s')

def kiemtra(DA=None):   # vc.py kiemtra [DA] — soát nhanh sau mỗi lần sửa công cụ (27/11/2026)
    """1) nạp được mọi module + JS không lỗi cú pháp  2) có DA: dựng lại, chụp 16 khung, so với bản chụp mốc DA/qc_mau (lần đầu → lưu làm mốc)"""
    import importlib, numpy as np; from PIL import Image
    vc = VC(); ok = True; sys.path[:0] = [os.path.join(vc, 'scripts'), T_DIR]
    for m in ('vc_build', 'vc_patch', 'cine', 'theme'):
        try: importlib.import_module(m); print(f'  ✓ {m}')
        except Exception as e: ok = False; print(f'  ✖ {m}: {e}')
    for f in (os.path.join(vc, 'assets', 'vucut.js'), os.path.join(T_DIR, 'qc_gate.cjs'), os.path.join(vc, 'scripts', 'preview.mjs')):
        r = subprocess.run(['node', '--check', f], capture_output=True, text=True)
        ok &= r.returncode == 0; print(('  ✓ ' if r.returncode == 0 else '  ✖ ') + os.path.basename(f) + ('' if r.returncode == 0 else ' ' + r.stderr[-300:]))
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

def keo(DA, giay='0.5'):   # vc.py keo DA [0.5] — video kết thúc đúng n giây sau lời cuối: thiếu thì giữ khung cuối, thừa thì cắt (tự chạy trong cut; anh chốt 0,5 s ngày 17/12/2026, trước 1,7)
    DA = os.path.abspath(os.path.expanduser(DA)); sp = os.path.join(DA, 'state.json'); S = json.load(open(sp)); c = S['video']; tam = c[:-4] + '_keo.mp4'
    cuoi = _load(DA)[-1]['end']; T = round(cuoi + float(giay), 2)
    if abs(T - S['T']) <= .05: print(f"  · đã đủ: lời cuối hết ở {cuoi:.2f} s, video {S['T']} s"); return
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', c, '-vf', f"tpad=stop_mode=clone:stop_duration={max(0, T - S['T']) + .5:.2f}", '-af', 'apad', '-t', str(T), '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', tam], check=True)
    fr = os.path.join(DA, 'frames'); F = sorted(x for x in os.listdir(fr) if x.endswith('.jpg')) if os.path.isdir(fr) else []   # khung người nói: lặp khung cuối
    for k in range(len(F) + 1, int(T * 30) + 3) if F else (): shutil.copy(os.path.join(fr, F[-1]), os.path.join(fr, f'{k:05d}.jpg'))
    os.replace(tam, c); S['T'] = T; json.dump(S, open(sp, 'w'), ensure_ascii=False, indent=1); print(f'  ✓ video dài {T} s (lời cuối hết ở {cuoi:.2f} s)')
def amduong(DA, video='', ra=''):   # vc.py amduong DA [video] [ra.mp4] — âm tuyến đường nương theo giọng, theo DA/amduong.json (xem đầu amduong.py)
    DA = os.path.abspath(os.path.expanduser(DA)); video = os.path.join(DA, video) if video else max((f for f in glob.glob(os.path.join(DA, 'out_v*.mp4')) if not f.endswith('_am.mp4')), key=os.path.getmtime); ra = os.path.join(DA, ra or os.path.basename(video)[:-4] + '_am.mp4')
    subprocess.run([sys.executable, '-X', 'utf8', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'amduong.py'), DA, video, ra], check=True); kiemxuat(DA, ra)

if __name__ == '__main__':
    c, *a = sys.argv[1:]
    {'setup': setup, 'go': go, 'cut': cut, 'build': build, 'out': out, 'wait': wait, 'grid': grid, 'ranh': ranh_tra, 'xem': xem, 'kiemtra': kiemtra, 'keo': keo, 'kiemxuat': kiemxuat, 'amduong': amduong, 'nhap': nhap, 'duong': duong, 'pcnhan': pcnhan}[c](*a)
