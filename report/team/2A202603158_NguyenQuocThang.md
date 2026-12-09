# Báo cáo cá nhân · Day 23

- MSSV: `2A202603158`
- Họ và tên: `Nguyễn Quốc Thắng` (TV3)
- Tên nhóm: ChillCungAI (`K5-L2-Day23-ChillCungAI-CabinDataQC`)

## Phần việc và bằng chứng

Phụ trách **Mảng Landmark (Bài 3) & Pose (Bài 4)**, đầu mối chuẩn hóa `ket-qua/issue_list.csv` và **kiểm chéo TV4 (OMS + Ô 4)**:

1. **Xây dựng module `src/qc_landmark_pose.py` và tích hợp vào `src/kiem_cabin.py`:**
   - **TODO-5 (`todo5_bai3_cau_truc`, Bài 3 – Facial Landmark 50):** cài đặt đủ 4 quy tắc bắt buộc (`trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai`), gộp đoạn frame liên tiếp bằng `_gop()`, tránh cờ nhầm ca đeo khẩu trang (`outside=1, occluded=0`).
   - **TODO-7 (`todo7_bai4_pose`, Bài 4 – Human Pose 17 điểm):** cài đặt đủ 4 quy tắc bắt buộc (`thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr`), tuân thủ quy ước L = số lẻ bên trái ảnh, chỉ kiểm vai (`7 < 6`) và hông (`13 < 12`) — không kiểm cổ tay để tránh cờ nhầm tư thế khoanh tay.
   - **Tuỳ chọn (+) Vị trí Bài 3 (`tuychon_bai3_vi_tri`):** cài đặt `diem_ngoai_hop`, `nhay_diem` (dùng trung vị dịch chuyển các điểm trong skeleton > 10% bề rộng hộp mặt, loại trừ ranh giới `dao_trai_phai` và frame hồi về sau spike 1 frame để không đếm trùng hay nhầm với lỗi 1 điểm ngoài hộp) và `thu_tu_doc` (mức thấp, loại trừ `mắt >= mũi` khi `head=up` với camera táp-lô).
   - **Kiểm thử tự động & Prompt AI:** viết bộ 6 test 5 ca sai / 5 ca đúng cho cả 3 nhóm quy tắc (TODO-5, TODO-7, Vị trí Bài 3) trong `tests/test_qc_landmark_pose.py` (toàn bộ 28/28 unit test nhóm pass), hoàn thiện **Phần 3 · Landmark & Pose** trong `ket-qua/prompt_ai.md`, và chấm trên lô luyện `luyen/CAB-L01` qua `src/cham_report.py`: toàn script nhóm đạt **100% recall (26/26) và 100% precision (40/40 điểm bắt buộc)**, trong đó mảng Bài 3 & Bài 4 đạt 100% ở cả phần bắt buộc và điểm cộng (`diem_ngoai_hop`, `nhay_diem`).

2. **Xác nhận ảnh trên `lo/CAB-B01` và chuẩn hóa hoàn chỉnh `ket-qua/issue_list.csv` (43 issue):**
   - Mở và kiểm tra bằng `src/xem.py` toàn bộ **6 cờ Bài 3** (`I-024`–`I-029`) và **4 cờ OMS mức `cao` phần Bài 4** (`I-030`–`I-033`), lưu đủ 10 ảnh cắt minh chứng trong `ket-qua/issue/`:
     - Bài 3 bắt buộc: `I-024` (`cab_1002`, 30-60, `dao_trai_phai`), `I-025` (`cab_1005`, 200-209, `trung_point_id`), `I-026` (`cab_1006`, 20-80, `thieu_skeleton` thiếu `longmayphai`), `I-027` (`cab_1006`, 220-230, `occ_va_out` điểm 27).
     - Bài 3 nâng cao (+): `I-028` (`cab_1001`, 180-180, `nhay_diem` toàn bộ `moingoai` nhảy 18,2% bề rộng mặt), `I-029` (`cab_1007`, 90-90, `diem_ngoai_hop` điểm 11 ngoài cạnh phải hộp mặt).
     - Bài 4 bắt buộc (100% cờ OMS mức `cao` phần pose): `I-030` (ảnh `23`, `ann=160`, `pose_dao_lr`), `I-031` (ảnh `26`, `ann=180`, `pose_occ_out` điểm 14), `I-032` (ảnh `28`, `ann=194`, `pose_thieu_scope`), `I-033` (ảnh `31`, `ann=206`, `thieu_pose`).
   - Phối hợp gộp và rà soát toàn bộ **43 issue (`I-001`–`I-043`)** trong `ket-qua/issue_list.csv` phủ đủ 57/57 cờ (đủ 10/10 cờ OMS mức `cao`) trên `ket-qua/report_CAB-B01.csv`.

