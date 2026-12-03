# vucut-tools

Công cụ dựng video talking-head 9:16 cho kênh **Lê Phong Vũ · BĐS Đắk Lắk** (skill `vucut`).
Từ 27/11/2026 **toàn bộ mã dựng nằm trong kho này**; skill `vucut` chỉ còn hướng dẫn (SKILL.md). Sửa công cụ = sửa ở đây.

## Cấu trúc

| Đường dẫn | Vai trò |
|---|---|
| `vc.py` | Lệnh chính (`setup · go · cut · build · xem · nhap · out · wait · grid · ranh · diadanh · duong · speakers · kiemtra`; `sb` storyboard đã bỏ) và các cảnh mẫu `P.*` dùng trong `scenes.py` |
| `mg_real.py` | Bộ đồ hoạ chân thực `R.*` (100 hình, 10 chủ đề) |
| `engine/scripts/` | Bộ máy: `vucut.py` (phiên âm, cắt, âm thanh, render), `vc_build.py` (lắp cảnh, phụ đề), `preview.mjs` (chụp khung, đã lắp sẵn chuỗi khung bản đồ 3D), `transcribe · autocut · tighten · facetrack · beats · make_sfx · sfx_mix · sfx_thin · matte_split · theme` |
| `engine/tools/` | `vc_patch.py` (chỉnh vc_build cho kênh: màu phụ đề, tự căn vùng an toàn…), `cine.py` + `cine_sfx.py` (hiệu ứng điện ảnh, âm), `qc_gate.cjs` (cổng kiểm tra trước khi xuất) |
| `engine/assets/` | Font, GSAP, khung HTML, `vucut.js/css`, ranh giới Đắk Lắk (`daklak/`), mô hình dò mặt |
| `engine/reference/` | Từ điển sửa chính tả, từ vựng, số liệu Đắk Lắk |

## Cài (đầu mỗi phiên — đã ghi trong SKILL.md)

```
mkdir -p ~/.vucut/tools && (git -C ~/.vucut/repo pull -q || git clone -q --depth 1 https://github.com/lephongbaovu/vucut-tools ~/.vucut/repo) \
  && cp ~/.vucut/repo/*.py ~/.vucut/tools/ && python3 -X utf8 ~/.vucut/tools/vc.py setup <thư mục skill>
```
`setup` tự lấy bộ máy từ `~/.vucut/repo/engine` (thư mục skill chỉ dùng khi kho chưa có `engine/`).

## Mặc định anh Vũ đã chốt

| Mục | Mặc định | Đổi trong `scenes.py` |
|---|---|---|
| Nhạc nền | **1 bài duy nhất** `'tin'` (đưa tin – kịch tính), −8 dB, tổng −11 LUFS | — (các bài cũ đã xoá 27/11/2026) |
| Chuyển cảnh | **Cắt gọn**: cắt thẳng, cảnh mới khựng nhẹ; mặt tự ẩn trong cảnh đồ hoạ | `P.chuyen('da' \| 'truot' \| 'net')` |
| Mở đầu mặt → bản đồ | — | `P.thu(giây)`: khung cắt đúng phần người trong ô kính rồi thu vào ô kính |
| Màu bản đồ | Chữ địa danh + chữ kêu gọi **vàng nhũ**, viền ranh giới **vàng xước** | `P.mau('nhu' \| 'xuoc' \| 'sampanh' \| 'hong')` |
| Bản đồ | Luôn 3D (Google + AWS Terrain); tuyến đường đỏ phát sáng | `P.sat(a, b, 'Đắk Lắk', t_draw=, focus="M'Drắk", t_focus=, rise=(t0, t1))` = cận xã → bay lên toàn tỉnh → vẽ viền |
| Đồ hoạ | **Chỉ hình 3D chi tiết, hoành tráng, khớp nội dung** — đã bỏ `P.so` `P.ds` `P.vanban` `chiso`; chưa có hình khớp thì tạo mới trong `mg_real.py` | — |
| Quy trình | **Không storyboard**: dựng → nháp 540p (`vc.py nhap`) gửi anh duyệt → xuất | — |
| Nền đồ hoạ | Đỏ trầm hạt nhiễu | `P.nen('do_ruc' \| 'than' \| 'dem' \| 'da' \| 'den')` |

