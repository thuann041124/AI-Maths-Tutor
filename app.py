# app.py — Math 6 Tutor / Gia sư Toán 6 (MỘT FILE DUY NHẤT, song ngữ Anh–Việt)
import re

import streamlit as st
from sympy import nsimplify, simplify
from sympy.parsing.sympy_parser import (
    convert_xor, implicit_multiplication_application, parse_expr,
    standard_transformations,
)

# =====================================================================
# 1. CHẤM ĐÁP ÁN (không cần AI)
# =====================================================================
_TRANS = standard_transformations + (convert_xor, implicit_multiplication_application)


def chuan_hoa(text):
    """Đưa đáp án về dạng gọn: chữ thường, bỏ 'x =', bỏ dấu cách giữa các chữ số."""
    t = str(text).strip().lower()
    t = t.replace("−", "-").replace("–", "-").replace("×", "*").replace("·", "*").replace(":", "/")
    t = re.sub(r"^[a-zđ]\s*=\s*", "", t)                  # bỏ tiền tố x = , a =
    t = re.sub(r"(?<=\d)[\s.](?=\d{3}\b)", "", t)          # 3 025 000 -> 3025000
    return t.rstrip(" .!")


def thanh_so(text):
    """Đổi chuỗi thành số SymPy (bỏ chữ đơn vị phía sau). Trả None nếu không đọc được."""
    t = re.sub(r"[^\d+\-*/^().,\s]", " ", chuan_hoa(text)).strip().replace(",", ".")
    if not t:
        return None
    try:
        return nsimplify(parse_expr(t, transformations=_TRANS, evaluate=True), rational=True)
    except Exception:
        return None


def thanh_tap_hop(text):
    """Đọc tập hợp dạng {4; 5; 6} hoặc {4, 5, 6} thành set các số."""
    m = re.search(r"\{(.*)\}", chuan_hoa(text))
    phan_tu = [p for p in re.split(r"[;,]", m.group(1) if m else chuan_hoa(text)) if p.strip()]
    so = [thanh_so(p) for p in phan_tu]
    return None if (not so or None in so) else set(so)


def bang_nhau(hoc_sinh, dap_an, loai):
    """True = đúng, False = sai, None = máy chưa đọc được bài làm."""
    doc = thanh_tap_hop if loai == "set" else thanh_so
    a, b = doc(hoc_sinh), doc(dap_an)
    if a is None:
        return None
    return a == b if loai == "set" else simplify(a - b) == 0