3. **Kiểm chéo TV4 (OMS Bài 2 & `report/team/group_report.md`):**
   - Phát hiện và sửa lỗi thiếu sót trong `src/qc_oms_matna.py` (trước đó quy tắc `mat_na_trung` chỉ lọc `part=diagonal` nên bỏ lọt lỗi 2 mặt nạ `lap` chồng nhau 91,6% ở ảnh `19`, `ann=131;132`).
   - Chạy lại sinh `ket-qua/report_CAB-B01.csv` (57 cờ, 47 mức cao, 10 OMS mức cao), mở ảnh `xem.py` xác nhận và bổ sung đầy đủ 3 cờ OMS Bài 2 kèm ảnh cắt vào `ket-qua/issue_list.csv`: `I-041` (ảnh `17`, `thieu_mat_na`), `I-042` (ảnh `19`, `mat_na_trung`), `I-043` (ảnh `21`, `mat_na_phu_tay`).
   - Kiểm tay thêm 5 ảnh OMS ngoài cờ (`oms_0001`, `oms_0024`, `oms_0029`, `oms_0033`, `oms_0038`) và cập nhật khớp số liệu 57 cờ / 43 issue vào Ô 4 (`report/team/group_report.md`).

## Điều rút ra

### 1. Mẫu hợp lệ đối chứng và xử lý giới hạn quy tắc (Bài 3 & Bài 4)
Khi kiểm thử trên `lo/CAB-B01`, có 3 trường hợp hợp lệ rất dễ bị script ngây thơ cờ nhầm nếu không bám sát guideline:
- **`cab_1006` (frame 122–188, `head=up`):** mở `xem.py dms lo/CAB-B01 cab_1006 150` thấy tài xế ngửa đầu trước camera táp-lô nên trung bình tung độ mắt thấp hơn sống mũi (`y_mat ~ 391 > y_mui ~ 378`, vẫn nhỏ hơn miệng `~441`). Đây là **mẫu hợp lệ đối chứng** cho quy tắc `thu_tu_doc`. Vì vậy script loại trừ điều kiện `mắt >= mũi` khi `head=up` để không báo nhầm. *Giới hạn:* nếu vừa có `head=up` vừa bị gán nhầm tọa độ mắt tụt xuống sát mũi nhưng vẫn trên miệng, quy tắc sẽ bỏ lọt và cần kiểm mẫu ngẫu nhiên bằng mắt.
- **`oms_0024` (`ann=166`, ghế S2):** hành khách khoanh tay nên cổ tay bắt chéo (`x(11)=326.9 > x(10)=284.6`), nhưng vai (`7 < 6`) và hông (`13 < 12`) đúng quy ước trái/phải theo ảnh. Không kiểm cổ tay trong `pose_dao_lr` giúp loại bỏ hoàn toàn cờ nhầm này.
- **`oms_0029` (`ann=198`, ghế S5):** chỉ còn 5/17 điểm Visible (mốc đầu 1–5) nhưng đã gắn `scope=UNCERTAIN_SCOPE` nên hợp lệ, khác với `I-032` (`oms_0028`, `ann=194`) để trống `scope`.

### 2. Lỗi có thể bỏ lọt và bài học kiểm chéo
- **Kiểm chéo bắt lỗi bỏ lọt thực tế:** khi kiểm tra độc lập mặt nạ OMS ngoài danh sách cờ, phát hiện `mat_na_trung` bị lọc hẹp ở `diagonal` (bỏ lọt `I-042`, 2 mặt nạ `lap` chồng 91,6%), đồng thời phát hiện 2 ca OMS nâng cao ngoài cờ (`oms_0033` `ann=219` bị che ngực nhưng gán `belt=fastened`; `oms_0038` `ann=246` nghiêng đầu gán nhầm `seat=S4`). Điều này khẳng định nguyên tắc "máy quét toàn bộ, người kiểm tay và kiểm chéo".
- **Tách bạch `nhay_diem` và `diem_ngoai_hop`:** dùng trung vị dịch chuyển (median) thay vì trung bình (mean) giúp một điểm đơn lẻ văng ngoài hộp (`I-029`, điểm 11 `cab_1007` f=90) không kéo lệch cả skeleton `songmui` và không sinh cờ nhầm `nhay_diem`.
