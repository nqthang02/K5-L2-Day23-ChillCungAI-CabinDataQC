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

### Prompt

1. **Dữ liệu vào**
   - `dms/frames.csv`: clip, frame, face_x1..face_y2, eye (`open|half|closed|occluded`), mouth
     (`closed|talk|yawn|occluded`), head, gaze (`road|mirror|cluster|side|phone`), can_review. 30 fps.
   - `dms/events.csv`: row, clip, event (`yawn|eyes_closed|phone`), start, end — frame, **tính cả hai đầu**.
   - `dms/face_points.csv`: clip, frame, group, skeleton, point_id (0–49), x, y, occluded, outside.
     Trái/phải **theo ảnh**: mattrai 14–21, matphai 22–29, môi trong 42–49.
   - `hoso/kich_ban.csv`: scenario, su_kien_ky_vong (vd `yawn=2`); `hoso/manifest.csv` nối file -> scenario.
   - Đã nạp sẵn: `L["frames"][clip]` (list dòng, sắp theo frame), `L["events"][clip]`, `L["diem"][(clip, frame)]`,
     `L["kich_ban"]`, `L["manifest"]`. Hàm có sẵn trong `cabin_chuan`: `ear_mat(diem, "mattrai")`, `mar(diem)`,
     `runs(list_bool)` trả các đoạn True liên tiếp, hằng `GIA_TRI`, `SO_FRAME_TOI_THIEU = {eyes_closed: 16, yawn: 30, phone: 30}`.
2. **Quy tắc** (chép từ docstring TODO-3/4 của `kiem_cabin.py`, guideline Day 21 và `docs/ma-quy-tac.md`, không đoán)
   - TODO-3a: trong sự kiện `eyes_closed` không được có frame `eye=open`; sự kiện `yawn`/`phone` phải có ≥ 1/2 số frame
     `mouth=yawn`/`gaze=phone` -> `su_kien_vs_frame`.
   - TODO-3b: đoạn `eye=closed` liên tục ≥ 16 frame, `mouth=yawn` ≥ 30, `gaze=phone` ≥ 30 mà sự kiện cùng loại phủ
     < 1/2 đoạn -> `frame_thieu_su_kien`.
   - TODO-3c/d: nhãn frame rỗng hoặc ngoài `GIA_TRI` -> `gia_tri_khong_hop_le`; hai sự kiện cùng loại chồng nhau -> `chong_lan`.
   - TODO-4: EAR từng mắt (6 trên 8 điểm: khoé 14/18, cặp đứng 15–21, 17–19; mắt phải 22/26, 23–29, 25–27).
     Mức mở của **từng clip** = trung vị EAR ở các frame `eye=open` của chính clip đó. Đoạn ≥ 5 frame `eye=open` mà
     EAR < 45% mức mở (mỗi mắt xét riêng) -> `ear_vs_nhan`. **Không** dùng ngưỡng chung 0,2.
   - (+) MAR môi trong (42/46 ngang, 44/48 đứng) cao ≥ 10 frame mà mouth không phải `yawn` -> `mar_vs_nhan`;
     số sự kiện khác `su_kien_ky_vong` của kịch bản -> `lech_kich_ban` (cờ cấp clip, vi_tri trống).
3. **Kết quả ra**: gọi `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` với `phan = "dms"`,
   `doi_tuong = clip`, `vi_tri = "start-end"` (gộp frame liền nhau thành đoạn).
4. **Ràng buộc**: chỉ thư viện chuẩn (statistics, collections, re); hàm nhận `(L, flag)` và **không** `import kiem_cabin`;
   không đọc ảnh/video; không sửa dữ liệu đầu vào; mỗi cờ là câu hỏi cho người kiểm, ghi số liệu vào `chi_tiet`.

### Thử trước khi tin (`python -m unittest tests/test_qc_dms_sukien.py -v`)

Dữ liệu thử dựng tay, mỗi ca là một clip riêng. Mắt dựng sao cho EAR = h/30 (mở 0,30), miệng MAR = m/40.

