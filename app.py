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
        {"mssv": "031041250052", "ho_ten": "Huỳnh Kim Ngân", "vai_tro": "Nhóm trưởng", "phan_cong": "Tìm hiểu ý tưởng và tài liệu BFS, DFS cho nhóm; phân công 4 bước phân tích, nghiệm thu Bước 1; thiết kế bản mockup; viết báo cáo Word", "dong_gop": "20%"},
        {"mssv": "031041250036", "ho_ten": "Nguyễn Thuỳ Thiên Lan", "vai_tro": "Thành viên", "phan_cong": "Bước 2: viết tài liệu mô tả hệ thống (SRS, use case), xác định đầu vào và đầu ra; làm bài PowerPoint; phối hợp tìm hiểu và giảng lại BFS cho nhóm", "dong_gop": "20%"},
        {"mssv": "031041250023", "ho_ten": "Thái Hoàng Thu Huệ", "vai_tro": "Thành viên", "phan_cong": "Tìm hiểu và giảng lại DFS cho nhóm; Bước 3: chia mini app thành các module; phối hợp viết báo cáo Word", "dong_gop": "20%"},
        {"mssv": "031041250054", "ho_ten": "Nguyễn Diệu Ngân", "vai_tro": "Thành viên", "phan_cong": "Tìm hiểu và giảng lại BFS cho nhóm; Bước 1: viết thành bài toán xác định rõ, tìm hiểu yêu cầu nộp bài; phối hợp làm video", "dong_gop": "20%"},
        {"mssv": "031041250046", "ho_ten": "Nguyễn Ngọc Trà Mi", "vai_tro": "Thành viên", "phan_cong": "Bước 4: gom phần lặp lại thành module dùng chung; làm video; phối hợp tìm hiểu và giảng lại DFS cho nhóm", "dong_gop": "20%"},
    ],
    "viec_chung": "Cả nhóm cùng làm: thảo luận và chọn đề tài; nghiệm thu kết quả 4 bước phân tích; xây dựng ứng dụng cùng AI và đưa web lên mạng; kiểm thử từng chức năng.",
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


def doc_tep_giao_dien(ten):
    """Đọc một tệp trong thư mục giao_dien (đọc lại mỗi lần chạy để luôn lấy bản mới nhất)."""
    with open(os.path.join(THU_MUC, "giao_dien", ten), encoding="utf-8") as f:
        return f.read()


@st.cache_resource
def tao_giao_dien(noi_dung_css, noi_dung_js):
    """Đăng ký component giao diện.
    Streamlit nhớ kết quả theo NỘI DUNG hai tệp truyền vào: khi đẩy giao_dien.js mới lên GitHub,
    nội dung đổi nên component được đăng ký lại, không còn hiện giao diện cũ."""
    return st.components.v2.component("de_tai_30_giao_dien", html='<div id="goc"></div>',
                                      css=noi_dung_css, js=noi_dung_js)


@st.cache_data
def doc_tep_mau():
    """Đọc sẵn 3 tệp mẫu. Mỗi tệp có bản CSV (dùng để nạp và tải về) và bản Excel (chỉ để tải về)."""
    ket = {}
    for khoa, ten in TEP_MAU.items():
        duong_dan_csv = os.path.join(THU_MUC, "du_lieu_mau", ten)
        with open(duong_dan_csv, "rb") as f:
            noi_dung_csv = f.read()
        duong_dan_xlsx = duong_dan_csv.replace(".csv", ".xlsx")
        ket[khoa] = {
            "bytes": noi_dung_csv,
            "csv": noi_dung_csv.decode("utf-8-sig"),
            "xlsx": doc_base64(duong_dan_xlsx),
        }
    return ket


@st.cache_data
def doc_khung():
    """Khung nhập liệu trống (chỉ có dòng tên cột) để người dùng tải về, điền rồi nạp lại."""
    goc = os.path.join(THU_MUC, "du_lieu_mau", "khung_nhap_lieu")
    noi_dung_csv = None
    if os.path.exists(goc + ".csv"):
        with open(goc + ".csv", encoding="utf-8") as f:
            noi_dung_csv = f.read()
    return {"csv": noi_dung_csv, "xlsx": doc_base64(goc + ".xlsx")}


