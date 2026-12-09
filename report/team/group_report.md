# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Hoài Nam (TV1) và nhóm ChillCungAI   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra · Day23 Ô 1–3 hồ sơ

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 56 phiếu | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 18 | 11 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 10 | 10 |

Tổng cộng 57 cờ, trong đó 47 cờ mức cao. Số liệu lấy từ `ket-qua/report_CAB-B01.csv` bằng lệnh
`python src/thong_ke_o4.py lo/CAB-B01 ket-qua/report_CAB-B01.csv`.

## 2. Người xem gì
- Đã mở ảnh/video: 57 cờ, tức toàn bộ report. Cách chọn: mở tất cả 10 cờ OMS mức cao (Bài 1: `I-019`–`I-021`, Bài 2: `I-041`–`I-043`, Bài 4: `I-030`–`I-033`), và mở toàn bộ cờ hồ sơ và DMS. Kết quả chuẩn hóa thành 43 issue trong `ket-qua/issue_list.csv`, ảnh bằng chứng ở `ket-qua/issue/`.
- Trong số đã mở: 57/57 cờ đều trỏ tới lỗi thật, 0 hợp lệ, precision ước lượng = 100%. Số issue (43) ít hơn số cờ (57) vì có lỗi sinh nhiều cờ, ví dụ một phiếu đồng ý lỗi kéo theo nhiều clip, hoặc một lỗi sự kiện DMS bị hai quy tắc cùng bắt. Ba cờ đúng nhưng phải sửa ở chỗ khác: `I-019` (sửa ghế của `ann=18`, không phải `ann=15`), `I-020` (sửa thuộc tính `age=adult`), `I-036` (sửa điểm mắt Bài 3 do lóa kính, giữ nhãn `eye=open`).
- Mẫu kiểm tay ngoài cờ:
  - Hồ sơ: 10 dòng manifest có ghi chú hoặc tên file khác mẫu `cab_`/`syn_` -> 0 lỗi lọt.
  - DMS: 3 clip không có cờ sự kiện (`cab_1002`, `cab_1005`, `cab_1006`, gồm ca đối chứng `cab_1006` f122–188 `head=up` hợp lệ) -> 0 lỗi lọt.
  - OMS: 5 ảnh không bị cờ (`oms_0001`, `oms_0024` khoanh tay hợp lệ, `oms_0029` gắn `UNCERTAIN_SCOPE` hợp lệ, `oms_0033`, `oms_0038`) -> thấy 2 lỗi thuộc nhóm nâng cao ngoài bộ quy tắc bắt buộc (`oms_0033` `ann=219` bị che ngực nhưng gán `belt=fastened` thay vì `unknown`; `oms_0038` `ann=246` hông ở S3, đầu nghiêng sang S4 nhưng gán `seat=S4`), ước lượng lỗi lọt phần OMS nâng cao ≈ 2/5 trên nhóm ca khó (cần rà soát bổ sung khi làm rework).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: danh tính nằm trong khung hình như mặt hay biển số trên video, vì script chỉ đọc tên file và ghi chú; phiếu đúng định dạng nhưng chữ ký giả; nhắm mắt ngắn hơn 16 frame, cái ngáp mở miệng ít hoặc ngắn hơn 10 frame, frame thiếu điểm mắt; nhãn hướng đầu, hướng nhìn sai nhưng vẫn là giá trị hợp lệ; điểm landmark trượt chậm (drift) dưới 10%/frame; nhóm OMS nâng cao chưa tự động hóa (`belt_khong_can_cu`, `seat_theo_hong`, `ghe_tre_khong_tre` — như 2 ca `oms_0033`, `oms_0038` phát hiện khi kiểm tay ngoài cờ); box lỏng hoặc thiếu hẳn nhãn ở OMS.
- Quy tắc còn báo nhầm nhiều: chưa thấy cờ nhầm trên lô luyện lẫn lô chấm, nhưng có ba điểm yếu. Quy tắc tên người dựa vào danh sách họ phổ biến nên có thể bắt nhầm chuỗi như `do_kinh_ngay`. Cờ EAR không phân biệt nhãn sai với điểm mắt sai do lóa kính (`I-036`). Một lỗi DMS có thể sinh hai cờ khác mã. Cách xử lý: luôn mở bảng hoặc ảnh trước khi sửa, và gộp cờ trùng thành một issue.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: Hold.
- Lý do (dẫn mã issue): dữ liệu của người đã rút đồng ý vẫn còn trong lô (`I-009`, 5 clip); 11 clip thiếu phiếu hoặc phiếu không hợp lệ (`I-006`, `I-007`, `I-010`, `I-011`) và 1 clip sai phiếu (`I-008`); danh tính lộ trong tên file và ghi chú (`I-001` đến `I-005`); tập test lẫn ảnh synthetic và rò rỉ người (`I-012` đến `I-014`, `I-016`). Ngoài quyền dữ liệu, nhãn cũng chưa dùng được: sự kiện DMS lệch, thiếu, trùng hoặc bỏ sót (`I-022`, `I-023`, `I-034`, `I-035`, `I-039`, `I-040`), nhãn mắt và gaze sai (`I-037`, `I-038`), điểm mặt Bài 3 và pose Bài 4 sai (`I-024` đến `I-033`, `I-036`), thuộc tính OMS Bài 1 và mặt nạ dây Bài 2 sai (`I-019` đến `I-021`, `I-041` đến `I-043`). Không được gửi khách khi chưa xử lý quyền dữ liệu.
- Việc phải xong trước khi gửi khách: xoá 5 clip của P021 cùng nhãn và ghi log; tạm giữ các clip thiếu hoặc sai phiếu tới khi có phiếu hợp lệ; đổi tên file, xoá toạ độ và biển số; chuyển ảnh synthetic về train và gom clip của P002 về một tập; sửa nhãn và sự kiện DMS, điểm mặt, pose, thuộc tính OMS và mặt nạ dây theo các issue `I-019`–`I-043` (kèm rà soát 2 ca ngoài cờ `oms_0033` `ann=219`, `oms_0038` `ann=246`); lên kế hoạch thu thêm cho 3 ô ma trận thiếu (`I-015`, `I-017`, `I-018`); chạy lại script và cập nhật Ô 4.
