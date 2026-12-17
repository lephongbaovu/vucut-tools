# vucut-tools

Công cụ dựng video talking-head 9:16 cho kênh **Lê Phong Vũ · BĐS Đắk Lắk** (skill `vucut`).
Từ 27/11/2026 **toàn bộ mã dựng nằm trong kho này**; skill `vucut` chỉ còn hướng dẫn (SKILL.md). Sửa công cụ = sửa ở đây.

## Cấu trúc

| Đường dẫn | Vai trò |
|---|---|
| `vc.py` | Lệnh chính (`setup · go · cut · build · xem · nhap · out · wait · grid · ranh · diadanh · duong · speakers · kiemtra`) và các cảnh mẫu `P.*` dùng trong `scenes.py` |
| `mg_real.py` | Bộ đồ hoạ chân thực `R.*` (100 hình nền + hình bổ sung 26/11–02/12; danh mục ở đầu file) |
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

| Mục | Mặc định | Đổi trong `scenes.py` |
|---|---|---|
| Nhạc nền | 1 bài `'tin'` (đưa tin – kịch tính), −8 dB, tổng −11 LUFS | — |
| Chuyển cảnh | Cắt gọn; mặt tự ẩn trong cảnh đồ hoạ | `P.chuyen('da'\|'truot'\|'net')` · mở đầu `P.thu(giây)` |
| Mở đầu bản đồ lớn | Biển Đông (Hoàng Sa, Trường Sa) zoom vào đích | `P.mo_biendong('xã'\|'khoá vùng'\|(lon,lat), 'CHỮ')` |
| Bản đồ | 3D (Google + AWS Terrain), **không khung người nói**, to nhất; **sáng đều**, trong ranh phủ đỏ nhẹ trong suốt; viền vàng xước dày + vệt sáng lướt; chữ địa danh vàng nắng cao nguyên, tự né chồng; tuyến đỏ phát sáng | `P.pipmap(True)` hiện khung · `dash=` vùng con nét đứt · `areas=[(chữ, điểm\|('scr',x,y), đích)]` chú thích có đường nối · routes `{'nofit':True}` · `sub='* …'` ghi chú nghiêng |
| Đồ hoạ | Chỉ hình 3D chi tiết, khớp nội dung; nền thương hiệu đỏ trầm + bản đồ Đắk Lắk dập chìm; **không watermark** | `P.nenbd(False)` · `P.nen(...)` |
| Watermark | LE PHONG VU trôi chìm ở cảnh mặt và bản đồ | `P.watermark(on=False)` |
| Quy trình | Không storyboard: dựng → nháp 540p (`vc.py nhap`) → anh duyệt → `vc.py out` | — |
| Viền ranh | Vàng xước mảnh + bóng đổ nổi khối; vẽ xong viền thì **tường kính vàng 3D** dâng lên chạy theo viền (mép trên chỉ vàng, vệt sáng nhẹ); viền lấy mẫu đều nên chạy mượt | `P.ranh(tuong=, bong=, sau=)` (`tuong=0` tắt tường) |
| Bản đồ dựng | Song song tối đa 3 cảnh; bộ đệm tự đổi khi mẫu dựng đổi (không tăng số phiên bản tay) | — |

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
- **16/12/2026** — Video quy hoạch Buôn Đôn: `P.ranh(tuong=0, toi=.5, do=0, chay=3.6, huong=55)` làm tối ngoài ranh + vệt sáng vàng kim chạy liên tục quanh ranh + chọn hướng nhìn (mặc định cũ giữ nguyên); `R.t3d` thêm 7 cảnh (`engine/assets/t3d/buondon.js`): `voi` `ngay` `qm` `gd` `mh` `tam` `dl` + mô hình voi 3D `voi.json`; sa bàn xã thật `_t3d_saban`. Sửa `vc.py ranh` (bị hàm viền đè tên).
- **16/12/2026 (2)** — `R.t3d(..., 'mot', dict(tt=, t={mốc giây}, cam=[1, 215, 1]))` = PHƯƠNG ÁN "MỘT SA BÀN, MỘT CÚ MÁY" (`engine/assets/t3d/motsaban.js`): cả phần đồ hoạ trên khối đất thật của xã (ranh, vệ tinh, cao độ, sông OSM `buondon_song.json`, rừng thẻ lá), camera bay liền mạch, ánh sáng theo giờ, bloom + tilt-shift, nhãn kính luôn nét. Khung nhân vật rộng bằng dòng LE PHONG VU: `P.khungnho(k=1.04, phude=775)`.
- **16/12/2026 (3)** — `'mot'` bản mạnh nhất: 3D TRÀN TOÀN MÀN HÌNH, hậu kỳ điện ảnh trong `motsaban.js` (HDR, bóng tiếp xúc AO, lấy nét theo chiều sâu, nhoè chuyển động theo máy quay, tia nắng, trời + biển mây theo tia nhìn, ACES, FXAA), người múa xoang `nguoi.json`, chim, mây, xe, đèn trời. Dựng nét 1080: `T3D_PR=1.5 vc.py build` (~2,2 s/khung, 1.279 khung ≈ 50 phút) rồi `vc.py out`.
- **16/12/2026 (4)** — `R.t3d(..., 'bd', …)` = BẢN ĐỒ + TUYẾN ĐƯỜNG điện ảnh (`bando.js`, hậu kỳ `hauky.js`, chữ 3D `lpv.json`): 3 lớp vệ tinh/cao độ thật lồng nhau, bay từ biển xuống xã, ranh vàng kim chạy, tuyến vẽ theo mốc lời + biển số đường tự né nhau, bay dọc QL.14C tới cửa khẩu. Tuyến ở `duong/<xã>.json` (OSM thật; tuyến chưa có tim đường phải ghi "minh hoạ"). Cùng hệ toạ độ với `'mot'` nên cắt cảnh khớp.
- **17/12/2026** — `phim/` = PHIM SA BÀN bằng Blender Cycles (dò tia ánh sáng thật, `pip bpy`, venv `/root/bl`): `the.py` địa hình/rừng/sông/ranh đồng của xã · `docu.py` đạo cụ (voi thổ cẩm, nhà dài, cầu treo, nhà kính, đô thị, cửa khẩu) · `phim.py <cảnh> thu|that` máy quay + ánh sáng + chữ đúc · `hau.py` nội suy 10→30 khung/s bằng vector chuyển động, nhoè, màu AgX (`lut.py`), biển số bám điểm. ~20 s/khung ở 720×1280 (2 nhân CPU), cả phim ~650 khung ≈ 3,5 giờ; lưu từng khung EXR, chạy lại `het.sh` là tiếp tục. Đường dẫn còn ghi cứng `/root/phim`, dữ liệu từ `s3d/t3d_bd_*` và `t3d_mot_*` của dự án; ghép cảnh xem `phim/vidu_scenes_buondon.py`.
- **17/12/2026 (2)** — `quyhoach/` = PHIM QUY HOẠCH (anh Vũ duyệt phong cách này; KHÔNG dùng kiểu sa bàn `phim/`): flycam trên vệ tinh + địa hình thật nhiều lớp (`anh.py`, `lay.py` ghép z16/z18 + cân màu), phủ màu phân vùng, tuyến dải phẳng có vệt chạy, khu trung tâm quy hoạch đặt trên quỹ đất trống thật (`nen.py`), cửa khẩu/nhà kính/buôn/cầu treo/voi đúng tỉ lệ mét (`do.py`), kịch bản bay + biển tên (`phimqh.py <cảnh> thu|that`), hậu kỳ + tiêu đề kiểu bản vẽ (`hauqh.py`, dùng chung `phim/hau.py`: nội suy Newton). ~20 s/khung, cả phim ≈ 650 khung. Nối nhiều đoạn: tính chỉ số khung bằng `int(x+.5+1e-4)`, KHÔNG `round()` (làm tròn .5 gây lặp/bỏ khung).
- **17/12/2026 (3)** — Phim quy hoạch bản 7: KHÔNG khung người nói nhỏ, KHÔNG chữ dưới khung; watermark LE PHONG VU chạy suốt video ở dải trống dưới phụ đề (không đè mặt); logo V © góc phải trên (x620 y143, 66 px, mờ 88 %) — mã ở cuối `quyhoach/vidu_scenes_buondon.py`; tiêu đề rộng tối đa 800 px chừa chỗ logo. `quyhoach/amduong.py` = âm thanh tuyến đường (vệt chạy + xe lướt + "ting" theo biển số), trộn sau khi `out`: thấp hơn nền ~7 dB.
- **17/12/2026 (4)** — `quyhoach/amduong2.py <dienanh|gon|xe|banve> ra.wav`: 4 kiểu âm tuyến đường (kiểu "ting" ở `amduong.py` anh Vũ KHÔNG ưng). Trộn sau `out`: phải `apad` tiếng gốc + `duration=longest` + `-t T` (thiếu thì mất ~0,16 s cuối, cụt chữ chót). Kết video: kéo dài ~1,7 s sau lời cuối (nối đuôi `cut/cut.mp4` + `state.json` T) để đọc kịp dòng CTA chót.
- **17/12/2026 (5)** — `quyhoach/amduong3.py ra.wav 3` = âm tuyến đường NƯƠNG THEO GIỌNG (anh Vũ yêu cầu: khớp voice, vừa đủ, không khó chịu): tự dò khoảng nghỉ trước tên đường để đặt làn gió, chạm trầm đúng lúc biển hiện, tự hạ khi có giọng, chừa dải 1–4 kHz. Sửa danh sách `L` (tên, khoảng dò, giây biển) cho video khác.
- **17/12/2026 (6)** — Đưa phần anh Vũ đã duyệt ở video Buôn Đôn bản 9 vào `vc.py` thành hàm dùng chung: `P.nhandien()` (logo V© góc phải trên + watermark suốt video dưới phụ đề + bỏ khung người nói nhỏ), `P.phim()` (chuỗi khung dựng sẵn tràn khung, `nen=True` làm nền cho `P.cta`), `vc.py keo DA` (giữ kết 1,7 s sau lời cuối), `vc.py amduong DA` (âm tuyến đường nương theo giọng, đọc `DA/amduong.json`; mẫu `quyhoach/vidu_amduong_buondon.json`). Không gọi thì video cũ giữ nguyên. `quyhoach/cai.sh` cài máy Blender. Âm cũ chuyển vào `quyhoach/cu/`.
  - **Phim quy hoạch cho xã khác** — phải sửa tay vì mã đang theo Buôn Đôn: `T3D` dữ liệu địa hình/tuyến `_t3d_bando` (khung kinh vĩ độ, `engine/assets/t3d/duong/<xã>.json`, sông) → đường dẫn `t3d_bd_*`, `t3d_mot_*` trong `anh.py lay.py nen.py phim/the.py` → `KM`, tâm `TT`, 4 vùng `vung_()`, quỹ đất trống đặt khu trung tâm trong `nen.py` → cảnh gần trong `do.py` → cú máy, giây, biển tên `SHOT` trong `phimqh.py` → tiêu đề trong `hauqh.py`. `/root/qh/bd0.jpg` = `bd0.jpg` của `t3d_bd_*` (bản Buôn Đôn có sửa tay ~2 % mảng ảnh loang xanh).
