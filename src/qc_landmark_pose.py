"""qc_landmark_pose.py — phần Landmark (Bài 3) & Pose (Bài 4) của TV3:
TODO-5, TODO-7 và tuỳ chọn Vị trí Bài 3.

Mỗi hàm nhận L (từ nap_lo) và hàm flag của kiem_cabin.py, để mọi cờ ghi vào cùng một report.
Quy tắc lấy từ docstring TODO trong kiem_cabin.py, cabin_chuan.py và bảng mã docs/ma-quy-tac.md.
"""
import math
import statistics
from collections import Counter, defaultdict

from cabin_chuan import SKELETON, MOC_DAU, NGUONG_POSE_VISIBLE

NGUONG_NHAY_TY_LE = 0.10  # skeleton nhảy > 10% bề rộng hộp mặt giữa 2 frame liên tiếp


def _gop(frames):
    """[3, 4, 5, 9, 10] -> [[3, 5], [9, 10]]: gộp các frame liền nhau thành đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out


def _diem(L, clip, frame):
    """point_id -> (x, y) cho điểm có toạ độ và không Outside (giống diem_dung_duoc)."""
    return {
        int(p["point_id"]): (float(p["x"]), float(p["y"]))
        for p in L["diem"].get((clip, frame), [])
        if p["x"] != "" and p["outside"] == "0"
    }


def _dao_trai_phai_trong_frame(d):
    """Trả về danh sách cặp bị đảo trái/phải theo ảnh (trái ảnh phải có x trung bình nhỏ hơn)."""
    def mean_x(ids):
        xs = [d[i][0] for i in ids if i in d]
        return statistics.mean(xs) if xs else None

    dao = []
    mt, mp = mean_x(SKELETON["mattrai"]), mean_x(SKELETON["matphai"])
    if mt is not None and mp is not None and mt >= mp:
        dao.append(f"mắt (trái {mt:.1f} >= phải {mp:.1f})")
    lt, lp = mean_x(SKELETON["longmaytrai"]), mean_x(SKELETON["longmayphai"])
    if lt is not None and lp is not None and lt >= lp:
        dao.append(f"lông mày (trái {lt:.1f} >= phải {lp:.1f})")
    return dao


def _la_visible_pose(r):
    """Điểm pose ở trạng thái Visible: không occluded, không outside, có toạ độ."""
    return r["occluded"] == "0" and r["outside"] == "0" and r["x"] != ""


# =====================================================================
# TODO-5 · Bài 3 (Facial Landmark 50): cấu trúc & trái/phải theo ảnh
# =====================================================================
def todo5_bai3_cau_truc(L, flag):
    """Kiểm tra 4 lỗi cấu trúc Bài 3 trên từng (clip, frame) rồi gộp thành đoạn:
    - trung_point_id : Point ID lặp trong cùng group
    - thieu_skeleton : skeleton thiếu hẳn (không có dòng nào trong frame)
    - occ_va_out     : điểm vừa occluded=1 vừa outside=1
    - dao_trai_phai  : trái/phải theo ảnh bị đảo ở mắt (14–21 vs 22–29) hoặc lông mày (0–4 vs 5–9)
    """
    tat_ca_skeleton = set(SKELETON.keys())

    for clip, rows in L["frames"].items():
        trung_pid = {}
        thieu_sk = {}
        occ_out = {}
        dao_tp = {}

        for r in rows:
            f = int(r["frame"])
            pts = L["diem"].get((clip, f), [])

            # 1) Point ID lặp trong cùng group
            theo_group = defaultdict(list)
            for p in pts:
                theo_group[p["group"]].append(int(p["point_id"]))
            lap = {}
            for g, pids in theo_group.items():
                dups = sorted(pid for pid, cnt in Counter(pids).items() if cnt > 1)
                if dups:
                    lap[g] = dups
            if lap:
                trung_pid[f] = lap

            # 2) Skeleton thiếu hẳn (không có dòng nào; điểm outside=1 vẫn có dòng nên không bị cờ)
            if not pts:
                thieu_sk[f] = sorted(tat_ca_skeleton)
            else:
                co_sk = {p["skeleton"] for p in pts}
                thieu = sorted(tat_ca_skeleton - co_sk)
                if thieu:
                    thieu_sk[f] = thieu

            # 3) Điểm vừa occluded=1 vừa outside=1
            oo = sorted({int(p["point_id"]) for p in pts if p["occluded"] == "1" and p["outside"] == "1"})
            if oo:
                occ_out[f] = oo

            # 4) Trái/phải theo ảnh: mattrai < matphai, longmaytrai < longmayphai
            d = _diem(L, clip, f)
            dao = _dao_trai_phai_trong_frame(d)
            if dao:
                dao_tp[f] = dao

        for s, t in _gop(trung_pid.keys()):
            pids = sorted({pid for f in range(s, t + 1) if f in trung_pid
                           for ds in trung_pid[f].values() for pid in ds})
            flag("dms", clip, f"{s}-{t}", "trung_point_id", "cao", "Bài 3",
                 f"Point ID lặp trong group: {pids}")

        for s, t in _gop(thieu_sk.keys()):
            sks = sorted({sk for f in range(s, t + 1) if f in thieu_sk for sk in thieu_sk[f]})
            flag("dms", clip, f"{s}-{t}", "thieu_skeleton", "cao", "Bài 3",
                 f"thiếu hẳn skeleton: {', '.join(sks)}")

        for s, t in _gop(occ_out.keys()):
            pids = sorted({pid for f in range(s, t + 1) if f in occ_out for pid in occ_out[f]})
            flag("dms", clip, f"{s}-{t}", "occ_va_out", "cao", "Bài 3",
                 f"điểm {pids} vừa occluded=1 vừa outside=1")

        for s, t in _gop(dao_tp.keys()):
            mau = "; ".join(dao_tp[s])
            flag("dms", clip, f"{s}-{t}", "dao_trai_phai", "cao", "Bài 3",
                 f"đảo trái/phải theo ảnh tại {mau}")


# =====================================================================
# TODO-7 · Bài 4 (Human Pose 17 điểm, L = trái ảnh = số lẻ)
# =====================================================================
def todo7_bai4_pose(L, flag):
    """Kiểm tra 4 lỗi pose Bài 4 cho từng box person:
    - thieu_pose       : person không có skeleton pose nào
    - pose_occ_out     : điểm vừa occluded=1 vừa outside=1
    - pose_thieu_scope : < 6 điểm Visible (khi còn mốc đầu 1–5) nhưng không gắn UNCERTAIN_SCOPE
    - pose_dao_lr      : L/R theo ảnh bị đảo ở vai (7 vs 6) hoặc hông (13 vs 12); không kiểm cổ tay
    """
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            pid = a["id"]
            pts = L["pose"].get(pid, {})

            # 1) Person không có skeleton nào
            if not pts:
                flag("oms", img, f"ann={pid}", "thieu_pose", "cao", "Bài 4",
                     "person không có skeleton pose")
                continue

            # 2) Điểm vừa occluded=1 vừa outside=1
            oo = sorted(pt for pt, r in pts.items() if r["occluded"] == "1" and r["outside"] == "1")
            if oo:
                flag("oms", img, f"ann={pid}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm pose {oo} vừa occluded=1 vừa outside=1")

            # 3) < 6 điểm Visible (còn mốc đầu 1–5) mà scope khác UNCERTAIN_SCOPE
            so_vis = sum(1 for r in pts.values() if _la_visible_pose(r))
            co_moc_dau = any(
                pt in pts and pts[pt]["outside"] == "0" and pts[pt]["x"] != ""
                for pt in MOC_DAU
            )
            co_uncertain = any(r.get("scope", "").strip() == "UNCERTAIN_SCOPE" for r in pts.values())
            if so_vis < NGUONG_POSE_VISIBLE and co_moc_dau and not co_uncertain:
                flag("oms", img, f"ann={pid}", "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {so_vis}/17 điểm Visible (còn mốc đầu 1–5) nhưng chưa gắn UNCERTAIN_SCOPE")

            # 4) Đảo L/R theo ảnh ở vai (7 < 6) và hông (13 < 12) — không kiểm cổ tay vì khoanh tay hợp lệ
            dao = []
            for r_id, l_id, ten_cap in ((6, 7, "vai"), (12, 13, "hông")):
                rr, rl = pts.get(r_id), pts.get(l_id)
                if rr and rl and rr["x"] != "" and rl["x"] != "" and rr["outside"] == "0" and rl["outside"] == "0":
                    xr, xl = float(rr["x"]), float(rl["x"])
                    if xl >= xr:
                        dao.append(f"{ten_cap} x({l_id})={xl:.1f} >= x({r_id})={xr:.1f}")
            if dao:
                flag("oms", img, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                     "đảo L/R theo ảnh (L là số lẻ bên trái ảnh): " + "; ".join(dao))


# =====================================================================
# TUỲ CHỌN (+) · Vị trí Bài 3 (diem_ngoai_hop, nhay_diem, thu_tu_doc)
# =====================================================================
def tuychon_bai3_vi_tri(L, flag):
    """Kiểm tra vị trí hình học Bài 3:
    - diem_ngoai_hop : điểm có toạ độ (không Outside) nằm ngoài hộp mặt (face_x1..face_y2)
    - nhay_diem      : skeleton nhảy > 10% bề rộng mặt giữa 2 frame liên tiếp (dùng trung vị dịch
                       chuyển các điểm trong skeleton để phân biệt với lỗi 1 điểm đơn lẻ ngoài hộp,
                       và bỏ qua ranh giới chuyển trạng thái dao_trai_phai / frame hồi về bình thường)
    - thu_tu_doc     : thứ tự dọc mắt < mũi < miệng (mức thấp; ngoại trừ mắt >= mũi khi head=up
                       do góc camera táp-lô nhìn ngửa lên là hợp lệ)
    """
    for clip, rows in L["frames"].items():
        # Tiền xử lý từng frame theo thứ tự thời gian
        frames_info = []
        for r in rows:
            f = int(r["frame"])
            x1, y1 = float(r["face_x1"]), float(r["face_y1"])
            x2, y2 = float(r["face_x2"]), float(r["face_y2"])
            d = _diem(L, clip, f)
            co_dao = bool(_dao_trai_phai_trong_frame(d))
            frames_info.append((f, r, (x1, y1, x2, y2), d, co_dao))

        ngoai_hop = {}
        nhay = {}
        nhay_theo_sk = defaultdict(set)  # skel -> set index frame vừa bị nhảy đơn lẻ
        thu_tu = {}

        for idx, (f, r, (x1, y1, x2, y2), d, co_dao) in enumerate(frames_info):
            w = x2 - x1

            # 1) Điểm nằm ngoài hộp mặt
            ngoai = sorted(
                pid for pid, (x, y) in d.items()
                if x < x1 or x > x2 or y < y1 or y > y2
            )
            if ngoai:
                ngoai_hop[f] = ngoai

            # 2) Skeleton nhảy > 10% bề rộng mặt so với frame liền trước
            if idx > 0 and w > 0:
                f_prev, _, _, d_prev, co_dao_prev = frames_info[idx - 1]
                if f == f_prev + 1 and not co_dao and not co_dao_prev:
                    sk_nhay = []
                    for sk, ids in SKELETON.items():
                        chung = [p for p in ids if p in d and p in d_prev]
                        if len(chung) < 2:
                            continue
                        kc_pts = [math.hypot(d[p][0] - d_prev[p][0], d[p][1] - d_prev[p][1]) for p in chung]
                        ty_le = statistics.median(kc_pts) / w
                        if ty_le <= NGUONG_NHAY_TY_LE:
                            continue
                        # Nếu frame trước vừa nhảy spike và frame hiện tại chỉ quay về vị trí frame idx-2 -> bỏ qua frame hồi về
                        if (idx - 1) in nhay_theo_sk[sk] and idx >= 2:
                            f_pp, _, _, d_pp, _ = frames_info[idx - 2]
                            if f_pp == f_prev - 1:
                                chung_pp = [p for p in ids if p in d and p in d_pp]
                                if len(chung_pp) >= 2:
                                    kc_pp = [math.hypot(d[p][0] - d_pp[p][0], d[p][1] - d_pp[p][1]) for p in chung_pp]
                                    if statistics.median(kc_pp) / w <= NGUONG_NHAY_TY_LE:
                                        continue
                        sk_nhay.append(f"{sk} ({ty_le:.1%} w)")
                        nhay_theo_sk[sk].add(idx)
                    if sk_nhay:
                        nhay[f] = sk_nhay

            # 3) Thứ tự dọc: mắt < mũi < miệng (y tăng dần từ trên xuống dưới)
            def mean_y(ids):
                ys = [d[i][1] for i in ids if i in d]
                return statistics.mean(ys) if ys else None

            y_mat = mean_y(SKELETON["mattrai"] + SKELETON["matphai"])
            y_mui = mean_y(SKELETON["songmui"])
            y_mieng = mean_y(SKELETON["moingoai"])
            sai_doc = []
            # Khi head=up với camera táp-lô, mắt thấp hơn mũi (y_mat >= y_mui) là hợp lệ
            if y_mat is not None and y_mui is not None and y_mat >= y_mui and r.get("head") != "up":
                sai_doc.append(f"mắt({y_mat:.1f}) >= mũi({y_mui:.1f})")
            if y_mui is not None and y_mieng is not None and y_mui >= y_mieng:
                sai_doc.append(f"mũi({y_mui:.1f}) >= miệng({y_mieng:.1f})")
            if y_mat is not None and y_mieng is not None and y_mat >= y_mieng:
                sai_doc.append(f"mắt({y_mat:.1f}) >= miệng({y_mieng:.1f})")
            if sai_doc:
                thu_tu[f] = sai_doc

        for s, t in _gop(ngoai_hop.keys()):
            pids = sorted({pid for f in range(s, t + 1) if f in ngoai_hop for pid in ngoai_hop[f]})
            flag("dms", clip, f"{s}-{t}", "diem_ngoai_hop", "tb", "Bài 3",
                 f"điểm {pids} nằm ngoài hộp mặt")

        for s, t in _gop(nhay.keys()):
            mau = ", ".join(nhay[s])
            flag("dms", clip, f"{s}-{t}", "nhay_diem", "tb", "Bài 3",
                 f"skeleton nhảy > 10% bề rộng mặt: {mau}")

        for s, t in _gop(thu_tu.keys()):
            mau = "; ".join(thu_tu[s])
            flag("dms", clip, f"{s}-{t}", "thu_tu_doc", "thap", "Bài 3",
                 f"thứ tự dọc bất thường (mức thấp, cần mở ảnh kiểm tra): {mau}")
