# gui_canh.py <bl> <tên việc> <thư mục cảnh> <thư mục ra> <tham số chay_phim…> → /mnt/user-data/outputs/pc/<mảnh + json> để chép vào D:\vucut-3d\phim\viec
import sys, os, json, zipfile
bl, n, canh, ra, *th = sys.argv[1:]; O = '/mnt/user-data/outputs/pc'; os.makedirs(O, exist_ok=True); z = f'/tmp/{n}.zip'; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f: f.write(os.path.join(bl, 'canh.blend'), 'canh.blend'); f.write(os.path.join(bl, 'phim.json'), 'phim.json'); f.write(os.path.join(H, 'chay_phim.py'), 'chay_phim.py')
b = open(z, 'rb').read(); K = 20 << 20; M = []
for i in range(0, len(b), K): m = f'{n}.{i // K:03d}'; open(os.path.join(O, m), 'wb').write(b[i:i + K]); M.append(m)
json.dump({'loai': 'blender', 'canh': canh, 'ra': ra, 'tham': th, 'manh': M}, open(os.path.join(O, n + '.json'), 'w')); print(M)