def doc_base64(duong_dan):
    """Đọc một tệp nhị phân (Excel) và mã hóa base64 để gửi sang giao diện. Không có tệp thì trả về None."""
    if not os.path.exists(duong_dan):
        return None
    with open(duong_dan, "rb") as f:
        return base64.b64encode(f.read()).decode()


def lam_sach(x):
    """Đổi mọi datetime thành chuỗi "dd/mm/yyyy hh:mm" để gửi sang giao diện (dạng JSON)."""
    if isinstance(x, datetime):
        return x.strftime("%d/%m/%Y %H:%M")
    if isinstance(x, dict):
        ket = {}
        for khoa, gia_tri in x.items():
            ket[khoa] = lam_sach(gia_tri)
        return ket
    if isinstance(x, (list, tuple)):
        ket = []
        for gia_tri in x:
            ket.append(lam_sach(gia_tri))
        return ket
    return x


def ngay_iso(d):
    """date -> "YYYY-MM-DD" (định dạng ô chọn ngày của trình duyệt); None -> ""."""
    if d is None:
        return ""
    return d.isoformat()


# =============================================================================
# Trạng thái giữ lại giữa các lần chạy lại của Streamlit
# =============================================================================
ss = st.session_state
GIA_TRI_BAN_DAU = {
    "do_thi": None,      # đồ thị của tệp đã nạp (toàn bộ tệp)
    "ten_tep": None,
    "loai_tep": None,
    "nap": None,         # kết quả lần nạp tệp gần nhất, để hiện trên màn Nạp dữ liệu
    "nonce_tep": None,   # mã của lần chọn tệp gần nhất, để không nạp lại cùng một tệp
    "bo_cuc": None,      # tọa độ vẽ sơ đồ
    "dat_lai": None,     # tài khoản gợi ý mặc định sau khi nạp
    "hieu_nang": None,
    "nonce_hn": 0,
}
for khoa, gia_tri in GIA_TRI_BAN_DAU.items():
    if khoa not in ss:
        ss[khoa] = gia_tri


# =============================================================================
# Bước 1. Đọc thao tác mới nhất từ giao diện
# =============================================================================
try:
    yc = dict(ss["giao_dien"]["yeu_cau"] or {})
except (KeyError, TypeError):
    yc = {}


# =============================================================================
# Bước 2. Nạp tệp khi người dùng chọn tệp mới
# =============================================================================
def lay_noi_dung_tep(tep):
    """Trả về (tên tệp, nội dung bytes) của tệp người dùng chọn: tệp mẫu hoặc tệp tải lên."""
    if tep.get("mau") in TEP_MAU:
        khoa = tep["mau"]
        return TEP_MAU[khoa], doc_tep_mau()[khoa]["bytes"]
    # Giao diện gửi tệp dạng base64 để Python tự nhận CSV/Excel và bảng mã
    ten_tep = tep.get("ten") or "tep.csv"
    try:
        noi_dung = base64.b64decode(tep["b64"])
    except (ValueError, TypeError):
        noi_dung = b""
    return ten_tep, noi_dung


