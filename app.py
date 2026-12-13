"""app.py — TẦNG GIAO DIỆN Streamlit · Đề tài 30: Mô hình hóa và tra cứu quan hệ chuyển tiền.

Chạy trên máy:   pip install -r requirements.txt  →  streamlit run app.py
Chạy trên Colab: xem ô "Chạy Streamlit" (Phần 8) trong notebook.
Triển khai công khai (khuyến khích): Streamlit Community Cloud, trỏ tới repo GitHub của nhóm.

Quy tắc: app.py KHÔNG chứa giải thuật — chỉ nhận thao tác từ giao diện, gọi thuat_toan.py
và gửi kết quả sang giao diện (giao_dien/giao_dien.js, chỉ làm nhiệm vụ hiển thị).
"""
import base64
import os
from datetime import datetime

import streamlit as st

import thuat_toan as tt

THU_MUC = os.path.dirname(os.path.abspath(__file__))
TEN_DE_TAI = "Mô hình hóa và tra cứu quan hệ chuyển tiền giữa các tài khoản"
THONG_TIN_NHOM = {                                   # <- nhóm sửa phần này nếu có thay đổi
    "ten_nhom": "BAF713_2611_1_D01_Nhom08",
    "de_tai": "Đề tài 30",
    "thanh_vien": [
        {"mssv": "031041250052", "ho_ten": "Huỳnh Kim Ngân", "vai_tro": "Nhóm trưởng", "phan_cong": "Điều phối nhóm; Chương 1, 2, 9; tổng hợp notebook (Phần 0–2, 10), GitHub và triển khai Streamlit; thuyết trình phần 1: bài toán và mục tiêu", "dong_gop": "20%"},
        {"mssv": "031041250036", "ho_ten": "Nguyễn Thuỳ Thiên Lan", "vai_tro": "Thành viên", "phan_cong": "Dữ liệu mô phỏng và tiền xử lý (doc_tep, doc_csv, doc_excel; tệp mẫu CSV và Excel), lớp đồ thị danh sách kề; Chương 3, mục 4.1–4.3; notebook Phần 4; thuyết trình phần 2: dữ liệu và CTDL", "dong_gop": "20%"},
        {"mssv": "031041250023", "ho_ten": "Thái Hoàng Thu Huệ", "vai_tro": "Thành viên", "phan_cong": "BFS, DFS, đường đi, thống kê và mã giả; mục 4.4, Chương 5; notebook Phần 3, 5; thuyết trình phần 3: giải thuật và độ phức tạp", "dong_gop": "20%"},
        {"mssv": "031041250054", "ho_ten": "Nguyễn Diệu Ngân", "vai_tro": "Thành viên", "phan_cong": "Ứng dụng Streamlit (app.py, giao diện, sơ đồ mạng lưới); Chương 6; notebook Phần 8; thuyết trình phần 4: demo chương trình", "dong_gop": "20%"},
        {"mssv": "031041250046", "ho_ten": "Nguyễn Ngọc Trà Mi", "vai_tro": "Thành viên", "phan_cong": "Kiểm thử tự động và thực nghiệm hiệu năng; Chương 7, 8; slide thuyết trình; notebook Phần 6, 7, 9; thuyết trình phần 5: kết quả, hạn chế, hướng phát triển", "dong_gop": "20%"},
    ],
    "lien_ket": [
        {"ten": "GitHub", "url": "https://github.com/huynhkimngan01062007/Do_an_Cau_truc_du_lieu_va_giai_thuat"},
        {"ten": "Colab (cập nhật sau)", "url": "#"}, {"ten": "Video demo (cập nhật sau)", "url": "#"},
    ],
    "khai_bao_ai": [
        {"cong_cu": "Claude (Anthropic) – Claude Opus 5.5", "muc_dich": "Thiết kế giao diện (mockup), gợi ý cấu trúc và cài đặt mã nguồn, viết ca kiểm thử, dựng khung báo cáo", "phan": "thuat_toan.py, app.py, giao_dien/, test_thuat_toan.py, notebook, khung báo cáo", "kiem_chung": "[Nhóm ghi rõ: đã chạy lại notebook, tự tính tay BFS/DFS trên dữ liệu mẫu, đã sửa những gì]"},
    ],
}
TEP_MAU = {"mau": "giao_dich_mau.csv", "loi": "giao_dich_co_loi.csv", "thieu": "giao_dich_thieu_cot.csv"}
GIOI_HAN_MB = 5  # giới hạn kích thước tệp tải lên

