# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Phạm Huỳnh (2A202603135), nhóm T030   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Nguồn số liệu: `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` (71 cờ) và `ket-qua/issue_list.csv` (41 cờ đã xác nhận).

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest (300 real, 54 synth) · 56 phiếu · 110 người · 354 dòng chia tập · 15 ô ma trận | 27 | 25 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame · 143.695 điểm landmark | 22 | 15 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn (97 person, 150 seatbelt, 10 child_seat, 7 item) · 1.632 điểm pose | 22 | 11 |
| **Tổng** | | **71** | **51** |

Quy tắc chạy: TODO-1…7 (phiếu, chia tập, ma trận, sự kiện ↔ frame, EAR theo từng clip, cấu trúc Bài 3, mặt nạ Bài 2, pose Bài 4) và phần tuỳ chọn (MAR/kịch bản, vị trí Bài 3, OMS nâng cao). Trên lô luyện CAB-L01, bản này đạt recall bắt buộc 100% (26/26), precision bắt buộc 96,3%.

## 2. Người xem gì
- Đã mở ảnh/video hoặc bảng: **41 cờ**. Cách chọn:
  - **toàn bộ 11 cờ OMS mức cao** (I-OMS-01…07, I-308…311);
  - 18 cờ DMS và Bài 3, phủ đủ 8 clip và mọi loại quy tắc DMS có cờ (I-DMS-01…11, I-301…307);
  - 12 cờ hồ sơ: mỗi phiếu lỗi, mỗi kiểu chia tập sai, ô ma trận 0 clip và cả 3 cờ danh tính (I-HS-01…12).
- Trong số đã mở: **39 lỗi thật, 2 hợp lệ** → precision ước lượng = **95%** (39/41). Mẫu thiên về cờ mức cao nên con số này có thể cao hơn precision của toàn report.
- 4 ca **cờ đúng nhưng sửa khác chỗ**:
  - I-DMS-04: EAR thấp do lóa kính → sửa landmark, giữ nhãn eye;
  - I-OMS-01: sửa seat, không xoá box;
  - I-OMS-02: sửa age, không phải trẻ ngồi ghế lái;
  - I-OMS-04: sửa seat của trẻ theo ghế trẻ em.
- **Mẫu kiểm tay ngoài cờ**: mở 4/22 ảnh OMS không bị cờ (ảnh 5, 14, 25, 35), soát seat, age, belt, mặt nạ dây và pose. Kết quả: **0 lỗi** → ước lượng lỗi OMS lọt thấp, nhưng mẫu nhỏ (4 ảnh) nên chưa đủ để khẳng định. DMS không có mẫu ngoài cờ cấp clip vì cả 8/8 clip đều có cờ.
- **30 cờ chưa mở**, chủ yếu mức tb/thấp:
  - `ghe_tre_khong_tre` (6 cờ);
  - `seat_theo_hong` (3 cờ, trong đó 2 cờ trùng lỗi với I-OMS-01/04);
  - `lech_kich_ban` (3 cờ);
  - `belt_khong_can_cu` (2 cờ);
  - các file còn lại dùng chung phiếu C021/C026/C045 (cùng nguyên nhân với I-HS-04/05/06).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được:**
  - Box lỏng hoặc lệch, và mặt nạ dây lệch vị trí: script chỉ kiểm thuộc tính và chồng lấn, không đo độ khít.
  - Nhãn thiếu hẳn: người hoặc vật không được vẽ box. Script chỉ đoán được trường hợp có child_seat mà không có trẻ.
  - Thuộc tính đúng định dạng nhưng sai nội dung: age, belt sai mà không vi phạm luật nào. I-OMS-02 chỉ bắt được nhờ trùng luật "trẻ ở ghế lái".
  - Landmark lệch nhỏ dưới 10% bề rộng mặt và trôi chậm qua nhiều frame.
  - Sự kiện `phone` khi nhãn `gaze` sai đồng loạt cả đoạn: hai nguồn cùng sai thì đối chiếu không lộ.
  - Hồ sơ: script tin vào bảng phiếu, không kiểm được chữ ký hay ngày ký thật.