def nap_tep(tep):
    """Đọc tệp bằng thuat_toan.doc_tep, dựng đồ thị và lưu vào session_state."""
    ss.nonce_tep = tep["nonce"]
    ten_tep, noi_dung = lay_noi_dung_tep(tep)

    if len(noi_dung) > GIOI_HAN_MB * 1024 * 1024:
        kq = tt.ket_qua(False, tt.EX_TEP, f"Tệp {ten_tep} lớn hơn {GIOI_HAN_MB} MB.", ten_tep=ten_tep,
                        loai_tep=None, tong_dong=0, giao_dich=[], loi=[], dau_phan_cach=None, trang_tinh=None)
    else:
        kq = tt.doc_tep(noi_dung, ten_tep)

    G_moi = None
    if kq["ok"]:
        G_moi = tt.tao_do_thi(kq["giao_dich"])

    so_tai_khoan = 0
    if G_moi is not None:
        so_tai_khoan = len(G_moi.tai_khoan)
    ss.nap = {
        "ok": kq["ok"], "ma_loi": kq["ma_loi"], "thong_bao": kq["thong_bao"], "ten_tep": ten_tep,
        "nguon": tep.get("mau"), "tong_dong": kq["tong_dong"], "so_hop_le": len(kq["giao_dich"]),
        "so_loi": len(kq["loi"]), "loi": kq["loi"], "dau_phan_cach": kq["dau_phan_cach"],
        "loai_tep": kq["loai_tep"], "trang_tinh": kq["trang_tinh"], "so_tk": so_tai_khoan,
    }
    if G_moi is None:
        return          # tệp lỗi: giữ nguyên dữ liệu đã nạp trước đó (nếu có)

    ss.do_thi = G_moi
    ss.ten_tep = ten_tep
    ss.loai_tep = {"loai": kq["loai_tep"], "trang_tinh": kq["trang_tinh"], "dau_phan_cach": kq["dau_phan_cach"]}
    ss.bo_cuc = tt.bo_cuc(G_moi)["vi_tri"]
    mac_dinh = tt.chon_mac_dinh(G_moi)
    ss.dat_lai = {"nonce": tep["nonce"], "goc": mac_dinh["goc"], "a": mac_dinh["a"], "b": mac_dinh["b"]}
    # Dữ liệu mới: đưa các ô nhập về giá trị gợi ý, bỏ bộ lọc và khoảng thời gian cũ
    yc.update({"src": mac_dinh["goc"], "a": mac_dinh["a"], "b": mac_dinh["b"],
               "loc": None, "tuKhoa": "", "tuNgay": "", "denNgay": ""})


tep = yc.get("tep") or {}
la_tep_moi = bool(tep.get("nonce")) and tep.get("nonce") != ss.nonce_tep
co_noi_dung = tep.get("mau") in TEP_MAU or tep.get("b64") is not None
if la_tep_moi and co_noi_dung:
    nap_tep(tep)


# =============================================================================
# Bước 3. Chạy thực nghiệm hiệu năng khi người dùng bấm nút
# =============================================================================
if yc.get("chayHn") and yc["chayHn"] != ss.nonce_hn:
    ss.nonce_hn = yc["chayHn"]
    ss.hieu_nang = {"nonce": yc["chayHn"], "bang": tt.thuc_nghiem(cac_n=(100, 1_000, 10_000), lap=5)}


# =============================================================================
# Bước 4. Lọc khoảng thời gian xét rồi gọi thuat_toan.py cho từng chức năng
# =============================================================================
G_day_du = ss.do_thi      # đồ thị của cả tệp
G = None                  # đồ thị chỉ gồm giao dịch trong khoảng ngày đang xét
khoang = None
if G_day_du is not None:
    khoang = tt.loc_theo_khoang(G_day_du, yc.get("tuNgay"), yc.get("denNgay"))
    G = khoang["do_thi"]


def bao_ngoai_khoang(kq, *cac_ma):
    """Tài khoản có trong tệp nhưng không có giao dịch trong khoảng ngày đang xét:
    thay câu "không tìm thấy" bằng câu nói đúng lý do."""
    if not kq or kq.get("ma_loi") != tt.EX_TK_KHONG_TON_TAI or G is G_day_du:
        return kq
    for ma in cac_ma:
        ma = tt.chuan_hoa_ma(ma)
        if G_day_du.co_tai_khoan(ma) and not G.co_tai_khoan(ma):
            kq = dict(kq)
            kq["thong_bao"] = (f"Tài khoản {ma} không có giao dịch nào trong khoảng thời gian đang xét. "
                               "Hãy nới khoảng thời gian ở thanh bên.")
            return kq
    return kq


