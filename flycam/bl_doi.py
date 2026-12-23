# EXR (Blender, tuyến tính, alpha nhân sẵn) → PNG BGRA 1080×1920 đã qua đường tông giống flycam.c
import os, sys, numpy as np
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'; import cv2
def tone(x): x = x * 1.06; x = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); return np.clip(x, 0, 1) ** (1 / 2.2) * 255
def doi(src, dst):
    e = cv2.imread(src, cv2.IMREAD_UNCHANGED)
    if e is None: return False
    e = np.nan_to_num(e.astype(np.float32)); A = np.clip(e[..., 3], 0, 1); c = tone(np.maximum(e[..., :3], 0) / np.maximum(A, 1e-3)[..., None])
    q = np.dstack([c, A * 255]).clip(0, 255).astype(np.uint8)
    if q.shape[:2] != (1920, 1080): q = cv2.resize(q, (1080, 1920), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(dst + '.tmp.png', q, [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(dst + '.tmp.png', dst); return True
if __name__ == '__main__':
    a, b = sys.argv[1], sys.argv[2]; os.makedirs(b, exist_ok=True); n = 0
    for f in sorted(os.listdir(a)):
        if f.endswith('.exr') and not f.endswith('.tmp.exr'):
            d = os.path.join(b, f[:-4] + '.png')
            if not os.path.exists(d) or os.path.getmtime(d) < os.path.getmtime(os.path.join(a, f)): n += doi(os.path.join(a, f), d)
    print('đổi', n, 'khung')
