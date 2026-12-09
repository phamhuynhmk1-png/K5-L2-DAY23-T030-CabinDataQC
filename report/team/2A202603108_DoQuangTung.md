# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603108
- **Họ và tên:** Đỗ Quang Tùng
- **Tên nhóm:** T030 (Lớp L2)

## Phần việc và bằng chứng

1. **Hoàn thiện quy tắc kiểm DMS bắt buộc trong `src/kiem_cabin.py`:**
   - **`todo3_dms_su_kien_vs_frame`**: đối chiếu hai chiều giữa `dms/events.csv` và `dms/frames.csv` (`su_kien_vs_frame`, `frame_thieu_su_kien`), kiểm tra nhãn frame ngoài tập giá trị `GIA_TRI` (`gia_tri_khong_hop_le`) và sự kiện cùng loại chồng lấn (`chong_lan`).
   - **`todo4_dms_ear`**: tính EAR riêng cho từng mắt (`mattrai`, `matphai`), lấy ngưỡng 45% trung vị EAR lúc `eye=open` của chính clip đó để gắn cờ `ear_vs_nhan` cho đoạn liên tiếp ≥ 5 frame, tránh cờ nhầm người đeo kính (`cab_9002` ở lô luyện).
2. **Hoàn thiện quy tắc điểm cộng DMS (`tuychon_dms_mar_kich_ban`):**
   - **`mar_vs_nhan`**: phát hiện đoạn ≥ 10 frame có MAR môi trong cao (≥ 0,60) nhưng `mouth != yawn`, phân biệt rõ với nói chuyện (`talk` có MAR tối đa ~0,30 trên `cab_1005`) và bắt được ca ngáp bị bỏ sót trên `cab_1008` (frame 126–173).
   - **`lech_kich_ban`**: đối chiếu số sự kiện trong `events.csv` với cột `su_kien_ky_vong` của `hoso/kich_ban.csv` (báo cờ cấp clip với `vi_tri` trống).
3. **Kiểm thử và xác nhận thủ công:**
   - Trên lô luyện `luyen/CAB-L01`: phần DMS bắt buộc đạt **5/5 Recall (100%)** và **0 cờ nhầm** (không dính bẫy đeo kính `CAB-L01-005`).
   - Trên lô chấm `lo/CAB-B01`: chạy tạo `ket-qua/report_CAB-B01.csv` (15 cờ DMS), mở biểu đồ EAR/MAR và ảnh frame bằng `src/xem.py` lưu vào `ket-qua/issue/`, và xác nhận 11 issue DMS (`I-DMS-01` đến `I-DMS-11`) trong `ket-qua/issue_list.csv`.

## Điều rút ra

- **Cờ tự động chỉ là câu hỏi, bắt buộc phải mở ảnh/video trước khi quyết định hướng sửa:** Điển hình là hai cờ `ear_vs_nhan` trên lô `CAB-B01`:
  - Ở **`cab_1004` (frame 92–109, `I-DMS-06`)**, khi mở ảnh `xem_cab_1004_f100.png` thấy cả hai mắt đều nhắm kín thật và landmark đặt đúng → lỗi nằm ở **nhãn frame** (`eye` bị ghi nhầm thành `open`, cần sửa thành `closed`).
  - Trái lại, ở **`cab_1003` (frame 154–171, `I-DMS-04`)**, khi mở ảnh `xem_cab_1003_f160.png` thấy tài xế đeo kính và **mắt đang mở to**, nhưng có đốm lóa trên tròng kính trái ảnh làm các điểm landmark `mattrai` (14–21) bị kéo bẹp → nhãn `eye=open` hoàn toàn đúng, lỗi thực sự là **sai điểm Bài 3**. Nếu sửa hàng loạt nhãn `eye` theo cờ mà không mở ảnh sẽ tạo ra lỗi mới.
- **Lỗi có thể còn bỏ lọt:** Các đoạn ngáp hoặc nhắm mắt ngắn sát ngưỡng (hoặc bị che khuất một phần như khẩu trang che toàn bộ điểm môi ở `cab_1007`) không tính được MAR/EAR, nên cần kết hợp kiểm tay ngẫu nhiên trên các clip không bị cờ.