| Bộ thử | 5 ca SAI cố ý (kỳ vọng cờ) | Cờ ra | 5 ca ĐÚNG (kỳ vọng 0 cờ) | Cờ ra |
|---|---|---|---|---|
| TODO-3 sự kiện ↔ frame | sự kiện ngáp đặt lệch 50 frame · sự kiện nhắm mắt có 5 frame open · nhắm 20 frame không sự kiện · `eye=blink` · hai sự kiện phone chồng nhau | 6 cờ đúng mã, đúng đoạn (ca 1 ra 2 cờ: sự kiện sai chỗ + đoạn ngáp thật thiếu sự kiện, đúng kỳ vọng) | ngáp khớp sự kiện · nhắm khớp sự kiện · chớp mắt 10 frame (< 16) · phone gõ đảo end/start · hai sự kiện phone nối tiếp không chồng | 0 |
| TODO-4 EAR theo clip | cả hai mắt thấp 8 frame · chỉ mắt trái thấp 6 frame (nghi lóa kính) · đúng 5 frame (biên) · người đeo kính (mở 0,20) nhắm 10 frame · chỉ mắt phải 7 frame | 5/5 đúng mã, đúng đoạn | đeo kính EAR 0,20 cả clip · chớp 4 frame (< 5) · EAR thấp nhưng nhãn `closed` · nheo mắt 60% mức mở · mắt bị che, thiếu điểm | 0 |
| (+) MAR / kịch bản | MAR 0,9 mà `closed` 12 frame · ngáp ghi `talk` · đúng 10 frame (biên) · kịch bản `yawn=2` chỉ diễn 1 · kịch bản `phone=1` không có | 5/5 đúng mã | ngáp ghi `yawn` · nói chuyện MAR 0,2 · MAR cao 9 frame · khẩu trang `mouth=occluded` · diễn đủ 2 lần ngáp nhưng thiếu 1 sự kiện | 0 |

Đối chứng ngưỡng chung (`test_doi_chung_nguong_chung_0_2`): clip đeo kính EAR mở ≈ 0,197 -> ngưỡng chung 0,2 cờ nhầm
**60/60 frame**; ngưỡng theo clip ra 0 cờ.

Thử bộ test có bắt được lỗi không: cố ý làm hỏng code rồi chạy lại, test đều **fail** đúng chỗ:
ngưỡng EAR chung 0,2 (2 test fail) · bỏ chuẩn hoá sự kiện gõ đảo (ca đúng TODO-3 fail) · kịch bản chỉ đếm sự kiện (ca đúng MAR/kịch bản fail).

Thử trên dữ liệu thật:

- Lô luyện `luyen/CAB-L01` (`python src/cham_report.py`): bắt **3/3** lỗi DMS thuộc TODO-3/4 (CAB-L01-001 ngáp lệch,
  003 nhắm mắt thiếu sự kiện, 009 nhãn mắt sai), **0** cờ DMS nhầm; **không** cờ bẫy CAB-L01-005 (đeo kính, EAR mở ~0,21).
  Ngưỡng chung 0,2 trên cùng clip cab_9002 cờ nhầm 75 frame.
- Hiệu chỉnh MAR trên cả hai lô: `talk` ≤ 0,29, `yawn` ≥ 0,59 -> chọn ngưỡng 0,5 và đoạn ≥ 10 frame để bỏ frame chuyển tiếp.
- Lô chấm `lo/CAB-B01`: 10 cờ từ TODO-3/4 và MAR (cab_1001, 1003, 1004, 1007, 1008), đã mở hết bằng `xem.py`:
  gộp thành 7 lỗi thật I-034…I-040 trong `issue_list.csv` (3 cặp cờ trỏ cùng một lỗi: cab_1001, cab_1004, cab_1007).
  Ca "cờ đúng nhưng sửa khác chỗ": I-036 cab_1003 154-171 chỉ **mắt trái** EAR thấp, ảnh f160 có đốm lóa trên kính
  -> sửa điểm Bài 3, giữ nhãn `eye=open`.

### Chỗ phải rà và sửa trong code AI viết

Đã sửa so với bản AI đầu tiên (thấy khi chạy lô luyện):

