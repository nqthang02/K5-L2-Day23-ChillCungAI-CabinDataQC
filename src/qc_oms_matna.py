"""QC OMS Bài 2 (mặt nạ dây) của TV4.

Các hàm nhận L từ ``kiem_cabin.nap_lo`` và ghi cờ qua callback ``flag``.
Không sửa dữ liệu đầu vào; đây chỉ là bộ kiểm tra tự động.
"""
from collections import defaultdict

import numpy as np
from PIL import Image, ImageDraw


def _cat_name(L, ann):
    return L["ten_lop"].get(ann.get("category_id"))


def _poly_points(ann):
    points = []
    for poly in ann.get("segmentation") or []:
        if isinstance(poly, list) and len(poly) >= 6:
            points.append([(float(poly[i]), float(poly[i + 1]))
                           for i in range(0, len(poly) - 1, 2)])
    return points


def _mask(L, image_id, ann):
    """Rasterize one annotation at the source image resolution."""
    info = next((x for x in L["coco"]["images"] if x["id"] == image_id), None)
    if info is None:
        return None
    w, h = int(info["width"]), int(info["height"])
    im = Image.new("1", (w, h), 0)
    draw = ImageDraw.Draw(im)
    polygons = _poly_points(ann)
    if polygons:
        for poly in polygons:
            draw.polygon(poly, fill=1)
    else:
        x, y, bw, bh = ann.get("bbox", [0, 0, 0, 0])
        draw.rectangle([x, y, x + bw, y + bh], fill=1)
    return np.asarray(im, dtype=bool)


def _point_in_mask(mask, x, y):
    if mask is None:
        return False
    ix, iy = int(round(float(x))), int(round(float(y)))
    h, w = mask.shape
    return 0 <= ix < w and 0 <= iy < h and bool(mask[iy, ix])


def _bbox_center(ann):
    x, y, w, h = ann.get("bbox", [0, 0, 0, 0])
    return float(x) + float(w) / 2, float(y) + float(h) / 2


def _point_in_rect(point, rect):
    x, y, w, h = rect
    px, py = point
    return float(x) <= px <= float(x) + float(w) and float(y) <= py <= float(y) + float(h)


