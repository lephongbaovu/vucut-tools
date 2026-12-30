import json, math, os, sys, numpy as np
sys.path.insert(0, '/root/p2')
def xuat(F, bd):   # độ cao mặt đất từng khu (lưới 10 m, đã nhân) + máy quay
    J = json.load(open(bd + '/xuat.json')); ex = float(F.EX); Z = {}
    for n in range(1, 10):
        k = json.load(open(f'/root/p2/k{n}.json')); R = k['R']; m = int(2 * R / 10) + 1; u = np.linspace(-R, R, m); X, Y = np.meshgrid(k['cx'] + u, k['cy'] + u); Z[f'k{n}'] = (F.cao(X, Y) * ex).astype(np.float32)
    x, y = np.meshgrid(np.linspace(-700, 700, 141), np.linspace(-700, 700, 141)); Z['era'] = (F.cao(-2215 + x, 3215 + y) * ex).astype(np.float32); np.savez_compressed('/root/p2/cao.npz', **Z)
    r = [[int(q[0]), float(F.KT[int(q[0])] / 30), *map(float, q[1:7])] for q in J['cams']]; json.dump({'FOC': J['FOC'], 'SH': J['SH'], 'cams': r}, open('/root/p2/cam.json', 'w')); print('CAM', len(r), {k: (round(float(v.min()), 1), round(float(v.max()), 1)) for k, v in Z.items()})
