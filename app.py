# app.py — Bản demo (MỘT FILE DUY NHẤT) Gia sư Toán 6: chọn bài, nhập đáp án, nhận gợi ý từng bậc
import json

import streamlit as st


# ===== 1. Chấm đáp án (không cần AI) =====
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


# ===== 2. Bộ bài tự soạn (sửa bài ngay tại đây) =====
DU_LIEU_BAI = r'''{
  "metadata": {
    "title": "Bộ bài tự soạn cho bản demo công khai (không lấy từ dữ liệu nhóm)",
    "grade": 6
  },
  "problems": [
    {
      "id": "DEMO_001",
      "skill": "Lũy thừa với số mũ tự nhiên",
      "difficulty": "L1",
      "problem": "Tính và viết kết quả dưới dạng một số: $2^3 \\cdot 2^2$",
      "answer": "32",
      "answer_type": "number",
      "hints": [
        "Hai lũy thừa này có cùng cơ số là bao nhiêu?",
        "Khi nhân hai lũy thừa cùng cơ số, ta làm gì với các số mũ: cộng hay nhân?",
        "Em viết gọn thành $2^{?}$ rồi tính giá trị nhé."
      ],
      "solution": ["$2^3 \\cdot 2^2 = 2^{3+2} = 2^5$", "$2^5 = 32$"],
      "known_errors": [
        {"answer": "64", "error_code": "F7", "question": "Có phải em đã **nhân** hai số mũ 3 và 2 không? Em thử viết $2^3$ và $2^2$ thành tích các thừa số 2 rồi đếm xem có bao nhiêu thừa số 2."},
        {"answer": "1024", "error_code": "C14", "question": "Có phải em đã nhân hai cơ số 2 · 2 = 4 rồi mới cộng số mũ không? Khi nhân lũy thừa cùng cơ số, cơ số có thay đổi không em?"}
      ]
    },
    {
      "id": "DEMO_002",
      "skill": "Thứ tự thực hiện phép tính",
      "difficulty": "L1",
      "problem": "Tính: $18 - 6 : 3 + 2$",
      "answer": "18",
      "answer_type": "number",
      "hints": [
        "Trong biểu thức có những phép tính nào? Phép nào phải làm trước?",
        "Em tính $6 : 3$ trước, rồi mới làm phép cộng, trừ.",
        "Với cộng và trừ, em làm lần lượt từ trái sang phải."
      ],
      "solution": ["$6 : 3 = 2$", "$18 - 2 + 2 = 16 + 2 = 18$"],
      "known_errors": [
        {"answer": "6", "error_code": "P5", "question": "Có phải em đã làm $18 - 6$ trước rồi mới chia cho 3 không? Trong biểu thức không có ngoặc, phép chia và phép trừ, phép nào được làm trước?"},
        {"answer": "14", "error_code": "P4", "question": "Có phải em đã tính $2 + 2$ trước rồi lấy 18 trừ đi kết quả không? Biểu thức này không có dấu ngoặc, vậy cộng và trừ làm theo thứ tự nào?"}
      ]
    },
    {
      "id": "DEMO_003",
      "skill": "Tập hợp – cách cho tập hợp",
      "difficulty": "L2",
      "problem": "Viết tập hợp $A$ các số tự nhiên lớn hơn 3 và không lớn hơn 7 bằng cách liệt kê phần tử. (Ví dụ cách nhập: {1; 2; 3})",
      "answer": "{4; 5; 6; 7}",
      "answer_type": "set",
      "hints": [
        "\"Lớn hơn 3\" thì số 3 có thuộc $A$ không?",
        "\"Không lớn hơn 7\" nghĩa là nhỏ hơn 7, hay nhỏ hơn **hoặc bằng** 7?",
        "Em liệt kê các số tự nhiên $x$ thỏa mãn $3 < x \\le 7$."
      ],
      "solution": ["$x \\in \\mathbb{N}$, $3 < x \\le 7$", "$A = \\{4; 5; 6; 7\\}$"],
      "known_errors": [
        {"answer": "{4; 5; 6}", "error_code": "W1", "question": "Em đọc lại cụm \"không lớn hơn 7\" nhé: số 7 có lớn hơn 7 không? Vậy 7 có thỏa mãn không?"},
        {"answer": "{3; 4; 5; 6; 7}", "error_code": "W1", "question": "Đề bài nói \"lớn hơn 3\". Số 3 có lớn hơn 3 không em?"}
      ]
    },
    {
      "id": "DEMO_004",
      "skill": "Ước chung lớn nhất",
      "difficulty": "L2",
      "problem": "Tìm ƯCLN(12, 18).",
      "answer": "6",
      "answer_type": "number",
      "hints": [
        "Em liệt kê các ước của 12 và các ước của 18.",
        "Những số nào vừa là ước của 12, vừa là ước của 18?",
        "Trong các ước chung đó, số nào lớn nhất?"
      ],
      "solution": ["$12 = 2^2 \\cdot 3$, $18 = 2 \\cdot 3^2$", "ƯCLN$(12, 18) = 2 \\cdot 3 = 6$"],
      "known_errors": [
        {"answer": "36", "error_code": "F5", "question": "36 có phải là **ước** của 12 không em? Có thể em đang nhầm ƯCLN với BCNN. Em đọc lại xem đề hỏi ước hay bội nhé."},
        {"answer": "3", "error_code": "R1", "question": "3 đúng là một ước chung của 12 và 18. Nhưng em đã xét hết các ước chung chưa? Còn ước chung nào lớn hơn 3 không?"},
        {"answer": "2", "error_code": "R1", "question": "2 đúng là một ước chung của 12 và 18. Nhưng em đã xét hết các ước chung chưa? Còn ước chung nào lớn hơn 2 không?"}
      ]
    },
    {
      "id": "DEMO_005",
      "skill": "Bội chung nhỏ nhất",
      "difficulty": "L2",
      "problem": "Tìm BCNN(4, 6).",
      "answer": "12",
      "answer_type": "number",
      "hints": [
        "Em viết vài bội đầu tiên (khác 0) của 4 và của 6.",
        "Số nào xuất hiện ở cả hai dãy bội?",
        "Trong các bội chung khác 0, số nào nhỏ nhất?"
      ],
      "solution": ["B(4) = {0; 4; 8; 12; 16; ...}, B(6) = {0; 6; 12; 18; ...}", "BCNN$(4, 6) = 12$"],
      "known_errors": [
        {"answer": "24", "error_code": "F7", "question": "24 đúng là một bội chung của 4 và 6. Nhưng có phải em đã lấy luôn tích $4 \\cdot 6$ không? Em thử tìm xem có bội chung nào nhỏ hơn 24 không."},
        {"answer": "2", "error_code": "F5", "question": "2 có phải là **bội** của 4 không em? Có thể em đang nhầm BCNN với ƯCLN."}
      ]
    },
    {
      "id": "DEMO_006",
      "skill": "Phép cộng số nguyên",
      "difficulty": "L1",
      "problem": "Tính: $(-7) + 4$",
      "answer": "-3",
      "answer_type": "number",
      "hints": [
        "Hai số này cùng dấu hay khác dấu?",
        "Với hai số khác dấu, em lấy số lớn trừ số nhỏ (không kể dấu): $7 - 4 = ?$",
        "Kết quả mang dấu của số có phần số tự nhiên lớn hơn. Đó là số $-7$ hay số $4$?"
      ],
      "solution": ["Hai số khác dấu: $7 - 4 = 3$", "Số $-7$ có phần số tự nhiên lớn hơn nên kết quả mang dấu trừ: $-3$"],
      "known_errors": [
        {"answer": "3", "error_code": "P3", "question": "Phần số 3 em tính đúng rồi. Còn dấu thì sao: số nào \"mạnh hơn\", $-7$ hay $4$? Hình dung em nợ 7 nghìn và có 4 nghìn: em còn nợ hay còn dư?"},
        {"answer": "-11", "error_code": "F7", "question": "Có phải em đã cộng $7 + 4$ như khi hai số cùng dấu không? Em xem lại: $-7$ và $4$ cùng dấu hay khác dấu?"}
      ]
    },
    {
      "id": "DEMO_007",
      "skill": "Phép cộng phân số",
      "difficulty": "L2",
      "problem": "Tính: $\\dfrac{3}{4} + \\dfrac{1}{6}$ (Ví dụ cách nhập phân số: 5/7)",
      "answer": "11/12",
      "answer_type": "number",
      "hints": [
        "Hai phân số này đã cùng mẫu chưa?",
        "Mẫu chung nhỏ nhất của 4 và 6 là bao nhiêu?",
        "Em quy đồng cả hai phân số về mẫu 12, rồi cộng các tử số."
      ],
      "solution": ["$\\dfrac{3}{4} = \\dfrac{9}{12}$, $\\dfrac{1}{6} = \\dfrac{2}{12}$", "$\\dfrac{9}{12} + \\dfrac{2}{12} = \\dfrac{11}{12}$"],
      "known_errors": [
        {"answer": "4/10", "error_code": "C4", "question": "Có phải em đã cộng tử với tử, mẫu với mẫu không? Em thử nghĩ: $\\frac{1}{2} + \\frac{1}{2}$ bằng bao nhiêu, có bằng $\\frac{2}{4}$ không?"},
        {"answer": "4/24", "error_code": "P9", "question": "Mẫu 24 là mẫu chung rồi, nhưng khi quy đồng thì tử số có phải nhân lên không em? Em thử kiểm tra lại $\\frac{3}{4} = \\frac{?}{24}$."}
      ]
    },
    {
      "id": "DEMO_008",
      "skill": "Bài toán về phân số",
      "difficulty": "L3",
      "problem": "Lớp 6A có 40 học sinh, trong đó $\\dfrac{3}{8}$ số học sinh thích bóng đá. Hỏi lớp có bao nhiêu học sinh thích bóng đá?",
      "answer": "15",
      "answer_type": "number",
      "hints": [
        "Đề cho biết tổng số học sinh và một phân số. Đề hỏi tìm gì?",
        "Muốn tìm $\\frac{3}{8}$ của 40, ta làm phép tính gì?",
        "Em tính $40 \\cdot \\frac{3}{8}$ nhé."
      ],
      "solution": ["Số học sinh thích bóng đá: $40 \\cdot \\dfrac{3}{8} = 15$ (học sinh)"],
      "known_errors": [
        {"answer": "25", "error_code": "A2", "question": "25 là số học sinh **không** thích bóng đá đúng không em? Em đọc lại xem đề hỏi số học sinh nào nhé."},
        {"answer": "5", "error_code": "P24", "question": "5 là $\\frac{1}{8}$ của 40. Đề hỏi $\\frac{3}{8}$, vậy em còn thiếu bước nào?"}
      ]
    }
  ]
}
'''

