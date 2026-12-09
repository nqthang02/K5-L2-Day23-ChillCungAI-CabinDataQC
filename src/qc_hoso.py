"""qc_hoso.py — TV1 · phần hồ sơ (Ô 1, Ô 2, Ô 3) của script QC Day 23.

Gồm:
  hoso_danh_tinh               thay hoso_danh_tinh_co_ban: tên Ho_Ten, GPS có toạ độ (bỏ "GPS tắt")
  todo1_hoso_phieu             TODO-1: thieu_phieu, phieu_khong_ton_tai, phieu_sai_nguoi, phieu_khong_hop_le
  todo2_hoso_chia_tap_ma_tran  TODO-2: synth_trong_test, ro_ri_nguoi, o_thieu
  tuychon_danh_tinh_nang_cao   (+) danh_tinh_ten_nang_cao, danh_tinh_gps_nang_cao, danh_tinh_bien_so

Quy ước cờ hồ sơ (docs/ma-quy-tac.md): doi_tuong = tên file / person_id / "ma_tran",
vi_tri = tên cột liên quan (file | ghi_chu | consent_id | split) hoặc "<phu_kien>|<light>".
"""
import re
from collections import Counter, defaultdict

import qc_chung

NGUON_THAT = "real"            # manifest.source: real | synth
O_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

# ---------------------------------------------------------------------
# Mẫu danh tính
# ---------------------------------------------------------------------
# Ho_Ten viết hoa chữ đầu, nối bằng "_" (Le_Thi_Hoa_dms02.mp4, Nguyen_Van_An_ngap.mp4)
TEN_HOA = re.compile(r"(?<![A-Za-z])[A-Z][a-z]+(?:_[A-Z][a-z]+){1,3}(?![a-z])")
# Họ phổ biến viết thường, nối bằng "." hoặc "_" hoặc "-" (tran.thi.binh_dms03.mp4)
HO_PHO_BIEN = ("nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly|"
               "dinh|trinh|truong|mai|cao|lam|luong|ta|ha|quach|doan|kieu|chu|tong")
TEN_THUONG = re.compile(rf"(?<![a-z0-9])(?:{HO_PHO_BIEN})[._-][a-z]+(?:[._-][a-z]+)*?[._-][a-z]+(?=[._-]|$)")
# Cặp toạ độ thập phân: 21.0285,105.8542 | 21.0131, 105.7768 | -33.86 151.21
TOA_DO = re.compile(r"(?<![\d.])-?\d{1,2}\.\d{3,}\s*[,; ]\s*-?\d{1,3}\.\d{3,}(?![\d.])")
CHU_GPS = re.compile(r"gps", re.I)
# Biển số VN: 30A-512.34, 51G-123.45, 29LD-1234, 30A12345
BIEN_SO = re.compile(r"(?<![A-Za-z0-9])\d{2}[A-Z]{1,2}\d?\s*-?\s*\d{3}\.?\d{2}(?![\d])")


def _o_chua(r, rx):
    """Trả về các cột (file, ghi_chu) có khớp mẫu rx."""
    return [c for c in ("file", "ghi_chu") if rx.search(r.get(c) or "")]


def hoso_danh_tinh(L, flag=None):
    """Bản thay cho hoso_danh_tinh_co_ban (bắt buộc, Ô 2).
    - Tên dạng Ho_Ten -> danh_tinh_ten (vi_tri = cột có tên).
    - Ghi chú có chữ GPS **và** có toạ độ -> danh_tinh_gps. "GPS tắt" không có toạ độ thì không cờ.
    """
    if flag is None:
        flag = qc_chung.flag
    for r in L["manifest"]:
        for cot in _o_chua(r, TEN_HOA):
            flag("hoso", r["file"], cot, "danh_tinh_ten", "cao", "Ô 2",
                 f"tên thật dạng Ho_Ten trong cột {cot}: đổi tên theo person_id")
        for cot in ("file", "ghi_chu"):
            v = r.get(cot) or ""
            if CHU_GPS.search(v) and TOA_DO.search(v):
                flag("hoso", r["file"], cot, "danh_tinh_gps", "cao", "Ô 2",
                     f"toạ độ GPS trong cột {cot}: xoá metadata vị trí")


