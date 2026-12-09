# Báo cáo cá nhân · Day 23

- MSSV: 2A202603047
- Họ và tên: Đặng Thu Hương
- Tên nhóm: T030

## Phần việc và bằng chứng

**Code** trong `src/kiem_cabin.py`:
- **TODO-5** `todo5_bai3_cau_truc`, landmark 50 điểm. Các mã: `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai`. Trái/phải so bằng trung bình x của mattrai/matphai và longmaytrai/longmayphai. Mắt và lông mày đảo cùng đoạn thì báo chung một đoạn.
- **TODO-7** `todo7_bai4_pose`, pose 17 điểm. Các mã: `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr`. Không kiểm cổ tay.
- **(+) Vị trí Bài 3** `tuychon_bai3_vi_tri`. Các mã: `diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc` (mức thấp).

**Thử trên lô luyện CAB-L01:**
- Bắt được mọi lỗi Bài 3/4 bắt buộc: CAB-L01-004, -007, -008, -023, -025.
- Bắt được hai lỗi điểm cộng: -002, -011.
- 0 cờ Bài 3/4 lệch đáp án. Ca khoanh tay (-024) và khẩu trang (-012) không bị cờ.

**Bộ thử quy tắc:** `src/thu_quy_tac_bai4.py` đạt 10/10 ca (5 sai, 5 đúng). Xem `ket-qua/prompt_ai.md`.

**Xác nhận cờ trên CAB-B01:**
- 11 cờ Bài 3 và Bài 4 đã mở ảnh bằng `src/xem.py`: I-301 đến I-311 trong `ket-qua/issue_list.csv`, ảnh trong `ket-qua/issue/`.
- 10 cờ là lỗi thật. Riêng I-307 là cờ nhầm hợp lệ.
- Đã xác nhận đủ 4 cờ OMS mức `cao` do pose tạo ra: I-308 đến I-311.

## Điều rút ra

Cờ `thu_tu_doc` ở cab_1006, frame 122–188 (I-307), là ví dụ máy gắn cờ nhưng không phải lỗi.

Script thấy mũi lên ngang mắt nên vi phạm thứ tự dọc mắt < mũi < miệng. Khi mở frame 150 và đọc `frames.csv`, cả đoạn có `head=up`: người lái ngửa đầu nên với camera táp-lô mũi nằm cao lên. Vì vậy mình giữ nguyên nhãn và để quy tắc ở mức `thap`.

Ngược lại, quy tắc `nhay_diem` bản đầu ra 9 cờ thừa ở ranh giới đoạn đảo trái/phải. Lỗi thật ở đó là `dao_trai_phai`, không phải điểm nhảy. Mình chỉ phát hiện ra khi đối chiếu với đáp án lô luyện, rồi sửa để quy tắc chỉ bắt cú nhảy một frame.

Bài học: mỗi cờ là một câu hỏi. Phải mở ảnh hoặc chạy trên lô có đáp án trước khi tin con số.