1. Sự kiện gõ đảo end < start bị bỏ qua khi tính độ phủ -> TODO-3b báo thêm `frame_thieu_su_kien` cho cab_9003 100-239
   (sai mã, thành cờ nhầm). Sửa: chuẩn hoá (min, max) khi tính độ phủ; lỗi gõ đảo để checker `end_nho_hon_start` báo.
2. Sự kiện quá ngắn (cab_9004 48-53, chớp mắt 6 frame) bị TODO-3a báo thêm `su_kien_vs_frame` -> cờ nhầm.
   Sửa: TODO-3a/3d bỏ sự kiện đã bị checker cơ bản báo (đảo hoặc < `SO_FRAME_TOI_THIEU`).
3. `lech_kich_ban` ban đầu chỉ đếm sự kiện -> cờ cab_9002, cab_9004 chỉ là hệ quả của thiếu sự kiện / sự kiện quá ngắn.
   Sửa: chỉ cờ khi **cả** số sự kiện hợp lệ **lẫn** số đoạn nhãn frame đều khác kịch bản (người diễn làm khác kịch bản);
   nếu nhãn frame khớp kịch bản thì đó là lỗi gán sự kiện, TODO-3 đã báo.
4. Tách code ra mô-đun riêng mà `import kiem_cabin` thì tạo bản FLAGS thứ hai, cờ không vào report.
   Sửa: hàm nhận `flag` làm tham số; `kiem_cabin.py` chỉ gọi `qc_dms_sukien.<ham>(L, flag)`.

Điểm đã kiểm tay trước khi tin (dễ sai nếu để AI đoán):

5. Ngưỡng EAR phải theo từng clip (trung vị lúc `eye=open`), mỗi mắt riêng; gộp đoạn của hai mắt thành một cờ để
   không đếm đôi. Frame thiếu điểm mắt (Outside) trả EAR `None` và không bị coi là "thấp".
6. MAR bỏ qua `mouth=occluded` (khẩu trang: môi Outside là hợp lệ, CAB-L01-012).
7. start/end tính cả hai đầu: độ dài = end − start + 1; vi_tri dùng số frame thật (`rows[i]["frame"]`), không dùng chỉ số list.

## Phần 3 · Landmark & Pose (TV3 · `src/qc_landmark_pose.py`)

### Prompt

1. **Dữ liệu vào**
   - `dms/face_points.csv`: `clip, frame, group, skeleton, point_id (0–49), x, y, occluded (0|1), outside (0|1)`.
     7 skeleton (`longmaytrai` 0–4, `longmayphai` 5–9, `songmui` 10–13, `mattrai` 14–21, `matphai` 22–29, `moingoai` 30–41, `moitrong` 42–49); **trái/phải tính theo ảnh**.
   - `dms/frames.csv`: `clip, frame, face_x1, face_y1, face_x2, face_y2, eye, mouth, head, gaze, can_review`.
   - `oms/instances_default.json` (COCO 1.0) & `oms/pose_points.csv`: `image_id, person_ann_id, point (1–17), x, y, occluded, outside, scope`.
     **L = bên trái ảnh = số lẻ**, **R = bên phải ảnh = số chẵn** (vai 6=R / 7=L, hông 12=R / 13=L; mốc đầu 1–5; ngưỡng Visible tối thiểu = 6).
   - Đã nạp sẵn trong dict `L`: `L["frames"][clip]`, `L["diem"][(clip, frame)]`, `L["anh"][image_id]`, `L["ten_lop"]`, `L["pose"][person_ann_id]`. Hằng số có sẵn trong `cabin_chuan.py`: `SKELETON`, `MOC_DAU`, `NGUONG_POSE_VISIBLE`.
