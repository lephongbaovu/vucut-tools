KIND = 'quyhoach'
# MẪU P.flycam (lời máy đọc, khu công trình đặt minh hoạ) — A: một xã nông nghiệp → B: cửa ngõ phía đông
P.flycam(0, 22.43, [('Ea Knuếc', .4), (P.tuyen('QL.26'), 6.3, {'ten': 'QUỐC LỘ 26', 'nho': 'XÃ EA KNUẾC'}),
                    ('KHU TRUNG TÂM MỚI', 13.0, {'nho': 'XÃ EA KNUẾC'}), ((108.1552, 12.6625), 16.8, {'km': .9, 'ten': 'NÚT GIAO CAO TỐC', 'nho': 'PHÍA NAM'}),
                    ('Ea Knuếc', 20.6, {'ten': 'CỬA NGÕ PHÍA ĐÔNG', 'nho': 'XÃ EA KNUẾC'})],
         mat=[(8.75, 11.2), (18.3, 19.7)], routes=[('QL.26', P.tuyen('QL.26'), 5.7), ('CT.24', P.tuyen('CT.24'), 15.4)],
         pins=[('NÚT GIAO', (108.1552, 12.6625), 16.3)], dothi=[('KHU TRUNG TÂM MỚI', (108.1690, 12.6905), .42, 12.2)])
V.audio(impacts=[.1, 12.2])
