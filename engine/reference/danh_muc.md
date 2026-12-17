# DANH MỤC HÌNH `R.` — nguồn duy nhất. Xem theo chủ đề: `vc.py hinh "quy hoạch" "hạ tầng"` · thêm hình mới thì thêm 1 dòng ở đây (`vc.py kiemtra` soát khớp mã)

## ƯU TIÊN (3D thế hệ mới)
- `lodat(price=,t_price=,w=,t_w=,d=,t_d=,area='140 m²',t_area=,tc='THỔ CƯ',t_tc=)` lô đất 3D + thước NGANG/DÀI + nhà + dấu pháp lý
- `dinhhuong(items=[(kind,NHÃN,t)] ≤4, center=)` khối 3D 4 khu, chỉ khi KHÔNG gắn địa phương cụ thể (có địa phương → `P.sat` + `phanvung=`) (`taichinh` `thuongmai` `dichvu` `dulich`; thứ tự trái·phải·dưới·trên)
- `dongbo(zones=[(NHÃN,kind,t)] ≤5)` khối 3D 5 khu (cùng điều kiện) đánh số + bảng nhãn (`o` `tm` `dv` `cx` `dl`)
- `quymo(items=[(kind,value,unit,label,t)] ≤3, source=)` màn hình quy mô 2–3 số (1 số thì tự dàn to giữa khung; số của 1 địa phương → ưu tiên `P.sat(so=)`) · kind `dan` `dat` `dothi`
- `goiduan(t0,n,t_n,value,unit,t_v)` n bệ dự án 3D + tổng vốn
- `nentang(items=[(kind,value,NHÃN,t,hơn)] ≤4)` nền tảng kinh tế 1 cụm: mặt bằng lớn + thẻ số chỉ đúng khu · kind `dn` nhà xưởng `cn` văn phòng `htx` ruộng `hkd` nhà phố
- `danhmuc(t0,t_pen,t_dk=,t_dn=,n=6,stamp=,pen=)` danh mục dự án kêu gọi đầu tư ≠ đã triển khai: lô nét đứt → vài lô thành nhà xưởng (2 chữ dấu có sẵn, lời không có thì đổi `stamp=` `pen=`)
- `cautruc(t0,nodes=[(vị trí,NHÃN,t)],axes=[(NHÃN,t)],t_link=,focus=,value=,unit=,t_val=,chips=)` sơ đồ 1 hạt nhân – các cực · vị trí `loi` `tay` `hd` `dong`
- `vungloi(area=(số,đơn vị,t),n=5,t_n=,total=(số,đơn vị,t))` vùng lõi đô thị + n khu đô thị mới mọc lần lượt
- `trucot(items=[(kind,NHÃN,t,[(dòng,t)])],n=,unit=,t_n=,t_all=)` 3 trụ cột nhiệm vụ
- `logioi(rows=[(TÊN,t,số m,t)])` mặt cắt lộ giới 3D
- `khachdulich(t0,value,unit,dest)` bờ biển + đám đông du khách
- `dachucnang(items=[(kind,NHÃN,t)] 3–6,center=)` bệ trung tâm toả ra các chức năng · kind `dothi` `tm` `haucan` `chebien` `dulich` `dan` `cang` `thuyen` `luoi` `duong` `maybay` `resort` `hatang` `dautu` `bien`
- `vuonsr(t0,value=,unit='ha')` vườn sầu riêng 3D
- `vonoda(t0,src='VỐN ODA',target=)` vốn ODA đổ vào con đường đang trải nhựa
- `logistics(t0,t1,left=,right=,up=)` giá trị nông sản ↔ nút thắt logistics
- `dansotang(steps=[(năm,số,t),(năm,số,t)])` dân số tăng qua 2 mốc
- `haihoa(items=[(NHÃN,t)] đúng 3,t_core=,core=)` 3 vòng kim loại đan nhau
- `duan4(plots=[(kind,t)],items=[(kind,NHÃN,t)],t_save=)` khu đất 4 ô dự án · kind `pv` điện mặt trời `lx` sân lái xe `nm` nhà máy
- `giaithuong(t_hi,t_n,name=,n=,pill=,award=,year=,org=)` đề cử/giải thưởng: cúp vàng + hàng bệ (chữ mẫu là Làng Lò → truyền đủ chữ theo lời)
- `t3d(mode,cues=,nums=,pills=)` cảnh 3D thật, dựng lâu: tiền 500.000đ `nui` `thap` `dong` `lx` `bien` · ngành `cn` `nn` `sp` `tt` `kd` `cm` (đọc docstring trước khi dùng)

