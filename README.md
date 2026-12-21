# vucut-tools

Công cụ dựng video talking-head 9:16 cho kênh **Lê Phong Vũ · BĐS Đắk Lắk** (skill `vucut`).
Từ 27/11/2026 **toàn bộ mã dựng nằm trong kho này**; skill `vucut` chỉ còn hướng dẫn (SKILL.md). Sửa công cụ = sửa ở đây.

## Cấu trúc

| Đường dẫn | Vai trò |
|---|---|
| `vc.py` | Lệnh chính (`setup · go · cut · build · xem · nhap · out · wait · grid · ranh · diadanh · duong · speakers · kiemtra`) và các cảnh mẫu `P.*` dùng trong `scenes.py` |
| `mg_real.py` | Bộ đồ hoạ chân thực `R.*` (danh mục: `engine/reference/danh_muc.md`, xem bằng `vc.py hinh <chủ đề>`) |
| `bay.py` + `engine/assets/bay/` | Máy bay quy hoạch (three.js, đơn vị km): `P.bay` một cú bay liền · `P.quyhoach` hiện trạng → 2030 → 2050 · `P.tacdong` vùng phút di chuyển |
| `flycam/` | `P.flycam` — PHIM QUY HOẠCH MỘT CÚ MÁY: `flycam.c` (máy dựng dò tia bằng C, tự biên dịch) + `flycam.py` (lớp vệ tinh, đường bay, khu công trình, nét vẽ, ghép trang) |
| `phuve.js` | Ký hiệu bản vẽ dùng chung cho `P.sat` và `bay`: mũi tên Bắc, thước tỉ lệ, chú giải màu |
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

## Mặc định anh Vũ đã chốt (vc.py tự làm)

**Một phong cách duy nhất: PHIM QUY HOẠCH** (17/12/2026, theo video Buôn Đôn bản 9). Trái với nhật ký cũ bên dưới thì bảng này đúng.

| Mục | Mặc định | Đổi trong `scenes.py` |
|---|---|---|
| Bản đồ `P.sat` | 3D Google + AWS Terrain; ngoài ranh tối hơn, trong ranh xanh tự nhiên; line vàng kim chạy quanh ranh, không tường, không phủ đỏ; tiêu đề bản vẽ góc trái trên (`nho=` dòng nhỏ); tuyến đỏ viền trắng + biển số QL xanh dương, ĐT xanh lá, CT tím; `phanvung=` tô màu phân vùng; phủ màu nhạt + viền rõ, vùng đang nói nổi lên, vùng ngoài ranh bị bỏ kèm cảnh báo; mũi tên Bắc, thước tỉ lệ, chú giải; `so=` số lớn trên ranh; dựng nét 1080; vùng nằm y 277–767, phụ đề y 774 (`SUBSAT`) | `P.ranh(...)` `P.diahinh(...)` · kiểu cũ: `P.phong('cu')` |
| Nền đồ hoạ, CTA | Ảnh vệ tinh ĐÚNG địa phương của bản đồ gần nhất, làm tối, trôi chậm (video không có bản đồ → `engine/assets/nen_vetinh.jpg`) | `P.nen('do')` = đỏ trầm cũ |
| Nhận diện | Tự bật: logo V© + watermark suốt video, không khung người nói nhỏ | `P.nhandien(khung=True)` |
| Font từ khoá | Luôn LPV Display (trước 17/12 bị đổi ngẫu nhiên theo video) | — |
| Nhạc nền | `'tin'`, −8 dB, tổng −11 LUFS (`_chot_am` đo và bù tới đúng mức) | — |
| Chuyển cảnh | Cắt gọn | `P.chuyen(...)` · `P.thu(giây)` |
| Kết | `cut` tự kết thúc 0,5 s sau lời cuối (thiếu thì giữ khung, thừa thì cắt) | — |
| Quy trình | dựng → nháp 540p → anh duyệt → `vc.py out`; xuất xong tự chạy `vc.py kiemxuat` (khung, màu BT.709, độ to, khung đen, đứng hình) | — |

**Tỷ lệ mặt / B-roll** (18/12/2026, `BANDS` trong `vc_build.py`): đếm mặt thật trên màn hình — `quyhoach` 15–30 % mặt · `tin` 30–55 % · `phantich` 35–65 % · `nhandinh` 50–75 %; mặt vắng liền tối đa 25 s (`quyhoach`), 12 s (loại khác).