2. **Quy tắc** (chép từ docstring TODO-5, TODO-7, tuỳ chọn Vị trí Bài 3 trong `src/kiem_cabin.py`, guideline Day 21–22 và `docs/ma-quy-tac.md`, không đoán)
   - **TODO-5 (Bài 3, `phan="dms"`, gộp frame liên tiếp thành đoạn `start-end`)**:
     - Point ID lặp trong cùng `group` -> `trung_point_id`.
     - Skeleton thiếu hẳn (không có dòng nào trong frame; lưu ý khẩu trang `outside=1` vẫn có dòng nên không phải thiếu skeleton) -> `thieu_skeleton`.
     - Điểm đồng thời `occluded=1` và `outside=1` -> `occ_va_out`.
     - Đảo trái/phải theo ảnh: trung bình `x` của `mattrai` (14–21) ≥ `matphai` (22–29) hoặc `longmaytrai` (0–4) ≥ `longmayphai` (5–9) -> `dao_trai_phai`.
   - **TODO-7 (Bài 4, `phan="oms"`, `vi_tri="ann=<id>"`, mức `cao`)**:
     - Box `person` không có skeleton pose nào -> `thieu_pose`.
     - Điểm pose đồng thời `occluded=1` và `outside=1` -> `pose_occ_out`.
     - Dưới 6 điểm Visible (`occluded=0`, `outside=0`, `x != ""`) khi còn mốc đầu 1–5 mà `scope` khác `UNCERTAIN_SCOPE` -> `pose_thieu_scope`.
     - Đảo L/R theo ảnh ở vai (`x(7) >= x(6)`) hoặc hông (`x(13) >= x(12)`) -> `pose_dao_lr`. **Không** kiểm cổ tay (10/11) vì khoanh tay là hợp lệ.
   - **(+) Vị trí Bài 3 (`phan="dms"`)**:
     - Điểm có toạ độ và `outside=0` nằm ngoài hộp mặt (`face_x1..face_y2`) -> `diem_ngoai_hop`.
     - Toàn bộ skeleton nhảy > 10% bề rộng mặt giữa 2 frame liên tiếp -> `nhay_diem` (dùng trung vị dịch chuyển các điểm trong skeleton để phân biệt với lỗi 1 điểm đơn lẻ ngoài hộp; bỏ qua ranh giới `dao_trai_phai` và frame hồi về sau spike 1 frame).
     - Thứ tự dọc `mắt < mũi < miệng` -> `thu_tu_doc` (mức `thap`; bỏ qua điều kiện `mắt >= mũi` khi `head=up` vì mặt ngửa trước camera táp-lô là hợp lệ).
3. **Kết quả ra**: gọi `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` với `phan="dms"` (`doi_tuong=clip`, `vi_tri="start-end"`) hoặc `phan="oms"` (`doi_tuong=image_id`, `vi_tri="ann=<id>"`).
4. **Ràng buộc**: chỉ dùng thư viện chuẩn (`math`, `statistics`, `collections`); mỗi hàm nhận `(L, flag)` và không `import kiem_cabin`; không đọc ảnh/video; không sửa dữ liệu đầu vào.

### Thử trước khi tin (`python -m unittest tests/test_qc_landmark_pose.py -v`)

| Bộ thử | 5 ca SAI cố ý (kỳ vọng 5 cờ) | Cờ ra | 5 ca ĐÚNG đối chứng (kỳ vọng 0 cờ) | Cờ ra |
|---|---|---|---|---|
| TODO-5 Bài 3 | trùng Point ID 20 (f0-1) · thiếu hẳn `longmayphai` (f2-3) · điểm 33 `occ+out` (f4) · đảo trái/phải mắt (f5-6) · đảo trái/phải lông mày (f8-9) | 5/5 đúng mã, đúng đoạn | 50 điểm hợp lệ · khẩu trang `outside=1` · mắt `occluded=1` · mặt dịch nhẹ 10px · 2 group F1/F2 độc lập dùng bộ 0–49 | 0 |
| TODO-7 Bài 4 | `person` thiếu pose · điểm 14 `occ+out` · 5 điểm đầu Visible thiếu `UNCERTAIN_SCOPE` · đảo vai `x(7)>x(6)` · đảo hông `x(13)>x(12)` | 5/5 đúng mã, đúng `ann=` | pose đủ 17 điểm · khoanh tay `x(11)>x(10)` · 5 điểm có `UNCERTAIN_SCOPE` · đúng 6 điểm Visible (biên) · box `item` (không phải `person`) | 0 |
| (+) Vị trí Bài 3 | điểm 12 ngoài cạnh phải hộp · skeleton `mattrai` nhảy 15% w (f4) · điểm 0 ngoài cạnh trên hộp · mắt ≥ mũi khi `head=front` · mũi ≥ miệng | 5/5 đúng mã, không báo trùng frame hồi về | điểm đúng trong hộp · chuyển động mượt 8% w (≤ 10%) · khẩu trang `outside=1` · `head=up` mắt thấp hơn mũi · ranh giới `dao_trai_phai` không sinh `nhay_diem` | 0 |