st.set_page_config(page_title="Tra cứu chuyển tiền · Đề tài 30", page_icon="💸", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown("""<style>
header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {display: none !important;}
.stApp {background: #F5F7FA;}
.block-container, [data-testid="stMainBlockContainer"] {padding: 0 !important; max-width: 100% !important;}
</style>""", unsafe_allow_html=True)


@st.cache_resource
def tao_giao_dien():
    """Đăng ký component giao diện một lần cho mỗi tiến trình."""
    def doc(ten):
        with open(os.path.join(THU_MUC, "giao_dien", ten), encoding="utf-8") as f:
            return f.read()
    return st.components.v2.component("de_tai_30_giao_dien", html='<div id="goc"></div>',
                                      css=doc("giao_dien.css"), js=doc("giao_dien.js"))


@st.cache_data
def doc_tep_mau():
    """Nội dung 3 tệp mẫu, mỗi tệp có bản CSV (dùng để nạp và tải về) và bản Excel (tải về)."""
    out = {}
    for k, ten in TEP_MAU.items():
        duong_dan = os.path.join(THU_MUC, "du_lieu_mau", ten)
        with open(duong_dan, "rb") as f:
            csv_bytes = f.read()
        xlsx = duong_dan[:-4] + ".xlsx"
        xlsx_b64 = base64.b64encode(open(xlsx, "rb").read()).decode() if os.path.exists(xlsx) else None
        out[k] = {"bytes": csv_bytes, "csv": csv_bytes.decode("utf-8-sig"), "xlsx": xlsx_b64}
    return out


@st.cache_data
def doc_khung():
    """Khung nhập liệu trống (chỉ có dòng tên cột) để người dùng tải về, điền rồi nạp lại."""
    goc = os.path.join(THU_MUC, "du_lieu_mau", "khung_nhap_lieu")
    csv_txt = open(goc + ".csv", encoding="utf-8").read() if os.path.exists(goc + ".csv") else None
    xlsx_b64 = base64.b64encode(open(goc + ".xlsx", "rb").read()).decode() if os.path.exists(goc + ".xlsx") else None
    return {"csv": csv_txt, "xlsx": xlsx_b64}


def lam_sach(x):
    """Chuyển datetime -> chuỗi để gửi sang giao diện (JSON)."""
    if isinstance(x, datetime):
        return x.strftime("%d/%m/%Y %H:%M")
    if isinstance(x, dict):
        return {k: lam_sach(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [lam_sach(v) for v in x]
    return x


ss = st.session_state
for khoa, gt in {"do_thi": None, "ten_tep": None, "loai_tep": None, "nap": None, "nonce_tep": None, "bo_cuc": None, "dat_lai": None,
                 "hieu_nang": None, "nonce_hn": 0}.items():
    ss.setdefault(khoa, gt)

# ---- 1. Đọc thao tác mới nhất từ giao diện
try:
    yc = dict(ss["giao_dien"]["yeu_cau"] or {})
except (KeyError, TypeError):
    yc = {}

# ---- 2. Nạp tệp (UC-01) khi có tệp mới
tep = yc.get("tep") or {}
if tep.get("nonce") and tep.get("nonce") != ss.nonce_tep and (tep.get("mau") in TEP_MAU or tep.get("b64") is not None):
    ss.nonce_tep = tep["nonce"]
    if tep.get("mau") in TEP_MAU:
        ten_tep, noi_dung = TEP_MAU[tep["mau"]], doc_tep_mau()[tep["mau"]]["bytes"]
    else:
        # Giao diện gửi tệp dạng nhị phân (base64) để Python tự nhận CSV/Excel và bảng mã
        ten_tep = tep.get("ten") or "tep.csv"
        try:
            noi_dung = base64.b64decode(tep["b64"])
        except (ValueError, TypeError):
            noi_dung = b""
    if len(noi_dung) > GIOI_HAN_MB * 1024 * 1024:
        kq = tt.ket_qua(False, tt.EX_TEP, f"Tệp {ten_tep} lớn hơn {GIOI_HAN_MB} MB.", ten_tep=ten_tep,
                        loai_tep=None, tong_dong=0, giao_dich=[], loi=[], dau_phan_cach=None, trang_tinh=None)
    else:
        kq = tt.doc_tep(noi_dung, ten_tep)
    G_moi = tt.tao_do_thi(kq["giao_dich"]) if kq["ok"] else None
    ss.nap = {"ok": kq["ok"], "ma_loi": kq["ma_loi"], "thong_bao": kq["thong_bao"], "ten_tep": ten_tep,
              "nguon": tep.get("mau"), "tong_dong": kq["tong_dong"], "so_hop_le": len(kq["giao_dich"]),
              "so_loi": len(kq["loi"]), "loi": kq["loi"], "dau_phan_cach": kq["dau_phan_cach"],
              "loai_tep": kq["loai_tep"], "trang_tinh": kq["trang_tinh"],
              "so_tk": len(G_moi.tai_khoan) if G_moi else 0}
    if G_moi:
        ss.do_thi, ss.ten_tep = G_moi, ten_tep
        ss.loai_tep = {"loai": kq["loai_tep"], "trang_tinh": kq["trang_tinh"], "dau_phan_cach": kq["dau_phan_cach"]}
        ss.bo_cuc = tt.bo_cuc(G_moi)["vi_tri"]
        md = tt.chon_mac_dinh(G_moi)
        ss.dat_lai = {"nonce": tep["nonce"], **md}
        yc.update({"src": md["goc"], "a": md["a"], "b": md["b"], "loc": None, "tuKhoa": ""})

# ---- 3. Chạy thực nghiệm hiệu năng khi được yêu cầu
if yc.get("chayHn") and yc["chayHn"] != ss.nonce_hn:
    ss.nonce_hn = yc["chayHn"]
    ss.hieu_nang = {"nonce": yc["chayHn"], "bang": tt.thuc_nghiem(cac_n=(100, 1_000, 10_000), lap=5)}

# ---- 4. Gọi thuat_toan.py cho từng chức năng
G = ss.do_thi
du_lieu = None
if G is not None:
    du_lieu = {"ten_tep": ss.ten_tep, "loai_tep": ss.loai_tep, "so_tk": len(G.tai_khoan), "so_gd": len(G.giao_dich),
               "tai_khoan": G.tai_khoan, "vi_tri": ss.bo_cuc,
               "canh": [[a, b, len(ds)] for (a, b), ds in G.cap_canh().items()]}
loc = yc.get("loc") or {}
du_lieu_gui = {
    "da_xu_ly": yc.get("seq", 0),
    "du_lieu": du_lieu,
    "nap": ss.nap,
    "dat_lai": ss.dat_lai,
    "mau_tep": {k: {"csv": v["csv"], "xlsx": v["xlsx"]} for k, v in doc_tep_mau().items()},
    "khung": doc_khung(),
    "lien_he": tt.tim_lien_he(G, yc.get("src", "TK0045"), yc.get("k", tt.K_MAC_DINH)) if G else None,
    "duong_di": tt.tim_duong_di(G, yc.get("a", ""), yc.get("b", "")) if G else None,
    "nhom": tt.nhom_lien_ket(G) if G else None,
    "thong_ke": tt.thong_ke(G, yc.get("sapXep", "ma"), yc.get("tuKhoa", "")) if G else None,
    "bang_goc": tt.loc_giao_dich(G, tai_khoan=loc.get("tk"), cap=tuple(loc["cap"]) if loc.get("cap") else None) if G else None,
    "hieu_nang": ss.hieu_nang,
    "thong_tin": THONG_TIN_NHOM,
}

# ---- 5. Hiển thị
tao_giao_dien()(key="giao_dien", data=lam_sach(du_lieu_gui), on_yeu_cau_change=lambda: None)