## Kiểm tra sau khi sửa công cụ

```
python3 -X utf8 ~/.vucut/tools/vc.py kiemtra            # nạp module + soát cú pháp JS
python3 -X utf8 ~/.vucut/tools/vc.py kiemtra ~/vucut/X  # + dựng lại dự án X, so 16 khung với bản mốc (lần đầu lưu mốc)
```
Đạt → mới đẩy lên kho.

## Nhật ký
- **29/11/2026 (4)** — Tối ưu: `vc.py go` nhận nhiều clip (`a.mp4+b.mp4` hoặc cả thư mục, nối theo thứ tự tên); `vc.py duong DA "QL.14" "<xã>" [km]` lấy tuyến OSM thật quanh xã (bỏ tuyến tránh, nối đoạn, kéo dài ra ngoài ranh) + `P.tuyen('QL.14')` trong scenes.py; `cut` cắt từng đoạn rồi nối (hết SIGKILL với video dài/HEVC); xoá mã storyboard chết (~120 dòng).
- **29/11/2026 (3)** — Anh chốt: bỏ đồ hoạ đơn giản (`P.so` số lớn trơn, `P.ds` bảng kẹp hồ sơ, `P.vanban` tờ giấy; gọi tới sẽ báo lỗi), mọi đồ hoạ phải 3D chi tiết, hoành tráng, khớp nội dung; bỏ storyboard (`vc.py sb` báo lỗi) — thay bằng gửi nháp 540p trước khi xuất.
- **29/11/2026 (2)** — Thêm `goiduan` (n bệ dự án 3D bật lần lượt khớp số n + tia vàng hội về thanh TỔNG VỐN đếm số); `P.hinh` bỏ tiếng máy đếm khi hình không có số chạy (vd `vungtrong` không `value`).
- **29/11/2026** — Video Pơng Drang: 2 hình mới trong `mg_real.py`: `nentang` (mặt bằng cụm CN 3D lớn + 4 thẻ số nổi chỉ vào đúng khu: nhà xưởng · văn phòng chi nhánh · ruộng HTX · nhà phố kinh doanh, số chạy xong trước khi đọc xong) và `danhmuc` (danh mục kêu gọi đầu tư ≠ đã triển khai: lô viền vàng + khối dựng nét đứt, dấu KÊU GỌI ĐẦU TƯ, thanh tiến độ, doanh nghiệp vào thì lô thành nhà xưởng); `P.sat(..., fit=(rộng, cao))` cho bản đồ to hơn khung vừa mặc định 640×520.
- **29/11/2026** — Từ khoá phụ đề: nới khung tô màu (đệm trên .36em, dưới .3em, bù lề âm — bố cục không đổi) để dấu chồng Ấ Ổ Ỷ Ộ không bị cắt khi chữ tô gradient.
- **29/11/2026** — Từ khoá phụ đề (anh Vũ chọn): màu NẮNG CAO NGUYÊN — gradient ngang vàng→cam (`[g:]`), ngọc→lá (`[l:]`), cam→đỏ (`[s:]`), không bóng/nhoè; cách hiện HIỆN GỌN (0.92→1, 0.3 s) + 1 vệt sáng trắng lướt qua chữ (0.7 s). `vc.py`: `KW_GRAD`, `KW_CSS`, `KW_JS` (thay `VC.serif`).
- **28/11/2026** — Dọn mã chết: bỏ `V.panel`/`V.g1` (gọi mg, mg_v4 đã gỡ) và lớp bọc `_panel` trong vc_patch, import mg_bds/mg_x, nhánh nhạc `music.py` (không còn file) + dòng nhắc `build_mau.py` trong vucut.py; nền thương hiệu dùng chung font watermark (không nhúng Cinzel 2 lần); `setup` báo lỗi rõ nếu thiếu `engine/` thay vì lặng lẽ chạy mã cũ trong thư mục skill.
- **28/11/2026** — NỀN THƯƠNG HIỆU mặc định cho mọi cảnh đồ hoạ: lớp `#nenbd` (vc.py `_nen_bd`) — bản đồ Đắk Lắk dập chìm trên nền đỏ trầm, vệt vàng chạy quanh ranh giới tỉnh, chấm vàng lan sóng ở Buôn Ma Thuột + Tuy Hòa, phóng chậm; tên LE PHONG VU khắc chìm (Cinzel) ngay dưới khung người nói. Bật đúng các khoảng cảnh đồ hoạ (`mg_real.NBD`, cả `P.cta`); `P.nen(khác 'do')` hoặc `P.nenbd(False)` tắt. Hình thỏi vàng: bỏ đốm vàng lem, vệt sáng nhoè, sàn loang.
- **28/11/2026** — Khung người nói nhỏ: bỏ chữ LE PHONG VU vàng xước + vạch vàng + lớp tối dưới đáy khung (anh Vũ yêu cầu; tên anh chuyển thành chữ khắc chìm trên nền bản đồ thương hiệu, đang duyệt).