# ===== 3. Giao diện =====
st.set_page_config(page_title="Gia sư Toán 6 – demo", page_icon="📐")

# Tên đầy đủ của 7 nhóm lỗi (theo chữ cái đầu của mã lỗi)
NHOM_LOI = {
    "F": "kiến thức / quy tắc", "P": "thao tác tính toán", "C": "hiểu khái niệm",
    "W": "đọc hiểu đề", "R": "suy luận", "A": "trả lời đúng câu hỏi", "U": "chưa xác định",
}


BAI = json.loads(DU_LIEU_BAI)["problems"]

# Bộ nhớ của phiên làm bài (mất khi tải lại trang; bản demo chưa lưu cơ sở dữ liệu)
ss = st.session_state
ss.setdefault("trang_thai", {})          # id bài -> {"so_lan": , "goi_y": , "dung": }

# ---------- Thanh bên: chọn bài ----------
st.sidebar.title("📐 Gia sư Toán 6")
nhan = [f"{'✅' if ss.trang_thai.get(b['id'], {}).get('dung') else '⬜'} {b['skill']} ({b['difficulty']})" for b in BAI]
chon = st.sidebar.radio("Chọn bài", range(len(BAI)), format_func=lambda i: nhan[i], key="chon_bai")
so_dung = sum(1 for v in ss.trang_thai.values() if v.get("dung"))
st.sidebar.progress(so_dung / len(BAI), text=f"Đã làm đúng {so_dung}/{len(BAI)} bài")
st.sidebar.caption("Bản demo dùng bộ bài tự soạn. Chấm bằng quy tắc, chưa dùng AI.")