Video quy hoạch dựng bằng **`P.flycam`** (một cú máy, ~45–50 s dựng/1 s hình). Hai mức còn lại cùng phong cách: **nhanh** (`P.sat` `P.bay` `P.quyhoach` `P.tacdong`, three.js, ~40 s dựng/1 s hình) cho mọi video · **cao cấp** (`quyhoach/`, Blender, 3–4 giờ/60 s) khi anh yêu cầu.

## Kiểm tra sau khi sửa công cụ

```
python3 -X utf8 ~/.vucut/tools/vc.py kiemtra            # nạp module + soát cú pháp JS
python3 -X utf8 ~/.vucut/tools/vc.py kiemtra ~/vucut/X  # + dựng lại dự án X, so 16 khung với bản mốc (lần đầu lưu mốc)
```
Đạt → mới đẩy lên kho.

## Nhật ký (gọn)
- **26–27/11/2026** — Bản đồ 3D, khung kính, CTA nhũ vàng; gộp bộ máy vào `engine/`, bỏ bộ hình cũ, bản đồ 2D, chuyển cảnh cũ; cắt gọn, `P.thu`, bản đồ bay lên (`focus/rise`), nhạc `'tin'` duy nhất.
- **28/11/2026** — Nền thương hiệu cho cảnh đồ hoạ; khung người nói không chữ; routes `lab_at`/`gold`; hình `quymo` `dansotang` `cautruc` `vungloi` `dachucnang`.
- **29/11/2026** — Bỏ đồ hoạ đơn giản (`so` `ds` `vanban` `chiso`) và storyboard; phụ đề từ khoá NẮNG CAO NGUYÊN; `vc.py go` nhiều clip; `vc.py duong` tuyến OSM thật; hình `goiduan` `nentang` `danhmuc`.
- **01/12/2026** — Video Hòa Hiệp: `P.vung` vùng tự dựng, `orbit`, `fade`, `fit`, chữ địa danh vàng nắng cao nguyên, mở đầu `mo_biendong`; hình `trucot` `logioi` `giaithuong` `khachdulich`.
- **03/12/2026 (4)** — Nhịp liền mạch: `P.hinh` dựng sẵn hình 0,45 s trước mốc cắt (`P.preroll`), cắt vào là đã có hình; `ccut` bỏ nảy 1.04/0,4 s → trôi 1.018/1,1 s. Khuyên dùng: mặt `push=True` thay nhấn zoom `nhan=`, gộp cảnh mặt < 2 s vào hình kề, không letterbox chen giữa câu.
- **03/12/2026 (3)** — `congvan`: thẻ `chips` đặt NGOÀI tờ giấy (dưới dòng nguồn), rộng đủ chữ; `_pillw` rộng hơn (hết tràn chữ); `tien500` núi tiền 30 cọc, chữ nhích lên 70 px.
- **03/12/2026 (2)** — Ghim bản đồ: chấm ĐỎ viền trắng + sóng radar nhẹ (thay chấm vàng); nhãn ghim `'<NHÃN'` đặt sang trái, nhãn luôn trong khung; `thunhap` cột = xấp tiền 500.000 (`_coc`, `_tiendefs`); bản đồ 1 ghim không lỗi yaw. Lưu ý: `dash=` chỉ vẽ khi khoá cũng có trong `names`.
- **03/12/2026** — Video phường BMT: hình mới `R.tien500` (cọc tiền 500.000 đồng, mặt trước ảnh thật `engine/assets/tien/500000.jpg`, đếm theo `COUNT_D`); `congvan` bút dạ chỉ tô dạ quang, bỏ vạch gạch dưới (đè chữ dòng sau).
- **02/12/2026** — Video KĐT Nam Tuy Hòa: bản đồ không khung người nói; routes `nofit`; `dash=` nét đứt; chú thích có đường nối; `sub='* …'`; hình `congvan` (văn bản thật) `lodat` `dinhhuong` `dongbo`.
- **03/12/2026** — Bản đồ sáng đều + phủ đỏ trong ranh, viền dày hơn; tắt watermark ở cảnh đồ hoạ. Tối ưu: `P.mo_biendong` dùng chung (font trong kho), bản đồ dựng song song + bộ đệm tự đổi, chữ vùng tự né chồng, mặc định không khung người nói trên bản đồ; dọn storyboard, ranh đỏ, màu sâm panh/vàng hồng, thân hàm `chiso`.
- 03/12/2026 (2): địa hình 3D rõ cao độ — phóng đại ×3, bóng sườn núi (hillshade, nắng hướng tây bắc), camera cuối nghiêng 39° (`DIAHINH`, `P.diahinh(ex=, bong=, nghieng=)`); bản đồ không khung người nói căn theo hợp khung MỌI thời điểm → ranh/tuyến/ghim luôn trong vùng an toàn x 50–670, y 200–880.
- **03/12/2026 (3)** — Địa hình 3D rõ cao độ (×3, bóng sườn núi, nghiêng 39°); ranh luôn trong vùng an toàn; viền mảnh + bóng đổ + tường kính vàng 3D chạy sau khi viền vẽ xong; đường ranh lấy mẫu đều → nét chạy mượt.
- 2026-12-10 · mg_real: thêm `banggiamoi` (lịch lật + bảng giá đất + mộc HIỆU LỰC), `lydo3` (3 dải lý do: lịch 3 năm · giấy tay → sổ đỏ · đường vòng vo → thẳng), `mocdoi` (trục 2–3 mốc: lịch năm · văn bản nghị định) — video Luật Đất đai 2026
- **15/12/2026** — `R.t3d` cảnh 3D THẬT (three.js, `engine/assets/t3d/`): tiền 500.000đ 5 kiểu chuyển động (`nui` nổ tung → núi tiền · `thap` xoáy ốc xếp tháp · `dong` dòng chảy về bản đồ · `lx` lốc xoáy 66 dự án · `bien` sóng tiền) + `tt` `kd` `cn` `nn` `sp` `cm`; hình nằm trong y 270–690, không chạm phụ đề. Sửa `mo_biendong` thiếu phông (BeVietnamPro vào kho).
- **15/12/2026 (2)** — `P.khungnho(k=.66, phude=785)` thu nhỏ khung người nói + hạ phụ đề; cảnh `R.t3d` phóng to 15–25 % (y 270–745, sân khấu tràn mép), núi tiền 14 tầng; bản đồ mở đầu (a = 0) được vẽ ranh từ 0,3 s.
- **15/12/2026 (3)** — `P.reels()`: bố cục theo ảnh vùng an toàn Reels anh gửi (x 33–686, y 141–1032, từ y 746 x ≤ 614): bỏ khung người nói, `R.t3d` cao y 290–880, phụ đề giữa y 888, nền bản đồ Đắk Lắk + tên xuống dưới y 1036, cổng kiểm dùng đúng vùng này. Cảnh `nui`: cục tiền rơi chồng lên bệ → bung thành mưa tiền → núi 18 tầng (bỏ 1 tờ 500.000 khổng lồ).
- **15/12/2026 (4)** — Xuất 1080: `T3D_PR=1.5 vc.py build` trước `vc.py out` để khung `R.t3d` nét 1080×1920 (nháp để mặc định 720).
- **16/12/2026** — `P.ranh(toi, do, chay, huong)`, `R.t3d` thêm cảnh Buôn Đôn (`buondon.js`, `motsaban.js`, `bando.js`). Kiểu sa bàn anh KHÔNG duyệt; các tệp này chỉ còn dùng để tạo dữ liệu địa hình/tuyến cho `quyhoach/` (`mot`, `bd`).
- **17/12/2026** — PHIM QUY HOẠCH `quyhoach/` (Blender Cycles): `anh.py` ảnh, `lay.py` cân màu, `nen.py` địa hình/phân vùng/khu trung tâm, `do.py` cảnh gần, `phimqh.py <cảnh> that 720 8` máy quay, `hauqh.py` hậu kỳ, `loi/` mã lõi dùng chung, `cai.sh` cài máy, `amduong.py` âm tuyến đường theo giọng. Mẫu ghép: `vidu_scenes_buondon.py`.
- **17/12/2026 (2)** — `P.nhandien()` `P.phim()` `vc.py keo` `vc.py amduong`.
- **17/12/2026 (3)** — GOM VỀ MỘT PHONG CÁCH: `P.sat`, nền đồ hoạ, CTA theo phim quy hoạch; `phanvung=` `nho=`; `P.phong('cu')`. Dọn: xoá `phim/` (sa bàn), `quyhoach/cu/` (âm không dùng), hàm trùng `trucot(cols=…)` cũ, hàm không ai gọi; khoá font từ khoá.
  - **Phim quy hoạch cho xã khác** — phải sửa tay vì mã đang theo Buôn Đôn: `T3D` dữ liệu địa hình/tuyến `_t3d_bando` (khung kinh vĩ độ, `engine/assets/t3d/duong/<xã>.json`, sông) → đường dẫn `t3d_bd_*`, `t3d_mot_*` trong `anh.py lay.py nen.py quyhoach/loi/the.py` → `KM`, tâm `TT`, 4 vùng `vung_()`, quỹ đất trống đặt khu trung tâm trong `nen.py` → cảnh gần trong `do.py` → cú máy, giây, biển tên `SHOT` trong `phimqh.py` → tiêu đề trong `hauqh.py`. `/root/qh/bd0.jpg` = `bd0.jpg` của `t3d_bd_*` (bản Buôn Đôn có sửa tay ~2 % mảng ảnh loang xanh).
