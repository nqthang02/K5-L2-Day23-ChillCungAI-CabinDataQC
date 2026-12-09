# Báo cáo cá nhân · Day 23

- MSSV: 2A202603186
- Họ và tên: Nguyễn Hoài Nam
- Tên nhóm: ChillCungAI (TV1 · Hồ sơ + tích hợp)

## Phần việc và bằng chứng

- **Code hồ sơ** `src/qc_hoso.py`:
  - TODO-1 `todo1_hoso_phieu` — `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le`, chỉ xét
    clip `source=real`. Bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`.
  - TODO-2 `todo2_hoso_chia_tap_ma_tran` — `synth_trong_test`, `ro_ri_nguoi` (theo person_id), `o_thieu` (duyệt đủ
    hang × cot của `muc_tieu.json`).
  - `hoso_danh_tinh` thay checker danh tính cơ bản: không cờ "GPS tắt".
  - (+) `tuychon_danh_tinh_nang_cao` — tên chữ thường `tran.thi.binh_...`, toạ độ không chữ GPS, biển số `30A-512.34`.
- **Kiểm thử**: `tests/test_qc_hoso.py` (5 ca sai / 5 ca đúng cho phiếu, chia tập + ma trận, danh tính); lô luyện
  CAB-L01 phần hồ sơ 11/11 lỗi, 0 cờ nhầm; lô chấm CAB-B01 29 cờ hồ sơ.
- **Tích hợp**: `src/qc_chung.py` (FLAGS dùng chung), `kiem_cabin.py` tự nạp `qc_*.py` của 4 thành viên;
  `src/thong_ke_o4.py` in số liệu Ô 4 từ report.
- **Hồ sơ nộp chung**: `TEAM.md`, `ket-qua/issue_list.csv` (I-001…I-018 hồ sơ, I-019…I-023 OMS/DMS cơ bản),
  `ket-qua/prompt_ai.md` (phần 1), bản nháp Ô 4 trong `report/team/group_report.md`.

## Điều rút ra

Cờ `phieu_sai_nguoi` ở **cab_2094.mp4** (I-008): manifest ghi P002 nhưng consent_id là C001 của P001. Máy không biết
sai ở cột nào — có thể person_id sai (clip thật của P001) hoặc consent_id sai (phải là C002). Hai cách sửa dẫn tới kết
quả khác nhau cho kiểm rò rỉ: nếu clip là của P001 thì P002 bớt một clip test, nhưng P002 vẫn còn cab_2074 ở train và 4
clip ở test, nên `ro_ri_nguoi` (I-016) vẫn đúng. Vì vậy tôi không sửa hàng loạt theo cờ: ghi việc cần làm là mở clip
xác định người, sửa đúng cột, rồi chạy lại script để xem cờ rò rỉ còn hay mất.

Một ca hợp lệ dễ cờ nhầm là **cab_2019.mp4** ghi chú "GPS tắt khi thu": có chữ GPS nhưng không có toạ độ nên không lộ
vị trí. Checker cơ bản cờ ca này; bản của tôi chỉ cờ khi có cặp toạ độ.