## VĂN BẢN THẬT
- `congvan(img, views=[(t, (x0,y0,x1,y1))], marks=[((x0,y0,x1,y1), t)], chips=[(CHỮ, t)], crop=, kicker=, source=)` — thông báo/quyết định/bản vẽ QH anh gửi: camera lia tới đúng dòng đang đọc, bút dạ vàng quét chữ (toạ độ pixel ảnh gốc; PDF → `pdftoppm -r 100`; ảnh để `$DA/assets/`).

## TIN BÁO CHÍ
- `bao(img, outlet='BÁO XÂY DỰNG', cap=, author=, kicker=)` — lời dẫn "theo báo …" + anh gửi ảnh: ảnh thật ĐỦ khung, "Tác giả: …" nhỏ góc phải dưới, "Nguồn: …"; không đặt ô số chạy trên ảnh báo.

## PHÁP LÝ
- `sohong(t0,t_hi,fields=[(nhãn,giá trị)],hi=)`
- `hopdong(t0,t_sign,clauses=[(chữ,t)])`
- `thuephi([(khoản,'2%',t)],total=('TỔNG','…'))`
- `thutuc([(bước,t,'15 NGÀY')],t_done=)`
- `canhbao([(chữ,t)],t_stamp=)`
- `tranhchap(t0,t_hit,left=,right=)`
- `chuyenmd(t0,t_conv,from_=,to=)`
- `tachthua(t0,t_split,parts=2,area=)`
- `denbu(t0,value=,unit=)`
- `gpxd(t0,t_ok)`

- `banggiamoi(t_board,t_flip,t_stamp,old=(ngày,tháng,năm),new=(ngày,tháng,năm),stamp=,stamp_sub=)` bảng giá đất mới: lịch lật + mộc hiệu lực (truyền đủ ngày theo lời)
- `lydo3(items=[(kind,CHỮ LỚN,dòng phụ,t)] ≤3)` 3 lý do · kind `lich3` `so` `thang`
- `mocdoi(items=[(kind,nhãn,CHỮ LỚN,dòng phụ,t)] ≤3)` mốc cần theo dõi · kind `lich` `vanban`

## QUY HOẠCH
- **Có tên địa phương cụ thể → KHÔNG dùng nhóm này**, dùng `P.quyhoach` / `P.sat(phanvung=)` trên đất thật. Nhóm này cho khái niệm chung.
- `khudothi(t0,t_hi,tag=)`
- `tyle(t0,t_zoom,lo='1/2000',hi='1/500')`
- `matdo(t0,pct=,floors=)`
- `sapnhap(t0,t_merge,left=,right=,new=)`
- `mocqh([(giai đoạn,t)])`
- `xoatreo(t0,t_free,tag=)`
- `phankhu([(NHÃN,'o'|'tm'|'cx'|'cn'|'gd',t)])`
- `vanhdai(t0,t_ring,tag=)`
- `dothimoi(t0,t_grow,tag=)`
- `congvien(t0,value=,unit='ha')`

## HẠ TẦNG
- Tuyến thật → `P.sat(routes=)`; thời gian đi từ 1 điểm thật → `P.tacdong` (thay `anhhuong`).
- `caotoc(t0,sign=(đích,'45 km'))`
- `tiendo(t0,'75',tag=)`
- `duongsat(t0,stations=(…))`
- `cau(t0,t_done,tag=)`
- `thoigian(t0,t1,'4 giờ','2 giờ')`
- `anhhuong(center,rings=[('5 KM',t)],pins=[(tên,t)])`
- `sanbay(t0,t_plane,tag=)`
- `nutgiao(t0,tag=)`
- `dien(t0,value=,unit='MW')`
- `cangbien(t0,t_ship,tag=)`