def todo6_bai2_mat_na(L, flag):
    """TODO-6: thiếu dây chéo, mask phủ cổ tay, và mask chồng nhau >30%."""
    diagonal_by_image_seat = defaultdict(list)
    belts_by_image = defaultdict(list)
    persons_by_image = defaultdict(list)

    for image_id, anns in L["anh"].items():
        for ann in anns:
            name = _cat_name(L, ann)
            attrs = ann.get("attributes", {})
            if name == "person":
                persons_by_image[image_id].append(ann)
                if attrs.get("belt") == "fastened":
                    belts_by_image[image_id].append(ann)
            elif name == "seatbelt" and attrs.get("part") == "diagonal":
                diagonal_by_image_seat[(image_id, attrs.get("seat"))].append(ann)

    # 1) Người cài dây phải có đúng/ít nhất một mask diagonal cùng ghế.
    for image_id, persons in persons_by_image.items():
        for person in persons:
            attrs = person.get("attributes", {})
            seat = attrs.get("seat")
            # Khi người bị che khuất, không đủ bằng chứng để kết luận thiếu
            # mask dây; đây là trường hợp belt_doan/che_nhung_thay_day của
            # guideline và được để người kiểm tay quyết định.
            if (attrs.get("belt") == "fastened" and attrs.get("occluded") is not True
                    and not diagonal_by_image_seat[(image_id, seat)]):
                flag("oms", image_id, f"ann={person['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"person ann={person['id']} ghế {seat}: belt=fastened nhưng thiếu mask diagonal")

    # 2) Cổ tay Visible (pose 10/11) không được nằm trong mask diagonal.
    for image_id, persons in persons_by_image.items():
        for person in persons:
            seat = person.get("attributes", {}).get("seat")
            masks = diagonal_by_image_seat[(image_id, seat)]
            if not masks:
                continue
            wrist_rows = [L["pose"].get(int(person["id"]), {}).get(p) for p in (10, 11)]
            wrist_rows = [r for r in wrist_rows if r and r.get("x") not in (None, "")
                          and r.get("occluded") == "0" and r.get("outside") == "0"]
            for row in wrist_rows:
                for mask in masks:
                    if _point_in_mask(_mask(L, image_id, mask), row["x"], row["y"]):
                        flag("oms", image_id, f"ann={mask['id']};{person['id']}", "mat_na_phu_tay",
                             "cao", "Bài 2", f"mask ann={mask['id']} phủ cổ tay point={row['point']} của person ann={person['id']}")
                        break

    # 3) Hai mask dây an toàn (cùng hoặc khác part) chồng nhau trên 30% diện tích mask nhỏ hơn.
    for image_id, anns in L["anh"].items():
        masks = [a for a in anns if _cat_name(L, a) == "seatbelt"]
        raster = {a["id"]: _mask(L, image_id, a) for a in masks}
        for i, left in enumerate(masks):
            for right in masks[i + 1:]:
                a, b = raster[left["id"]], raster[right["id"]]
                if a is None or b is None:
                    continue
                smaller = min(int(a.sum()), int(b.sum()))
                overlap = int(np.logical_and(a, b).sum())
                if smaller and overlap / smaller > 0.30:
                    flag("oms", image_id, f"ann={left['id']};{right['id']}", "mat_na_trung",
                         "cao", "Bài 2", f"hai mask dây an toàn chồng {overlap / smaller:.1%} diện tích mask nhỏ hơn")


def tuychon_oms_nang_cao(L, flag):
    """Các quy tắc OMS nâng cao: belt, ghế theo hông và child seat."""
    for image_id, anns in L["anh"].items():
        persons = [a for a in anns if _cat_name(L, a) == "person"]
        child_seats = [a for a in anns if _cat_name(L, a) == "child_seat"]

        # Belt fastened trên người bị che ngực là không có căn cứ đủ chắc;
        # người kiểm tay cần đổi thành unknown. Mã grader tương ứng là belt_doan.
        for person in persons:
            attrs = person.get("attributes", {})
            visible_diagonal_on_person = any(
                _cat_name(L, a) == "seatbelt"
                and a.get("attributes", {}).get("part") == "diagonal"
                and _point_in_rect(_bbox_center(a), person["bbox"])
                for a in anns
            )
            if (attrs.get("belt") == "fastened" and attrs.get("occluded") is True
                    and not visible_diagonal_on_person):
                flag("oms", image_id, f"ann={person['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                     f"person ann={person['id']} bị che nhưng belt=fastened; rà soát thành unknown")

        # Seat theo hông: dùng trung điểm hai mốc hông 12/13 và vùng ghế của lô.
        for person in persons:
            seat = person.get("attributes", {}).get("seat")
            pts = L["pose"].get(int(person["id"]), {})
            hips = [pts.get(p) for p in (12, 13)]
            hips = [p for p in hips if p and p.get("x") not in (None, "")
                    and p.get("occluded") == "0" and p.get("outside") == "0"]
            if len(hips) != 2 or not seat:
                continue
            midpoint = ((float(hips[0]["x"]) + float(hips[1]["x"])) / 2,
                        (float(hips[0]["y"]) + float(hips[1]["y"])) / 2)
            inferred = next((s for s, rect in L["vung_ghe"].items()
                             if _point_in_rect(midpoint, rect)), None)
            same_seat_diagonal = any(
                _cat_name(L, a) == "seatbelt"
                and a.get("attributes", {}).get("part") == "diagonal"
                and a.get("attributes", {}).get("seat") == seat
                for a in anns
            )
            if inferred and inferred != seat and not same_seat_diagonal:
                flag("oms", image_id, f"ann={person['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                     f"seat={seat} nhưng trung điểm hông ở {inferred}; kiểm lại theo so_do_ghe.json")

        # Child seat phải có đúng quan hệ với person child cùng seat. Chỉ dùng
        # tâm bbox để tránh cờ nhầm do các box chỉ chạm nhau ở biên.
        for child_seat in child_seats:
            cs_seat = child_seat.get("attributes", {}).get("seat")
            children = [p for p in persons if p.get("attributes", {}).get("age") == "child"]
            inside = [p for p in children if _point_in_rect(_bbox_center(p), child_seat["bbox"])]
            same_seat = [p for p in children if p.get("attributes", {}).get("seat") == cs_seat]
            same_seat_person = [p for p in persons if p.get("attributes", {}).get("seat") == cs_seat]
            if same_seat_person and not same_seat:
                flag("oms", image_id, f"ann={child_seat['id']}", "ghe_tre_khong_tre", "tb", "Bài 1",
                     f"child_seat ann={child_seat['id']} ghế {cs_seat} không có person age=child cùng ghế")
            for child in inside:
                if child.get("attributes", {}).get("seat") != cs_seat:
                    flag("oms", image_id, f"ann={child_seat['id']};{child['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"person child ann={child['id']} nằm trong child_seat ann={child_seat['id']} nhưng seat khác")