- **28/11/2026** — CTA: chừa khoảng dưới nhãn BÌNH LUẬN để dấu chữ nhũ (Ể, Ấ…) không chồng nhãn.
- **28/11/2026** — `P.sat` routes: `{'line':…, 'lab_at':(lon,lat)}` đặt thẻ tuyến ở điểm chọn (vd ra ngoài ranh giới); `{'line':…, 'gold':True}` nhánh vàng không thẻ (vẽ nút giao có nhánh lên xuống); thẻ tuyến tự giữ trong khung.
- **28/11/2026** — `cautruc` + `vungloi` vẽ lại quy mô lớn (anh yêu cầu hoành tráng hơn): mặt bằng gần kín khung, hạt nhân 9 cao ốc + cột sáng, mỗi cực 6 toà, khu thấp tầng quanh lõi, ruộng – cây – xe chạy trên quốc lộ; mỗi khu đô thị mới có cụm cao ốc + nhà phố; tổng diện tích lên góc phải trên.
- **28/11/2026** — `cautruc`: nhãn nút đặt theo `CT_LAB` (không chồng nhau, không đè trục), bỏ mũi tên nam; thêm `dachucnang` (bệ trung tâm toả tới các khối chức năng) thay bảng liệt kê khi anh muốn đồ hoạ.
- **28/11/2026** — Video Ea Knuếc: bản đồ 3D vùng to hơn (khung vừa 640×520, trước 570×470; cận xã 600×500); 4 hình mới trong `mg_real.py`: `quymo` (màn quy mô 2–3 chỉ số), `dansotang` (dân số 2 mốc năm), `cautruc` (sơ đồ 1 hạt nhân – các cực, chế độ `focus` từng nút), `vungloi` (vùng lõi + n khu đô thị mới + tổng diện tích); storyboard mô tả đúng tên hình dùng qua `P.hinh`.
- **27/11/2026** — Gộp bộ máy từ skill vào `engine/`; bỏ bộ hình cũ (mg_x, mg_bds, mg_v4, mg_journey, mg_nganh, mg, mg_dl), bản đồ 2D, các kiểu chuyển cảnh cũ (wipe/whip/zoom/flash/glitch, bộ "phong cách" xoay vòng), nhạc tạo 2 lần; thêm `vc.py kiemtra` và `vc.py nhap` (bản nháp 540p). Dựng lại video M'Drắk: 31/31 khung giống hệt trước khi dọn.
- **27/11/2026** — Viền vàng xước, chuyển cảnh cắt gọn, `P.thu`, bản đồ bay lên (`focus/rise`), nhạc `'tin'` duy nhất.
- **26/11/2026** — Bản đồ 3D, khung kính, CTA nhũ vàng, nhạc `hung_tin` (đã thay).