# =====================================================================
# 2. BỘ BÀI TỰ SOẠN (song ngữ) — sửa bài ngay tại đây
#    Mỗi trường chữ có 2 bản: "en" (tiếng Anh) và "vi" (tiếng Việt)
# =====================================================================
BAI = [
    {
        "id": "DEMO_001", "level": "L1", "type": "number", "answer": "32",
        "skill": {"en": "Powers with natural exponents", "vi": "Lũy thừa với số mũ tự nhiên"},
        "problem": {"en": "Evaluate and write the result as a single number: $2^3 \\cdot 2^2$",
                    "vi": "Tính và viết kết quả dưới dạng một số: $2^3 \\cdot 2^2$"},
        "hints": {
            "en": ["What is the base of both powers?",
                   "When you multiply powers with the same base, do you add or multiply the exponents?",
                   "Write it as $2^{?}$, then find its value."],
            "vi": ["Hai lũy thừa này có cùng cơ số là bao nhiêu?",
                   "Khi nhân hai lũy thừa cùng cơ số, ta cộng hay nhân các số mũ?",
                   "Em viết gọn thành $2^{?}$ rồi tính giá trị nhé."]},
        "solution": ["$2^3 \\cdot 2^2 = 2^{3+2} = 2^5$", "$2^5 = 32$"],
        "errors": [
            {"answer": "64", "code": "F7",
             "en": "Did you **multiply** the exponents 3 and 2? Try writing $2^3$ and $2^2$ as products of 2s and count how many 2s there are.",
             "vi": "Có phải em đã **nhân** hai số mũ 3 và 2 không? Em thử viết $2^3$ và $2^2$ thành tích các thừa số 2 rồi đếm xem có bao nhiêu thừa số 2."},
            {"answer": "1024", "code": "C14",
             "en": "Did you multiply the bases ($2 \\cdot 2 = 4$) before adding the exponents? When multiplying powers with the same base, does the base change?",
             "vi": "Có phải em đã nhân hai cơ số $2 \\cdot 2 = 4$ rồi mới cộng số mũ không? Khi nhân lũy thừa cùng cơ số, cơ số có thay đổi không em?"}]},
    {
        "id": "DEMO_002", "level": "L1", "type": "number", "answer": "18",
        "skill": {"en": "Order of operations", "vi": "Thứ tự thực hiện phép tính"},
        "problem": {"en": "Evaluate: $18 - 6 \\div 3 + 2$", "vi": "Tính: $18 - 6 : 3 + 2$"},
        "hints": {
            "en": ["Which operations do you see? Which one comes first?",
                   "Do $6 \\div 3$ first, then the addition and subtraction.",
                   "For addition and subtraction, work from left to right."],
            "vi": ["Trong biểu thức có những phép tính nào? Phép nào phải làm trước?",
                   "Em tính $6 : 3$ trước, rồi mới làm phép cộng, trừ.",
                   "Với cộng và trừ, em làm lần lượt từ trái sang phải."]},
        "solution": ["$6 \\div 3 = 2$", "$18 - 2 + 2 = 16 + 2 = 18$"],
        "errors": [
            {"answer": "6", "code": "P5",
             "en": "Did you do $18 - 6$ first and then divide by 3? With no parentheses, which comes first: division or subtraction?",
             "vi": "Có phải em đã làm $18 - 6$ trước rồi mới chia cho 3 không? Không có ngoặc thì phép chia hay phép trừ được làm trước?"},
            {"answer": "14", "code": "P4",
             "en": "Did you add $2 + 2$ first and subtract the result from 18? There are no parentheses here, so in what order do we add and subtract?",
             "vi": "Có phải em đã tính $2 + 2$ trước rồi lấy 18 trừ đi kết quả không? Biểu thức không có ngoặc, vậy cộng và trừ làm theo thứ tự nào?"}]},
    {
        "id": "DEMO_003", "level": "L2", "type": "set", "answer": "{4; 5; 6; 7}",
        "skill": {"en": "Sets – listing elements", "vi": "Tập hợp – cách cho tập hợp"},
        "problem": {"en": "List the elements of set $A$: the whole numbers greater than 3 and not greater than 7. (Type it like {1, 2, 3})",
                    "vi": "Viết tập hợp $A$ các số tự nhiên lớn hơn 3 và không lớn hơn 7 bằng cách liệt kê phần tử. (Ví dụ cách nhập: {1; 2; 3})"},
        "hints": {
            "en": ["\"Greater than 3\": is 3 itself in $A$?",
                   "\"Not greater than 7\": does it mean less than 7, or less than **or equal to** 7?",
                   "List the whole numbers $x$ with $3 < x \\le 7$."],
            "vi": ["\"Lớn hơn 3\" thì số 3 có thuộc $A$ không?",
                   "\"Không lớn hơn 7\" nghĩa là nhỏ hơn 7, hay nhỏ hơn **hoặc bằng** 7?",
                   "Em liệt kê các số tự nhiên $x$ thỏa mãn $3 < x \\le 7$."]},
        "solution": ["$3 < x \\le 7$", "$A = \\{4, 5, 6, 7\\}$"],
        "errors": [
            {"answer": "{4; 5; 6}", "code": "W1",
             "en": "Read \"not greater than 7\" again: is 7 greater than 7? So does 7 belong to $A$?",
             "vi": "Em đọc lại cụm \"không lớn hơn 7\" nhé: số 7 có lớn hơn 7 không? Vậy 7 có thỏa mãn không?"},
            {"answer": "{3; 4; 5; 6; 7}", "code": "W1",
             "en": "The problem says \"greater than 3\". Is 3 greater than 3?",
             "vi": "Đề bài nói \"lớn hơn 3\". Số 3 có lớn hơn 3 không em?"}]},
    {
        "id": "DEMO_004", "level": "L2", "type": "number", "answer": "6",
        "skill": {"en": "Greatest common factor (GCF)", "vi": "Ước chung lớn nhất (ƯCLN)"},
        "problem": {"en": "Find the GCF of 12 and 18.", "vi": "Tìm ƯCLN(12, 18)."},
        "hints": {
            "en": ["List the factors of 12 and the factors of 18.",
                   "Which numbers are factors of both 12 and 18?",
                   "Among those common factors, which is the greatest?"],
            "vi": ["Em liệt kê các ước của 12 và các ước của 18.",
                   "Những số nào vừa là ước của 12, vừa là ước của 18?",
                   "Trong các ước chung đó, số nào lớn nhất?"]},
        "solution": ["$12 = 2^2 \\cdot 3$, $18 = 2 \\cdot 3^2$", "GCF $= 2 \\cdot 3 = 6$"],
        "errors": [
            {"answer": "36", "code": "F5",
             "en": "Is 36 a **factor** of 12? You may be mixing up the GCF with the LCM. Check whether the problem asks for factors or multiples.",
             "vi": "36 có phải là **ước** của 12 không em? Có thể em đang nhầm ƯCLN với BCNN. Em đọc lại xem đề hỏi ước hay bội nhé."},
            {"answer": "3", "code": "R1",
             "en": "3 is a common factor of 12 and 18. But have you checked all the common factors? Is there one greater than 3?",
             "vi": "3 đúng là một ước chung của 12 và 18. Nhưng em đã xét hết các ước chung chưa? Còn ước chung nào lớn hơn 3 không?"},
            {"answer": "2", "code": "R1",
             "en": "2 is a common factor of 12 and 18. But have you checked all the common factors? Is there one greater than 2?",
             "vi": "2 đúng là một ước chung của 12 và 18. Nhưng em đã xét hết các ước chung chưa? Còn ước chung nào lớn hơn 2 không?"}]},
    {
        "id": "DEMO_005", "level": "L2", "type": "number", "answer": "12",
        "skill": {"en": "Least common multiple (LCM)", "vi": "Bội chung nhỏ nhất (BCNN)"},
        "problem": {"en": "Find the LCM of 4 and 6.", "vi": "Tìm BCNN(4, 6)."},
        "hints": {
            "en": ["Write the first few non-zero multiples of 4 and of 6.",
                   "Which numbers appear in both lists?",
                   "Among the common multiples, which is the smallest?"],
            "vi": ["Em viết vài bội đầu tiên (khác 0) của 4 và của 6.",
                   "Số nào xuất hiện ở cả hai dãy bội?",
                   "Trong các bội chung khác 0, số nào nhỏ nhất?"]},
        "solution": ["Multiples of 4: 4, 8, **12**, 16, …  ·  Multiples of 6: 6, **12**, 18, …", "LCM $= 12$"],
        "errors": [
            {"answer": "24", "code": "F7",
             "en": "24 is a common multiple of 4 and 6. But did you just multiply $4 \\cdot 6$? Is there a common multiple smaller than 24?",
             "vi": "24 đúng là một bội chung của 4 và 6. Nhưng có phải em đã lấy luôn tích $4 \\cdot 6$ không? Có bội chung nào nhỏ hơn 24 không?"},
            {"answer": "2", "code": "F5",
             "en": "Is 2 a **multiple** of 4? You may be mixing up the LCM with the GCF.",
             "vi": "2 có phải là **bội** của 4 không em? Có thể em đang nhầm BCNN với ƯCLN."}]},
    {
        "id": "DEMO_006", "level": "L1", "type": "number", "answer": "-3",
        "skill": {"en": "Adding integers", "vi": "Phép cộng số nguyên"},
        "problem": {"en": "Evaluate: $(-7) + 4$", "vi": "Tính: $(-7) + 4$"},
        "hints": {
            "en": ["Do the two numbers have the same sign or different signs?",
                   "With different signs, subtract the smaller absolute value from the larger: $7 - 4 = ?$",
                   "The result takes the sign of the number with the larger absolute value. Is that $-7$ or $4$?"],
            "vi": ["Hai số này cùng dấu hay khác dấu?",
                   "Với hai số khác dấu, em lấy số lớn trừ số nhỏ (không kể dấu): $7 - 4 = ?$",
                   "Kết quả mang dấu của số có giá trị tuyệt đối lớn hơn. Đó là $-7$ hay $4$?"]},
        "solution": ["$|-7| - |4| = 7 - 4 = 3$", "$|-7| > |4|$ so the result is negative: $-3$"],
        "errors": [
            {"answer": "3", "code": "P3",
             "en": "The 3 part is right. What about the sign? Imagine you owe \\$7 and you have \\$4: do you still owe money, or have some left?",
             "vi": "Phần số 3 em tính đúng rồi. Còn dấu thì sao? Hình dung em nợ 7 nghìn và có 4 nghìn: em còn nợ hay còn dư?"},
            {"answer": "-11", "code": "F7",
             "en": "Did you add $7 + 4$ as if the signs were the same? Check again: do $-7$ and $4$ have the same sign?",
             "vi": "Có phải em đã cộng $7 + 4$ như khi hai số cùng dấu không? Em xem lại: $-7$ và $4$ cùng dấu hay khác dấu?"}]},
    {
        "id": "DEMO_007", "level": "L2", "type": "number", "answer": "11/12",
        "skill": {"en": "Adding fractions", "vi": "Phép cộng phân số"},
        "problem": {"en": "Evaluate: $\\dfrac{3}{4} + \\dfrac{1}{6}$ (type fractions like 5/7)",
                    "vi": "Tính: $\\dfrac{3}{4} + \\dfrac{1}{6}$ (ví dụ cách nhập phân số: 5/7)"},
        "hints": {
            "en": ["Do the two fractions have the same denominator?",
                   "What is the least common denominator of 4 and 6?",
                   "Rewrite both fractions with denominator 12, then add the numerators."],
            "vi": ["Hai phân số này đã cùng mẫu chưa?",
                   "Mẫu chung nhỏ nhất của 4 và 6 là bao nhiêu?",
                   "Em quy đồng cả hai phân số về mẫu 12, rồi cộng các tử số."]},
        "solution": ["$\\dfrac{3}{4} = \\dfrac{9}{12}$, $\\dfrac{1}{6} = \\dfrac{2}{12}$",
                     "$\\dfrac{9}{12} + \\dfrac{2}{12} = \\dfrac{11}{12}$"],
        "errors": [
            {"answer": "4/10", "code": "C4",
             "en": "Did you add numerator to numerator and denominator to denominator? Think: is $\\frac{1}{2} + \\frac{1}{2}$ equal to $\\frac{2}{4}$?",
             "vi": "Có phải em đã cộng tử với tử, mẫu với mẫu không? Em thử nghĩ: $\\frac{1}{2} + \\frac{1}{2}$ có bằng $\\frac{2}{4}$ không?"},
            {"answer": "4/24", "code": "P9",
             "en": "24 works as a common denominator, but when you rewrite the fractions, do the numerators change too? Check: $\\frac{3}{4} = \\frac{?}{24}$.",
             "vi": "Mẫu 24 là mẫu chung rồi, nhưng khi quy đồng thì tử số có phải nhân lên không em? Em kiểm tra lại $\\frac{3}{4} = \\frac{?}{24}$."}]},
    {
        "id": "DEMO_008", "level": "L3", "type": "number", "answer": "15",
        "skill": {"en": "Word problems with fractions", "vi": "Bài toán về phân số"},
        "problem": {"en": "Class 6A has 40 students, and $\\dfrac{3}{8}$ of them like football. How many students like football?",
                    "vi": "Lớp 6A có 40 học sinh, trong đó $\\dfrac{3}{8}$ số học sinh thích bóng đá. Hỏi lớp có bao nhiêu học sinh thích bóng đá?"},
        "hints": {
            "en": ["You know the total and a fraction. What does the question ask for?",
                   "To find $\\frac{3}{8}$ of 40, which operation do you use?",
                   "Compute $40 \\cdot \\frac{3}{8}$."],
            "vi": ["Đề cho biết tổng số học sinh và một phân số. Đề hỏi tìm gì?",
                   "Muốn tìm $\\frac{3}{8}$ của 40, ta làm phép tính gì?",
                   "Em tính $40 \\cdot \\frac{3}{8}$ nhé."]},
        "solution": ["$40 \\cdot \\dfrac{3}{8} = 15$"],
        "errors": [
            {"answer": "25", "code": "A2",
             "en": "Is 25 the number of students who do **not** like football? Read again which students the question asks about.",
             "vi": "25 là số học sinh **không** thích bóng đá đúng không em? Em đọc lại xem đề hỏi số học sinh nào nhé."},
            {"answer": "5", "code": "P24",
             "en": "5 is $\\frac{1}{8}$ of 40. The question asks for $\\frac{3}{8}$. Which step is missing?",
             "vi": "5 là $\\frac{1}{8}$ của 40. Đề hỏi $\\frac{3}{8}$, vậy em còn thiếu bước nào?"}]},
]

