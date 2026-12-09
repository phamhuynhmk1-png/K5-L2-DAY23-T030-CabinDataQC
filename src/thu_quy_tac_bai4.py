"""thu_quy_tac_bai4.py — thử TODO-7 (Bài 4, pose 17 điểm) trên 5 ca SAI cố ý và 5 ca ĐÚNG.

Chạy:  python src/thu_quy_tac_bai4.py
Dữ liệu tự dựng (không đọc ảnh), đúng định dạng nap_lo(): L["anh"], L["pose"], L["ten_lop"].
Ca SAI phải ra đúng 1 cờ đúng mã; ca ĐÚNG phải ra 0 cờ.
"""
import kiem_cabin as K

# Pose chuẩn của một người ngồi nhìn camera trần: L (số lẻ) nằm bên trái ảnh, x nhỏ hơn.
CHUAN = {1: (500, 100), 2: (515, 90), 3: (485, 90), 4: (530, 95), 5: (470, 95),
         6: (560, 180), 7: (440, 180), 8: (580, 250), 9: (420, 250), 10: (560, 300),
         11: (440, 300), 12: (540, 330), 13: (460, 330), 14: (545, 420), 15: (455, 420),
         16: (545, 500), 17: (455, 500)}

def pose(sua=None, an=(), occ_out=(), scope=""):
    """sua: {point: (x, y)}; an: các điểm Occluded; occ_out: điểm vừa Occluded vừa Outside."""
    P = {}
    for k, (x, y) in CHUAN.items():
        x, y = (sua or {}).get(k, (x, y))
        P[k] = dict(x=str(x), y=str(y), occluded="1" if k in an or k in occ_out else "0",
                    outside="1" if k in occ_out else "0", scope=scope)
    return P

KHONG_DAU_TREN = tuple(range(6, 18))  # chỉ còn 5 mốc đầu Visible

CA = [
    # (tên, pose hoặc None = không có skeleton, mã cờ mong đợi hoặc None)
    ("SAI-1 đảo vai 6/7",          pose({6: (440, 180), 7: (560, 180)}),               "pose_dao_lr"),
    ("SAI-2 đảo hông 12/13",       pose({12: (460, 330), 13: (540, 330)}),             "pose_dao_lr"),
    ("SAI-3 điểm 14 Occ+Out",      pose(occ_out=(14,)),                                 "pose_occ_out"),
    ("SAI-4 person không có pose", None,                                                "thieu_pose"),
    ("SAI-5 5/17 Visible, trống scope", pose(an=KHONG_DAU_TREN),                        "pose_thieu_scope"),
    ("DUNG-1 pose chuẩn",          pose(),                                              None),
    ("DUNG-2 khoanh tay (cổ tay chéo)", pose({10: (440, 300), 11: (560, 300)}),         None),
    ("DUNG-3 5/17 Visible có UNCERTAIN_SCOPE", pose(an=KHONG_DAU_TREN, scope="UNCERTAIN_SCOPE"), None),
    ("DUNG-4 quay lưng: mất cả mốc đầu", pose(an=tuple(range(1, 6)) + KHONG_DAU_TREN[:8]), None),
    ("DUNG-5 chân Occluded (bị ghế che)", pose(an=(14, 15, 16, 17)),                    None),
]

def chay():
    dat = 0
    for i, (ten, P, mong) in enumerate(CA, start=1):
        K.FLAGS.clear()
        L = {"ten_lop": {1: "person"},
             "anh": {i: [{"id": i, "image_id": i, "category_id": 1, "attributes": {}}]},
             "pose": {i: P} if P else {}}
        K.todo7_bai4_pose(L)
        ma = [f["quy_tac"] for f in K.FLAGS]
        ok = ma == ([mong] if mong else [])
        dat += ok
        print(f"{'OK ' if ok else 'SAI'} {ten:42s} -> {ma or 'không cờ'}")
    print(f"{dat}/{len(CA)} ca đúng kỳ vọng")
    return dat == len(CA)

if __name__ == "__main__":
    raise SystemExit(0 if chay() else 1)
