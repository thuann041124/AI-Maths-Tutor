# app.py — Bản demo Gia sư Toán 6: chọn bài, nhập đáp án, nhận gợi ý từng bậc
import json
from pathlib import Path

import streamlit as st

from answer_check import bang_nhau

st.set_page_config(page_title="Gia sư Toán 6 – demo", page_icon="📐")

# Tên đầy đủ của 7 nhóm lỗi (theo chữ cái đầu của mã lỗi)
NHOM_LOI = {
    "F": "kiến thức / quy tắc", "P": "thao tác tính toán", "C": "hiểu khái niệm",
    "W": "đọc hiểu đề", "R": "suy luận", "A": "trả lời đúng câu hỏi", "U": "chưa xác định",
}


@st.cache_data
def nap_bai():
    """Đọc bộ bài tự soạn (chỉ bộ này được đưa lên web công khai)."""
    duong_dan = Path(__file__).parent / "data" / "demo_tu_soan.json"
    return json.loads(duong_dan.read_text(encoding="utf-8"))["problems"]


BAI = nap_bai()

# Bộ nhớ của phiên làm bài (mất khi tải lại trang; bản demo chưa lưu cơ sở dữ liệu)
ss = st.session_state
ss.setdefault("trang_thai", {})          # id bài -> {"so_lan": , "goi_y": , "dung": }

# ---------- Thanh bên: chọn bài ----------
st.sidebar.title("📐 Gia sư Toán 6")
nhan = [f"{'✅' if ss.trang_thai.get(b['id'], {}).get('dung') else '⬜'} {b['skill']} ({b['difficulty']})" for b in BAI]
chon = st.sidebar.radio("Chọn bài", range(len(BAI)), format_func=lambda i: nhan[i])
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
