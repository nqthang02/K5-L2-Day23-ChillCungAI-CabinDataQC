"""TV1 · thử quy tắc hồ sơ (qc_hoso) trên 5 ca SAI cố ý và 5 ca ĐÚNG cho mỗi nhóm quy tắc.

Chạy: python -m unittest tests/test_qc_hoso.py -v
"""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import qc_chung
import qc_hoso as hs


def dong(file, pid="P001", source="real", cid="C001", light="ngay", ghi_chu=""):
    return dict(file=file, person_id=pid, scenario="DMS-01", camera="guong", light=light,
                source=source, consent_id=cid, ghi_chu=ghi_chu)


def phieu(cid, pid, **sua):
    p = dict(consent_id=cid, person_id=pid, phien_ban="v2", muc_dich="1", du_lieu="1", thoi_han="1",
             rut_lai="1", lien_he="1", don_vi="1", nguoi_tick="nguoi_tham_gia", trang_thai="hieu_luc",
             ngay_rut="")
    p.update(sua)
    return p


def chay(fn, L):
    with patch.object(qc_chung, "FLAGS", []):
        fn(L)
        return list(qc_chung.FLAGS)


class Todo1Phieu(unittest.TestCase):
    def setUp(self):
        self.phieu = {p["consent_id"]: p for p in [
            phieu("C001", "P001"), phieu("C002", "P002"),
            phieu("C003", "P003", trang_thai="da_rut", ngay_rut="2026-12-01"),
            phieu("C004", "P004", lien_he="0"), phieu("C005", "P005", nguoi_tick="nhan_vien")]}

    def test_5_ca_sai(self):
        L = {"phieu": self.phieu, "manifest": [
            dong("a.mp4", "P001", cid=""),                 # thiếu phiếu
            dong("b.mp4", "P009", cid="C999"),             # mã phiếu không tồn tại
            dong("c.mp4", "P002", cid="C001"),             # phiếu của người khác
            dong("d.mp4", "P003", cid="C003"),             # phiếu đã rút
            dong("e.mp4", "P004", cid="C004"),             # thiếu tick lien_he
        ]}
        co = chay(hs.todo1_hoso_phieu, L)
        self.assertEqual([(c["doi_tuong"], c["quy_tac"]) for c in co], [
            ("a.mp4", "thieu_phieu"), ("b.mp4", "phieu_khong_ton_tai"), ("c.mp4", "phieu_sai_nguoi"),
            ("d.mp4", "phieu_khong_hop_le"), ("e.mp4", "phieu_khong_hop_le")])
        self.assertTrue(all(c["vi_tri"] == "consent_id" for c in co))

    def test_nguoi_tick_khong_phai_nguoi_tham_gia(self):
        L = {"phieu": self.phieu, "manifest": [dong("f.mp4", "P005", cid="C005")]}
        self.assertEqual([c["quy_tac"] for c in chay(hs.todo1_hoso_phieu, L)], ["phieu_khong_hop_le"])

    def test_5_ca_dung(self):
        L = {"phieu": self.phieu, "manifest": [
            dong("ok1.mp4", "P001", cid="C001"),
            dong("ok2.mp4", "P002", cid="C002"),
            dong("syn_0001.png", "S001", source="synth", cid=""),   # synthetic không cần phiếu
            dong("syn_0002.png", "S002", source="synth", cid=""),
            dong("ok3.mp4", "P001", cid="C001", ghi_chu="GPS tắt"),
        ]}
        self.assertEqual(chay(hs.todo1_hoso_phieu, L), [])