- **17/12/2026 (4)** — `quyhoach/nangcap/` = BẢN THỬ nâng cấp hình cho phim quy hoạch (CHƯA duyệt, chưa dùng mặc định): nắng xiên, địa hình nổi (`ZF=1.6` cho cảnh bản đồ), vân đất, kính phản chiếu, sân lát, cột đèn, chiều lên đèn (`MOOD=toi`). Chạy trong `/root/qh2`: `chup.sh <cảnh> <giây> <tên>`.
- **17/12/2026 (5)** — Sửa lỗi: `quymo`/`dongbo` không tự ghi "dự thảo quy hoạch" nữa (hình có số mà thiếu `source=` → nhắc khi dựng); bỏ luật sửa "tài nguyên → Tây Nguyên"; vùng ngoài ranh bị bỏ cả màu lẫn nhãn; file xuất gắn chuẩn màu BT.709; bản đồ dựng 1080 (`S3D_DPR=1` để nhanh); `_chot_am` chốt đúng LUFS; `kiemxuat` tự kiểm file. Hình: phủ màu nhạt thấy vệ tinh, nền đồ hoạ theo địa phương, `so=`, `quymo` 1 số dàn giữa khung, phụ đề cảnh bản đồ xuống dải riêng, ký hiệu bản vẽ. Mới: `bay.py`. Vùng phút lấy từ Valhalla (OSM), đệm ở `~/.vucut/iso`.
- **17/12/2026 (6)** — Gọn skill: danh mục hình về kho + lệnh `vc.py hinh`, `kiemtra` soát danh mục khớp mã; tự bật nhận diện, tự giữ kết khi `cut`, `R.t3d` mặc định nét 1080, `amduong` tự lấy video mới nhất và kiểm file; bản đồ/cú bay không còn bị báo "lặp hình".
- **17/12/2026 (7)** — Kết còn 0,5 s sau lời cuối (trước 1,7 s); đuôi thừa cũng được cắt.
- **18/12/2026** — `P.flycam`: cả phim là một đường bay liền, dùng được cho mọi xã; `mat=` cắt sang mặt thì máy bay đứng lại, cắt về bay tiếp đúng khung; giữa hai chặng pha 2 trạng thái trôi nên không khựng; khu công trình tự sinh (`_khu`), ranh/tuyến/biển số vẽ đè theo độ sâu; `thu=[giây…]` chụp ảnh soát góc máy; dựng dở chạy lại làm tiếp. Sửa luật tỷ lệ mặt: hình toàn khung tính 0 % mặt (trước .2 do khung người nói nhỏ đã bỏ), thêm `KIND='quyhoach'`, báo THIẾU/THỪA MẶT. Mẫu: `flycam/vidu_scenes.py`.
- **21/12/2026** — Mẫu phim quy hoạch cao cấp v3 Khu Đông BMT (`quyhoach/khudong/`): một cú máy liền, người tách nền nổi trên bản đồ, 7 tấm lớp hạ tầng, HUD 1 số mỗi lúc, phụ đề không nền đen, nguồn 1 dòng, đô thị cửa ngõ dựng chi tiết, ga đặt theo bản vẽ quy hoạch.
