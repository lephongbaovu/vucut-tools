KIND = 'quyhoach'
# MẪU (hồn 21/12/2026): một cú máy suốt video, anh nổi lên ở câu nhận định, HUD tiến trình, khu cửa ngõ hiện lâu ở kết.
# A: một xã nông nghiệp → B: cửa ngõ phía đông. Câu đắt 16.8 s = wow (nút giao + khu trung tâm mới cùng hiện).
P.flycam(0, 22.43, [('Ea Knuếc', .4), (P.tuyen('QL.26'), 6.3, {'ten': 'QUỐC LỘ 26'}),
                    ('KHU TRUNG TÂM MỚI', 13.0), ((108.1552, 12.6625), 16.8, {'km': .9, 'ten': 'NÚT GIAO CAO TỐC'}),
                    ('KHU TRUNG TÂM MỚI', 20.6, {'km': .8})],
         noi=[(8.75, 11.2)], routes=[('QL.26', P.tuyen('QL.26'), 5.7), ('CT.24', P.tuyen('CT.24'), 15.4)],
         pins=[('NÚT GIAO', (108.1552, 12.6625), 16.3)], dothi=[('KHU TRUNG TÂM MỚI', (108.1690, 12.6905), .42, 12.2)])
P.noi(0, 3.0, mo=1.4)
P.hud(chuong=[(3.1, 8.7, 1, 'XÃ EA KNUẾC', 'QUỐC LỘ 26', ''), (11.3, 15.4, 2, 'XÃ EA KNUẾC', 'KHU TRUNG TÂM MỚI', 'Phối cảnh minh hoạ'), (15.5, 22.4, 3, 'PHÍA NAM', 'CỬA NGÕ PHÍA ĐÔNG', '')], tang=3)
P.hook('CỬA NGÕ?', gold=True, out=2.6)
V.audio(impacts=[.1, 16.8], duck=[16.5])