def tuychon_danh_tinh_nang_cao(L, flag=None):
    """(+) Danh tính nâng cao: tên chữ thường, toạ độ không có chữ GPS, biển số.
    Không trùng với hoso_danh_tinh: chỉ cờ ca mà bản bắt buộc không bắt."""
    if flag is None:
        flag = qc_chung.flag
    for r in L["manifest"]:
        for cot in _o_chua(r, TEN_THUONG):
            if cot not in _o_chua(r, TEN_HOA):
                flag("hoso", r["file"], cot, "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                     f"tên người chữ thường trong cột {cot}: đổi tên theo person_id")
        for cot in ("file", "ghi_chu"):
            v = r.get(cot) or ""
            if TOA_DO.search(v) and not CHU_GPS.search(v):
                flag("hoso", r["file"], cot, "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                     f"toạ độ không ghi chữ GPS trong cột {cot}: xoá vị trí")
        for cot in _o_chua(r, BIEN_SO):
            flag("hoso", r["file"], cot, "danh_tinh_bien_so", "cao", "Ô 2",
                 f"biển số xe trong cột {cot}: xoá hoặc che")


# ---------------------------------------------------------------------
# TODO-1 · phiếu đồng ý
# ---------------------------------------------------------------------
def kiem_mot_phieu(p):
    """Trả về list lý do phiếu không hợp lệ (rỗng nếu hợp lệ)."""
    ly_do = [f"thiếu tick {o}" for o in O_TICK if (p.get(o) or "").strip() != "1"]
    if (p.get("nguoi_tick") or "").strip() != "nguoi_tham_gia":
        ly_do.append(f"nguoi_tick={p.get('nguoi_tick') or 'trống'} (không tự nguyện)")
    if (p.get("trang_thai") or "").strip() == "da_rut":
        ly_do.append(f"đã rút {p.get('ngay_rut') or ''}".strip())
    return ly_do


def todo1_hoso_phieu(L, flag=None):
    """TODO-1 (Ô 2). Chỉ clip source=real cần phiếu; mỗi file một cờ, doi_tuong = tên file."""
    if flag is None:
        flag = qc_chung.flag
    for r in L["manifest"]:
        if r["source"] != NGUON_THAT:
            continue                                   # synthetic: không có người thật -> không cần phiếu
        cid = (r["consent_id"] or "").strip()
        if not cid:
            ghi = f" (ghi chú: {r['ghi_chu']})" if r.get("ghi_chu") else ""
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật của {r['person_id']} không có consent_id{ghi}")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"clip của {r['person_id']} nhưng phiếu {cid} thuộc {p['person_id']}")
            continue
        ly_do = kiem_mot_phieu(p)
        if ly_do:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid} ({p['person_id']}): " + "; ".join(ly_do))


# ---------------------------------------------------------------------
# TODO-2 · chia tập + ma trận phủ
# ---------------------------------------------------------------------
def todo2_hoso_chia_tap_ma_tran(L, flag=None):
    """TODO-2 (Ô 1, Ô 3)."""
    if flag is None:
        flag = qc_chung.flag
    nguon = {r["file"]: r["source"] for r in L["manifest"]}
    nguoi_cua = {r["file"]: r["person_id"] for r in L["manifest"]}

    # a1) synthetic không được nằm ở test
    for f, split in L["chia_tap"].items():
        if split == "test" and nguon.get(f) not in (None, NGUON_THAT):
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3",
                 "dữ liệu synthetic nằm trong tập test (test chỉ dữ liệu thật)")

    # a2) một người có clip thật ở cả train và test
    tap = defaultdict(lambda: defaultdict(list))       # person -> split -> [file]
    for f, split in L["chia_tap"].items():
        if nguon.get(f) == NGUON_THAT and nguoi_cua.get(f):
            tap[nguoi_cua[f]][split].append(f)
    for pid in sorted(tap):
        if tap[pid].get("train") and tap[pid].get("test"):
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid}: train {len(tap[pid]['train'])} clip, test {sorted(tap[pid]['test'])}")

    # b) ma trận phủ theo (phu_kien, light), chỉ clip thật
    mt = L["muc_tieu"]
    muc = int(mt["muc_tieu_moi_o"])
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] != NGUON_THAT:
            continue
        pk = (L["nguoi"].get(r["person_id"]) or {}).get("phu_kien")
        if pk:
            dem[(pk, r["light"])] += 1
    hang = mt.get("hang") or sorted({k[0] for k in dem})
    cot = mt.get("cot") or sorted({k[1] for k in dem})
    for pk in hang:
        for li in cot:
            n = dem[(pk, li)]
            if n < muc:
                flag("hoso", "ma_tran", f"{pk}|{li}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {li}: {n} clip thật < mục tiêu {muc}, cần thêm {muc - n}")