bai = BAI[chon]
tt = ss.trang_thai.setdefault(bai["id"], {"so_lan": 0, "goi_y": 0, "dung": False, "phan_hoi": None})

# ---------- Đề bài ----------
st.caption(f"Kỹ năng: **{bai['skill']}** · Mức độ {bai['difficulty']}")
st.markdown(f"### {bai['problem']}")

with st.form(key=f"form_{bai['id']}", clear_on_submit=False):
    tra_loi = st.text_input("Đáp án của em:")
    nop = st.form_submit_button("Nộp bài")

if nop and tra_loi.strip():
    tt["so_lan"] += 1
    ket_qua = bang_nhau(tra_loi, bai["answer"], bai["answer_type"])
    if ket_qua is True:
        tt["dung"] = True
        tt["phan_hoi"] = ("success", "🎉 Chính xác! Em làm tốt lắm.")
        st.rerun()  # tải lại để thanh bên cập nhật dấu ✅
    elif ket_qua is None:
        tt["phan_hoi"] = ("warning", "Thầy/cô chưa đọc được cách em viết. Em xem lại ví dụ cách nhập trong đề nhé.")
    else:
        # Tìm xem đáp án sai có trùng một sai lầm hay gặp không
        loi = next((e for e in bai["known_errors"]
                    if bang_nhau(tra_loi, e["answer"], bai["answer_type"])), None)
        if loi:
            nhom = NHOM_LOI[loi["error_code"][0]]
            tt["phan_hoi"] = ("error", f"Chưa đúng rồi. {loi['question']}\n\n"
                                       f"*Sai lầm hay gặp: {nhom} (mã {loi['error_code']}).*")
        else:
            tt["phan_hoi"] = ("error", "Chưa đúng rồi. Em thử bấm **Gợi ý** để thầy/cô hỏi em từng bước nhé.")

if tt["phan_hoi"]:
    kieu, loi_nhan = tt["phan_hoi"]
    getattr(st, kieu)(loi_nhan)

# ---------- Gợi ý từng bậc (không lộ đáp án) ----------
col1, col2 = st.columns(2)
if col1.button("💡 Gợi ý", disabled=tt["goi_y"] >= len(bai["hints"]), key=f"hint_{bai['id']}"):
    tt["goi_y"] += 1
    st.rerun()
for i, g in enumerate(bai["hints"][: tt["goi_y"]], start=1):
    st.info(f"**Gợi ý {i}:** {g}")

# Chỉ cho xem lời giải sau khi em đã thử ít nhất 2 lần hoặc đã làm đúng
duoc_xem = tt["dung"] or tt["so_lan"] >= 2
if col2.toggle("📖 Xem lời giải", disabled=not duoc_xem, key=f"sol_{bai['id']}",
               help=None if duoc_xem else "Em thử làm ít nhất 2 lần trước nhé."):
    for buoc in bai["solution"]:
        st.markdown(f"- {buoc}")
    st.markdown(f"**Đáp án:** {bai['answer']}")
