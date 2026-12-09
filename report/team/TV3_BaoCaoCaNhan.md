# Báo cáo cá nhân · Day 23

- MSSV: `<Điền MSSV>` *(đổi tên tệp thành `report/team/<MSSV>_<HoTen>.md` trước khi nộp)*
- Họ và tên: `<Điền Họ và tên>` (TV3)
- Tên nhóm: ChillCungAI (`K5-L2-Day23-ChillCungAI-CabinDataQC`)

## Phần việc và bằng chứng

Phụ trách **Mảng Landmark (Bài 3) & Pose (Bài 4)** cùng đầu mối chuẩn hóa `ket-qua/issue_list.csv`:

1. **Xây dựng module `src/qc_landmark_pose.py` và tích hợp vào `src/kiem_cabin.py`:**
   - **TODO-5 (`todo5_bai3_cau_truc`, Bài 3 – Facial Landmark 50):** cài đặt đủ 4 quy tắc bắt buộc (`trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai`), gộp đoạn frame liên tiếp bằng `_gop()`, tránh cờ nhầm ca đeo khẩu trang (`outside=1, occluded=0`).
   - **TODO-7 (`todo7_bai4_pose`, Bài 4 – Human Pose 17 điểm):** cài đặt đủ 4 quy tắc bắt buộc (`thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr`), tuân thủ quy ước L = số lẻ bên trái ảnh, chỉ kiểm vai (`7 < 6`) và hông (`13 < 12`) — không kiểm cổ tay để tránh cờ nhầm tư thế khoanh tay.
   - **Tuỳ chọn (+) Vị trí Bài 3 (`tuychon_bai3_vi_tri`):** cài đặt `diem_ngoai_hop`, `nhay_diem` (dùng trung vị dịch chuyển các điểm trong skeleton > 10% bề rộng hộp mặt, loại trừ ranh giới `dao_trai_phai` và frame hồi về sau spike 1 frame để không đếm trùng hay nhầm với lỗi 1 điểm ngoài hộp) và `thu_tu_doc` (mức thấp, loại trừ `mắt >= mũi` khi `head=up` với camera táp-lô).
   - **Kiểm thử tự động:** viết 7 unit test trong `tests/test_qc_landmark_pose.py` (toàn bộ 15/15 test pass) và chấm trên lô luyện `luyen/CAB-L01` qua `src/cham_report.py`: đạt **100% recall và 100% precision** trên toàn bộ các lỗi thuộc mảng Bài 3 & Bài 4 (`dao_trai_phai` 1/1, `trung_point_id` 1/1, `occ_va_out` 1/1, `pose_dao_lr` 1/1, `pose_thieu_scope` 1/1, `diem_ngoai_hop` 1/1, `nhay_diem` 1/1; 0 cờ nhầm trên `khau_trang_outside` và `co_tay_bat_cheo_hop_le`).

2. **Xác nhận bằng ảnh (`src/xem.py`) trên lô chấm `lo/CAB-B01` và lập `ket-qua/issue_list.csv`:**
   - Mở và kiểm tra toàn bộ **6 cờ Bài 3** (`I-001` đến `I-006`) và **toàn bộ 4 cờ OMS mức `cao` phần Bài 4** (`I-007` đến `I-010`), lưu đủ 10 ảnh cắt minh chứng trong `ket-qua/issue/`:
     - Bài 3 bắt buộc: `I-001` (`cab_1002`, 30-60, `dao_trai_phai`), `I-002` (`cab_1005`, 200-209, `trung_point_id`), `I-003` (`cab_1006`, 20-80, `thieu_skeleton` thiếu `longmayphai`), `I-004` (`cab_1006`, 220-230, `occ_va_out` điểm 27).
     - Bài 3 nâng cao (+): `I-005` (`cab_1001`, 180-180, `nhay_diem` toàn bộ `moingoai` nhảy 18,2% bề rộng mặt), `I-006` (`cab_1007`, 90-90, `diem_ngoai_hop` điểm 11 ngoài cạnh phải hộp mặt).
     - Bài 4 bắt buộc (100% cờ OMS mức `cao` phần pose): `I-007` (ảnh `23`, `ann=160`, `pose_dao_lr`), `I-008` (ảnh `26`, `ann=180`, `pose_occ_out` điểm 14), `I-009` (ảnh `28`, `ann=194`, `pose_thieu_scope`), `I-010` (ảnh `31`, `ann=206`, `thieu_pose`).
   - Đã chuẩn hóa cấu trúc `ket-qua/issue_list.csv` theo đúng mẫu `mau/issue_list.csv` (10/10 cờ TV3 đều xác nhận `loi_that`), sẵn sàng gộp thêm các dòng xác nhận từ TV1, TV2, TV4 để hoàn thiện ≥20 cờ và đủ 100% cờ OMS mức `cao` toàn nhóm.