# =====================================================================
# 3. CHỮ TRÊN GIAO DIỆN (song ngữ)
# =====================================================================
T = {
    "en": {
        "title": "Math 6 Tutor", "tagline": "Find your first mistake. Fix it yourself. Learn for good.",
        "choose": "Choose a problem", "done": "Solved {a} of {b}",
        "skill": "Skill", "level": "Level", "your_answer": "Your answer", "submit": "Check my answer",
        "hint": "💡 Give me a hint", "solution": "📖 Show solution", "answer": "Answer",
        "sol_locked": "Try at least twice before opening the solution.",
        "correct": "🎉 Correct! Great job.", "unread": "I couldn't read your answer. Check the input example in the problem.",
        "wrong": "Not quite.", "wrong_generic": "Not quite. Press **Give me a hint** and I'll guide you step by step.",
        "pattern": "Common mistake: {g} (code {c})", "hint_n": "Hint {n}",
        "lang": "Language", "about": "About this demo",
        "about_text": (
            "An adaptive-learning prototype for Grade 6 mathematics. Instead of simply marking answers "
            "right or wrong, it recognises **common mistakes** and responds like a tutor: with a guiding "
            "question, never revealing the answer first.\n\n"
            "- **Hybrid grading:** answers are checked symbolically with SymPy (e.g. 22/24 = 11/12, "
            "sets in any order).\n"
            "- **Error taxonomy:** each known mistake is labelled with a code from a 7-group taxonomy "
            "(Factual, Procedural, Conceptual, Word-problem, Reasoning, Answer, Uncertain).\n"
            "- **Socratic hints:** three levels of hints, from noticing to doing.\n"
            "- **Works without AI:** everything here runs without an LLM, so it works offline-style "
            "and at zero cost.\n\n"
            "All problems in this public demo were written by the author."),
        "groups": {"F": "factual knowledge", "P": "procedure", "C": "concept", "W": "reading the problem",
                   "R": "reasoning", "A": "answering what was asked", "U": "unclear"},
    },
    "vi": {
        "title": "Gia sư Toán 6", "tagline": "Tìm ra chỗ sai đầu tiên. Tự sửa. Nhớ lâu.",
        "choose": "Chọn bài", "done": "Đã làm đúng {a}/{b} bài",
        "skill": "Kỹ năng", "level": "Mức độ", "your_answer": "Đáp án của em", "submit": "Nộp bài",
        "hint": "💡 Gợi ý cho em", "solution": "📖 Xem lời giải", "answer": "Đáp án",
        "sol_locked": "Em thử làm ít nhất 2 lần trước nhé.",
        "correct": "🎉 Chính xác! Em làm tốt lắm.", "unread": "Thầy/cô chưa đọc được cách em viết. Em xem lại ví dụ cách nhập trong đề nhé.",
        "wrong": "Chưa đúng rồi.", "wrong_generic": "Chưa đúng rồi. Em bấm **Gợi ý cho em** để thầy/cô hỏi em từng bước nhé.",
        "pattern": "Sai lầm hay gặp: {g} (mã {c})", "hint_n": "Gợi ý {n}",
        "lang": "Ngôn ngữ", "about": "Giới thiệu bản demo",
        "about_text": (
            "Bản mẫu học tập thích ứng cho Toán 6. Thay vì chỉ chấm đúng/sai, hệ thống nhận ra **các sai lầm "
            "hay gặp** và phản hồi như một gia sư: bằng câu hỏi gợi mở, không đưa đáp án ngay.\n\n"
            "- **Chấm lai:** so đáp án bằng SymPy (22/24 = 11/12, tập hợp không phân biệt thứ tự).\n"
            "- **Taxonomy lỗi:** mỗi sai lầm gắn một mã thuộc 7 nhóm (F, P, C, W, R, A, U).\n"
            "- **Gợi ý Socratic:** 3 bậc, từ nhận ra đến tự làm.\n"
            "- **Chạy không cần AI:** miễn phí, không phụ thuộc API.\n\n"
            "Toàn bộ bài trong bản demo công khai do tác giả tự soạn."),
        "groups": {"F": "kiến thức / quy tắc", "P": "thao tác", "C": "hiểu khái niệm", "W": "đọc hiểu đề",
                   "R": "suy luận", "A": "trả lời đúng câu hỏi", "U": "chưa xác định"},
    },
}

