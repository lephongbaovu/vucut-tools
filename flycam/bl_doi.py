# EXR (Blender, tuyến tính, alpha nhân sẵn) → PNG BGRA 1080×1920 đã qua đường tông giống flycam.c + %04dg.jpg quầng sáng của phần phát quang
import os, sys, numpy as np
from multiprocessing import Pool
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'; import cv2
def tone(x): x = x * 1.06; x = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); return np.clip(x, 0, 1) ** (1 / 2.2) * 255
def doi(src, dst):
    e = cv2.imread(src, cv2.IMREAD_UNCHANGED)
    if e is None: return False
    e = np.nan_to_num(e.astype(np.float32)); A = np.clip(e[..., 3], 0, 1); c = tone(np.maximum(e[..., :3], 0) / np.maximum(A, 1e-3)[..., None]); q = np.dstack([c, A * 255]).clip(0, 255).astype(np.uint8)
    m_ = c.max(2, keepdims=True); n_ = c.min(2, keepdims=True); sa = (m_ - n_) / np.maximum(m_, 1); k_ = 1.12 + .75 * np.clip((m_ - 150) / 60, 0, 1) * np.clip((sa - .22) / .15, 0, 1); q = np.dstack([m_ - (m_ - c) * k_, A * 255]).clip(0, 255).astype(np.uint8)   # đậm màu tuyến đường phát sáng (đường tông làm nhạt màu)
    if q.shape[:2] != (1920, 1080): q = cv2.resize(q, (1080, 1920), interpolation=cv2.INTER_CUBIC)
    g = np.maximum(e[..., :3], 0); mx = g.max(2, keepdims=True); mn = g.min(2, keepdims=True); g = np.minimum(g * np.clip((mx - .5) / .4, 0, 1) * np.clip((mx - mn) / np.maximum(mx, 1e-3) * 1.6, .1, 1), 2.5)   # chỉ phần sáng rực, có màu
    g = cv2.resize(g, (270, 480), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(g, (0, 0), 1.6) * .42 + cv2.GaussianBlur(g, (0, 0), 6) * .5; cv2.imwrite(dst[:-4] + 'g.jpg', (np.clip(g * 1.5, 0, 1) ** (1 / 1.15) * 255 * .8).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    cv2.imwrite(dst + '.tmp.png', q, [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(dst + '.tmp.png', dst); return True
def _1(x): return doi(*x)
if __name__ == '__main__':
    a, b = sys.argv[1], sys.argv[2]; os.makedirs(b, exist_ok=True); v = []
    for f in sorted(os.listdir(a)):
        if f.endswith('.exr') and not f.endswith('.tmp.exr'):
            d = os.path.join(b, f[:-4] + '.png')
            if not os.path.exists(d) or os.path.getmtime(d) < os.path.getmtime(os.path.join(a, f)): v.append((os.path.join(a, f), d))
    with Pool(2) as p: print('đổi', sum(p.map(_1, v)), 'khung')