## Điều rút ra

### 1. Mẫu hợp lệ đối chứng và xử lý giới hạn quy tắc (Bài 3 & Bài 4)
Khi kiểm thử trên `lo/CAB-B01`, có 3 trường hợp hợp lệ rất dễ bị script ngây thơ cờ nhầm nếu không bám sát guideline:
- **`cab_1006` (frame 122–188, `head=up`):** mở `xem.py dms lo/CAB-B01 cab_1006 150` thấy tài xế ngửa đầu trước camera táp-lô nên trung bình tung độ mắt thấp hơn sống mũi (`y_mat ~ 391 > y_mui ~ 378`, vẫn nhỏ hơn miệng `~441`). Đây là **mẫu hợp lệ đối chứng** cho quy tắc `thu_tu_doc`. Vì vậy script loại trừ điều kiện `mắt >= mũi` khi `head=up` để không báo nhầm. *Giới hạn:* nếu vừa có `head=up` vừa bị gán nhầm tọa độ mắt tụt xuống sát mũi nhưng vẫn trên miệng, quy tắc sẽ bỏ lọt và cần kiểm mẫu ngẫu nhiên bằng mắt.
- **`oms_0024` (`ann=166`, ghế S2):** hành khách khoanh tay nên cổ tay bắt chéo (`x(11)=326.9 > x(10)=284.6`), nhưng vai (`7 < 6`) và hông (`13 < 12`) đúng quy ước trái/phải theo ảnh. Không kiểm cổ tay trong `pose_dao_lr` giúp loại bỏ hoàn toàn cờ nhầm này.
- **`oms_0029` (`ann=198`, ghế S5):** chỉ còn 5/17 điểm Visible (mốc đầu 1–5) nhưng đã gắn `scope=UNCERTAIN_SCOPE` nên hợp lệ, khác với `I-009` (`oms_0028`, `ann=194`) để trống `scope`.

### 2. Lỗi có thể bỏ lọt và cách khắc phục
- **Lỗi điểm lẻ bị dịch nhẹ trong hộp mặt hoặc trượt dần theo thời gian (drift):** `nhay_diem` dùng ngưỡng trung vị > 10% bề rộng mặt giữa 2 frame liên tiếp nên sẽ không bắt được trường hợp chỉ 1–2 điểm lệch nhỏ nhưng vẫn nằm trong hộp mặt, hoặc toàn bộ skeleton trượt chậm 2–3%/frame qua nhiều frame. Để hạn chế bỏ lọt, cần kết hợp kiểm tay ngẫu nhiên 2–3 clip/ảnh ngoài danh sách cờ trước khi chốt quyết định lô.
- **Sai phân biệt giữa `nhay_diem` và `diem_ngoai_hop`:** nếu dùng tâm trung bình (mean) thay vì trung vị (median) cho `nhay_diem`, một điểm đơn lẻ văng xa ra ngoài hộp mặt (như điểm 11 trong `cab_1007` f=90) sẽ kéo lệch trung bình cả skeleton `songmui` và sinh cờ nhầm `nhay_diem`. Đổi sang trung vị dịch chuyển giúp tách bạch sạch hai loại lỗi.
