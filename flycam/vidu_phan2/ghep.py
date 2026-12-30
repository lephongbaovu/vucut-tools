import glob, os, shutil
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'phan2'); fs = sorted(glob.glob(os.path.join(H, 'phan2.blend.[0-9][0-9]')))
if fs:
    with open(os.path.join(H, 'phan2.blend'), 'wb') as o: [shutil.copyfileobj(open(f, 'rb'), o) for f in fs]
    [os.remove(f) for f in fs]
print('GHEP', len(fs), os.path.getsize(os.path.join(H, 'phan2.blend')))
