"""TV2 · thử quy tắc DMS (qc_dms_sukien) trên 5 ca SAI cố ý và 5 ca ĐÚNG cho mỗi nhóm quy tắc.

Chạy: python -m unittest tests/test_qc_dms_sukien.py -v

Dữ liệu dựng tay, mỗi ca là một clip riêng để thấy rõ cờ nào do ca nào sinh ra.
Mắt: khoé cách nhau 30 px, hai cặp đứng cách nhau h px -> EAR = h / 30 (mở h=9 -> 0,30).
Miệng: khoé 42/46 cách nhau 40 px, 44/48 cách nhau m px -> MAR = m / 40.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import qc_dms_sukien as dms

N = 60  # số frame mỗi clip thử


def mat(id0, x0, h):
    """8 điểm một mắt: khoé id0 và id0+4, cặp đứng (id0+1, id0+7), (id0+3, id0+5) cách nhau h."""
    return {id0: (x0, 0), id0 + 4: (x0 + 30, 0),
            id0 + 1: (x0 + 8, -h / 2), id0 + 7: (x0 + 8, h / 2),
            id0 + 3: (x0 + 22, -h / 2), id0 + 5: (x0 + 22, h / 2),
            id0 + 2: (x0 + 15, -h / 2), id0 + 6: (x0 + 15, h / 2)}


def mieng(m):
    return {42: (0, 50), 46: (40, 50), 44: (20, 50 - m / 2), 48: (20, 50 + m / 2)}


def diem_frame(h_trai=9.0, h_phai=9.0, m=2.0, bo=()):
    d = {**mat(14, 0, h_trai), **mat(22, 60, h_phai), **mieng(m)}
    return [dict(point_id=str(p), x=str(x), y=str(y), occluded="0", outside="0")
            for p, (x, y) in d.items() if p not in bo]


class Clip:
    """Dựng một clip: nhãn frame mặc định (open, closed, front, road) và điểm mặt mở bình thường."""

    def __init__(self, ten, n=N, h_mo=9.0):
        self.ten = ten
        self.rows = [dict(clip=ten, frame=str(f), eye="open", mouth="closed", head="front", gaze="road")
                     for f in range(n)]
        self.diem = {f: dict(h_trai=h_mo, h_phai=h_mo, m=2.0, bo=()) for f in range(n)}
        self.events = []

    def nhan(self, cot, gt, a, b):
        for f in range(a, b + 1):
            self.rows[f][cot] = gt
        return self

    def dat(self, a, b, **kw):
        for f in range(a, b + 1):
            self.diem[f].update(kw)
        return self

    def su_kien(self, ten, s, t):
        self.events.append(dict(row=str(len(self.events) + 2), clip=self.ten, event=ten, start=str(s), end=str(t)))
        return self


def lo(*clips, manifest=(), kich_ban=None):
    return {"frames": {c.ten: c.rows for c in clips},
            "events": {c.ten: c.events for c in clips},
            "diem": {(c.ten, f): diem_frame(**kw) for c in clips for f, kw in c.diem.items()},
            "manifest": list(manifest), "kich_ban": kich_ban or {}}


def chay(fn, L):
    co = []
    fn(L, lambda *a: co.append(dict(zip(("phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"), a))))
    return co


def tom_tat(co):
    return sorted((c["doi_tuong"], c["vi_tri"], c["quy_tac"]) for c in co)


# =====================================================================
class Todo3SuKienVsFrame(unittest.TestCase):
    def test_5_ca_sai(self):
        L = lo(
            Clip("s1_ngap_lech", n=100).nhan("mouth", "yawn", 0, 39).su_kien("yawn", 50, 89),  # sự kiện đặt lệch 50 frame
            Clip("s2_nham_co_mo").nhan("eye", "closed", 10, 29).nhan("eye", "open", 20, 24)
                                 .su_kien("eyes_closed", 10, 29),                               # sự kiện có frame open
            Clip("s3_thieu_su_kien").nhan("eye", "closed", 10, 29),                           # nhắm 20 frame, không sự kiện
            Clip("s4_nhan_la").nhan("eye", "blink", 30, 33),                                  # giá trị ngoài GIA_TRI
            Clip("s5_chong").nhan("gaze", "phone", 0, 59).su_kien("phone", 0, 35).su_kien("phone", 30, 59),
        )
        self.assertEqual(tom_tat(chay(dms.todo3_dms_su_kien_vs_frame, L)), [
            ("s1_ngap_lech", "0-39", "frame_thieu_su_kien"),   # đoạn ngáp thật không có sự kiện phủ
            ("s1_ngap_lech", "50-89", "su_kien_vs_frame"),     # sự kiện không có frame yawn nào
            ("s2_nham_co_mo", "10-29", "su_kien_vs_frame"),
            ("s3_thieu_su_kien", "10-29", "frame_thieu_su_kien"),
            ("s4_nhan_la", "30-33", "gia_tri_khong_hop_le"),
            ("s5_chong", "0-59", "chong_lan"),
        ])

    def test_5_ca_dung(self):
        L = lo(
            Clip("d1_ngap_khop").nhan("mouth", "yawn", 10, 49).su_kien("yawn", 10, 49),
            Clip("d2_nham_khop").nhan("eye", "closed", 20, 39).su_kien("eyes_closed", 20, 39),
            Clip("d3_chop_mat").nhan("eye", "closed", 30, 39),                     # 10 frame < 16: chớp mắt
            Clip("d4_go_dao").nhan("gaze", "phone", 10, 49).su_kien("phone", 49, 10),  # end<start: checker cơ bản báo
            Clip("d5_noi_tiep").nhan("gaze", "phone", 0, 59).su_kien("phone", 0, 29).su_kien("phone", 30, 59),
        )
        self.assertEqual(chay(dms.todo3_dms_su_kien_vs_frame, L), [])


class Todo4Ear(unittest.TestCase):
    def test_5_ca_sai(self):
        L = lo(
            Clip("s1_ca_hai_mat").dat(20, 27, h_trai=1.5, h_phai=1.5),          # nhãn open, mắt nhắm thật
            Clip("s2_mat_trai_loa").dat(10, 15, h_trai=1.0),                    # chỉ mắt trái: nghi lóa kính
            Clip("s3_dung_5_frame").dat(40, 44, h_trai=1.5, h_phai=1.5),        # biên: đúng 5 frame
            Clip("s4_deo_kinh", h_mo=6.0).dat(30, 39, h_trai=1.5, h_phai=1.5),  # mức mở 0,20 vẫn bắt được
            Clip("s5_mat_phai").dat(0, 6, h_phai=1.0),
        )
        self.assertEqual(tom_tat(chay(dms.todo4_dms_ear, L)), [
            ("s1_ca_hai_mat", "20-27", "ear_vs_nhan"),
            ("s2_mat_trai_loa", "10-15", "ear_vs_nhan"),
            ("s3_dung_5_frame", "40-44", "ear_vs_nhan"),
            ("s4_deo_kinh", "30-39", "ear_vs_nhan"),
            ("s5_mat_phai", "0-6", "ear_vs_nhan"),
        ])

    def test_5_ca_dung(self):
        L = lo(
            Clip("d1_deo_kinh", h_mo=6.0),                                     # EAR mở 0,20: ngưỡng chung 0,2 sẽ cờ nhầm
            Clip("d2_chop_4_frame").dat(20, 23, h_trai=1.0, h_phai=1.0),       # < 5 frame
            Clip("d3_nhan_closed").nhan("eye", "closed", 10, 29).dat(10, 29, h_trai=1.0, h_phai=1.0),
            Clip("d4_nheo_mat").dat(10, 40, h_trai=5.4, h_phai=5.4),          # 60% mức mở, trên ngưỡng 45%
            Clip("d5_mat_bi_che").dat(10, 30, bo=tuple(range(14, 30))),        # thiếu điểm mắt: không tính EAR
        )
        self.assertEqual(chay(dms.todo4_dms_ear, L), [])

    def test_doi_chung_nguong_chung_0_2(self):
        """Đối chứng: ngưỡng chung 0,2 cờ nhầm clip đeo kính (EAR mở ~0,20 ở mọi frame)."""
        L = lo(Clip("d1_deo_kinh", h_mo=5.9))
        from cabin_chuan import ear_mat
        thap = [f for (c, f), ds in L["diem"].items()
                if ear_mat({int(p["point_id"]): (float(p["x"]), float(p["y"])) for p in ds}, "mattrai") < 0.2]
        self.assertEqual(len(thap), N)
        self.assertEqual(chay(dms.todo4_dms_ear, L), [])


class TuyChonMarKichBan(unittest.TestCase):
    KB = {"DMS-01": dict(scenario="DMS-01", su_kien_ky_vong="yawn=2"),
          "DMS-02": dict(scenario="DMS-02", su_kien_ky_vong="phone=1")}

    def test_5_ca_sai(self):
        L = lo(
            Clip("s1_mar_closed").dat(10, 21, m=36),                                  # MAR 0,9, nhãn closed 12 frame
            Clip("s2_mar_talk").nhan("mouth", "talk", 20, 34).dat(20, 34, m=36),      # ngáp mà ghi talk
            Clip("s3_mar_10_frame").dat(40, 49, m=30),                                # biên: đúng 10 frame
            Clip("s4_kb_ngap").nhan("mouth", "yawn", 10, 49).su_kien("yawn", 10, 49).dat(10, 49, m=36),
            Clip("s5_kb_phone"),
            manifest=[dict(file="s4_kb_ngap.mp4", scenario="DMS-01"), dict(file="s5_kb_phone.mp4", scenario="DMS-02")],
            kich_ban=self.KB)
        self.assertEqual(tom_tat(chay(dms.tuychon_dms_mar_kich_ban, L)), [
            ("s1_mar_closed", "10-21", "mar_vs_nhan"),
            ("s2_mar_talk", "20-34", "mar_vs_nhan"),
            ("s3_mar_10_frame", "40-49", "mar_vs_nhan"),
            ("s4_kb_ngap", "", "lech_kich_ban"),       # kỳ vọng yawn=2, chỉ diễn 1 lần
            ("s5_kb_phone", "", "lech_kich_ban"),      # kỳ vọng phone=1, không có
        ])

    def test_5_ca_dung(self):
        L = lo(
            Clip("d1_ngap_dung").nhan("mouth", "yawn", 10, 49).dat(10, 49, m=36),
            Clip("d2_noi").nhan("mouth", "talk", 0, 59).dat(0, 59, m=8),               # nói: MAR 0,2
            Clip("d3_mar_9_frame").dat(20, 28, m=36),                                  # < 10 frame
            Clip("d4_khau_trang").nhan("mouth", "occluded", 0, 59).dat(0, 59, m=36),  # khẩu trang: không xét
            Clip("d5_thieu_su_kien", n=80).nhan("mouth", "yawn", 0, 34).nhan("mouth", "yawn", 40, 79)
                                    .dat(0, 34, m=36).dat(40, 79, m=36).su_kien("yawn", 0, 34),
            manifest=[dict(file="d5_thieu_su_kien.mp4", scenario="DMS-01")],
            kich_ban=self.KB)
        # d5: diễn đủ 2 lần ngáp (nhãn frame có 2 đoạn) nhưng thiếu 1 sự kiện -> lỗi gán sự kiện (TODO-3), không phải lệch kịch bản
        self.assertEqual(chay(dms.tuychon_dms_mar_kich_ban, L), [])


if __name__ == "__main__":
    unittest.main()
