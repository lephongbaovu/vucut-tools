# vucut-tools

Công cụ dựng video talking-head 9:16 cho kênh **Lê Phong Vũ · BĐS Đắk Lắk** (skill `vucut`). Skill chỉ còn hướng dẫn; sửa công cụ = sửa ở đây.

## Hồn của cách dựng (21/12/2026)
Một mạch liền (phim một cú máy chạy suốt) · anh Vũ tách nền nổi lên trên phim ở câu cần, không cắt sang mặt · nội dung có thứ tự → HUD tiến trình · mỗi lúc một số, chữ không đè · khu anh bán hiện lâu, làm nền cho kết · một khoảnh khắc wow · nhịp thở · mỗi thứ một màu · âm theo chuyển động · đúng vị trí, đúng sự thật · hình hoành tráng có ánh sáng. Chi tiết: SKILL.md §0.

## Cấu trúc
| Đường dẫn | Vai trò |
|---|---|
| `vc.py` | Lệnh (`setup · go · cut · build · xem · out · wait · grid · kiemxuat · kiemtra · ranh · duong · keo · amduong`) và công cụ trong `scenes.py`: `P.flycam` `P.noi` `P.hud` `P.hook` `P.cta` `P.sub` `P.skip` `P.tuyen` |
| `flycam/` | `P.flycam` — phim một cú máy: `flycam.c` (máy dò tia C: vệ tinh + địa hình, trời, mây, bóng mây, nhà mọc lên; tự biên dịch) + `flycam.py` (lớp vệ tinh, đường bay, tuyến, nhãn) |
| `flycam/bl_*.py`, `flycam/chay_bl.py`, `flycam/pc/` | 3D Blender cho `dothi=` trong cửa sổ `blender={'cua': [(a, b)]}`: `bl_canh.py` dựng `canh.blend` từ `bl/xuat.json` (khối chia ô, chỉ đổi vị trí/độ cao mỗi khung) · `chay_bl.py` dựng trên card máy anh Vũ (`D:\vucut-3d`, `pc/DUNG_BLENDER.bat`, OptiX) hoặc CPU · `bl_doi.py` EXR → PNG ghép dưới nhãn |
| `flycam/pc/DUNG_NEN.bat`, `dung_nen.py`, `flycam.exe` | Dựng khung thô (máy dò tia) trên CPU máy anh Vũ: `VUCUT_PC=<thư mục> vc.py build` đóng gói `in_*.zip` + `khung.txt` + `khoa.json` → chép vào `D:\vucut-3d\nen\` → `DUNG_NEN.bat` → lấy `nen\goi_*.zip` về → `vc.py pcnhan <kq> <thư mục gói>` → `build`. Nhanh ~1,7–2× máy Claude; chia đôi khung (một nửa mỗi bên) thì ~2,7×. `flycam.exe` biên dịch chéo: `x86_64-w64-mingw32-gcc -O3 -march=haswell -ffast-math -static flycam.c -lm -lpthread` |
| `amduong.py` | Âm tuyến đường nương theo giọng (`vc.py amduong`) |
| `phim/` | Mẫu bản cao cấp Khu Đông BMT (máy dò tia + đô thị chi tiết + Blender + người nướng vào khung) — xem `phim/README.md` |
| `engine/scripts/` | Bộ máy: phiên âm, cắt, âm thanh, lắp trang (`vc_build.py`), chụp khung (`preview.mjs`) |
| `engine/tools/` | `vc_patch.py`, `cine.py` + `cine_sfx.py` (âm điện ảnh), `qc_gate.cjs` (cổng kiểm) |
| `engine/assets/` | Font, GSAP, khung HTML, `vucut.js/css`, ranh giới Đắk Lắk, mô hình dò mặt |

## Mặc định (vc.py tự làm)
| Mục | Mặc định |
|---|---|
| Nhạc nền | `'tin'`, −8 dB, tổng −11 LUFS |
| Phụ đề | 1 dòng/cụm, từ khoá NẮNG CAO NGUYÊN (vàng/xanh lá/đỏ) có vệt sáng; KHÔNG nền đen, viền chữ mảnh |
| Người nói | Chỉ hiện qua `P.noi` (tách nền RVM, mô hình tải 1 lần về `~/.vucut/rvm_resnet50.onnx`) |
| Nhận diện | Logo V© góc phải trên + watermark tên chạy suốt video |
| Ghi chú | 1 dòng "Tuyến đường và phối cảnh minh hoạ" khi có phần tự vẽ |
| Kết | 0,5 s sau lời cuối · xuất xong tự `kiemxuat` |

## Kiểm tra sau khi sửa công cụ
```
python3 -X utf8 ~/.vucut/tools/vc.py kiemtra            # nạp module + soát cú pháp JS
python3 -X utf8 ~/.vucut/tools/vc.py kiemtra ~/vucut/X  # + dựng lại dự án X, so 16 khung với bản mốc
```
Đạt → mới đẩy lên kho.

## Nhật ký (gọn — chi tiết các bản trước xem lịch sử git)
- **26/11–17/12/2026** — Các kiểu dựng cũ: bản đồ 3D three.js (`P.sat`, `P.bay`), bộ hình chân thực `R.*`, nền đỏ trầm, khung kính người nói, phim quy hoạch Buôn Đôn (Blender). Đã gỡ ngày 21/12/2026.
- **18/12/2026** — `P.flycam`: cả phim là một đường bay liền.
- **21/12/2026** — Mẫu phim cao cấp Khu Đông BMT (`phim/`).
- **21/12/2026 (2)** — DỌN KHO theo hồn mới: bỏ mọi kiểu dựng cũ (P.sat, P.bay, P.quyhoach, P.tacdong, P.mo_biendong, P.hinh + bộ hình R., P.mat, chuyển cảnh, khung người nói, nền đỏ, bản đồ three.js, phim Buôn Đôn). Thêm `P.noi` (người tách nền nổi trên phim, `mo=` cho mở đầu), `P.hud` (tiến trình + 1 số mỗi lúc); `P.flycam` không dừng máy (`noi=` thay `mat=`), máy dò tia bản Khu Đông (trời, mây, bóng mây), ghi chú 1 dòng; phụ đề không nền đen; bỏ cảnh báo tỷ lệ mặt / đa dạng hình.
- **23/12/2026** — Phim quy hoạch Phường Tân Lập (mẫu `flycam/vidu_scenes_tanlap.py`): mở đầu QHC toàn đô thị → mờ dần → bản vẽ phường (`banve=` nhiều bản vẽ có cửa sổ `lan`); tuyến sáng nhiều màu có cửa sổ hiện/tắt `lan`, nhãn 4,8 s đầu, `het`; tự có tiếng "vút + lấp lánh" khi mỗi tuyến hiện (cách ≥ 0,9 s); khu tuỳ biến `nhaga · chc · kho · gahang · gakhach · cuango2`; 3D Blender dựng trên card máy anh Vũ (OptiX), ghép khớp góc máy; bộ đệm khung thô theo từng khung (đổi góc máy chỉ dựng lại khung đổi).
- **23/12/2026 (2)** — Dựng khung thô trên máy anh Vũ (`flycam/pc/`, `VUCUT_PC`, `vc.py pcnhan`); máy dò tia ghi thẳng JPG + PNG 16-bit khi có `FC_RA` (mã hoá chạy luồng riêng); thêm sửa phiên âm Tân Lập, Ea Cuôr Kăp, Võ Nguyên Giáp.
- **24/12/2026** — Phim Buôn Jung: BẢN 3D TRỌN PHIM. `flycam/bl_phim.py` dựng một cảnh Blender cho cả phim (đường 3D co giãn bề rộng có xe chạy đúng làn, tàu, máy bay cất hạ cánh, đô thị chi tiết, mặt hồ phản chiếu, cột sáng + vòng bán kính quanh lô đất, tiện ích) · `chay_phim.py` dựng từng khung trên card (~4 s/khung 1080p) · `khudothi.py` = `dothi` kiểu `'nutgiao'` · `pc/DUNG_PHIM.bat` + `cho_viec.py` = máy anh Vũ chờ việc (bấm 1 lần, gửi việc bằng `pc/gui_canh.py`) · `P.flycam(ex=, blender={'xuat': hàm})`, tuyến `'bl': True` = Blender vẽ, chỉ giữ biển tên · `VUCUT_W=900` dựng nền nét hơn (góc máy không đổi theo bề rộng) · mẫu `vidu_scenes_buonjung.py` + `vidu_xuat3d_buonjung.py`. Tự cắt lời không bỏ "vân vân" nữa.
- **28/12/2026** — Phim 5 dự án BMT Phần 1 (mẫu `flycam/vidu_scenes_5duan.py`, `vidu_khop_5duan.py`, `vidu_khoi_5duan.py`): `dothi` kiểu `'sodo'` = khối nhà mọc từ chính sơ đồ mặt bằng khớp toạ độ (cao, vật liệu, màu mái từng nhóm theo phối cảnh; `nt` = giây mọc của từng nhóm); ghim lệch `'^cao,ngang|NHÃN'`; nhiều bản vẽ có mức thu nhỏ. Máy anh Vũ (`dung_nen.py`): hết kẹt ống dẫn, tắt hãm tiến trình nền của Windows (nhanh 5 lần, ~0,56 s/khung), 1 tiến trình 16 luồng (`chinh.txt` đổi lúc đang chạy), gói vá `va_*.zip` chỉ thay vài file. Lưu ý: đổi `_khoi.npz` phải xoá `s3d/fly*` trước khi `build`.
- **28/12/2026 (2)** — Sửa theo góp ý anh Vũ: `autocut` chỉ rút khoảng LẶNG THẬT (đo tiếng, không tin mốc từ của Whisper — hay trễ ở chữ số, làm mất đầu các con số); hiệu ứng rơi vào lúc đọc số tự hạ 9 dB; `P.flycam(gian=[(t0, t1, n)])` giãn phim theo lời mà dùng lại khung thô cũ; `flycam/xoa_ghe.py` xoá ghế xe còn dính sau vai ở lớp tách nền.
- **28/12/2026 (3)** — Era City dựng lại bằng Blender theo đúng phối cảnh (mẫu `flycam/vidu_era/`: `mo_hinh.py` → `era.blend`, `chay_era.py` dựng trên card máy anh ~4 s/khung, `era_doi.py` đổi EXR → `bl/khung/NNNN.png`). `P.flycam` thêm: `gian=` giãn phim, chặng có `d` (cự ly m) `nang` `xoay` `tien`, `dothi` cờ `bl`. Khung nền gửi máy anh dựng (`pc/dung_5duan.py`, 0,65 s/khung, gói vá `va_*.zip`). CTA muốn thấy phim bay phía sau: `P.NBD.pop()` + đổi nền `#cta…bg`. Máy quay ngang giữ ≤ 55°/s, trên 90°/s nhìn gắt.
- **30/12/2026** — Phim Phần 2 · 9 khu sắp triển khai (mẫu `flycam/vidu_phan2/`): dựng 3D MINH HOẠ cho khu chưa có phối cảnh. `lo.py` = bộ chia lô (ranh + tim đường + loại đất → ảnh mặt bằng + danh sách nhà, cây, xe; sân golf, hồ, công viên, sân thể thao, bãi xe), `khu.py` = 9 khu, `nha2.py` = thư viện mẫu nhà (liền kề, biệt thự, NOXH, tháp, khách sạn, nhà rông, nhà dài, bảo tàng, vòng quay…), `canh2.py` = một cảnh Blender nhân bản bằng nút hình học (mọc nảy theo giờ), `chay2.py` = dựng trên card (~3–4 s/khung; gửi `moi.blend.NN` + `moi_du.txt` thì tự thay cảnh). Nền vệ tinh phóng quanh khu đã có khối cây, nhà nên Blender chỉ vẽ phần dự án, mép mờ 2,5 m. Bay thấp phải để tiền cảnh nằm TRONG khu, ra ngoài sẽ lộ cây bị nhòe. Ranh, quy mô dự án kêu gọi đầu tư: ipc.daklakdpi.gov.vn. `volang.py` giữ vô lăng ở lớp tách nền.
