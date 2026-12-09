# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: T030
- Level/lớp: L2
- URL fork public: https://github.com/phamhuynhmk1-png/K5-L2-DAY23-T030-CabinDataQC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603135 | Phạm Huỳnh | **Hồ sơ + tích hợp.** TODO-1 (phiếu đồng ý, bỏ lời gọi `hoso_thieu_phieu_co_ban` trong `main()`), TODO-2 (chia tập, ma trận phủ), (+) danh tính nâng cao. Xác nhận cờ hồ sơ trong issue list. Tích hợp script, viết Ô 4 và quyết định lô | Nguyễn Quốc Việt |
| 2A202603108 | Đỗ Quang Tùng | **DMS.** TODO-3 (sự kiện ↔ nhãn frame, giá trị ngoài tập, sự kiện chồng lấn), TODO-4 (EAR theo ngưỡng từng clip), (+) MAR/kịch bản. Xác nhận cờ DMS trong issue list | Đặng Thu Hương |
| 2A202603047 | Đặng Thu Hương | **Điểm mốc Bài 3 + Bài 4.** TODO-5 (landmark 50 điểm), TODO-7 (pose 17 điểm), (+) vị trí Bài 3. Xác nhận cờ landmark và cờ OMS mức cao do pose tạo. Viết `ket-qua/prompt_ai.md` | Đỗ Quang Tùng |
| 2A202603224 | Nguyễn Quốc Việt | **OMS.** TODO-6 (mặt nạ dây an toàn), (+) OMS nâng cao. Xác nhận cờ OMS mức cao của Bài 1 và mặt nạ. Viết đoạn rủi ro OMS cho Ô 4 | Phạm Huỳnh |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Phạm Huỳnh | `src/kiem_cabin.py` chạy được trên `lo/CAB-B01`; `ket-qua/report_CAB-B01.csv` sinh từ bản cuối |
| Đối chiếu cờ DMS, OMS và hồ sơ | Đỗ Quang Tùng (DMS), Đặng Thu Hương (Bài 3, pose), Nguyễn Quốc Việt (OMS Bài 1, mặt nạ), Phạm Huỳnh (hồ sơ) | `ket-qua/issue_list.csv` ≥20 cờ, đủ cờ OMS mức `cao`; ảnh cắt trong `ket-qua/issue/` |
| Tổng hợp Ô 4 và quyết định lô | Phạm Huỳnh, Nguyễn Quốc Việt hỗ trợ phần OMS | `report/team/group_report.md` |
| Soát fork và hồ sơ nộp | Phạm Huỳnh | Fork public đủ tệp theo `SUBMISSION.md`; mỗi người tự nộp URL và Ô 5 trên LMS |
