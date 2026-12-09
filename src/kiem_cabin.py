"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    O_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        # Lớp 0: chỉ người thật mới cần phiếu (synth không có người thật -> bỏ qua)
        if r["source"] != "real":
            continue
        f, cid = r["file"], r["consent_id"].strip()
        # Lớp 1: không ghi mã phiếu (ghi chú "đã đồng ý" không thay được phiếu)
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"{r['person_id']} là người thật nhưng consent_id trống")
            continue
        # Lớp 2: mã phiếu không có trong phieu_dong_y.csv
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"{cid} không có trong phieu_dong_y.csv")
            continue
        # Lớp 3: phiếu của người khác
        if p["person_id"] != r["person_id"]:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} thuộc {p['person_id']}, clip là {r['person_id']}")
            continue
        # Lớp 4: nội dung phiếu không hợp lệ
        ly_do = [o for o in O_TICK if p[o].strip() != "1"]
        ly_do = ["thiếu tick " + ",".join(ly_do)] if ly_do else []
        if p["nguoi_tick"] != "nguoi_tham_gia":
            ly_do.append(f"người tick = {p['nguoi_tick']}")
        if p["trang_thai"] == "da_rut":
            ly_do.append(f"đã rút {p['ngay_rut']}")
        if ly_do:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"{cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    # a1) synthetic không được nằm trong tập test (test phải phản ánh người thật)
    tap_cua_nguoi = defaultdict(lambda: defaultdict(list))   # person_id -> split -> [file]
    for r in L["manifest"]:
        f = r["file"]
        split = L["chia_tap"].get(f, "")
        if r["source"] != "real":
            if split == "test":
                flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3",
                     f"{f} ({r['source']}) nằm trong test")
            continue
        tap_cua_nguoi[r["person_id"]][split].append(f)
    # a2) một người không được có clip ở cả train và test (rò rỉ danh tính)
    for pid, tap in sorted(tap_cua_nguoi.items()):
        if tap.get("train") and tap.get("test"):
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid}: {len(tap['train'])} clip train, {len(tap['test'])} clip test "
                 f"(vd train {tap['train'][0]}, test {tap['test'][0]})")
    # b) ma trận phủ: đếm clip THẬT theo (phụ kiện của người, light)
    mt = L["muc_tieu"]
    can = mt["muc_tieu_moi_o"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        nguoi = L["nguoi"].get(r["person_id"])
        if nguoi:
            dem[(nguoi["phu_kien"], r["light"])] += 1
    for pk in mt["hang"]:                     # duyệt đủ mọi ô, kể cả ô 0 clip
        for light in mt["cot"]:
            n = dem[(pk, light)]
            if n < can:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb" if n else "cao", "Ô 1",
                     f"ô {pk} × {light}: {n} clip thật < mục tiêu {can}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    map_ev = [("eyes_closed", "eye", "closed"), ("yawn", "mouth", "yawn"), ("phone", "gaze", "phone")]
    for clip, frames in L["frames"].items():
        # 1) Nhãn frame ngoài tập GIA_TRI
        for col, hop_le in GIA_TRI.items():
            sai = [int(r["frame"]) for r in frames if r[col] not in hop_le]
            for a, b in gop_frame(sai):
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS", f"{col} ngoài tập giá trị")

        # Lọc các sự kiện có start <= end (end < start đã bị dms_bang_su_kien bắt)
        evs_hop_le = []
        evs_phu = defaultdict(list)
        for e in L["events"].get(clip, []):
            s, t, ev, row = int(e["start"]), int(e["end"]), e["event"], e["row"]
            evs_phu[ev].append((min(s, t), max(s, t)))
            if s <= t:
                evs_hop_le.append((s, t, ev, row))

        # 2) Hai sự kiện cùng loại chồng lấn
        theo_loai = defaultdict(list)
        for s, t, ev, row in evs_hop_le:
            theo_loai[ev].append((s, t, row))
        for ev, ds in theo_loai.items():
            ds.sort()
            cur_end, cur_row = -1, None
            for s, t, row in ds:
                if s <= cur_end:
                    flag("dms", clip, f"{s}-{min(cur_end, t)}", "chong_lan", "cao", "DMS",
                         f"{ev} chồng lấn (dòng {cur_row}, {row})")
                if t > cur_end:
                    cur_end, cur_row = t, row

        # 3) Chiều đi: sự kiện trong events.csv đối chiếu nhãn frame (bỏ qua sự kiện quá ngắn đã bị dms_bang_su_kien bắt)
        for s, t, ev, row in evs_hop_le:
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ev, 1):
                continue
            fs = [r for r in frames if s <= int(r["frame"]) <= t]
            if not fs:
                continue
            if ev == "eyes_closed":
                if any(r["eye"] == "open" for r in fs):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: eyes_closed có frame eye=open")
            elif ev == "yawn":
                n_ok = sum(r["mouth"] == "yawn" for r in fs)
                if n_ok * 2 < len(fs):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: yawn chỉ {n_ok}/{len(fs)} frame mouth=yawn")
            elif ev == "phone":
                n_ok = sum(r["gaze"] == "phone" for r in fs)
                if n_ok * 2 < len(fs):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: phone chỉ {n_ok}/{len(fs)} frame gaze=phone")

        # 4) Chiều về: đoạn nhãn frame đủ dài nhưng thiếu sự kiện phủ ít nhất một nửa
        for ev, col, val in map_ev:
            toi_thieu = SO_FRAME_TOI_THIEU[ev]
            for i, j in runs([r[col] == val for r in frames]):
                s, t = int(frames[i]["frame"]), int(frames[j]["frame"])
                do_dai = t - s + 1
                if do_dai < toi_thieu:
                    continue
                duoc_phu = any(
                    max(0, min(t, et) - max(s, es) + 1) * 2 >= do_dai
                    for es, et in evs_phu.get(ev, [])
                )
                if not duoc_phu:
                    flag("dms", clip, f"{s}-{t}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{col}={val} liên tục {do_dai} frame nhưng thiếu sự kiện {ev}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frames in L["frames"].items():
        diems = [diem_dung_duoc(L, clip, int(r["frame"])) for r in frames]
        bad_frames = defaultdict(set)
        nguong_mat = {}
        for mat in ("mattrai", "matphai"):
            ears = [ear_mat(d, mat) for d in diems]
            open_ears = [v for r, v in zip(frames, ears) if r["eye"] == "open" and v is not None]
            if not open_ears:
                continue
            med = statistics.median(open_ears)
            nguong = 0.45 * med
            nguong_mat[mat] = (med, nguong)
            thap = [r["eye"] == "open" and v is not None and v < nguong for r, v in zip(frames, ears)]
            for i, j in runs(thap):
                if j - i + 1 >= 5:
                    for k in range(i, j + 1):
                        bad_frames[int(frames[k]["frame"])].add(mat)
        for a, b in gop_frame(bad_frames.keys()):
            mats = sorted({m for f in range(a, b + 1) for m in bad_frames.get(f, ())})
            info = ", ".join(f"{m} (med={nguong_mat[m][0]:.3f}, <{nguong_mat[m][1]:.3f})" for m in mats)
            flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                 f"eye=open nhưng EAR thấp: {info}")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    cac_frame = defaultdict(lambda: defaultdict(list))   # (clip, quy_tac, khoa) -> list frame
    def tb_x(diem, ids):
        xs = [diem[i][0] for i in ids if i in diem]
        return sum(xs) / len(xs) if xs else None
    for (clip, fr), rows in L["diem"].items():
        # trùng Point ID trong cùng group
        dem = Counter((r["group"], int(r["point_id"])) for r in rows)
        for (g, pid), n in dem.items():
            if n > 1:
                cac_frame[(clip, "trung_point_id")][f"group {g} point {pid}"].append(fr)
        # skeleton thiếu hẳn
        co = {r["skeleton"] for r in rows}
        for sk in SKELETON:
            if sk not in co:
                cac_frame[(clip, "thieu_skeleton")][sk].append(fr)
        # vừa Occluded vừa Outside
        for r in rows:
            if r["occluded"] == "1" and r["outside"] == "1":
                cac_frame[(clip, "occ_va_out")][f"điểm {r['point_id']}"].append(fr)
        # trái/phải theo ảnh
        d = diem_dung_duoc(L, clip, fr)
        for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            xt, xp = tb_x(d, SKELETON[trai]), tb_x(d, SKELETON[phai])
            if xt is not None and xp is not None and xt >= xp:
                cac_frame[(clip, "dao_trai_phai")][f"{trai}/{phai}"].append(fr)
    # gộp: dao_trai_phai của mắt và lông mày báo chung một đoạn
    for (clip, qt), theo_khoa in sorted(cac_frame.items()):
        if qt == "dao_trai_phai":
            frs = [f for v in theo_khoa.values() for f in v]
            theo_khoa = {"/".join(sorted(theo_khoa)): frs}
        for khoa, frs in theo_khoa.items():
            for a, b in gop_frame(frs):
                flag("dms", clip, f"{a}-{b}", qt, "cao", "Bài 3", f"{khoa} ({b - a + 1} frame)")

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    from PIL import Image, ImageDraw
    import numpy as np

    ten = L["ten_lop"]
    img_size = {im["id"]: (im["width"], im["height"]) for im in L["coco"].get("images", [])}

    def ve_mask(seg, w, h):
        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        if isinstance(seg, list):
            for poly in seg:
                if isinstance(poly, list) and len(poly) >= 6:
                    pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)]
                    d.polygon(pts, outline=1, fill=1)
        return np.array(m, dtype=bool)

    for img, anns in L["anh"].items():
        w, h = img_size.get(img, (1280, 720))
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]

        diag_seats = {
            b.get("attributes", {}).get("seat")
            for b in belts
            if b.get("attributes", {}).get("part") == "diagonal"
        }
        for p in persons:
            at = p.get("attributes", {})
            if (at.get("belt") == "fastened" and at.get("seat") not in diag_seats
                    and not at.get("occluded")):
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"ghế {at.get('seat')} belt=fastened thiếu mặt nạ diagonal")

        masks = [(b, ve_mask(b.get("segmentation", []), w, h)) for b in belts]

        for b, m in masks:
            if b.get("attributes", {}).get("part") != "diagonal":
                continue
            seat_b = b.get("attributes", {}).get("seat")
            for p in persons:
                if seat_b and p.get("attributes", {}).get("seat") != seat_b:
                    continue
                pose = L["pose"].get(p["id"], {})
                for pt in (10, 11):
                    r = pose.get(pt)
                    if not r or r.get("occluded") != "0" or r.get("outside") != "0":
                        continue
                    x, y = int(round(float(r["x"]))), int(round(float(r["y"])))
                    if 0 <= x < w and 0 <= y < h and m[y, x]:
                        flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"cổ tay {pt} nằm trong mặt nạ")

        for i in range(len(masks)):
            b1, m1 = masks[i]
            a1 = int(m1.sum())
            if a1 == 0:
                continue
            for j in range(i + 1, len(masks)):
                b2, m2 = masks[j]
                a2 = int(m2.sum())
                if a2 == 0:
                    continue
                inter = int(np.logical_and(m1, m2).sum())
                ty_le = inter / min(a1, a2)
                if ty_le > 0.30:
                    flag("oms", img, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"trùng {ty_le:.0%}")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    def thay(r):
        return r is not None and r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"
    for img, anns in sorted(L["anh"].items()):
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            vt = f"ann={a['id']}"
            P = L["pose"].get(a["id"])
            if not P:
                flag("oms", img, vt, "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
                continue
            hai = [k for k, r in sorted(P.items()) if r["occluded"] == "1" and r["outside"] == "1"]
            if hai:
                flag("oms", img, vt, "pose_occ_out", "cao", "Bài 4",
                     "điểm vừa Occluded vừa Outside: " + ",".join(map(str, hai)))
            so_thay = sum(1 for r in P.values() if thay(r))
            con_dau = any(thay(P.get(k)) for k in MOC_DAU)
            scope = {(r.get("scope") or "").strip() for r in P.values()} - {""}
            if so_thay < NGUONG_POSE_VISIBLE and con_dau and "UNCERTAIN_SCOPE" not in scope:
                flag("oms", img, vt, "pose_thieu_scope", "cao", "Bài 4",
                     f"{so_thay}/17 điểm Visible mà không ghi UNCERTAIN_SCOPE")
            dao = []
            for r_, l_ in ((6, 7), (12, 13)):
                if thay(P.get(r_)) and thay(P.get(l_)) and float(P[l_]["x"]) >= float(P[r_]["x"]):
                    dao.append(f"x({l_})>=x({r_})")
            if dao:
                flag("oms", img, vt, "pose_dao_lr", "cao", "Bài 4",
                     "L/R đảo theo ảnh: " + ", ".join(dao))

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    clip_to_sc = {os.path.splitext(r["file"])[0]: r["scenario"] for r in L["manifest"]}
    for clip, frames in L["frames"].items():
        # 1) MAR môi trong cao >= 10 frame nhưng mouth != yawn (ngưỡng 0.60 tách biệt rõ talk ~0.16-0.30 và yawn >0.60)
        mars = [mar(diem_dung_duoc(L, clip, int(r["frame"]))) for r in frames]
        mar_cao = [r["mouth"] != "yawn" and v is not None and v >= 0.60 for r, v in zip(frames, mars)]
        for i, j in runs(mar_cao):
            if j - i + 1 >= 10:
                s, t = int(frames[i]["frame"]), int(frames[j]["frame"])
                med_mar = statistics.median([v for v in mars[i:j + 1] if v is not None])
                flag("dms", clip, f"{s}-{t}", "mar_vs_nhan", "tb", "DMS × Bài 3",
                     f"MAR cao (med={med_mar:.2f}) {j - i + 1} frame nhưng mouth!=yawn")

        # 2) Đối chiếu số sự kiện theo kich_ban.csv
        sc = clip_to_sc.get(clip)
        if not sc or sc not in L["kich_ban"]:
            continue
        raw = L["kich_ban"][sc].get("su_kien_ky_vong", "").strip()
        ky_vong = Counter()
        if raw and raw != "-":
            for item in raw.split(";"):
                if "=" in item:
                    k, v = item.split("=", 1)
                    ky_vong[k.strip()] = int(v.strip())
        thuc_te = Counter(e["event"] for e in L["events"].get(clip, []) if e["event"] in SU_KIEN)
        if ky_vong != thuc_te:
            flag("dms", clip, "", "lech_kich_ban", "tb", "DMS",
                 f"kịch bản {sc} kỳ vọng {dict(ky_vong)}, thực tế {dict(thuc_te)}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]
    vung = L.get("vung_ghe", {})

    def ghe_chua(x, y):
        for seat, (x1, y1, x2, y2) in vung.items():
            if x1 <= x <= x2 and y1 <= y <= y2:
                return seat
        return None

    def diem_visible(r):
        return (r is not None and r.get("x") not in ("", None) and r.get("y") not in ("", None)
                and r.get("occluded") == "0" and r.get("outside") == "0")

    def tam_bbox(a):
        x, y, w, h = a.get("bbox", [0, 0, 0, 0])
        return x + w / 2, y + h / 2

    for img, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        child_seats = [a for a in anns if ten[a["category_id"]] == "child_seat"]

        for p in persons:
            at = p.get("attributes", {})
            pose = L["pose"].get(p["id"], {})
            r12, r13 = pose.get(12), pose.get(13)
            if diem_visible(r12) and diem_visible(r13):
                cx = (float(r12["x"]) + float(r13["x"])) / 2
                cy = (float(r12["y"]) + float(r13["y"])) / 2
                g = ghe_chua(cx, cy)
                if g and at.get("seat") and g != at.get("seat"):
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1",
                         f"hông ở {g} nhưng seat={at.get('seat')}")

            if at.get("belt") == "fastened":
                r6, r7 = pose.get(6), pose.get(7)
                if not diem_visible(r6) and not diem_visible(r7):
                    flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                         "belt=fastened nhưng 2 vai không Visible")

        for cs in child_seats:
            cs_seat = cs.get("attributes", {}).get("seat")
            bx, by, bw, bh = cs.get("bbox", [0, 0, 0, 0])
            for p in persons:
                px, py = tam_bbox(p)
                if bx <= px <= bx + bw and by <= py <= by + bh:
                    p_seat = p.get("attributes", {}).get("seat")
                    if p_seat and cs_seat and p_seat != cs_seat:
                        flag("oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "cao", "Bài 1",
                             f"person seat={p_seat} nằm trong child_seat seat={cs_seat}")

            if cs_seat and not any(
                p.get("attributes", {}).get("seat") == cs_seat and p.get("attributes", {}).get("age") == "child"
                for p in persons
            ):
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat ghế {cs_seat} không có nhãn trẻ cùng seat (ứng viên)")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    ngoai, nhay, doc = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list)), defaultdict(list)
    def tam(d, ids):
        ps = [d[i] for i in ids if i in d]
        return (sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps)) if ps else None
    for clip, rows in L["frames"].items():
        hop = {int(r["frame"]): tuple(float(r[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
               for r in rows if r["face_x1"] != ""}
        D = {f: diem_dung_duoc(L, clip, f) for f in hop}
        for f, (x1, y1, x2, y2) in hop.items():
            d = D[f]
            # điểm ngoài hộp mặt (điểm không Outside mà toạ độ nằm ngoài hộp)
            for pid, (x, y) in d.items():
                if not (x1 <= x <= x2 and y1 <= y <= y2):
                    ngoai[clip][f"điểm {pid}"].append(f)
            # nhảy điểm: skeleton ở frame f lệch khỏi trung bình hai frame kề > 10% bề rộng mặt
            if f - 1 in D and f + 1 in D:
                w = x2 - x1
                for sk, ids in SKELETON.items():
                    ids = [i for i in ids if i in d and i in D[f - 1] and i in D[f + 1]]
                    if not ids:
                        continue
                    # trung vị: một điểm lạc (đã có diem_ngoai_hop) không kéo cả skeleton
                    lech = statistics.median(math.hypot(d[i][0] - (D[f-1][i][0] + D[f+1][i][0]) / 2,
                                                        d[i][1] - (D[f-1][i][1] + D[f+1][i][1]) / 2) for i in ids)
                    # hai frame kề phải gần nhau: nếu không, đó là ranh giới đoạn (vd. đảo trái/phải), không phải nhảy
                    ke = statistics.median(math.hypot(D[f-1][i][0] - D[f+1][i][0], D[f-1][i][1] - D[f+1][i][1]) for i in ids)
                    if w > 0 and lech > 0.1 * w and ke <= 0.1 * w:
                        nhay[clip][sk].append(f)
            # thứ tự dọc: mắt < mũi < miệng (y tăng xuống dưới)
            mat = tam(d, SKELETON["mattrai"] + SKELETON["matphai"])
            mui = tam(d, SKELETON["songmui"])
            mieng = tam(d, SKELETON["moingoai"])
            if mat and mui and mieng and not (mat[1] < mui[1] < mieng[1]):
                doc[clip].append(f)
    for clip, kh in sorted(ngoai.items()):
        for k, frs in kh.items():
            for a, b in gop_frame(frs):
                flag("dms", clip, f"{a}-{b}", "diem_ngoai_hop", "tb", "Bài 3", f"{k} nằm ngoài hộp mặt")
    for clip, kh in sorted(nhay.items()):
        for k, frs in kh.items():
            for a, b in gop_frame(frs):
                flag("dms", clip, f"{a}-{b}", "nhay_diem", "tb", "Bài 3", f"{k} nhảy >10% bề rộng mặt")
    for clip, frs in sorted(doc.items()):
        for a, b in gop_frame(frs):
            flag("dms", clip, f"{a}-{b}", "thu_tu_doc", "thap", "Bài 3",
                 "thứ tự dọc mắt<mũi<miệng không giữ (mặt ngửa có thể hợp lệ)")

# =====================================================================
def main():
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   # console Windows (cp1252) không in được tiếng Việt
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
