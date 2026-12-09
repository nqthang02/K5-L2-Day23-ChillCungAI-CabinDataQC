# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Hoài Nam (TV1) và nhóm ChillCungAI   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra · Day23 Ô 1–3 hồ sơ

> **Bản nháp.** Số liệu dưới đây lấy từ `ket-qua/report_CAB-B01.csv` khi mới tích hợp phần hồ sơ (TV1);
> TODO-3…7 của TV2–TV4 chưa nối. Sau khi nối đủ, chạy lại
> `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` và
> `python src/thong_ke_o4.py lo/CAB-B01 ket-qua/report_CAB-B01.csv` rồi thay bảng mục 1.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 56 phiếu | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 2 | 2 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 3 | 3 |
| **Tổng** | | **34** | **31** |

Hồ sơ: 14 `phieu_khong_hop_le` (3 phiếu: C021 đã rút, C026 thiếu tick rut_lai, C045 nhân viên tick), 2 `thieu_phieu`,
1 `phieu_sai_nguoi`, 3 `synth_trong_test`, 1 `ro_ri_nguoi`, 3 `o_thieu`, 5 cờ danh tính (2 bắt buộc + 3 nâng cao).
Trên lô luyện CAB-L01, phần hồ sơ bắt 11/11 lỗi, 0 cờ nhầm.

## 2. Người xem gì
- Đã mở bảng/ảnh/video: 23 cờ (cách chọn: tất cả cờ OMS mức cao hiện có + 2 cờ DMS + 18 cờ hồ sơ đại diện cho mọi
  mã quy tắc và mọi phiếu lỗi). Chi tiết ở `ket-qua/issue_list.csv` (I-001…I-023), ảnh ở `ket-qua/issue/`.
- Trong số đã mở: 23 lỗi thật, 0 hợp lệ -> precision ước lượng = 100 % trên mẫu (mẫu còn nhỏ ở DMS/OMS).
  Hai cờ đúng nhưng **sửa khác chỗ**: I-019 (trùng ghế: sửa ann=18 sang S4, không phải ann=15), I-020 (trẻ ở ghế lái:
  sửa age=adult).
- Mẫu kiểm tay ngoài cờ (hồ sơ): rà toàn bộ dòng manifest có ghi_chu khác rỗng hoặc tên file không theo mẫu
  `cab_*`/`syn_*` (10 dòng) -> không thấy lỗi lọt; 1 ca hợp lệ không bị cờ đúng như mong muốn (cab_2019 "GPS tắt khi thu").
  _DMS/OMS: TV2–TV4 bổ sung mẫu ngoài cờ._

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: danh tính nằm **trong khung hình** (mặt, biển số trên video) — script chỉ đọc
  tên file và ghi chú; phiếu đúng định dạng nhưng chữ ký giả; tên người viết theo dạng khác (không dấu cách, không thuộc
  danh sách họ phổ biến); box lỏng, nhãn thiếu hẳn ở OMS.
- Quy tắc có thể báo nhầm: `danh_tinh_ten_nang_cao` dựa danh sách họ phổ biến nên có thể bắt nhầm chuỗi như
  `do_kinh_ngay`; `o_thieu` chỉ đúng khi `nguoi_tham_gia.csv` ghi đúng phụ kiện. Cách xử lý: mọi cờ danh tính đều mở
  bảng trước khi đổi tên.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định (đề xuất, chờ nhóm chốt khi có đủ cờ DMS/OMS): **Hold**.
- Lý do (dẫn mã issue): dữ liệu của người đã rút đồng ý vẫn trong lô (I-009, 5 clip); 11 clip có phiếu không hợp lệ
  hoặc thiếu (I-006, I-007, I-010, I-011) và 1 clip sai phiếu (I-008); danh tính lộ trong tên file/ghi chú (I-001…I-005);
  tập test bị nhiễm synthetic và rò rỉ người (I-012…I-014, I-016). Không được gửi khách khi chưa xử lý quyền dữ liệu.
- Việc phải xong trước khi gửi khách: xoá 5 clip P021 + nhãn và ghi log; tạm giữ clip thiếu/sai phiếu tới khi có
  phiếu hợp lệ; đổi tên/xoá toạ độ, biển số; chuyển synthetic về train và gom P002 về một tập; sửa nhãn OMS/DMS theo
  I-019…I-023; lên kế hoạch thu thêm cho 3 ô ma trận thiếu (I-015, I-017, I-018); chạy lại script và Ô 4.