class Todo2ChiaTapMaTran(unittest.TestCase):
    def L(self, manifest, chia, nguoi, muc=2):
        return {"manifest": manifest, "chia_tap": chia, "nguoi": nguoi,
                "muc_tieu": {"muc_tieu_moi_o": muc, "hang": ["kinh", "khong"], "cot": ["ngay", "ham"]}}

    def test_5_ca_sai(self):
        nguoi = {"P1": {"phu_kien": "kinh"}, "P2": {"phu_kien": "khong"}}
        man = [dong("s1.png", "S1", "synth", ""), dong("s2.png", "S2", "synth", ""),
               dong("a.mp4", "P1"), dong("b.mp4", "P1"), dong("c.mp4", "P2", light="ham")]
        chia = {"s1.png": "test", "s2.png": "test", "a.mp4": "train", "b.mp4": "test", "c.mp4": "train"}
        co = chay(hs.todo2_hoso_chia_tap_ma_tran, self.L(man, chia, nguoi))
        got = sorted((c["quy_tac"], c["doi_tuong"], c["vi_tri"]) for c in co)
        # 2 synth_trong_test + 1 ro_ri_nguoi + ô thiếu: kinh|ham=0, khong|ngay=0, khong|ham=1 (kinh|ngay=2 đủ)
        self.assertEqual(got, sorted([
            ("synth_trong_test", "s1.png", "split"), ("synth_trong_test", "s2.png", "split"),
            ("ro_ri_nguoi", "P1", "split"),
            ("o_thieu", "ma_tran", "kinh|ham"), ("o_thieu", "ma_tran", "khong|ngay"),
            ("o_thieu", "ma_tran", "khong|ham")]))

    def test_5_ca_dung(self):
        nguoi = {"P1": {"phu_kien": "kinh"}, "P2": {"phu_kien": "khong"}}
        man = [dong("s1.png", "S1", "synth", ""), dong("a.mp4", "P1"), dong("b.mp4", "P1", light="ham"),
               dong("c.mp4", "P2"), dong("d.mp4", "P2", light="ham")]
        chia = {"s1.png": "train", "a.mp4": "train", "b.mp4": "train", "c.mp4": "test", "d.mp4": "test"}
        co = chay(hs.todo2_hoso_chia_tap_ma_tran, self.L(man, chia, nguoi, muc=1))
        self.assertEqual(co, [])


class DanhTinh(unittest.TestCase):
    def test_5_ca_sai(self):
        L = {"manifest": [
            dong("Nguyen_Van_An_ngap.mp4"),                                 # danh_tinh_ten
            dong("cab_1.mp4", ghi_chu="GPS 21.0285,105.8542 bãi thử"),      # danh_tinh_gps
            dong("tran.thi.binh_dms03.mp4"),                                # ten nâng cao
            dong("cab_2.mp4", ghi_chu="bãi thử 21.0131, 105.7768"),        # gps nâng cao
            dong("cab_3.mp4", ghi_chu="xe 30A-512.34, cửa trái"),          # biển số
        ]}
        co = chay(hs.hoso_danh_tinh, L) + chay(hs.tuychon_danh_tinh_nang_cao, L)
        self.assertEqual(sorted((c["doi_tuong"], c["vi_tri"], c["quy_tac"]) for c in co), sorted([
            ("Nguyen_Van_An_ngap.mp4", "file", "danh_tinh_ten"),
            ("cab_1.mp4", "ghi_chu", "danh_tinh_gps"),
            ("tran.thi.binh_dms03.mp4", "file", "danh_tinh_ten_nang_cao"),
            ("cab_2.mp4", "ghi_chu", "danh_tinh_gps_nang_cao"),
            ("cab_3.mp4", "ghi_chu", "danh_tinh_bien_so")]))

    def test_5_ca_dung(self):
        L = {"manifest": [
            dong("cab_2019.mp4", ghi_chu="GPS tắt khi thu"),
            dong("cab_2033.mp4", ghi_chu="phiếu gửi sau"),
            dong("syn_0001.png", source="synth", cid=""),
            dong("cab_2276.mp4", ghi_chu="cửa trái, đèn 12.5 lux"),
            dong("P014_dms02.mp4"),
        ]}
        self.assertEqual(chay(hs.hoso_danh_tinh, L) + chay(hs.tuychon_danh_tinh_nang_cao, L), [])


if __name__ == "__main__":
    unittest.main()
