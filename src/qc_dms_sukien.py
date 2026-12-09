"""qc_dms_sukien.py — phần DMS của TV2: TODO-3, TODO-4 và tuỳ chọn MAR/kịch bản.

Mỗi hàm nhận L (từ nap_lo) và hàm flag của kiem_cabin.py, để mọi cờ ghi vào cùng một report.
Quy tắc lấy từ docstring TODO trong kiem_cabin.py và bảng mã docs/ma-quy-tac.md.
"""
import re
import statistics
from collections import Counter, defaultdict

from cabin_chuan import GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, ear_mat, mar, runs

# Nhãn frame tương ứng với từng sự kiện
NHAN_SU_KIEN = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}


def _su_kien(L, clip):
    """Mọi sự kiện đọc được, đã chuẩn hoá (start <= end): dùng để tính độ phủ, vì sự kiện
    gõ đảo end/start vẫn là sự kiện có thật (lỗi đó do checker end_nho_hon_start báo)."""
    out = []
    for e in L["events"].get(clip, []):
        try:
            s, t = int(e["start"]), int(e["end"])
        except ValueError:
            continue
        if e["event"] in SU_KIEN:
            out.append((e["event"], min(s, t), max(s, t), e["row"], t < s))
    return out


def _su_kien_hop_le(L, clip):
    """Sự kiện không bị checker cơ bản báo: end >= start và đủ SO_FRAME_TOI_THIEU."""
    return [(ten, s, t, row) for ten, s, t, row, dao in _su_kien(L, clip)
            if not dao and t - s + 1 >= SO_FRAME_TOI_THIEU[ten]]


