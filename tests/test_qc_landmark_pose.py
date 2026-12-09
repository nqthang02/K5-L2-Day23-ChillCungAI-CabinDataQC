"""Unit tests cho module src/qc_landmark_pose.py (TV3: TODO-5, TODO-7, Vị trí Bài 3)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cabin_chuan import SKELETON
import qc_landmark_pose as qclp


def _tao_frame(frame, head="front", box=(100.0, 100.0, 300.0, 300.0)):
    return {
        "clip": "clip_test",
        "frame": str(frame),
        "face_x1": str(box[0]),
        "face_y1": str(box[1]),
        "face_x2": str(box[2]),
        "face_y2": str(box[3]),
        "eye": "open",
        "mouth": "closed",
        "head": head,
        "gaze": "road",
        "can_review": "0",
    }


def _tao_50_diem_hop_le(frame, dx=0.0, dy=0.0):
    """Sinh 50 điểm hợp lệ nằm trong hộp mặt (100..300, 100..300) với thứ tự dọc mắt < mũi < miệng."""
    rows = []
    # toạ độ mẫu theo từng skeleton
    vi_tri = {
        "longmaytrai": (140.0, 140.0),
        "longmayphai": (240.0, 140.0),
        "songmui":     (200.0, 195.0),
        "mattrai":     (150.0, 165.0),
        "matphai":     (250.0, 165.0),
        "moingoai":    (200.0, 245.0),
        "moitrong":    (200.0, 245.0),
    }
    for sk, ids in SKELETON.items():
        bx, by = vi_tri[sk]
        for idx, pid in enumerate(ids):
            rows.append({
                "clip": "clip_test",
                "frame": str(frame),
                "group": "F1",
                "skeleton": sk,
                "point_id": str(pid),
                "x": str(bx + dx + idx * 0.5),
                "y": str(by + dy + (idx % 2) * 0.5),
                "occluded": "0",
                "outside": "0",
            })
    return rows


def _tao_pose_17_hop_le(pid=1, scope=""):
    """Sinh 17 điểm pose hợp lệ: L (số lẻ) < R (số chẵn) theo ảnh."""
    pts = {}
    xs = {
        1: 200.0,
        2: 210.0, 3: 190.0,
        4: 225.0, 5: 175.0,
        6: 260.0, 7: 140.0,   # vai: x(7)=140 < x(6)=260
        8: 270.0, 9: 130.0,
        10: 275.0, 11: 125.0,
        12: 245.0, 13: 155.0, # hông: x(13)=155 < x(12)=245
        14: 245.0, 15: 155.0,
        16: 245.0, 17: 155.0,
    }
    for pt in range(1, 18):
        pts[pt] = {
            "image_id": "1",
            "person_ann_id": str(pid),
            "point": str(pt),
            "x": str(xs[pt]),
            "y": str(100.0 + pt * 10.0),
            "occluded": "0",
            "outside": "0",
            "scope": scope,
        }
    return pts


class Todo5Bai3Test(unittest.TestCase):
    def _run(self, L):
        flags = []
        qclp.todo5_bai3_cau_truc(L, lambda *a: flags.append(a))
        return flags

    def test_hop_le_va_khau_trang_outside_khong_bi_co(self):
        pts = _tao_50_diem_hop_le(0)
        for p in pts:
            if p["skeleton"] in ("moingoai", "moitrong"):
                p["x"] = ""
                p["y"] = ""
                p["outside"] = "1"
        L = {"frames": {"clip_test": [_tao_frame(0)]}, "diem": {("clip_test", 0): pts}}
        self.assertEqual(self._run(L), [])

    def test_4_loi_todo5_va_gop_frame(self):
        # Frame 0-1: trùng point_id; frame 2-3: thiếu skeleton; frame 4: occ+out; frame 5-6: đảo trái/phải
        frames = [_tao_frame(i) for i in range(7)]
        diem = {}
        for i in range(7):
            diem[("clip_test", i)] = _tao_50_diem_hop_le(i)

        # Trùng point_id 20 (thay 21 thành 20) ở frame 0..1
        for i in (0, 1):
            for p in diem[("clip_test", i)]:
                if p["point_id"] == "21":
                    p["point_id"] = "20"

        # Thiếu hẳn longmayphai ở frame 2..3
        for i in (2, 3):
            diem[("clip_test", i)] = [p for p in diem[("clip_test", i)] if p["skeleton"] != "longmayphai"]

        # Vừa occluded=1 vừa outside=1 ở frame 4
        diem[("clip_test", 4)][33]["occluded"] = "1"
        diem[("clip_test", 4)][33]["outside"] = "1"

        # Đảo trái/phải mắt ở frame 5..6
        for i in (5, 6):
            for p in diem[("clip_test", i)]:
                if p["skeleton"] == "mattrai":
                    p["x"] = "255.0"
                elif p["skeleton"] == "matphai":
                    p["x"] = "145.0"

        flags = self._run({"frames": {"clip_test": frames}, "diem": diem})
        ket_qua = {(f[3], f[2]) for f in flags}
        self.assertEqual(
            ket_qua,
            {
                ("trung_point_id", "0-1"),
                ("thieu_skeleton", "2-3"),
                ("occ_va_out", "4-4"),
                ("dao_trai_phai", "5-6"),
            },
        )


class Todo7Bai4PoseTest(unittest.TestCase):
    def _run(self, L):
        flags = []
        qclp.todo7_bai4_pose(L, lambda *a: flags.append(a))
        return flags

    def test_hop_le_khoanh_tay_va_scope_dung_khong_bi_co(self):
        # ann 1: khoanh tay (cổ tay x(11) > x(10) nhưng vai/hông đúng) -> hợp lệ
        p1 = _tao_pose_17_hop_le(1)
        p1[10]["x"] = "160.0"
        p1[11]["x"] = "240.0"

        # ann 2: chỉ 5 điểm đầu Visible nhưng đã gắn UNCERTAIN_SCOPE -> hợp lệ
        p2 = _tao_pose_17_hop_le(2, scope="UNCERTAIN_SCOPE")
        for pt in range(6, 18):
            p2[pt]["occluded"] = "1"

        L = {
            "ten_lop": {1: "person", 2: "item"},
            "anh": {1: [
                {"id": 1, "category_id": 1},
                {"id": 2, "category_id": 1},
                {"id": 3, "category_id": 2},
            ]},
            "pose": {1: p1, 2: p2},
        }
        self.assertEqual(self._run(L), [])

    def test_4_loi_todo7(self):
        # ann 10: thiếu pose
        # ann 11: điểm 14 vừa occluded=1 vừa outside=1
        p11 = _tao_pose_17_hop_le(11)
        p11[14]["occluded"] = "1"
        p11[14]["outside"] = "1"

        # ann 12: 5 điểm đầu Visible nhưng scope trống -> pose_thieu_scope
        p12 = _tao_pose_17_hop_le(12, scope="")
        for pt in range(6, 18):
            p12[pt]["occluded"] = "1"

        # ann 13: đảo L/R vai (x(7) > x(6)) -> pose_dao_lr
        p13 = _tao_pose_17_hop_le(13)
        p13[6]["x"], p13[7]["x"] = "140.0", "260.0"

        L = {
            "ten_lop": {1: "person"},
            "anh": {
                1: [
                    {"id": 10, "category_id": 1},
                    {"id": 11, "category_id": 1},
                    {"id": 12, "category_id": 1},
                    {"id": 13, "category_id": 1},
                ]
            },
            "pose": {11: p11, 12: p12, 13: p13},
        }
        flags = self._run(L)
        ket_qua = {(f[3], f[2]) for f in flags}
        self.assertEqual(
            ket_qua,
            {
                ("thieu_pose", "ann=10"),
                ("pose_occ_out", "ann=11"),
                ("pose_thieu_scope", "ann=12"),
                ("pose_dao_lr", "ann=13"),
            },
        )


class OptionalBai3ViTriTest(unittest.TestCase):
    def _run(self, L):
        flags = []
        qclp.tuychon_bai3_vi_tri(L, lambda *a: flags.append(a))
        return flags

    def test_diem_ngoai_hop_khong_co_nham_nhay_diem(self):
        frames = [_tao_frame(i) for i in range(3)]
        diem = {("clip_test", i): _tao_50_diem_hop_le(i) for i in range(3)}
        # Chỉ 1 điểm (pid 12 trong songmui) nhảy ra ngoài hộp mặt ở frame 1
        for p in diem[("clip_test", 1)]:
            if p["point_id"] == "12":
                p["x"] = "350.0"
        flags = self._run({"frames": {"clip_test": frames}, "diem": diem})
        self.assertEqual([(f[3], f[2]) for f in flags], [("diem_ngoai_hop", "1-1")])

    def test_nhay_diem_spike_1_frame_khong_bao_frame_hoi_ve(self):
        frames = [_tao_frame(i) for i in range(3)]
        diem = {("clip_test", i): _tao_50_diem_hop_le(i) for i in range(3)}
        # Toàn bộ skeleton mattrai dịch 30px (= 15% bề rộng 200px) ở frame 1 rồi hồi về ở frame 2
        for p in diem[("clip_test", 1)]:
            if p["skeleton"] == "mattrai":
                p["x"] = str(float(p["x"]) + 30.0)
        flags = self._run({"frames": {"clip_test": frames}, "diem": diem})
        self.assertEqual([(f[3], f[2]) for f in flags], [("nhay_diem", "1-1")])

    def test_thu_tu_doc_bo_qua_head_up_nhung_bat_head_front(self):
        # Frame 0: head=up, mắt thấp hơn mũi -> hợp lệ (không cờ)
        # Frame 1: head=front, mắt thấp hơn mũi -> cờ thu_tu_doc
        frames = [_tao_frame(0, head="up"), _tao_frame(1, head="front")]
        diem = {("clip_test", i): _tao_50_diem_hop_le(i) for i in range(2)}
        for i in (0, 1):
            for p in diem[("clip_test", i)]:
                if p["skeleton"] in ("mattrai", "matphai"):
                    p["y"] = "210.0"  # > mũi (195.0) nhưng < miệng (245.0)
        flags = self._run({"frames": {"clip_test": frames}, "diem": diem})
        # Chỉ báo thu_tu_doc ở frame 1 (và không báo nhay_diem vì chuyển từ 210 -> 210)
        self.assertEqual([(f[3], f[2]) for f in flags], [("thu_tu_doc", "1-1")])


if __name__ == "__main__":
    unittest.main()