# =====================================================================
# 4. GIAO DIỆN: màu sắc + font chữ (CSS)
# =====================================================================
st.set_page_config(page_title="Math 6 Tutor", page_icon="🧮", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap');
html, body, [class*="css"], .stApp, .stMarkdown, p, li, label, input, button, textarea {
    font-family: 'Nunito', sans-serif !important;
}
/* Nền sáng, tươi */
.stApp { background: linear-gradient(180deg, #FFF8EE 0%, #F2FBFF 100%); color: #23324A; }
.stApp p, .stApp li, .stApp label, .stApp span { color: #23324A; }
[data-testid="stHeader"] { background: transparent; }
/* Thanh bên */
[data-testid="stSidebar"] { background: linear-gradient(180deg, #5B5FEF 0%, #7B4DE0 100%); }
[data-testid="stSidebar"] * { color: #FFFFFF !important; }
/* Khung tiêu đề */
.hero { background: linear-gradient(120deg, #FF7A59 0%, #FFB347 55%, #FFD86B 100%);
        border-radius: 22px; padding: 22px 28px; margin-bottom: 18px;
        box-shadow: 0 10px 25px rgba(255,122,89,.25); }
.hero h1, .hero h1 *, .hero p * { color: #FFFFFF !important; }
.hero h1 { color: #FFFFFF !important; font-weight: 900; font-size: 2.3rem; margin: 0; }
.hero p  { color: #FFFFFF !important; font-weight: 700; font-size: 1.05rem; margin: 4px 0 0 0; opacity: .95; }
/* Thẻ đề bài */
.card { margin: 4px 0 0 0; }
.card .problem { font-size: 1.35rem; font-weight: 700; color: #23324A; line-height: 1.6; }
.chip { display: inline-block; padding: 3px 12px; border-radius: 999px; font-size: .85rem;
        font-weight: 800; margin-right: 6px; margin-bottom: 10px; }
.chip-skill { background: #E3F8F6; color: #149488 !important; }
.chip-L1 { background: #E6F6E9; color: #2E9E48 !important; }
.chip-L2 { background: #FFF1D6; color: #C77C00 !important; }
.chip-L3 { background: #FFE3E0; color: #D9452F !important; }
/* Nút bấm */
.stButton > button, .stFormSubmitButton > button {
    border-radius: 14px; font-weight: 800; border: none; padding: .55rem 1.2rem;
    background: #2EC4B6; color: #FFFFFF !important; box-shadow: 0 4px 12px rgba(46,196,182,.35);
    transition: transform .08s ease;
}
.stButton > button p, .stFormSubmitButton > button p { color: #FFFFFF !important; font-weight: 800; }
.stButton > button:hover, .stFormSubmitButton > button:hover { transform: translateY(-1px); background: #25AFA2; }
.stButton > button:disabled { background: #C9D3DD; box-shadow: none; }
/* Ô nhập */
.stTextInput input { border-radius: 12px; font-size: 1.15rem; font-weight: 700; background: #FFFFFF;
                     color: #23324A; border: 2px solid #DDE5EE; }
[data-testid="stForm"] { background: #FFFFFF; border-radius: 20px; border: none;
                         box-shadow: 0 6px 20px rgba(35,50,74,.08); }
/* Hộp phản hồi, gợi ý bo tròn */
[data-testid="stAlert"] > div { border-radius: 16px; font-size: 1.05rem; }
/* Đề bài to, rõ */
h4 { font-weight: 800 !important; font-size: 1.45rem !important; line-height: 1.6 !important; }
.footer { text-align: center; color: #8A97A8 !important; font-size: .85rem; margin-top: 30px; }
</style>
""", unsafe_allow_html=True)

# =====================================================================
# 5. TRANG
# =====================================================================
ss = st.session_state
# Tên khóa có số phiên bản: đổi cấu trúc thì tăng số, tránh lỗi do dữ liệu cũ còn trong trình duyệt
KHOA = "trang_thai_v2"
ss.setdefault(KHOA, {})   # id bài -> trạng thái làm bài trong phiên

# ---- Thanh bên ----
lang = st.sidebar.radio("🌐 Language / Ngôn ngữ", ["en", "vi"], horizontal=True,
                        format_func=lambda x: "English" if x == "en" else "Tiếng Việt", key="lang")
t = T[lang]
st.sidebar.markdown(f"## 🧮 {t['title']}")
nhan = [f"{'✅ ' if ss[KHOA].get(b['id'], {}).get('dung') else ''}{b['skill'][lang]}" for b in BAI]
chon = st.sidebar.radio(t["choose"], range(len(BAI)), format_func=lambda i: nhan[i], key="chon_bai")
so_dung = sum(1 for v in ss[KHOA].values() if v.get("dung"))
st.sidebar.progress(so_dung / len(BAI), text=t["done"].format(a=so_dung, b=len(BAI)))

bai = BAI[chon]
tt = ss[KHOA].setdefault(bai["id"], {"so_lan": 0, "goi_y": 0, "dung": False, "phan_hoi": None})

# ---- Tiêu đề ----
st.markdown(f'<div class="hero"><h1>🧮 {t["title"]}</h1><p>{t["tagline"]}</p></div>', unsafe_allow_html=True)

# ---- Đề bài (chip kỹ năng + mức độ) ----
st.markdown(
    f'<div class="card"><span class="chip chip-skill">{t["skill"]}: {bai["skill"][lang]}</span>'
    f'<span class="chip chip-{bai["level"]}">{t["level"]} {bai["level"]}</span></div>',
    unsafe_allow_html=True)
st.markdown(f"#### {bai['problem'][lang]}")

with st.form(key=f"form_{bai['id']}"):
    tra_loi = st.text_input(t["your_answer"])
    nop = st.form_submit_button(t["submit"])

if nop and tra_loi.strip():
    tt["so_lan"] += 1
    kq = bang_nhau(tra_loi, bai["answer"], bai["type"])
    if kq is True:
        tt["dung"] = True
        tt["phan_hoi"] = ("success", "correct", None)
        st.rerun()                      # tải lại để thanh bên hiện dấu ✅
    elif kq is None:
        tt["phan_hoi"] = ("warning", "unread", None)
    else:
        loi = next((e for e in bai["errors"] if bang_nhau(tra_loi, e["answer"], bai["type"])), None)
        tt["phan_hoi"] = ("error", "pattern", loi) if loi else ("error", "wrong_generic", None)

# Phản hồi lưu theo "khóa" nên đổi ngôn ngữ vẫn hiển thị đúng
if tt.get("phan_hoi") and len(tt["phan_hoi"]) == 3:
    kieu, khoa, loi = tt["phan_hoi"]
    if loi:
        nhom = t["groups"][loi["code"][0]]
        noi_dung = f"{t['wrong']} {loi[lang]}\n\n*{t['pattern'].format(g=nhom, c=loi['code'])}*"
    else:
        noi_dung = t[khoa]
    getattr(st, kieu)(noi_dung)

# ---- Gợi ý từng bậc + lời giải ----
c1, c2 = st.columns(2)
if c1.button(t["hint"], disabled=tt["goi_y"] >= 3, key=f"hint_{bai['id']}", use_container_width=True):
    tt["goi_y"] += 1
    st.rerun()
duoc_xem = tt["dung"] or tt["so_lan"] >= 2
xem = c2.toggle(t["solution"], disabled=not duoc_xem, key=f"sol_{bai['id']}",
                help=None if duoc_xem else t["sol_locked"])
for i, g in enumerate(bai["hints"][lang][: tt["goi_y"]], start=1):
    st.info(f"**{t['hint_n'].format(n=i)}:** {g}", icon="💡")
if xem:
    for buoc in bai["solution"]:
        st.markdown(f"- {buoc}")
    st.markdown(f"**{t['answer']}:** {bai['answer'].replace(';', ',')}")

with st.expander(f"ℹ️ {t['about']}"):
    st.markdown(t["about_text"])

st.markdown('<p class="footer">Inspired by adaptive learning platforms · Built with Python, Streamlit & SymPy</p>',
            unsafe_allow_html=True)