def tom_tat_du_lieu():
    """Thông tin chung về dữ liệu đang xét, để giao diện vẽ sơ đồ, gợi ý tài khoản và ô khoảng thời gian."""
    tk_ngoai_khoang = []
    for tk in G_day_du.tai_khoan:
        if not G.co_tai_khoan(tk):
            tk_ngoai_khoang.append(tk)

    canh = []      # mỗi cạnh: [gửi, nhận, số giao dịch]
    for (gui, nhan), cac_gd in G.cap_canh().items():
        canh.append([gui, nhan, len(cac_gd)])

    # Số giao dịch liên quan (gửi + nhận) của từng tài khoản, lấy từ thong_ke(): dùng cho ô gợi ý
    so_gd_tk = {}
    for dong in tt.thong_ke(G)["dong"]:
        so_gd_tk[dong["tai_khoan"]] = dong["so_gd_gui"] + dong["so_gd_nhan"]

    return {
        "ten_tep": ss.ten_tep, "loai_tep": ss.loai_tep,
        "so_tk": len(G.tai_khoan), "so_gd": len(G.giao_dich),
        "so_tk_tong": len(G_day_du.tai_khoan), "so_gd_tong": len(G_day_du.giao_dich),
        "tk_ngoai_khoang": tk_ngoai_khoang,
        "khoang": {
            "tu": ngay_iso(khoang["tu"]), "den": ngay_iso(khoang["den"]),
            "ngay_dau": ngay_iso(khoang["ngay_dau"]), "ngay_cuoi": ngay_iso(khoang["ngay_cuoi"]),
            "so_gd_xet": khoang["so_gd_xet"], "so_gd_tong": khoang["so_gd_tong"],
        },
        "tai_khoan": G.tai_khoan, "vi_tri": ss.bo_cuc, "canh": canh, "so_gd_tk": so_gd_tk,
    }


def goi_cac_chuc_nang():
    """Gọi thuat_toan.py cho các màn hình tra cứu. Chưa có dữ liệu thì trả về toàn None."""
    if G is None:
        return {"lien_he": None, "duong_di": None, "nhom": None, "thong_ke": None, "bang_goc": None}

    theo_thoi_gian = bool(yc.get("theoTg"))
    tk_goc = yc.get("src", "TK0045")
    a = yc.get("a", "")
    b = yc.get("b", "")
    lien_he = tt.tim_lien_he(G, tk_goc, yc.get("k", tt.K_MAC_DINH), theo_thoi_gian)
    duong_di = tt.tim_duong_di(G, a, b, theo_thoi_gian)

    loc = yc.get("loc") or {}
    cap = None
    if loc.get("cap"):
        cap = tuple(loc["cap"])
    return {
        "lien_he": bao_ngoai_khoang(lien_he, tk_goc),
        "duong_di": bao_ngoai_khoang(duong_di, a, b),
        "nhom": tt.nhom_lien_ket(G),
        "thong_ke": tt.thong_ke(G, yc.get("sapXep", "ma"), yc.get("tuKhoa", "")),
        "bang_goc": tt.loc_giao_dich(G, tai_khoan=loc.get("tk"), cap=cap),
    }


du_lieu = None
if G is not None:
    du_lieu = tom_tat_du_lieu()

mau_tep = {}
for khoa, tep_mau in doc_tep_mau().items():
    mau_tep[khoa] = {"csv": tep_mau["csv"], "xlsx": tep_mau["xlsx"]}

du_lieu_gui = {
    "da_xu_ly": yc.get("seq", 0),
    "du_lieu": du_lieu,
    "nap": ss.nap,
    "dat_lai": ss.dat_lai,
    "mau_tep": mau_tep,
    "khung": doc_khung(),
    "hieu_nang": ss.hieu_nang,
    "thong_tin": THONG_TIN_NHOM,
}
du_lieu_gui.update(goi_cac_chuc_nang())


# =============================================================================
# Bước 5. Gửi kết quả sang giao diện để hiển thị
# =============================================================================
def khong_lam_gi():
    """Streamlit cần một hàm xử lý khi giao diện gửi thao tác mới; việc xử lý đã nằm ở Bước 1–4."""
    return None


tao_giao_dien(doc_tep_giao_dien("giao_dien.css"), doc_tep_giao_dien("giao_dien.js"))(key="giao_dien", data=lam_sach(du_lieu_gui), on_yeu_cau_change=khong_lam_gi)
