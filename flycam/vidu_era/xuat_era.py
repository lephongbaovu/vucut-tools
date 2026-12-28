import json, math, numpy as np
TD = json.load(open('/root/era/td.json')); S_ = .41377; a, b = TD['a'], TD['b']; n = math.hypot(a, b); th = math.atan2(b, a); E0 = np.array(TD['E0'])
def mb_xy(px, py): return a * px + b * py + TD['c'] + E0[0], -a * py + b * px + TD['d'] + E0[1]   # px mặt bằng → mét phim
O = np.array(mb_xy(900, 470))
def ve_mb(X, Y): x, y = X - O[0], Y - O[1]; k = S_ / n; return (x * math.cos(th) + y * math.sin(th)) * k, (-x * math.sin(th) + y * math.cos(th)) * k
def xuat(F, bd):
    J = json.load(open(bd + '/xuat.json')); g = [[float(F.cao(*mb_xy(x, y))) for x in (520, 700, 900, 1100, 1250)] for y in (180, 330, 480, 640)]; print('CAO', np.round(g, 1).tolist()); z0 = float(np.median(g)); r = []
    for q in J['cams']:
        i, ex, ey, ez, tx, ty, tz, exa = q; e = ve_mb(ex, ey); t = ve_mb(tx, ty); r.append([int(i), float(F.KT[int(i)] / 30), *e, ez - z0 * exa - .3, *t, tz - z0 * exa - .3])
    json.dump({'FOC': J['FOC'], 'SH': J['SH'], 'cams': r}, open('/root/era/cam.json', 'w')); print('CAM', len(r))
