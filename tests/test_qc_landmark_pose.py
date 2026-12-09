"""Unit tests cho module src/qc_landmark_pose.py (TV3: TODO-5, TODO-7, Vị trí Bài 3).

Gồm bộ thử 5 ca SAI cố ý và 5 ca ĐÚNG đối chứng cho từng nhóm quy tắc (khớp ket-qua/prompt_ai.md).
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cabin_chuan import SKELETON
import qc_landmark_pose as qclp


def _tao_frame(frame, head="front", box=(100.0, 100.0, 300.0, 300.0), clip="clip_test"):
    return {
        "clip": clip,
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


def _tao_50_diem_hop_le(frame, dx=0.0, dy=0.0, clip="clip_test"):
    """Sinh 50 điểm hợp lệ nằm trong hộp mặt (100..300, 100..300) với thứ tự dọc mắt < mũi < miệng."""
    rows = []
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
                "clip": clip,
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

    def test_5_ca_sai(self):
        """5 ca sai TODO-5: trùng point_id, thiếu skeleton, occ+out, đảo mắt, đảo lông mày."""
        frames = [_tao_frame(i) for i in range(10)]
        diem = {("clip_test", i): _tao_50_diem_hop_le(i) for i in range(10)}

        # Ca 1 (frame 0-1): trùng point_id 20 (thiếu 21) trong group F1
        for i in (0, 1):
            for p in diem[("clip_test", i)]:
                if p["point_id"] == "21":
                    p["point_id"] = "20"

        # Ca 2 (frame 2-3): thiếu hẳn skeleton longmayphai
        for i in (2, 3):
            diem[("clip_test", i)] = [p for p in diem[("clip_test", i)] if p["skeleton"] != "longmayphai"]

        # Ca 3 (frame 4): điểm 33 vừa occluded=1 vừa outside=1
        diem[("clip_test", 4)][33]["occluded"] = "1"
        diem[("clip_test", 4)][33]["outside"] = "1"

        # Ca 4 (frame 5-6): đảo trái/phải mắt
        for i in (5, 6):
            for p in diem[("clip_test", i)]:
                if p["skeleton"] == "mattrai":
                    p["x"] = "255.0"
                elif p["skeleton"] == "matphai":
                    p["x"] = "145.0"

        # Ca 5 (frame 8-9): đảo trái/phải lông mày (tách đoạn bởi frame 7 hợp lệ)
        for i in (8, 9):
            for p in diem[("clip_test", i)]:
                if p["skeleton"] == "longmaytrai":
                    p["x"] = "245.0"
                elif p["skeleton"] == "longmayphai":
                    p["x"] = "135.0"

        flags = self._run({"frames": {"clip_test": frames}, "diem": diem})
        self.assertEqual(
            {(f[3], f[2]) for f in flags},
            {
                ("trung_point_id", "0-1"),
                ("thieu_skeleton", "2-3"),
                ("occ_va_out", "4-4"),
                ("dao_trai_phai", "5-6"),
                ("dao_trai_phai", "8-9"),
            },
        )

    def test_5_ca_dung(self):
        """5 ca đúng TODO-5: bình thường, khẩu trang outside=1, mắt bị che occluded=1,
        dịch mặt nhẹ hợp lệ, và 2 group độc lập F1/F2 dùng chung bộ ID 0-49."""
        frames = [_tao_frame(i) for i in range(5)]
        diem = {("clip_test", i): _tao_50_diem_hop_le(i) for i in range(5)}

        # Ca 2 (frame 1): khẩu trang -> moingoai + moitrong outside=1, x=""
        for p in diem[("clip_test", 1)]:
            if p["skeleton"] in ("moingoai", "moitrong"):
                p["x"] = ""
                p["y"] = ""
                p["outside"] = "1"

        # Ca 3 (frame 2): 1 phần mắt occluded=1, outside=0
        for p in diem[("clip_test", 2)]:
            if p["skeleton"] == "mattrai":
                p["occluded"] = "1"

        # Ca 4 (frame 3): mặt dịch sang phải 10px, trái/phải vẫn đúng
        diem[("clip_test", 3)] = _tao_50_diem_hop_le(3, dx=10.0)

        # Ca 5 (frame 4): có 2 group F1 và F2, mỗi group đủ 0-49 không lặp trong cùng group
        f2 = _tao_50_diem_hop_le(4)
        for p in f2:
            p["group"] = "F2"
        diem[("clip_test", 4)].extend(f2)

        self.assertEqual(self._run({"frames": {"clip_test": frames}, "diem": diem}), [])


class Todo7Bai4PoseTest(unittest.TestCase):
    def _run(self, L):
        flags = []
        qclp.todo7_bai4_pose(L, lambda *a: flags.append(a))
        return flags

    def test_5_ca_sai(self):
        """5 ca sai TODO-7: thiếu pose, occ+out, thiếu UNCERTAIN_SCOPE, đảo vai, đảo hông."""
        # Ca 1 (ann 10): thiếu pose
        # Ca 2 (ann 11): điểm 14 vừa occluded=1 vừa outside=1
        p11 = _tao_pose_17_hop_le(11)
        p11[14]["occluded"] = "1"
        p11[14]["outside"] = "1"

        # Ca 3 (ann 12): chỉ 5 điểm đầu Visible nhưng scope trống
        p12 = _tao_pose_17_hop_le(12, scope="")
        for pt in range(6, 18):
            p12[pt]["occluded"] = "1"

        # Ca 4 (ann 13): đảo L/R vai (x(7) > x(6))
        p13 = _tao_pose_17_hop_le(13)
        p13[6]["x"], p13[7]["x"] = "140.0", "260.0"

        # Ca 5 (ann 14): đảo L/R hông (x(13) > x(12))
        p14 = _tao_pose_17_hop_le(14)
        p14[12]["x"], p14[13]["x"] = "155.0", "245.0"

        L = {
            "ten_lop": {1: "person"},
            "anh": {
                1: [
                    {"id": 10, "category_id": 1},
                    {"id": 11, "category_id": 1},
                    {"id": 12, "category_id": 1},
                    {"id": 13, "category_id": 1},
                    {"id": 14, "category_id": 1},
                ]
            },
            "pose": {11: p11, 12: p12, 13: p13, 14: p14},
        }
        flags = self._run(L)
        self.assertEqual(
            {(f[3], f[2]) for f in flags},
            {
                ("thieu_pose", "ann=10"),
                ("pose_occ_out", "ann=11"),
                ("pose_thieu_scope", "ann=12"),
                ("pose_dao_lr", "ann=13"),
                ("pose_dao_lr", "ann=14"),
            },
        )

    def test_5_ca_dung(self):
        """5 ca đúng TODO-7: pose đủ 17 điểm, khoanh tay (cổ tay bắt chéo), 5 điểm có UNCERTAIN_SCOPE,
        đúng 6 điểm Visible (ngưỡng biên), và lớp không phải person (item/child_seat)."""
        # Ca 1 (ann 1): đủ 17 điểm hợp lệ
        p1 = _tao_pose_17_hop_le(1)

        # Ca 2 (ann 2): khoanh tay (x(11) > x(10) nhưng vai/hông đúng)
        p2 = _tao_pose_17_hop_le(2)
        p2[10]["x"] = "160.0"
        p2[11]["x"] = "240.0"

        # Ca 3 (ann 3): 5 điểm đầu Visible đã gắn UNCERTAIN_SCOPE
        p3 = _tao_pose_17_hop_le(3, scope="UNCERTAIN_SCOPE")
        for pt in range(6, 18):
            p3[pt]["occluded"] = "1"

        # Ca 4 (ann 4): đúng 6 điểm Visible (biên >= 6, không cần UNCERTAIN_SCOPE)
        p4 = _tao_pose_17_hop_le(4, scope="")
        for pt in range(7, 18):
            p4[pt]["occluded"] = "1"

        L = {
            "ten_lop": {1: "person", 2: "item", 3: "child_seat"},
            "anh": {
                1: [
                    {"id": 1, "category_id": 1},
                    {"id": 2, "category_id": 1},
                    {"id": 3, "category_id": 1},
                    {"id": 4, "category_id": 1},
                    {"id": 5, "category_id": 2},  # Ca 5: không phải person
                ]
            },
            "pose": {1: p1, 2: p2, 3: p3, 4: p4},
        }
        self.assertEqual(self._run(L), [])


class OptionalBai3ViTriTest(unittest.TestCase):
    def _run(self, L):
        flags = []
        qclp.tuychon_bai3_vi_tri(L, lambda *a: flags.append(a))
        return flags

    def test_5_ca_sai(self):
        """5 ca sai (+) Vị trí Bài 3: điểm ngoài hộp mặt (trái & phải), skeleton nhảy >10% w,
        mắt thấp hơn mũi khi head=front, mũi thấp hơn miệng."""
        # Clip 1: điểm ngoài hộp (f1) + skeleton nhảy 1 frame (f4)
        f1 = [_tao_frame(i, clip="c1") for i in range(6)]
        d1 = {("c1", i): _tao_50_diem_hop_le(i, clip="c1") for i in range(6)}
        for p in d1[("c1", 1)]:
            if p["point_id"] == "12":
                p["x"] = "350.0"  # Ca 1: ngoài cạnh phải hộp mặt
        for p in d1[("c1", 4)]:
            if p["skeleton"] == "mattrai":
                p["x"] = str(float(p["x"]) + 30.0)  # Ca 2: nhảy 15% bề rộng (200px)

        # Clip 2: điểm ngoài cạnh trên hộp mặt (f0)
        f2 = [_tao_frame(0, clip="c2")]
        d2 = {("c2", 0): _tao_50_diem_hop_le(0, clip="c2")}
        for p in d2[("c2", 0)]:
            if p["point_id"] == "0":
                p["y"] = "80.0"  # Ca 3: ngoài cạnh trên (< 100.0)

        # Clip 3: mắt >= mũi khi head=front (f0)
        f3 = [_tao_frame(0, head="front", clip="c3")]
        d3 = {("c3", 0): _tao_50_diem_hop_le(0, clip="c3")}
        for p in d3[("c3", 0)]:
            if p["skeleton"] in ("mattrai", "matphai"):
                p["y"] = "210.0"  # Ca 4: mắt (210) >= mũi (195)

        # Clip 4: mũi >= miệng (f0)
        f4 = [_tao_frame(0, head="front", clip="c4")]
        d4 = {("c4", 0): _tao_50_diem_hop_le(0, clip="c4")}
        for p in d4[("c4", 0)]:
            if p["skeleton"] == "songmui":
                p["y"] = "260.0"  # Ca 5: mũi (260) >= miệng (245)

        L = {
            "frames": {"c1": f1, "c2": f2, "c3": f3, "c4": f4},
            "diem": {**d1, **d2, **d3, **d4},
        }
        flags = self._run(L)
        self.assertEqual(
            {(f[1], f[3], f[2]) for f in flags},
            {
                ("c1", "diem_ngoai_hop", "1-1"),
                ("c1", "nhay_diem", "4-4"),
                ("c2", "diem_ngoai_hop", "0-0"),
                ("c3", "thu_tu_doc", "0-0"),
                ("c4", "thu_tu_doc", "0-0"),
            },
        )

    def test_5_ca_dung(self):
        """5 ca đúng (+) Vị trí Bài 3: điểm đúng trong hộp, chuyển động mượt <=10% w,
        head=up mắt thấp hơn mũi (hợp lệ), khẩu trang outside=1, ranh giới dao_trai_phai không sinh cờ nhay_diem."""
        # Clip 1: f0 bình thường, f1 dịch nhẹ 8% w (16px <= 20px), f2 khẩu trang outside=1
        f1 = [_tao_frame(i, clip="c1") for i in range(3)]
        d1 = {
            ("c1", 0): _tao_50_diem_hop_le(0, clip="c1"),
            ("c1", 1): _tao_50_diem_hop_le(1, dx=16.0, clip="c1"),
            ("c1", 2): _tao_50_diem_hop_le(2, dx=16.0, clip="c1"),
        }
        for p in d1[("c1", 2)]:
            if p["skeleton"] in ("moingoai", "moitrong"):
                p["x"] = ""
                p["y"] = ""
                p["outside"] = "1"

        # Clip 2: head=up, mắt thấp hơn mũi (hợp lệ với camera táp-lô)
        f2 = [_tao_frame(0, head="up", clip="c2")]
        d2 = {("c2", 0): _tao_50_diem_hop_le(0, clip="c2")}
        for p in d2[("c2", 0)]:
            if p["skeleton"] in ("mattrai", "matphai"):
                p["y"] = "210.0"

        # Clip 3: ranh giới dao_trai_phai ở f1 -> không sinh cờ nhầm nhay_diem
        f3 = [_tao_frame(0, clip="c3"), _tao_frame(1, clip="c3")]
        d3 = {
            ("c3", 0): _tao_50_diem_hop_le(0, clip="c3"),
            ("c3", 1): _tao_50_diem_hop_le(1, clip="c3"),
        }
        for p in d3[("c3", 1)]:
            if p["skeleton"] == "mattrai":
                p["x"] = "250.0"
            elif p["skeleton"] == "matphai":
                p["x"] = "150.0"

        L = {
            "frames": {"c1": f1, "c2": f2, "c3": f3},
            "diem": {**d1, **d2, **d3},
        }
        self.assertEqual(self._run(L), [])


if __name__ == "__main__":
    unittest.main()
