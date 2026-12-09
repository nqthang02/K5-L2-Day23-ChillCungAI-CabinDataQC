# Quy tắc nhờ trợ lý AI viết — nhóm ChillCungAI · Day 23

Mỗi phần gồm prompt 4 phần (dữ liệu vào · quy tắc · kết quả ra · ràng buộc), kết quả thử 5 ca SAI cố ý / 5 ca ĐÚNG,
và chỗ nhóm phải sửa code AI viết. Không dán ảnh mặt, video hay dữ liệu ngoài bộ lab vào trợ lý AI.

---

## Phần 1 · Hồ sơ (TV1 · `src/qc_hoso.py`)

### Prompt

1. **Dữ liệu vào**
   - `hoso/manifest.csv`: file, person_id, scenario, camera, light, source (`real` | `synth`), consent_id, ghi_chu.
   - `hoso/phieu_dong_y.csv`: consent_id, person_id, phien_ban, muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi
     (mỗi ô tick là `1`/`0`), nguoi_tick (`nguoi_tham_gia` | khác), trang_thai (`hieu_luc` | `da_rut`), ngay_rut.
   - `hoso/nguoi_tham_gia.csv`: person_id, nhom_tuoi, phu_kien (`kinh` | `khau_trang` | `khong`), nguon.
   - `hoso/chia_tap.csv`: file, split (`train` | `test`). `hoso/muc_tieu.json`: muc_tieu_moi_o, hang (phụ kiện), cot (light).
   - Đã nạp sẵn thành dict `L` (`L["manifest"]` list dòng, `L["phieu"]` theo consent_id, `L["nguoi"]` theo person_id,
     `L["chia_tap"]` file -> split, `L["muc_tieu"]`).
2. **Quy tắc** (chép từ guideline Ô 1–3 Day 23 và `docs/ma-quy-tac.md`, không đoán)
   - Chỉ clip `source=real` cần phiếu; synthetic không có người thật nên consent_id trống là hợp lệ.
   - consent_id trống -> `thieu_phieu`; không có trong phiếu -> `phieu_khong_ton_tai`; person_id phiếu khác clip ->
     `phieu_sai_nguoi`; thiếu một trong 6 ô tick, hoặc nguoi_tick khác `nguoi_tham_gia`, hoặc trang_thai `da_rut` ->
     `phieu_khong_hop_le`. Báo theo từng file, `vi_tri = consent_id`.
   - Synthetic ở `test` -> `synth_trong_test` (`vi_tri = split`). Một person_id có clip thật ở cả train và test ->
     `ro_ri_nguoi` (`doi_tuong = person_id`).
   - Ma trận: đếm clip thật theo (phu_kien qua person_id, light), xét **mọi** ô hang × cot của muc_tieu.json,
     ô < muc_tieu_moi_o -> `o_thieu`, `doi_tuong = ma_tran`, `vi_tri = <phu_kien>|<light>`.
   - Danh tính: tên `Ho_Ten` -> `danh_tinh_ten`; chữ GPS kèm toạ độ -> `danh_tinh_gps`; "GPS tắt" (không toạ độ) không cờ.
     (+) tên họ phổ biến chữ thường nối bằng dấu chấm (`tran.thi.binh_...`) -> `danh_tinh_ten_nang_cao`;
     toạ độ không có chữ GPS -> `danh_tinh_gps_nang_cao`; biển số kiểu `30A-512.34` -> `danh_tinh_bien_so`.
3. **Kết quả ra**: gọi `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` (ghi vào report có cột
   phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet), `phan = "hoso"`.
4. **Ràng buộc**: chỉ thư viện chuẩn (re, collections); mỗi quy tắc ngắn, đọc được; không đọc ảnh/video;
   không sửa dữ liệu đầu vào.

### Thử trước khi tin (`python -m unittest tests/test_qc_hoso.py -v`)

