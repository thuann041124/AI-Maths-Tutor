# answer_check.py — Chuẩn hóa và so sánh đáp án (không cần AI)
import re
from sympy import nsimplify, simplify
from sympy.parsing.sympy_parser import (
    parse_expr, standard_transformations, convert_xor,
    implicit_multiplication_application,
)

_TRANS = standard_transformations + (convert_xor, implicit_multiplication_application)


def chuan_hoa(text: str) -> str:
    """Đưa đáp án về dạng gọn: chữ thường, bỏ 'x =', bỏ dấu cách giữa các chữ số."""
    t = str(text).strip().lower()
    t = t.replace("−", "-").replace("–", "-").replace("×", "*").replace("·", "*").replace(":", "/")
    t = re.sub(r"^[a-zđ]\s*=\s*", "", t)                 # bỏ tiền tố như x = , a =
    t = re.sub(r"(?<=\d)[\s.](?=\d{3}\b)", "", t)          # 3 025 000 hoặc 3.025.000 -> 3025000
    t = t.rstrip(" .!")
    return t


def _thanh_so(text: str):
    """Đổi chuỗi thành số SymPy; bỏ chữ đơn vị phía sau (vd '15 học sinh'). Trả None nếu không đọc được."""
    t = chuan_hoa(text)
    t = re.sub(r"[^\d+\-*/^().,\s]", " ", t).strip()     # bỏ chữ (đơn vị)
    t = t.replace(",", ".")                                # số thập phân kiểu Việt Nam 2,5
    if not t:
        return None
    try:
        return nsimplify(parse_expr(t, transformations=_TRANS, evaluate=True), rational=True)
    except Exception:
        return None


def _thanh_tap_hop(text: str):
    """Đọc tập hợp dạng {4; 5; 6} thành set các số. Trả None nếu không đọc được."""
    t = chuan_hoa(text)
    m = re.search(r"\{(.*)\}", t)
    noi_dung = m.group(1) if m else t
    phan_tu = [p for p in re.split(r"[;,]", noi_dung) if p.strip()]
    ket_qua = set()
    for p in phan_tu:
        so = _thanh_so(p)
        if so is None:
            return None
        ket_qua.add(so)
    return ket_qua


def bang_nhau(hoc_sinh: str, dap_an: str, loai: str) -> bool | None:
    """True = đúng, False = sai, None = máy chưa đọc được bài làm."""
    if loai == "set":
        a, b = _thanh_tap_hop(hoc_sinh), _thanh_tap_hop(dap_an)
        return None if a is None else a == b
    if loai == "number":
        a, b = _thanh_so(hoc_sinh), _thanh_so(dap_an)
        return None if a is None else simplify(a - b) == 0
    return chuan_hoa(hoc_sinh) == chuan_hoa(dap_an)
