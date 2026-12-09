# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: `ChillCungAI`
- Level/lớp: `K5 · L2`
- URL fork public: `https://github.com/nqthang02/K5-L2-Day23-ChillCungAI-CabinDataQC`

## Phân công 4 thành viên (độc lập theo mảng, khối lượng tương đương)

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| `2A202603186` | `Nguyễn Hoài Nam` (TV1) | **Mảng Hồ sơ + Tích hợp**: Code `TODO-1`, `TODO-2` (+ tùy chọn `danh_tinh_nang_cao`) trong `src/qc_hoso.py` (nhớ bỏ `hoso_thieu_phieu_co_ban`); xác nhận 5–6 cờ `hoso`; setup fork, tích hợp 4 module vào `src/kiem_cabin.py`, chạy `CAB-L01`/`CAB-B01` và soát hồ sơ nộp. | TV4 |
| `2A202603187` | `Đỗ Hoàng Anh` (TV2) | **Mảng DMS (Sự kiện & EAR) + `prompt_ai.md`**: Code `TODO-3`, `TODO-4` (+ tùy chọn `dms_mar_kich_ban`) trong `src/qc_dms_sukien.py`; dùng `xem.py` xác nhận 5–6 cờ `dms` (sự kiện & EAR); viết hoàn chỉnh `ket-qua/prompt_ai.md` (prompt 4 phần + test 5 ca sai, 5 ca đúng). | TV1 |
| `2A202603158` | `Nguyễn Quốc Thắng` (TV3) | **Mảng Landmark & Pose (Bài 3 + Bài 4) + `issue_list.csv`**: Code `TODO-5`, `TODO-7` (+ tùy chọn `bai3_vi_tri`) trong `src/qc_landmark_pose.py`; dùng `xem.py` xác nhận 5–6 cờ Bài 3 và **toàn bộ cờ OMS mức `cao` phần Bài 4 (pose)**; gộp và chuẩn hóa `ket-qua/issue_list.csv` (≥20 cờ, đủ mọi cờ OMS `cao`). | TV2 |
| `2A202603116` | `Nguyễn Quang Thức` (TV4) | **Mảng OMS (Mặt nạ dây & Box) + Ô 4 (`group_report.md`)**: Code `TODO-6` (+ tùy chọn `oms_nang_cao`, rà soát `oms_bai1_co_ban`) trong `src/qc_oms_matna.py`; dùng `xem.py` xác nhận **toàn bộ cờ OMS mức `cao` phần Bài 1 & Bài 2** + kiểm tay 2–3 mẫu ngoài cờ; hoàn thiện `report/team/group_report.md` (Ô 4 & quyết định lô). | TV3 |

> **Phần việc chung (mỗi người tự làm):** viết báo cáo cá nhân `report/team/<MSSV>_<HoTen>.md`, điền Ô 5 `local/tu_cham_<MSSV>.csv` nộp riêng trên LMS và tự nộp URL fork public trên LMS.

## Đầu mối các hạng mục nhóm

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | TV1 | Fork public, `src/kiem_cabin.py` gọi đủ 4 module, kết quả `cham_report.py` trên `CAB-L01` và `ket-qua/report_CAB-B01.csv` |
| Đối chiếu cờ DMS, OMS và hồ sơ | TV3 (tổng hợp); cả 4 thành viên tự xác nhận mảng của mình | `ket-qua/issue_list.csv` (≥20 cờ, đủ 100% cờ OMS `cao`) và ảnh cắt trong `ket-qua/issue/` |
| Quy tắc nhờ AI & kiểm thử 5 sai / 5 đúng | TV2 | `ket-qua/prompt_ai.md` đủ 4 phần kèm kết quả thử 5 ca sai, 5 ca đúng |
| Tổng hợp Ô 4 và quyết định lô | TV4 | `report/team/group_report.md` khớp số liệu `report_CAB-B01.csv` và dẫn mã issue |
| Soát fork và hồ sơ nộp | TV1 (TV4 kiểm chéo) | `git status --short` sạch, đủ tệp theo `SUBMISSION.md`, cả 4 thành viên hoàn tất nộp LMS |

## Quy trình phối hợp bất đồng bộ (cho nhóm khác lớp)

1. **Tách file để tránh xung đột Git:** Mỗi người chỉ sửa 1 module riêng trong `src/` (`qc_hoso.py`, `qc_dms_sukien.py`, `qc_landmark_pose.py`, `qc_oms_matna.py`) và tự kiểm tra độ phủ lỗi mảng mình trên `luyen/CAB-L01` bằng `src/cham_report.py`.
2. **Mốc đồng bộ 1 (Chốt script):** TV1–TV4 push 4 module -> TV1 ghép vào `src/kiem_cabin.py`, chạy `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` và push lên fork để cả nhóm lấy cờ kiểm tay.
3. **Mốc đồng bộ 2 (Chốt báo cáo & nộp):** Mỗi người xác nhận cờ mảng mình rồi gửi TV3 gộp `ket-qua/issue_list.csv` -> TV4 lấy số liệu chốt `report/team/group_report.md` -> từng thành viên đẩy `report/team/<MSSV>_<HoTen>.md` -> TV1 soát cuối và báo cả nhóm nộp link fork + Ô 5 lên LMS.
