# Báo cáo cá nhân · Day 23

- MSSV: 2A202603224
- Họ và tên: Nguyễn Quốc Việt
- Tên nhóm: T030

## Phần việc và bằng chứng

**Code** trong `src/kiem_cabin.py`:
- **TODO-6** `todo6_bai2_mat_na`: kiểm tra mặt nạ dây an toàn (Bài 2, `category 'seatbelt'`, thuộc tính `part`/`seat`). Các mã: `thieu_mat_na` (`person` có `belt=fastened` nhưng ghế thiếu mặt nạ `part=diagonal`), `mat_na_phu_tay` (cổ tay pose `10`/`11` ở trạng thái `Visible` nằm trong polygon mặt nạ `diagonal`), `mat_na_trung` (hai mặt nạ trùng nhau $> 30\%$ diện tích mặt nạ nhỏ hơn, vẽ polygon bằng `PIL.ImageDraw.polygon` và tính giao bằng `numpy`).
- **(+) OMS nâng cao** `tuychon_oms_nang_cao`: kiểm tra `seat_theo_hong` (trung điểm pose `12–13` theo `so_do_ghe.json`), `belt_khong_can_cu` (`belt=fastened` nhưng cả 2 vai `6`, `7` đều không `Visible`), `ghe_tre_lech` (`person` nằm trong bbox `child_seat` nhưng khác `seat`), `ghe_tre_khong_tre` (`child_seat` không có nhãn `person` với `age=child` cùng `seat`, mức `thap`).

**Thử trên lô luyện CAB-L01:**
- Bắt được 100% lỗi OMS bắt buộc (`mask_phu_tay`: 1/1, `that_day_khong_mask`: 1/1, cùng các lỗi Bài 1 & Bài 4).
- Bắt được 100% lỗi điểm cộng OMS (`belt_doan`: 1/1, `seat_theo_dau`: 1/1, `thieu_tre`: 1/1).
- `ghe_tre_khong_tre` ở mức `thap` có gắn cờ 1 ca ghế trẻ em trống thật (`CAB-L01-029`) — đúng thiết kế xuất ứng viên để người kiểm mở ảnh xác nhận.

**Xác nhận cờ trên CAB-B01:**
- Đã kiểm tra và xác nhận 7 cờ OMS mức `cao` của Bài 1 và mặt nạ Bài 2: `I-OMS-01` đến `I-OMS-07` trong `ket-qua/issue_list.csv`, ảnh đối chiếu ở `ket-qua/issue/`.
- Cả 7 cờ đều là lỗi thật, trong đó có 3 ca **cờ đúng nhưng sửa khác chỗ**: `I-OMS-01` (sửa `seat` của `ann=18` từ S5 thành S4), `I-OMS-02` (ảnh 9: người lớn ở S1 cầm vô-lăng bị gán nhầm `age=child`, sửa thành `adult`), `I-OMS-04` (sửa `seat` của trẻ `ann=107` từ S5 thành S4 theo `child_seat`).
- Đã đọc và thống nhất với Ô 4 trong `report/team/group_report.md` (quyết định **HOLD**).

## Điều rút ra

- Quy tắc `ghe_tre_khong_tre` là ví dụ điển hình của nguyên lý "mỗi cờ là một câu hỏi": máy chỉ phát hiện `child_seat` không có nhãn `person` (`age=child`) đi kèm, nhưng không thể tự phân biệt đó là ghế trẻ em đang bỏ trống hợp lệ hay bị thiếu nhãn trẻ em. Vì vậy cần đặt ở mức `thap` và mở ảnh kiểm tra trực tiếp.
- Khi kiểm tra mặt nạ dây an toàn (`mat_na_phu_tay`), chỉ kiểm tra cổ tay ở trạng thái `Visible` (`occluded=0`, `outside=0`) và chỉ tô pixel nhìn thấy giúp tránh cờ nhầm khi tay bị che khuất hoặc nằm ngoài vùng ảnh.