def _diem(L, clip, frame):
    """point_id -> (x, y) cho điểm có toạ độ và không Outside (giống diem_dung_duoc)."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"].get((clip, frame), []) if p["x"] != "" and p["outside"] == "0"}


# =====================================================================
# TODO-3 · sự kiện <-> nhãn frame
# =====================================================================
def todo3_dms_su_kien_vs_frame(L, flag):
    for clip, rows in L["frames"].items():
        so_frame = {int(r["frame"]): r for r in rows}
        evs = _su_kien_hop_le(L, clip)      # a), d): bỏ sự kiện đã bị checker cơ bản báo
        evs_phu = _su_kien(L, clip)         # b): mọi sự kiện, kể cả gõ đảo

        # a) sự kiện -> frame
        for ten, s, t, row in evs:
            cot, gt = NHAN_SU_KIEN[ten]
            nhan = [so_frame[f][cot] for f in range(s, t + 1) if f in so_frame]
            if not nhan:
                continue
            if ten == "eyes_closed":
                mo = sum(v == "open" for v in nhan)
                if mo:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: eyes_closed có {mo}/{len(nhan)} frame eye=open")
            else:
                dung = sum(v == gt for v in nhan)
                if dung * 2 < len(nhan):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: {ten} chỉ {dung}/{len(nhan)} frame {cot}={gt}")

        # b) frame -> sự kiện: đoạn nhãn dài mà không có sự kiện cùng loại phủ >= 1/2
        for ten, (cot, gt) in NHAN_SU_KIEN.items():
            for s, t in runs([r[cot] == gt for r in rows]):
                fs, ft = int(rows[s]["frame"]), int(rows[t]["frame"])
                dai = ft - fs + 1
                if dai < SO_FRAME_TOI_THIEU[ten]:
                    continue
                phu = sum(max(0, min(ft, et) - max(fs, es) + 1) for en, es, et, _, _ in evs_phu if en == ten)
                if phu * 2 < dai:
                    flag("dms", clip, f"{fs}-{ft}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gt} liên tục {dai} frame, sự kiện {ten} chỉ phủ {phu}")

        # c) nhãn frame rỗng hoặc ngoài tập giá trị
        for cot, hop_le in GIA_TRI.items():
            sai = [int(r["frame"]) for r in rows if r.get(cot, "") not in hop_le]
            for a, b in _gop(sai):
                vd = Counter(so_frame[f].get(cot, "") for f in range(a, b + 1) if f in so_frame)
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "tb", "DMS",
                     f"{cot} ngoài GIA_TRI: {dict(vd)}")

        # d) hai sự kiện cùng loại chồng nhau
        for ten in SU_KIEN:
            cung = sorted((s, t, row) for en, s, t, row in evs if en == ten)
            for i in range(len(cung)):
                for j in range(i + 1, len(cung)):
                    s1, t1, r1 = cung[i]
                    s2, t2, r2 = cung[j]
                    if s2 <= t1:
                        flag("dms", clip, f"{s1}-{max(t1, t2)}", "chong_lan", "tb", "DMS",
                             f"{ten} dòng {r1} ({s1}-{t1}) chồng dòng {r2} ({s2}-{t2})")


def _gop(frames):
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out


# =====================================================================
# TODO-4 · EAR theo từng clip
# =====================================================================
TI_LE_EAR = 0.45
DOAN_EAR_TOI_THIEU = 5


def todo4_dms_ear(L, flag):
    for clip, rows in L["frames"].items():
        ear = {m: [] for m in ("mattrai", "matphai")}
        for r in rows:
            d = _diem(L, clip, int(r["frame"]))
            for m in ear:
                ear[m].append(ear_mat(d, m))

        doan = []
        chi_tiet = {}
        for m, ds in ear.items():
            mo = [v for v, r in zip(ds, rows) if r["eye"] == "open" and v is not None]
            if not mo:
                continue
            muc_mo = statistics.median(mo)
            nguong = TI_LE_EAR * muc_mo
            thap = [r["eye"] == "open" and v is not None and v < nguong for v, r in zip(ds, rows)]
            for s, t in runs(thap):
                if t - s + 1 >= DOAN_EAR_TOI_THIEU:
                    fs, ft = int(rows[s]["frame"]), int(rows[t]["frame"])
                    doan.append([fs, ft])
                    tb = statistics.mean(ds[s:t + 1])
                    chi_tiet.setdefault((fs, ft), []).append(f"{m} EAR~{tb:.2f} < {nguong:.2f} (mở {muc_mo:.2f})")

        # gộp đoạn của hai mắt chồng nhau thành một cờ
        for fs, ft in _gop_doan(doan):
            ghi = [x for (a, b), xs in chi_tiet.items() if a <= ft and fs <= b for x in xs]
            flag("dms", clip, f"{fs}-{ft}", "ear_vs_nhan", "tb", "DMS × Bài 3",
                 "eye=open nhưng " + "; ".join(ghi) + " -> nhãn sai hay điểm sai? mở video")


def _gop_doan(doan):
    out = []
    for s, t in sorted(doan):
        if out and s <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], t)
        else:
            out.append([s, t])
    return out


# =====================================================================
# TUỲ CHỌN (+) · MAR và kịch bản
# =====================================================================
MAR_CAO = 0.5            # môi trong mở cao (hiệu chỉnh trên lô luyện, xem chú thích trong báo cáo)
DOAN_MAR_TOI_THIEU = 10


def tuychon_dms_mar_kich_ban(L, flag):
    # MAR cao >= 10 frame mà mouth không phải yawn (bỏ qua mouth=occluded: khẩu trang)
    for clip, rows in L["frames"].items():
        ds = [mar(_diem(L, clip, int(r["frame"]))) for r in rows]
        cao = [v is not None and v >= MAR_CAO and r["mouth"] not in ("yawn", "occluded")
               for v, r in zip(ds, rows)]
        for s, t in runs(cao):
            if t - s + 1 >= DOAN_MAR_TOI_THIEU:
                fs, ft = int(rows[s]["frame"]), int(rows[t]["frame"])
                nhan = Counter(r["mouth"] for r in rows[s:t + 1])
                flag("dms", clip, f"{fs}-{ft}", "mar_vs_nhan", "thap", "DMS × Bài 3",
                     f"MAR ~{statistics.mean(ds[s:t + 1]):.2f} >= {MAR_CAO} nhưng mouth={dict(nhan)}")

    # Số sự kiện theo kịch bản
    for r in L["manifest"]:
        clip = r["file"].rsplit(".", 1)[0]
        kb = L["kich_ban"].get(r["scenario"])
        if clip not in L["frames"] or not kb:
            continue
        ky_vong = Counter({k: int(v) for k, v in re.findall(r"(\w+)\s*=\s*(\d+)", kb["su_kien_ky_vong"])})
        # Kịch bản lệch = người diễn làm khác số lần kịch bản, nên cả sự kiện hợp lệ LẪN nhãn frame
        # đều khác kỳ vọng. Nếu nhãn frame khớp kịch bản mà sự kiện lệch, đó là lỗi gán sự kiện
        # (TODO-3 / checker cơ bản đã báo), không phải lệch kịch bản.
        rows = L["frames"][clip]
        su_kien = Counter(ten for ten, *_ in _su_kien_hop_le(L, clip))
        nhan = Counter({ten: sum(t - s + 1 >= SO_FRAME_TOI_THIEU[ten]
                                 for s, t in runs([x[cot] == gt for x in rows]))
                        for ten, (cot, gt) in NHAN_SU_KIEN.items()})
        lech = {k: (ky_vong[k], su_kien[k], nhan[k]) for k in SU_KIEN
                if ky_vong[k] != su_kien[k] and ky_vong[k] != nhan[k]}
        if lech:
            flag("dms", clip, "", "lech_kich_ban", "tb", "DMS",
                 f"{r['scenario']}: " + ", ".join(f"{k} kỳ vọng {a}, sự kiện {b}, đoạn nhãn {c}"
                                                   for k, (a, b, c) in sorted(lech.items())))