- 01/12/2026 (video phường Hòa Hiệp): thêm hình 3D `trucot` (3 nhóm nhiệm vụ), `logioi` (mặt cắt lộ giới), `giaithuong` (đề cử giải thưởng + cúp); `dachucnang` thêm kind cang · thuyen · luoi · duong · maybay · resort; `mo_biendong.py` dựng cảnh mở đầu bản đồ vệ tinh lớn (Biển Đông, Hoàng Sa, Trường Sa) zoom vào 1 phường, khớp khung đầu bản đồ 3D bằng SIFT.
- 01/12/2026 (Hòa Hiệp v2): P.nhan('trang') chữ địa danh bản đồ 3D trắng sáng viền tối; ghim sát mép phải tự lật chip sang trái; trucot to hơn; thêm khachdulich (bờ biển + đám đông du khách).
- 01/12/2026 (Hòa Hiệp v3): P.vung(key, tên, [ring]) khai báo vùng tự dựng (vd ranh KKT Nam Phú Yên) dùng như 1 xã trong P.sat; P.sat(..., orbit=độ/giây) flycam bay vòng chậm quanh vùng.
- 01/12/2026 (Hòa Hiệp v4): chữ địa danh bản đồ mặc định VÀNG NẮNG CAO NGUYÊN + vệt sáng (P.nhan); ghim không bị kẹp lệch; fit=(rộng, cao, y tâm) né khung người nói; mặt nền ngoài ×8 hết mép đen; tên xã mở đầu có chữ PHƯỜNG/XÃ.
- 01/12/2026 (Hòa Hiệp v5): ô ảnh vệ tinh thiếu (biển xa) lấy ô cha phóng lên — hết mép đen; mặt nền ngoài ×16; mo_biendong: chữ quần đảo trắng chữ thưa như BIỂN ĐÔNG.
- 01/12/2026 (Hòa Hiệp v7): thẻ tuyến/ghim tự gỡ chồng (đẩy thẻ đè xuống dưới); khung cận trước khi bay lên (rise) tính cả ghim — ghim không bị kẹp lệch chỗ.
- 01/12/2026 (Hòa Hiệp v8): P.sat(..., fade=giây) tuyến/ghim cũ mờ + tắt thẻ để tuyến mới nổi; vệt sáng chạy quanh ranh dài hơn, chạy vòng liên tục.
- 01/12/2026 (Hòa Hiệp, bản xuất): vệt sáng ranh giới = ánh sáng LƯỚT QUA (1 lượt 1,6 s, lặp mỗi 4 s, mảnh như cũ), màu ranh giữ nguyên.
- 02/12/2026 (video KĐT Nam Tuy Hòa): P.pipmap(False) / P.sat(..., pip=False) — bản đồ không khung người nói, khung vừa FIT_NOPIP (700×760, y 520, x 360) to nhất; fit nhận thêm x tâm (fit[3]); hình mới congvan (văn bản thật: ảnh thông báo/quyết định/bản vẽ QH trên tờ giấy nổi, camera lia tới dòng đang đọc, bút dạ vàng quét chữ, thẻ vàng).
- 02/12/2026 (2): 3 hình hoành tráng mới lodat · dinhhuong · dongbo (nhãn rộng đúng chữ, không chồng); bản đồ không khung người nói: chữ vùng (areas) và thẻ được xuống tới y 880, chữ vùng không bị cắt mép.
- 02/12/2026 (3): P.sat routes {'nofit': True} — tuyến kéo dài hết khung, không tính khi căn camera; red='khoá' — ranh vùng đó màu đỏ (phân biệt vùng con trong vùng lớn); sub='* chữ' → ghi chú nhỏ mảnh nghiêng trắng (vd '* Ranh giới minh hoạ').
- 02/12/2026 (4): dash='khoá' ranh vàng xước NÉT ĐỨT (vùng con trong vùng lớn); areas=[(chữ, điểm|('scr',x,y), đích)] — đường nối chú thích từ chữ tới vòng tròn khoanh vùng; giữ đúng chuỗi glow/core để bảng màu vàng xước thay được (lỗi ranh dày ở bản trước).
- 03/12/2026: bản đồ sáng đều (bỏ làm tối/ngả xám ngoài ranh), trong ranh phủ đỏ nhẹ trong suốt (.58); viền vàng xước dày hơn (glow 10.5, lõi 5.2); watermark tự tắt ở cảnh đồ hoạ nền thương hiệu (R.NBD).