- **Quy tắc còn báo nhầm nhiều:**
  - `ghe_tre_khong_tre` (mức thấp): ghế trẻ em trống là hợp lệ. Trên lô luyện, quy tắc này cờ nhầm 1 ca. Giữ ở mức `thap` để người mở ảnh, không tự sửa.
  - `thu_tu_doc`: mặt ngửa với camera táp-lô là hợp lệ (I-307). Nên bỏ qua đoạn có `head=up`.
  - `danh_tinh` cơ bản: cờ cả chữ "GPS tắt" dù không có toạ độ (I-HS-12). Sửa bằng regex chỉ bắt toạ độ dạng số (phần danh tính nâng cao).
  - `lech_kich_ban`: trên lô luyện có 2 cờ không khớp đáp án. Cần soát lại cách đếm sự kiện khi có sự kiện chồng lấn hoặc quá ngắn.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định: HOLD.** Không gửi khách. Hồ sơ pháp lý phải xử lý trước; phần nhãn trả về Rework có mục tiêu theo issue list.
- **Lý do (dẫn mã issue):**
  1. *Đồng ý (chặn pháp lý):*
     - I-HS-04: P021 đã rút đồng ý nhưng 5 clip vẫn trong lô;
     - I-HS-01, I-HS-02: 2 clip người thật không có phiếu;
     - I-HS-03: phiếu sai người;
     - I-HS-05, I-HS-06: phiếu C026 thiếu mục `rut_lai`, phiếu C045 do nhân viên tick.
     
     Tổng cộng 17 file chưa được phép dùng.
  2. *Chia tập (làm hỏng đánh giá):*
     - I-HS-07: P002 rò rỉ giữa train và test;
     - I-HS-08: 3 ảnh synthetic nằm trong test.
  3. *Độ phủ:* I-HS-09, ô khau_trang × nang_gat có 0/10 clip, thêm 2 ô khẩu trang khác thiếu. Không sửa được bằng nhãn, phải thu thêm.
  4. *Danh tính:* I-HS-10 (tên thật trong tên file), I-HS-11 (toạ độ GPS trong ghi chú).
  5. *Nhãn:*
     - DMS: lỗi ở cả 8/8 clip (I-DMS-01…11, I-301…306);
     - OMS: 11/40 ảnh có lỗi mức cao (I-OMS-01…07, I-308…311).
     
     Lỗi khu trú, sửa được theo từng dòng issue, nên chọn Rework có mục tiêu thay vì làm lại cả lô.
- **Việc phải xong trước khi gửi khách:**
  1. Xoá 5 clip của C021. Tạm rút các clip của I-HS-01/02/03 và các phiếu C026, C045 cho tới khi có phiếu hợp lệ.
  2. Chuyển syn_0001…0003 sang train. Đưa toàn bộ clip của P002 về một tập. Báo team model chạy lại phần chia tập.
  3. Đổi tên `Nguyen_Van_An_ngap.mp4` theo mã. Xoá toạ độ trong ghi chú của cab_2252.
  4. Annotator sửa theo cột `viec_can_lam` của các issue DMS/OMS lỗi thật. Ưu tiên I-OMS-02 (age ở ghế lái) và I-DMS-06/07 (nhãn mắt nhắm).
  5. Chạy lại `kiem_cabin.py` sau khi sửa: mọi cờ mức cao đã xác nhận phải hết. Mở lại mẫu ngoài cờ (≥ 8 ảnh OMS) trước khi Release.
  6. Lên kế hoạch thu thêm clip người đeo khẩu trang (nắng gắt, đêm IR, hầm) cho lô sau. Ghi rõ với khách là lô này chưa đạt ma trận phủ.
