# Báo cáo cá nhân · Day 23

- MSSV: 2A202603187
- Họ và tên: Đỗ Hoàng Anh
- Tên nhóm: ChillCungAI (TV2 · DMS sự kiện và EAR)

## Phần việc và bằng chứng

- Code DMS trong src/qc_dms_sukien.py, nối vào src/kiem_cabin.py:
  - TODO-3 đối chiếu hai chiều giữa sự kiện và nhãn từng frame: sự kiện không khớp nhãn (su_kien_vs_frame), đoạn nhãn dài mà thiếu sự kiện (frame_thieu_su_kien), nhãn rỗng hoặc ngoài tập giá trị (gia_tri_khong_hop_le), hai sự kiện cùng loại chồng nhau (chong_lan).
  - TODO-4 so độ mở mắt (EAR) với nhãn eye, ngưỡng tính theo từng clip bằng 45% trung vị EAR lúc mắt mở, xét riêng từng mắt (ear_vs_nhan).
  - Phần cộng: độ mở miệng (MAR) cao từ 10 frame mà nhãn không phải ngáp (mar_vs_nhan), số sự kiện lệch kịch bản (lech_kich_ban).
- Kiểm thử: tests/test_qc_dms_sukien.py gồm 5 ca sai và 5 ca đúng cho mỗi nhóm quy tắc, tất cả đều pass. Tôi cố ý làm hỏng code ba lần (dùng ngưỡng EAR chung 0,2, bỏ xử lý sự kiện gõ đảo, đếm kịch bản chỉ theo sự kiện) và lần nào test cũng báo lỗi đúng chỗ.
- Lô luyện CAB-L01: phần của tôi bắt 3/3 lỗi DMS (ngáp lệch, nhắm mắt thiếu sự kiện, nhãn mắt sai), không có cờ nhầm, và không cờ ca đeo kính CAB-L01-005. Sau khi nối phần DMS, recall bắt buộc của nhóm tăng từ 30,8% lên 42,3%, precision từ 26,7% lên 33,3% (lúc đó chưa có phần của các bạn khác).
- Lô chấm CAB-B01: mở toàn bộ 10 cờ do quy tắc của tôi tạo ra bằng xem.py, gộp thành 7 lỗi thật I-034 đến I-040 trong ket-qua/issue_list.csv, kèm ảnh trong ket-qua/issue/.
- Hồ sơ nhóm: viết Phần 2 trong ket-qua/prompt_ai.md; đưa phần DMS vào Ô 4 và viết lại report/team/group_report.md gọn theo template; kiểm chéo phần của TV3 trên lô luyện (các lỗi Bài 3 và Bài 4 đều 1/1, không cờ nhầm, cả bộ test của nhóm đều pass).

## Điều rút ra

Cờ ear_vs_nhan ở cab_1003, frame 154 đến 171 (I-036), là một cờ đúng nhưng phải sửa ở chỗ khác. Script báo nhãn eye=open trong khi EAR rất thấp, nên đọc lướt dễ nghĩ là nhãn sai và đổi thành closed. Khi mở ảnh frame 160 tôi thấy có một đốm lóa trên tròng kính bên trái ảnh, mắt vẫn mở, còn tám điểm mắt trái bị đặt dồn thành một đường thẳng. Mắt phải trong cùng đoạn vẫn có EAR khoảng 0,22. Vì vậy cách xử lý đúng là sửa điểm Bài 3 của mắt trái và giữ nguyên nhãn eye=open. Nếu sửa nhãn theo cờ thì clip sẽ có thêm một đoạn nhắm mắt giả, làm sai dữ liệu cảnh báo buồn ngủ. Từ ca này, tôi ghi vào Ô 4 rằng mọi cờ EAR đều phải mở ảnh trước khi sửa.

Phần có thể bỏ lọt: quy tắc của tôi không bắt được lần nhắm mắt ngắn hơn 16 frame vì quy ước coi đó là chớp mắt, cái ngáp mở miệng ít hoặc ngắn hơn 10 frame, và những frame thiếu điểm mắt nên không tính được EAR. Để bù lại, tôi xem biểu đồ EAR và MAR của 3 clip không có cờ (cab_1002, cab_1005, cab_1006) và đối chiếu với kịch bản, không thấy lỗi lọt. Với lô sau, tôi sẽ chọn thêm vài clip ngẫu nhiên để kiểm tay theo cách này.