Thử trên dữ liệu thật:

- Lô luyện `luyen/CAB-L01` (`python src/cham_report.py`): bắt **100% (5/5)** lỗi bắt buộc Bài 3 & Bài 4 (`dao_trai_phai`, `trung_point_id`, `occ_va_out`, `pose_dao_lr`, `pose_thieu_scope`) và **100% (2/2)** lỗi điểm cộng Vị trí Bài 3 (`diem_ngoai_hop`, `nhay_diem`), **0** cờ nhầm (không cờ bẫy `khau_trang_outside` và `co_tay_bat_cheo_hop_le`).
- Lô chấm `lo/CAB-B01`: sinh 10 cờ (6 cờ Bài 3 + 4 cờ OMS `cao` Bài 4), đã mở ảnh xác nhận toàn bộ bằng `src/xem.py` thành 10/10 lỗi thật `I-024`–`I-033` trong `ket-qua/issue_list.csv`; đối chứng 3 ca hợp lệ không bị cờ nhầm (`cab_1006` f122–188 `head=up`, `oms_0024` `ann=166` khoanh tay, `oms_0029` `ann=198` `UNCERTAIN_SCOPE`).
- Kiểm chéo TV4 (`src/qc_oms_matna.py`): phát hiện quy tắc `mat_na_trung` ban đầu chỉ lọc `part=diagonal` nên bỏ lọt lỗi 2 mặt nạ `lap` chồng 91,6% ở `oms_0019` (`ann=131;132`), đã sửa kiểm mọi `seatbelt` và bổ sung `I-041`–`I-043` vào `ket-qua/issue_list.csv`.

### Chỗ phải rà và sửa trong code AI viết

1. **Dùng trung vị (`median`) thay vì trung bình (`mean`) cho `nhay_diem`:** bản nháp đầu tính dịch chuyển tâm trung bình của skeleton khiến lỗi 1 điểm đơn lẻ văng ra ngoài hộp mặt (`cab_9004` f260, `cab_1007` f90 — điểm `songmui`) kéo lệch trung bình cả skeleton > 20% và sinh cờ nhầm `nhay_diem`. Đổi sang trung vị dịch chuyển từng điểm giúp tách bạch hoàn toàn `nhay_diem` với `diem_ngoai_hop`.
2. **Loại trừ ranh giới `dao_trai_phai` và frame hồi về sau spike 1 frame:** khi một đoạn đảo trái/phải bắt đầu và kết thúc (`cab_9002` f160/f191, `cab_1002` f30/f61), nhãn trái–phải đổi chỗ khiến hiệu toạ độ nhảy > 50% w; tương tự spike 1 frame (`cab_9001` f150, `cab_1001` f180) sẽ nhảy trở lại ở frame kế tiếp (`f+1`). Đã bổ sung kiểm tra bỏ qua cặp frame có `dao_trai_phai` và bỏ qua frame hồi về vị trí `f-1` để không tạo cờ nhầm hay lệch khoảng frame.
3. **Ngoại lệ `head=up` cho `thu_tu_doc`:** trên `cab_1006` f122–188, tài xế ngửa đầu trước camera táp-lô nên `y_mat > y_mui` là hợp lệ (`mat_thap_hon_mui_hop_le`). Đã loại trừ điều kiện `mắt >= mũi` khi `head=up` (vẫn giữ kiểm tra `mũi >= miệng` và `mắt >= miệng`).
4. **Không cờ `thieu_skeleton` khi khẩu trang bật `outside=1`:** chỉ cờ khi skeleton không có bất kỳ dòng nào trong `face_points.csv` (như `cab_1006` f20–80 thiếu hẳn `longmayphai`).

---

## Phần 4 · OMS mặt nạ & box (TV4 · `src/qc_oms_matna.py`)

