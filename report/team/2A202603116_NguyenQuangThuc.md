# Báo cáo cá nhân · Day 23

- MSSV: 2A202603116
- Họ và tên: Nguyễn Quang Thức
- Tên nhóm: ChillCungAI (TV4 · OMS + Ô 4)

## Phần việc và bằng chứng

- Tạo `src/qc_oms_matna.py` và hoàn thành TODO-6:
  - `thieu_mat_na`: người `belt=fastened` nhưng thiếu mask `diagonal`.
  - `mat_na_phu_tay`: cổ tay Visible nằm trong mask dây chéo.
  - `mat_na_trung`: hai mask chồng trên 30% diện tích mask nhỏ hơn.
- Nối module OMS vào `src/kiem_cabin.py`.
- Rà soát các cờ OMS Bài 1: `thieu_thuoc_tinh`, `tre_ghe_lai`, `trung_ghe`.
- Kiểm thử bằng chứng:
  - `29 passed` bằng pytest.
  - CAB-L01: precision bắt buộc 100%, recall bắt buộc 100%, không có cờ OMS nhầm.
  - TODO-6 trên CAB-L01 bắt đúng `thieu_mat_na` và `mat_na_phu_tay`.
- Kiểm chéo TV1: xác nhận `qc_hoso.py` có test, có kết quả hồ sơ CAB-L01 và `kiem_cabin.py` gọi đủ các module nhóm.

## Điều rút ra

Cờ OMS cần được mở ảnh bằng `xem.py` trước khi kết luận. Người bị che khuất có thể cần người kiểm tay quyết định thay vì tự động kết luận thiếu mask; vì vậy checker không cờ thiếu mask khi thuộc tính `occluded=true`.

Phần tiếp theo là gửi kết quả OMS cho TV3 để gộp `issue_list.csv`, sau đó lấy số liệu report cuối để hoàn thiện Ô 4 trong `group_report.md`.
