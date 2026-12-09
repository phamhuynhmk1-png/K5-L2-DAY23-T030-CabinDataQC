# Quy tắc nhờ AI viết — TODO-7 (Bài 4, pose 17 điểm)

Người viết: Đặng Thu Hương (2A202603047) · Nhóm T030 · Trợ lý: Claude Code
Code: `todo7_bai4_pose` trong `src/kiem_cabin.py` · Bộ thử: `src/thu_quy_tac_bai4.py`

## Prompt (4 phần)

1. **Dữ liệu vào.**
   - `oms/instances_default.json` (COCO 1.0): đọc qua `L["anh"]` (image_id -> annotation) và `L["ten_lop"]`. Chỉ xét annotation lớp `person`.
   - `oms/pose_points.csv`: các cột image_id, person_ann_id, point (1–17), x, y (pixel), occluded, outside (0/1), scope. Đọc qua `L["pose"][person_ann_id][point]`.
   - Nối với box bằng `person_ann_id = annotation id`.
   - Điểm Visible là điểm có x khác rỗng, occluded=0 và outside=0.
2. **Quy tắc.** Chép từ guideline Bài 4 (Day 22) và docstring TODO-7, không để AI đoán.
   - L = trái ảnh = số lẻ; R = số chẵn. Mốc đầu là điểm 1–5. Ngưỡng là `NGUONG_POSE_VISIBLE = 6`.
   - person không có dòng pose nào: `thieu_pose`.
   - Có điểm vừa occluded=1 vừa outside=1: `pose_occ_out`, liệt kê số điểm.
   - Dưới 6 điểm Visible, còn ít nhất một mốc đầu Visible, và scope không có `UNCERTAIN_SCOPE`: `pose_thieu_scope`.
   - Khi cả hai điểm của cặp đều Visible: x(7) ≥ x(6) hoặc x(13) ≥ x(12) là `pose_dao_lr`.
   - **Không** kiểm cổ tay 10/11: khoanh tay là hợp lệ.
3. **Kết quả ra.** Gọi `flag("oms", image_id, "ann=<id>", <mã>, "cao", "Bài 4", <chi tiết>)`. Hàm này ghi vào report với các cột phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet.
4. **Ràng buộc.** Chỉ dùng thư viện chuẩn. Không đọc ảnh. Mỗi person ra tối đa một cờ cho mỗi mã. Không đổi chữ ký hàm.

Không dán ảnh vào trợ lý. Chỉ đưa tên cột và vài dòng toạ độ của lô mô phỏng.

## Thử trước khi tin

Chạy `python src/thu_quy_tac_bai4.py`. Bộ thử dựng pose giả, không đọc ảnh. Pose chuẩn có L ở bên trái ảnh.

| Ca | Dữ liệu | Kỳ vọng | Kết quả |
| --- | --- | --- | --- |
| SAI-1 | đảo vai 6/7 | `pose_dao_lr` | `pose_dao_lr` ✔ |
| SAI-2 | đảo hông 12/13 | `pose_dao_lr` | `pose_dao_lr` ✔ |
| SAI-3 | điểm 14 occluded=1, outside=1 | `pose_occ_out` | `pose_occ_out` ✔ |
| SAI-4 | person không có dòng pose | `thieu_pose` | `thieu_pose` ✔ |
| SAI-5 | 5/17 Visible (chỉ mốc đầu), scope trống | `pose_thieu_scope` | `pose_thieu_scope` ✔ |
| ĐÚNG-1 | pose chuẩn | 0 cờ | 0 cờ ✔ |
| ĐÚNG-2 | khoanh tay, cổ tay 10/11 bắt chéo | 0 cờ | 0 cờ ✔ |
| ĐÚNG-3 | 5/17 Visible, scope = `UNCERTAIN_SCOPE` | 0 cờ | 0 cờ ✔ |
| ĐÚNG-4 | quay lưng, mất cả mốc đầu (4/17 Visible) | 0 cờ | 0 cờ ✔ |
| ĐÚNG-5 | chân 14–17 Occluded do ghế che | 0 cờ | 0 cờ ✔ |

**Bộ SAI ra 5/5 cờ đúng mã. Bộ ĐÚNG ra 0/5 cờ.**

Đối chiếu thêm trên lô luyện CAB-L01 (`cham_report`):
- `pose_dao_lr` bắt được 1/1 lỗi, `pose_thieu_scope` bắt được 1/1 lỗi.
- Ca khoanh tay CAB-L01-024 không bị cờ.
- Không có cờ Bài 4 nào lệch đáp án.

## Chỗ phải sửa code AI viết

- **TODO-7:** không phải sửa logic sau khi chạy bộ thử. Mình chỉ kiểm lại một điểm: điều kiện "còn mốc đầu" phải đi kèm, để người quay lưng (ĐÚNG-4) không bị cờ thiếu scope.
- **Quy tắc `nhay_diem` (phần tuỳ chọn Bài 3, cùng trợ lý viết):** bản đầu so trung bình độ lệch của skeleton với trung bình hai frame kề. Trên lô luyện, bản này ra 9 cờ thừa:
  - 8 cờ ở ranh giới đoạn đảo trái/phải cab_9002 (f159–160 và f190–191).
  - 1 cờ songmui do một điểm ngoài hộp kéo cả skeleton.

  Mình đã sửa hai chỗ:
  1. Dùng trung vị thay cho trung bình.
  2. Chỉ cờ khi hai frame kề gần nhau (≤ 10% bề rộng mặt), tức là chỉ cờ cú nhảy một frame, không cờ ranh giới đoạn.

  Kết quả sau khi sửa: còn 0 cờ thừa, vẫn bắt được CAB-L01-002.
