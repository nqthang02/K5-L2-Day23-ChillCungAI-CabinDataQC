"""qc_chung.py — phần dùng chung cho script QC của cả nhóm.

Mọi mô-đun qc_*.py đều ghi cờ qua cùng một danh sách FLAGS ở đây, để kiem_cabin.py
(chạy dưới tên __main__) và các mô-đun thành viên không tạo ra hai bản FLAGS khác nhau.

    from qc_chung import flag, gop_frame
"""

FLAGS = []


def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))


def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out