| Bộ thử | 5 ca SAI cố ý (kỳ vọng 5 cờ) | Cờ ra | 5 ca ĐÚNG (kỳ vọng 0 cờ) | Cờ ra |
|---|---|---|---|---|
| TODO-1 phiếu | consent trống · C999 không tồn tại · clip P002 dùng C001 · phiếu da_rut · thiếu tick lien_he (+ ca nguoi_tick=nhan_vien) | 5/5 đúng mã (+1/1) | 2 clip phiếu hợp lệ · 2 synthetic consent trống · clip có "GPS tắt" | 0 |
| TODO-2 chia tập + ma trận | 2 synth ở test · P1 ở train và test · ô kinh\|ham = 0 · ô khong\|ham = 1 (< 2) | 6 cờ đúng mã, đúng ô (thêm ô khong\|ngay = 0, đúng kỳ vọng) | synth ở train · mỗi người một tập · đủ mọi ô | 0 |
| Danh tính (+ nâng cao) | Nguyen_Van_An · GPS 21.0285,105.8542 · tran.thi.binh · toạ độ không chữ GPS · 30A-512.34 | 5/5 đúng mã | "GPS tắt khi thu" · "phiếu gửi sau" · synthetic · "đèn 12.5 lux" · P014_dms02.mp4 | 0 |

Thử trên dữ liệu thật:

- Lô luyện `luyen/CAB-L01` (`python src/cham_report.py`): phần hồ sơ bắt **11/11** lỗi bắt buộc, **0** cờ nhầm;
  không cờ bẫy `gps_bay` (cab_2019 "GPS tắt") và bẫy `synth_khong_phieu` (21 ảnh synthetic không phiếu).
- Lô chấm `lo/CAB-B01`: 29 cờ hồ sơ, đã mở bảng xác nhận (xem `issue_list.csv` I-001…I-018). Ca hợp lệ không cờ:
  cab_2019 "GPS tắt khi thu".

### Chỗ phải rà và sửa trong code AI viết

Đã sửa so với starter / bản AI đầu tiên:

1. Checker danh tính cơ bản cờ cả "GPS tắt" (bẫy `gps_bay`). Thay bằng `hoso_danh_tinh`: chỉ cờ GPS khi có toạ độ,
   tách mã `danh_tinh_ten` / `danh_tinh_gps`; bỏ lời gọi `hoso_danh_tinh_co_ban` và `hoso_thieu_phieu_co_ban` trong `main()`.
2. Khi tách code ra `src/qc_hoso.py`, `from kiem_cabin import flag` tạo bản FLAGS thứ hai (script chạy dưới tên
   `__main__`) nên cờ hồ sơ không vào report. Sửa: đưa FLAGS/flag/gop_frame vào `src/qc_chung.py`, sửa test
   `tests/test_qc.py` patch `qc_chung.FLAGS`.

Điểm đã kiểm tay trước khi tin (dễ sai nếu để AI đoán):

3. Giá trị nguồn trong dữ liệu là `synth`, không phải `synthetic` -> code chỉ kiểm phiếu khi `source == "real"`.
4. Ma trận phải duyệt đủ `hang × cot` của muc_tieu.json; nếu chỉ lặp khoá trong `Counter` thì ô 0 clip
   (khau_trang|nang_gat) bị bỏ lọt.
5. `ro_ri_nguoi` báo `doi_tuong = person_id` (không phải tên file) để khớp bảng mã; chỉ xét clip thật.
6. Regex toạ độ cần cặp số có ≥ 3 chữ số thập phân để không bắt "12.5 lux" (ca đúng số 4 trong bộ thử).

---

## Phần 2 · DMS sự kiện & EAR (TV2 · `src/qc_dms_sukien.py`)

_TV2 điền: prompt 4 phần, 5 ca sai / 5 ca đúng, chỗ phải sửa._

## Phần 3 · Landmark & Pose (TV3 · `src/qc_landmark_pose.py`)

_TV3 điền._

## Phần 4 · OMS mặt nạ & box (TV4 · `src/qc_oms_matna.py`)

_TV4 điền._