## THỊ TRƯỜNG
- `chukytt(t0,t_pin,pos=0–3)`
- `cungcau(t0,t_tip,tip='cau',gap=)`
- `laisuat(t0,[(kỳ,'9')])`
- `nhietke(t0,level=0–1,chot=)`
- `giathue(t0,price=,rent=,yld=)`
- `khanang(t0,t_gap,gap=)`
- `giaodich(t0,value=)`
- `giadat([(KHU,giá,t)],unit=)`
- `tonkho(t0,value=)`
- `kenhdautu([(TÊN,'12%',t)])` (chukytt, nhietke tự ghi "nhận định cá nhân")

## NHÀ Ở – DỰ ÁN
- `noxh(t0,value=,unit='căn',tag=)`
- `mocnam([('2026',t),('2030',t)],value=,unit=)`
- `canho(t0,area=,rooms=[(nhãn,t)])`
- `nhapho(t0,floors,n,tag=)`
- `bietthu(t0,tag=)`
- `datnen(t0,lots,tag=,area=)`
- `bangiao(t0,t_key)`
- `xaydung(t0,pct=,floors=)`
- `vaymua(t0,ltv=,years=)`
- `thanhtoan([(ĐỢT,'30%',t)])`

## KINH TẾ
- `tien500(t0,value,unit='tỷ đồng')` núi cọc tờ 500.000 đồng + số lớn
- `vondt(t0,'21.900','tỷ đồng')`
- `tangtruong(t0,'7,2',years=[(nhãn,số)])`
- `dongvon(t0,[(nguồn,t)],target=)`
- `ngansach(t0,value=)`
- `fdi(t0,value=,sources=[(NƯỚC,t)])`
- `xuatkhau(t0,value=,item=)`
- `thunhap(t0,value=)`
- `danso(t0,value=)`
- `dautucong(t0,pct=)`

## NÔNG NGHIỆP
- `caphe(t0,value=,unit='tấn',label=)` bao bố cà phê + hạt rang đổ ra
- `sanluong(t0,số,'tấn')`
- `giansan([(tên,giá,'+5%',t)])`
- `vungtrong(t0,số,'ha')`
- `saurieng(t0,value=)`
- `hotieu(t0,value=)`
- `caosu(t0,value=)`
- `traibo(t0,value=)`
- `tuoinuoc(t0,tag=)`
- `chebien(t0,item=,value=)`
- `nhakinh(t0,value=)`

## LOGISTICS
- `cangcan(t0,tag=)`
- `mangluoi(t0,hub,[(tên,t)])`
- `chiphi(t0,t1,trước,sau)`
- `khobai(t0,value=)`
- `vantai(t0,from_=,to=,dist=)`
- `thongquan(t0,t_ok,tag=)`
- `hangkhong(t0,value=)`
- `giaohang(t0,value=)`
- `chuoicu([(NÚT,t)])`
- `kholanh(t0,tag=)`

## CÔNG NGHIỆP
- `nhamay(t0,tag=)`
- `lapday(t0,'72',name=)`
- `vieclam(t0,số)`
- `khucn(t0,value=,tag=)`
- `tuabingio(t0,value=)`
- `robot(t0,tag=)`
- `vatlieu(t0,items=[(NHÃN,t)])`
- `xuongthue(t0,value=)`
- `datacenter(t0,tag=)`
- `xulynuoc(t0,tag=)`

## TM – DỊCH VỤ
- `banle(t0,số)`
- `cuakhau(t0,left=,right=)`
- `tmdt([(đơn,t)])`
- `dulich(t0,số,unit=)`
- `luutru(t0,'68')`
- `tienich([('school'|'hospital'|'market'|'park'|'mall',tên,'500 m',t)],center=,rings=)`
- `tttm(t0,tag=)`
- `khachsan(t0,value=,tag=)`
- `benhvien(t0,value=,tag=)`
- `truonghoc(t0,value=,tag=)`
