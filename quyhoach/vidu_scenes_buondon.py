KIND = 'phantich'
# VÍ DỤ ĐÃ DUYỆT (bản 9, 17/12/2026) — phim quy hoạch xã Buôn Đôn. A: Buôn Đôn chỉ là chỗ du lịch voi → B: đã có quy hoạch 2050 với trung tâm, trục, vùng, động lực. Cao trào 64.6 s.
# Phá luật mềm: mặt ít hơn 50 % vì anh yêu cầu 3D bám sát nội dung; cảnh tuyến đường giữ bản đồ tới hết đoạn nói về đường.
P.khungnho(k=1.04, phude=775)
G = 'Google · AWS Terrain · OSM · '
P.phim('qh_A', 0, 5.45, 'Google · AWS Terrain · Ranh giới: Bộ NN&MT', [(.05, 'sub'), (.6, 'shimmer'), (2.05, 'whoosh'), (2.95, 'sub'), (4.1, 'shimmer')])
P.mat(5.45, 10.50, push=True)
P.phim('qh_B', 10.50, 20.40, G + 'Ranh vùng, phối cảnh công trình: minh hoạ', [(10.8, 'thud'), (12.6, 'riser'), (12.95, 'whoosh'), (14.65, 'thud'), (16.3, 'shimmer'), (18.3, 'thud')])
P.mat(20.40, 21.80, push=True)
P.phim('qh_D', 21.80, 36.65, G + 'Ranh vùng, phối cảnh công trình: minh hoạ', [(22.1, 'thud'), (22.8, 'riser'), (23.5, 'thud'), (24.6, 'whoosh'), (26.5, 'shimmer'), (28.0, 'pop'), (28.17, 'pop'), (28.34, 'pop'), (28.5, 'pop'), (28.95, 'shimmer'), (30.2, 'whoosh'), (32.6, 'whoosh'), (34.95, 'pop'), (35.5, 'pop'), (35.98, 'pop'), (36.35, 'whoosh')])
P.phim('qh_GG', 36.65, 46.30, G + 'CT.23, ĐT.696C: hướng tuyến minh hoạ', [(36.7, 'sub')])
P.phim('qh_H', 46.30, 50.91, G + 'Hướng tuyến cao tốc, mô hình cửa khẩu: minh hoạ', [(49.15, 'whoosh'), (50.05, 'hit')])
P.mat(50.91, 53.85, nhan=52.17)
P.phim('qh_I', 53.85, 66.65, G + 'Ranh vùng, phối cảnh công trình: minh hoạ', [(54.0, 'thud'), (56.3, 'whoosh'), (56.45, 'thud'), (57.65, 'pop'), (59.1, 'whoosh'), (59.35, 'thud'), (60.35, 'pop'), (62.7, 'whoosh'), (64.1, 'riser'), (65.1, 'hit')])
P.mat(66.65, 69.15, push=True)
P.phim('qh_C', 69.15, 75.80, nen=True)
P.cta(69.15, 75.80, follow=70.95, hoi=69.61, hoi_txt=('ĐỂ LẠI', 'Ý KIẾN'), chu=[('QUY HOẠCH', 72.42), ('HẠ TẦNG', 72.89), ('BĐS ĐẮK LẮK', 73.36)])
P.nhandien()
V.audio(impacts=[.1, 26.57, 64.6], duck=[64.3])