### Prompt

Bạn là trợ lý viết quy tắc QC cho nhãn OMS cabin. Chỉ dùng schema COCO 1.0,
`attributes` của person/seatbelt và `pose_points.csv`; không suy đoán từ ảnh
ngoài dữ liệu được cung cấp. Trả về các cờ có đúng các trường
`phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`.

Quy tắc bắt buộc:

1. Bài 1 — với mỗi `person`, kiểm tra `seat`, `age`, `belt` không trống;
   `age=child` ở `seat=S1` là `tre_ghe_lai`; nhiều person cùng ghế là
   `trung_ghe`, ngoại lệ hợp lệ là đúng một `adult` và một `child` cùng ghế.
   Không cờ `can_review=true` của trẻ vì đây là hàng chờ kiểm tay hợp lệ.
2. Bài 2 — người `belt=fastened` và không bị che khuất phải có mask
   `category=seatbelt`, `part=diagonal` cùng ghế; cờ `thieu_mat_na`.
   Cổ tay pose 10/11 chỉ cờ khi có tọa độ, `occluded=0`, `outside=0` và
   điểm nằm trong vùng polygon mask diagonal; cờ `mat_na_phu_tay`.
   Hai mask diagonal cùng ảnh chồng trên 30% diện tích mask nhỏ hơn là
   `mat_na_trung`. Rasterize polygon ở đúng kích thước ảnh, không dùng bbox
   thay cho polygon khi polygon có sẵn.
3. Người bị che khuất không đủ bằng chứng để tự kết luận thiếu mask; để người
   kiểm tay xem xét. Mask phải được đối chiếu bằng `image_id`, `ann=<id>` và
   `seat`; không sửa dữ liệu đầu vào.
4. Ràng buộc kiểm thử: dùng mã quy tắc trong `docs/ma-quy-tac.md`, không cờ
   các ca hợp lệ, mở ảnh bằng `xem.py` trước khi quyết định lỗi thật hay hợp lệ,
   và ghi bằng chứng ảnh/tọa độ cho issue list.

### Thử trước khi tin

| Nhóm | 5 ca SAI cố ý | Kết quả mong đợi |
|---|---|---|
| OMS Bài 1 | person thiếu `belt`; child ở S1; hai adult cùng ghế; person thiếu `seat`; person thiếu `age` | 5 cờ đúng mã `thieu_thuoc_tinh`/`tre_ghe_lai`/`trung_ghe` |
| OMS Bài 2 | belt fastened không có diagonal; diagonal phủ cổ tay Visible; hai diagonal chồng >30%; polygon mask lệch khỏi person; mask có `part=lap` nhưng thiếu diagonal | 3 nhóm cờ đúng: `thieu_mat_na`, `mat_na_phu_tay`, `mat_na_trung`; ca polygon/part sai không bị bỏ qua |

| Nhóm | 5 ca ĐÚNG đối chứng | Kết quả mong đợi |
|---|---|---|
| OMS Bài 1 | adult + child cùng ghế; child có `can_review=true`; child ở S2; person đủ seat/age/belt; hai person khác ghế | 0 cờ OMS Bài 1 |
| OMS Bài 2 | belt fastened có diagonal cùng ghế; cổ tay nằm ngoài mask; hai mask chồng ≤30%; người bị che khuất thiếu mask; belt not_fastened không có diagonal | 0 cờ TODO-6 |

### Kết quả thử và kiểm tay

- `python -m pytest -q`: **29 passed**.
- Trên `luyen/CAB-L01`: bắt đúng `thieu_mat_na` và `mat_na_phu_tay`,
  không có cờ OMS nhầm; precision và recall bắt buộc đều **100%**.
- Trên `lo/CAB-B01`: report ghi nhận các cờ OMS mức cao gồm `thieu_mat_na`
  và `mat_na_phu_tay`; TV4 đã mở toàn bộ cờ OMS mức cao và kiểm thêm các mẫu
  OMS ngoài cờ theo `group_report.md`.
- Giới hạn: các lỗi nâng cao như belt không có căn cứ, seat theo hông và
  child seat trống cần kiểm tay hoặc triển khai checker cộng điểm riêng.
