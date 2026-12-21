# Mẫu PHIM QUY HOẠCH BẢN CAO CẤP v3 — Khu Đông Buôn Ma Thuột (21/12/2026)

Anh Vũ duyệt bản này làm chuẩn cho phim quy hoạch cao cấp. Mã viết riêng cho Khu Đông (toạ độ trong `canh.py`, `ve.py`, `may3.py`, `hinh3.py`, `thanhpho.py`); làm vùng khác thì chép cả thư mục rồi đổi dữ liệu.

## Nguyên tắc đã chốt
- **Một cú máy liền 0 → hết phim**, không cắt bố cục. Mặt anh được TÁCH NỀN (`tachnguoi.py`, RobustVideoMatting `rvm_resnet50` ONNX) và nướng thẳng vào khung: mở đầu là video thật trong xe, nền xe tan dần thành bản đồ đang bay, người trượt xuống (0–4 s). Các chỗ khác người trồi lên từ đáy khung, bản đồ vẫn bay và mờ nhẹ phía sau, rồi lại trượt xuống. Không giữ tỷ lệ mặt, chỉ hiện ở câu cần (nhận định, câu hỏi cuối). Vô lăng: ép đục bằng đa giác tĩnh `VOLANG` nếu tách thiếu.
- **Lớp hạ tầng**: mở bằng chồng 7 tấm kính nổi trên địa hình, mỗi tấm sáng + nhãn đúng lúc đọc tên, rồi xếp lại; mỗi "lớp thứ N" thì tuyến của lớp đó là vạch sáng nổi, có màn sáng buông xuống mặt đất, bóng đổ, hạt xe chạy khi được nhắc.
- **HUD gọn**: biểu tượng 7 tấm (tấm đang nói sáng vàng) + "LỚP HẠ TẦNG N" + tiêu đề; MỘT số lớn mỗi lúc, không hàng thẻ; nhãn cách nhau ≥ 14 px, không trùng; nhãn chỉ trong 560–1130 px.
- **Phụ đề không nền đen**: bỏ `.vignette` và dải tối, chỉ viền mảnh sắc (CSS trong `vidu_phimkd.py`). Watermark tránh vùng phụ đề.
- **Nguồn 1 dòng**: "Tuyến đường và phối cảnh minh hoạ".
- **Khu anh đang bán hiện lâu**: đô thị cửa ngõ phía Đông (dựng chi tiết bằng `thanhpho.py`: biệt thự cong theo bờ hồ, golf, CBD tháp kính, logistics, bến thuyền, cây) hiện ở 21–25 s và cả đoạn kết là vòng bay chậm quanh nó, các tuyến sáng lại khi nhắc tên.
- **Vị trí công trình quy hoạch** (ga, nút giao, đường nối) lấy từ bản đồ PDF đã khớp toạ độ (`geo.py`, `gagop.py`) và đối chiếu ký hiệu trên bản vẽ (chữ G đỏ = ga). Ga dựng hoành tráng bằng Blender (`bl3.py`).

## Thứ tự chạy (máy 2 nhân, ~12 giờ cho 158 s)
1. `geo.py` `osm.py` `mang.py` → mạng tuyến; `ve.py` nạp lớp vệ tinh/địa hình (`d/`).
2. `thanhpho.py` → bản đồ cao đô thị 8192² cho `flycam3.c` (`gcc -O3 -march=native -ffast-math -o fly3 flycam3.c -lm -lpthread`).
3. `may3.py` = đường bay (giây video); thử: `python3 hinh3.py 23.5,130,148 540 1` → `/tmp/x.jpg`. Gửi anh vài ảnh tĩnh trước.
4. `duong.py` → `bl3_ds.py` (dùng lại khung Blender cũ khi máy trùng) → `bl3.py <cảnh> het 1080 8 <thư mục>` chạy nền.
5. `tachnguoi.py a b thư_mục` cho từng đoạn mặt; `dung3.py` dựng khung `s3d/kd4/%04d.jpg` (tự chờ khung Blender, chạy lại làm tiếp); `sua3.py "[(a,b)]"` dựng lại đoạn lỗi.
6. Dự án: `vidu_phimkd.py` → `phimkd.py` trong `$DA`, `vidu_scenes_khudong.py` → `scenes.py`; `vc.py build` → `out` → `amduong` (`vidu_amduong_khudong.json`) → `kiemxuat` → nén ~13 Mbps.
