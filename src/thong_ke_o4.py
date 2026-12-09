"""thong_ke_o4.py — số liệu cho Ô 4 (report/team/group_report.md), lấy từ report + lô.

Chạy: python src/thong_ke_o4.py lo/CAB-B01 ket-qua/report_CAB-B01.csv
In bảng "Máy quét gì" (số mục quét, số cờ, cờ mức cao) và đếm cờ theo quy tắc, để số liệu Ô 4
luôn khớp report tái tạo. Chạy lại mỗi khi script đổi.
"""
import csv, json, os, sys
from collections import Counter


def main(lo, report):
    co = list(csv.DictReader(open(report, encoding="utf-8-sig", newline="")))
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    so_dong = lambda p: sum(1 for _ in csv.DictReader(open(p, encoding="utf-8", newline="")))
    n_manifest = so_dong(os.path.join(hd, "manifest.csv"))
    n_phieu = so_dong(os.path.join(hd, "phieu_dong_y.csv"))
    frames = list(csv.DictReader(open(os.path.join(dd, "frames.csv"), encoding="utf-8", newline="")))
    n_clip = len({r["clip"] for r in frames})
    coco = json.load(open(os.path.join(od, "instances_default.json"), encoding="utf-8"))
    quet = {
        "hoso": f"{n_manifest} dòng manifest, {n_phieu} phiếu",
        "dms": f"{n_clip} clip / {len(frames)} frame",
        "oms": f"{len(coco['images'])} ảnh / {len(coco['annotations'])} nhãn",
    }
    ten = {"hoso": "Hồ sơ (manifest, phiếu, chia tập, ma trận)", "dms": "DMS (frame, sự kiện, Bài 3)",
           "oms": "OMS (Bài 1, 2, 4)"}
    print("| Phần | Số mục quét | Số cờ | Cờ mức cao |\n|---|---|---|---|")
    for p in ("hoso", "dms", "oms"):
        cp = [c for c in co if c["phan"] == p]
        print(f"| {ten[p]} | {quet[p]} | {len(cp)} | {sum(c['muc'] == 'cao' for c in cp)} |")
    print(f"| **Tổng** | | **{len(co)}** | **{sum(c['muc'] == 'cao' for c in co)}** |\n")
    print("Cờ theo quy tắc:")
    for (p, q), n in sorted(Counter((c["phan"], c["quy_tac"]) for c in co).items()):
        print(f"  {p:5s} {q:24s} {n}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
