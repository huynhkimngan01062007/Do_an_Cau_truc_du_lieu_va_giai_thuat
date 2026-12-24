"""thuat_toan.py — TẦNG GIẢI THUẬT · Đề tài 30: Mô hình hóa và tra cứu quan hệ chuyển tiền.

Quy tắc (theo mẫu Project cuối kỳ CTDL&GT): mọi cấu trúc dữ liệu và giải thuật nằm ở file này.
app.py (Streamlit) chỉ gọi hàm và hiển thị kết quả. Notebook Colab dùng lại đúng file này
để báo cáo, kiểm thử và đo hiệu năng.

Mô hình:
    - mỗi tài khoản là một ĐỈNH,
    - mỗi giao dịch chuyển tiền là một CẠNH CÓ HƯỚNG (tài khoản gửi -> tài khoản nhận).
Đồ thị lưu bằng DANH SÁCH KỀ (dict chứa list). BFS và DFS do nhóm tự viết, không dùng thư viện đồ thị.

Dữ liệu chỉ là MÔ PHỎNG — không dùng số tài khoản hay thông tin khách hàng thật.

Các phần của file:
    0. Hằng số và hàm tiện ích
    1. Đọc và kiểm tra dữ liệu (CSV, Excel)
    2. Cấu trúc dữ liệu (đồ thị, hàng đợi, ngăn xếp)
    3. Giải thuật (BFS, BFS theo thời gian, lọc khoảng thời gian, DFS, thống kê)
    4. Bố cục sơ đồ (tọa độ để vẽ)
    5. Phương án cơ sở để so sánh
    6. Thực nghiệm đo thời gian (sinh dữ liệu mô phỏng rồi đo)
"""
from __future__ import annotations

import csv
import io
import math
import random
import re
import statistics
import time
from collections import deque
from datetime import date, datetime, timedelta


# =============================================================================
# 0. HẰNG SỐ VÀ HÀM TIỆN ÍCH
# =============================================================================

# 5 cột bắt buộc của tệp giao dịch: tên cột trong tệp -> tên hiển thị cho người dùng
COT_BAT_BUOC = {
    "ma_giao_dich": "Mã giao dịch",
    "tai_khoan_gui": "Tài khoản gửi",
    "tai_khoan_nhan": "Tài khoản nhận",
    "so_tien": "Số tiền",
    "thoi_gian": "Thời gian giao dịch",
}

# Các kiểu viết thời gian được chấp nhận, ví dụ "01/11/2026 14:54"
DINH_DANG_THOI_GIAN = (
    "%d/%m/%Y %H:%M",
    "%d/%m/%Y %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M:%S",
)

K_MAC_DINH = 3          # số bước mặc định khi tra cứu tài khoản liên quan
KHONG_GIOI_HAN = 0      # chọn k = 0 nghĩa là xét mọi bước, không giới hạn
GIOI_HAN_DONG = 50_000  # tệp có nhiều dòng hơn thì từ chối
DUOI_CSV = (".csv", ".txt")
DUOI_EXCEL = (".xlsx", ".xlsm")

# Mã lỗi dùng chung: giao diện và kiểm thử dựa vào đây để biết loại lỗi
EX_TEP = "EX-01"               # tệp không đọc được hoặc sai cấu trúc
EX_CHUA_CO_DO_THI = "EX-04"    # chưa nạp dữ liệu
EX_TK_KHONG_TON_TAI = "EX-05"  # tài khoản không có trong dữ liệu


def ket_qua(ok, ma_loi=None, thong_bao="", **du_lieu):
    """Mọi hàm chức năng đều trả về cùng một dạng dict:
    {"ok": True/False, "ma_loi": ..., "thong_bao": ..., cộng thêm các dữ liệu kết quả}."""
    goi = {"ok": ok, "ma_loi": ma_loi, "thong_bao": thong_bao}
    goi.update(du_lieu)
    return goi


def format_vnd(so_tien):
    """48500000 -> '48.500.000 ₫'"""
    chuoi = f"{so_tien:,.0f}"            # "48,500,000"
    return chuoi.replace(",", ".") + " ₫"


def chuan_hoa_ma(ma):
    """Bỏ khoảng trắng hai đầu và viết hoa: ' tk0045 ' -> 'TK0045'."""
    if ma is None:
        return ""
    return str(ma).strip().upper()


# =============================================================================
# 1. ĐỌC VÀ KIỂM TRA DỮ LIỆU
# =============================================================================

def _doc_thoi_gian(chuoi):
    """Thử lần lượt từng kiểu viết thời gian. Không khớp kiểu nào thì trả về None."""
    for kieu in DINH_DANG_THOI_GIAN:
        try:
            return datetime.strptime(chuoi, kieu)
        except ValueError:
            pass
    return None


def _doc_so_tien(chuoi):
    """Đọc số tiền nguyên. Chấp nhận 48500000, 48.500.000 hoặc 48,500,000. Sai thì trả về None."""
    s = str(chuoi).replace(" ", "")
    chi_co_chu_so = re.fullmatch(r"[0-9]+", s)
    nghin_dau_cham = re.fullmatch(r"[0-9]{1,3}(\.[0-9]{3})+", s)   # 48.500.000
    nghin_dau_phay = re.fullmatch(r"[0-9]{1,3}(,[0-9]{3})+", s)    # 48,500,000
    if chi_co_chu_so or nghin_dau_cham or nghin_dau_phay:
        return int(s.replace(".", "").replace(",", ""))
    return None


def _lay_o(dong, ten_cot):
    """Lấy giá trị một ô của dòng (dict), đổi về chuỗi và bỏ khoảng trắng hai đầu."""
    gia_tri = dong.get(ten_cot)
    if gia_tri is None:
        return ""
    return str(gia_tri).strip()


def kiem_tra_hop_le(dong_tho, so_dong_that=None):
    """Kiểm tra từng dòng giao dịch. Trả về (danh sách hợp lệ, danh sách lỗi).

    dong_tho     : list các dict, khóa là tên cột chuẩn (ma_giao_dich, tai_khoan_gui, ...)
    so_dong_that : số dòng thật trong tệp của từng phần tử, để báo lỗi đúng dòng
                   (bỏ trống thì coi dòng 1 là tiêu đề, dữ liệu bắt đầu từ dòng 2)
    Dùng chung cho CSV và Excel nên quy tắc kiểm tra chỉ viết ở một chỗ.
    Mã trùng được phát hiện bằng dict (bảng băm): mỗi lần kiểm tra O(1) trung bình.
    """
    hop_le = []
    loi = []
    ma_da_gap = {}   # mã giao dịch (viết hoa) -> số dòng gặp lần đầu; gd01 và GD01 là cùng một mã

    for vi_tri in range(len(dong_tho)):
        dong = dong_tho[vi_tri]
        if so_dong_that:
            so_dong = so_dong_that[vi_tri]
        else:
            so_dong = vi_tri + 2

        ma = _lay_o(dong, "ma_giao_dich")
        khoa_ma = chuan_hoa_ma(ma)
        gui = chuan_hoa_ma(_lay_o(dong, "tai_khoan_gui"))
        nhan = chuan_hoa_ma(_lay_o(dong, "tai_khoan_nhan"))
        tien_goc = _lay_o(dong, "so_tien")
        thoi_gian_goc = _lay_o(dong, "thoi_gian")

        ly_do = []
        if ma == "":
            ly_do.append("Mã giao dịch trống")
        elif khoa_ma in ma_da_gap:
            ly_do.append(f"Mã giao dịch {ma} trùng với dòng {ma_da_gap[khoa_ma]}")
        if gui == "":
            ly_do.append("Thiếu tài khoản gửi")
        if nhan == "":
            ly_do.append("Thiếu tài khoản nhận")
        if gui != "" and gui == nhan:
            ly_do.append("Tài khoản nhận trùng tài khoản gửi")
        so_tien = _doc_so_tien(tien_goc)
        if so_tien is None or so_tien <= 0:
            ly_do.append(f"Số tiền không hợp lệ ('{tien_goc}')")
        thoi_gian = _doc_thoi_gian(thoi_gian_goc)
        if thoi_gian is None:
            ly_do.append(f"Thời gian không hợp lệ ('{thoi_gian_goc}')")

        if ma != "" and khoa_ma not in ma_da_gap:
            ma_da_gap[khoa_ma] = so_dong

        if len(ly_do) > 0:
            ma_hien_thi = ma if ma != "" else "(trống)"
            loi.append({"dong": so_dong, "ma_giao_dich": ma_hien_thi, "ly_do": "; ".join(ly_do)})
        else:
            hop_le.append({"ma": ma, "gui": gui, "nhan": nhan, "so_tien": so_tien, "thoi_gian": thoi_gian})
    return hop_le, loi


def _ket_qua_rong(ten_tep, loai_tep, **them):
    """Phần dữ liệu đi kèm khi đọc tệp thất bại (chưa có dòng nào)."""
    du_lieu = {"ten_tep": ten_tep, "loai_tep": loai_tep, "tong_dong": 0, "giao_dich": [], "loi": [],
               "dau_phan_cach": None, "trang_tinh": None}
    du_lieu.update(them)
    return du_lieu


def _xu_ly_bang(tieu_de, dong_tho, so_dong_that, ten_tep, loai_tep, **them):
    """Bước chung sau khi đã đọc tệp thành (tiêu đề, các dòng): kiểm tra cột rồi kiểm tra từng dòng."""
    du_lieu = _ket_qua_rong(ten_tep, loai_tep, **them)

    thieu = []
    for cot, ten_hien_thi in COT_BAT_BUOC.items():
        if cot not in tieu_de:
            thieu.append(ten_hien_thi)
    if thieu:
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} thiếu cột bắt buộc: " + ", ".join(thieu) + ".", **du_lieu)
    if len(dong_tho) > GIOI_HAN_DONG:
        return ket_qua(False, EX_TEP, f"Tệp vượt giới hạn {GIOI_HAN_DONG:,} dòng.", **du_lieu)
    if len(dong_tho) == 0:
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} mới có dòng tên cột, chưa có giao dịch nào: "
                                      "hãy điền giao dịch từ dòng 2.", **du_lieu)

    hop_le, loi = kiem_tra_hop_le(dong_tho, so_dong_that)
    du_lieu["tong_dong"] = len(dong_tho)
    du_lieu["loi"] = loi
    if len(hop_le) == 0:
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} không có dòng giao dịch hợp lệ nào.", **du_lieu)
    du_lieu["giao_dich"] = hop_le
    return ket_qua(True, None, "", **du_lieu)


def doc_csv(noi_dung, ten_tep="tep.csv"):
    """Chức năng 1 – Đọc tệp CSV (bytes hoặc chuỗi). Tự nhận dấu phân cách ',' hoặc ';'.

    Nếu là bytes thì thử lần lượt các bảng mã: UTF-8 (có hoặc không BOM),
    Windows-1258 (Excel tiếng Việt lưu ra), Latin-1.
    """
    if isinstance(noi_dung, bytes):
        for bang_ma in ("utf-8-sig", "cp1258", "latin-1"):
            try:
                noi_dung = noi_dung.decode(bang_ma)
                break
            except UnicodeDecodeError:
                continue
    noi_dung = noi_dung.lstrip("\ufeff")                 # bỏ ký tự BOM nếu còn sót
    if noi_dung.strip() == "":
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} rỗng, không có dòng tiêu đề.", **_ket_qua_rong(ten_tep, "CSV"))

    # Dòng đầu có nhiều dấu ';' hơn dấu ',' thì tệp dùng ';' (Excel tiếng Việt hay lưu như vậy)
    dong_dau = noi_dung.splitlines()[0]
    if dong_dau.count(";") > dong_dau.count(","):
        phan_cach = ";"
    else:
        phan_cach = ","

    bo_doc = csv.DictReader(io.StringIO(noi_dung), delimiter=phan_cach)
    tieu_de = []
    for ten_cot in (bo_doc.fieldnames or []):
        tieu_de.append((ten_cot or "").strip().lower())
    bo_doc.fieldnames = tieu_de

    dong_tho = []
    so_dong = []
    for dong in bo_doc:                     # DictReader tự bỏ qua dòng trống
        dong_tho.append(dong)
        so_dong.append(bo_doc.line_num)     # số dòng thật trong tệp, để báo lỗi đúng chỗ
        if len(dong_tho) > GIOI_HAN_DONG:
            break
    return _xu_ly_bang(tieu_de, dong_tho, so_dong, ten_tep, "CSV", dau_phan_cach=phan_cach)


def _chuan_hoa_o(gia_tri):
    """Đưa giá trị một ô Excel về chuỗi giống như khi đọc từ CSV.
    Ô số 48500000.0 -> "48500000"; ô ngày giờ -> "dd/mm/yyyy hh:mm"; ô trống -> "".
    Ô số có phần lẻ được ghi chú "(số lẻ)" để không bị hiểu nhầm: 123.456 không phải 123456."""
    if gia_tri is None:
        return ""
    if isinstance(gia_tri, bool):
        return str(gia_tri)
    if isinstance(gia_tri, datetime):
        if gia_tri.second:
            return gia_tri.strftime("%d/%m/%Y %H:%M:%S")
        return gia_tri.strftime("%d/%m/%Y %H:%M")
    if isinstance(gia_tri, date):
        return gia_tri.strftime("%d/%m/%Y 00:00")
    if isinstance(gia_tri, float):
        if gia_tri.is_integer():
            return str(int(gia_tri))
        return f"{gia_tri} (số lẻ)"
    return str(gia_tri).strip()


def _doc_mot_trang_tinh(trang):
    """Đọc một trang tính Excel. Dòng không trống đầu tiên là tiêu đề.
    Trả về (tiêu đề, các dòng dạng dict, số dòng thật); trang trống thì tiêu đề là None."""
    tieu_de = None
    dong_tho = []
    so_dong = []
    so_hang = 0
    for hang in trang.iter_rows(values_only=True):
        so_hang += 1
        cac_o = []
        for gia_tri in hang:
            cac_o.append(_chuan_hoa_o(gia_tri))
        if not any(cac_o):
            continue                              # bỏ qua dòng trống
        if tieu_de is None:
            tieu_de = []
            for o in cac_o:
                tieu_de.append(o.lower())
            continue
        dong = {}
        for vi_tri in range(min(len(tieu_de), len(cac_o))):
            dong[tieu_de[vi_tri]] = cac_o[vi_tri]
        dong_tho.append(dong)
        so_dong.append(so_hang)
        if len(dong_tho) > GIOI_HAN_DONG:
            break
    return tieu_de, dong_tho, so_dong


def doc_excel(noi_dung, ten_tep="tep.xlsx"):
    """Chức năng 1 – Đọc tệp Excel .xlsx (bytes) bằng thư viện openpyxl.
    Lấy trang tính đầu tiên có đủ 5 cột bắt buộc, rồi kiểm tra bằng đúng hàm như CSV."""
    try:
        from openpyxl import load_workbook
    except ImportError:
        return ket_qua(False, EX_TEP, "Máy chưa cài thư viện openpyxl nên chưa đọc được tệp Excel.",
                       **_ket_qua_rong(ten_tep, "Excel"))

    thong_bao_hong = f"Không mở được tệp Excel {ten_tep}: tệp bị hỏng hoặc không đúng định dạng .xlsx."
    try:
        so_tinh = load_workbook(io.BytesIO(noi_dung), read_only=True, data_only=True)
    except Exception as loi:   # tệp hỏng có thể gây nhiều loại lỗi khác nhau
        return ket_qua(False, EX_TEP, thong_bao_hong, **_ket_qua_rong(ten_tep, "Excel", chi_tiet=type(loi).__name__))

    trang_chon = None   # trang tính sẽ dùng: (tên, tiêu đề, các dòng, số dòng, có đủ cột không)
    try:
        for trang in so_tinh.worksheets:
            tieu_de, dong_tho, so_dong = _doc_mot_trang_tinh(trang)
            if tieu_de is None:
                continue                          # trang tính trống
            du_cot = True
            for cot in COT_BAT_BUOC:
                if cot not in tieu_de:
                    du_cot = False
            # Giữ trang đầu tiên có dữ liệu; nếu gặp trang đủ cột thì ưu tiên trang đó
            if trang_chon is None or (du_cot and not trang_chon[4]):
                trang_chon = (trang.title, tieu_de, dong_tho, so_dong, du_cot)
            if du_cot:
                break
    finally:
        so_tinh.close()

    if trang_chon is None:
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} không có dữ liệu ở trang tính nào.",
                       **_ket_qua_rong(ten_tep, "Excel"))
    ten_trang, tieu_de, dong_tho, so_dong, du_cot = trang_chon
    return _xu_ly_bang(tieu_de, dong_tho, so_dong, ten_tep, "Excel", trang_tinh=ten_trang)


def doc_tep(noi_dung, ten_tep="tep.csv"):
    """Chức năng 1 – Điểm vào chung khi nạp tệp: nhận diện loại tệp rồi gọi doc_csv hoặc doc_excel.
        .xlsx / .xlsm (hoặc nội dung bắt đầu bằng 'PK', dạng nén của Excel) -> doc_excel
        .csv / .txt                                                       -> doc_csv
        .xls (Excel đời cũ) hoặc Excel đặt mật khẩu                        -> báo lưu lại thành .xlsx
        đuôi khác                                                         -> từ chối
    """
    ten = (ten_tep or "tep").lower()
    if "." in ten:
        duoi = ten[ten.rfind("."):]
    else:
        duoi = ""
    if isinstance(noi_dung, bytes):
        dau_tep = noi_dung[:8]
    else:
        dau_tep = b""

    if dau_tep.startswith(b"\xd0\xcf\x11\xe0") or duoi == ".xls":
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} là Excel đời cũ (.xls) hoặc đang được đặt mật khẩu. "
                       "Hãy mở bằng Excel, bỏ mật khẩu nếu có, rồi chọn Lưu thành › Excel Workbook (.xlsx).",
                       **_ket_qua_rong(ten_tep, "Excel"))
    if duoi in DUOI_EXCEL or dau_tep.startswith(b"PK"):
        if not isinstance(noi_dung, bytes):
            return ket_qua(False, EX_TEP, f"Tệp {ten_tep} phải được đọc dạng nhị phân.",
                           **_ket_qua_rong(ten_tep, "Excel"))
        return doc_excel(noi_dung, ten_tep)
    if duoi in DUOI_CSV or duoi == "":
        return doc_csv(noi_dung, ten_tep)
    loai = duoi.lstrip(".").upper()
    if loai == "":
        loai = "?"
    return ket_qua(False, EX_TEP, f"Không đọc được tệp {ten_tep}: chỉ nhận tệp .csv hoặc .xlsx.",
                   **_ket_qua_rong(ten_tep, loai))


# =============================================================================
# 2. CẤU TRÚC DỮ LIỆU
# =============================================================================

def _khoa_thoi_gian_roi_ma(gd):
    """Dùng để sắp giao dịch: theo thời gian, cùng thời gian thì theo mã."""
    return (gd["thoi_gian"], gd["ma"])


class DoThiGiaoDich:
    """Đồ thị có hướng lưu bằng DANH SÁCH KỀ.

    ke_ra[tk]   : list các giao dịch tk GỬI đi   (cạnh đi ra)
    ke_vao[tk]  : list các giao dịch tk NHẬN về  (cạnh đi vào)
    theo_cap[(gửi, nhận)] : list giao dịch của cặp đó, để lấy giao dịch từng chặng trong O(1)
    giao_dich   : dict mã giao dịch -> giao dịch (bảng băm, tra cứu O(1))
    tai_khoan   : list mã tài khoản, sắp tăng dần
    Giữ MỌI giao dịch giữa cùng một cặp tài khoản (không gộp mất giao dịch nào).
    """

    def __init__(self, danh_sach_giao_dich):
        self.giao_dich = {}
        self.ke_ra = {}
        self.ke_vao = {}
        self.theo_cap = {}
        for gd in sorted(danh_sach_giao_dich, key=_khoa_thoi_gian_roi_ma):
            self.giao_dich[gd["ma"]] = gd
            for tk in (gd["gui"], gd["nhan"]):
                if tk not in self.ke_ra:        # lần đầu gặp tài khoản: tạo danh sách rỗng
                    self.ke_ra[tk] = []
                    self.ke_vao[tk] = []
            self.ke_ra[gd["gui"]].append(gd)
            self.ke_vao[gd["nhan"]].append(gd)
            cap = (gd["gui"], gd["nhan"])
            if cap not in self.theo_cap:
                self.theo_cap[cap] = []
            self.theo_cap[cap].append(gd)
        self.tai_khoan = sorted(self.ke_ra)

        # Danh sách tài khoản kề (không trùng, sắp tăng dần) tính sẵn một lần để BFS/DFS dùng lại
        self._ke_ra_sap_xep = {}
        self._ke_vao_sap_xep = {}
        for tk in self.tai_khoan:
            nguoi_nhan = set()
            for gd in self.ke_ra[tk]:
                nguoi_nhan.add(gd["nhan"])
            nguoi_gui = set()
            for gd in self.ke_vao[tk]:
                nguoi_gui.add(gd["gui"])
            self._ke_ra_sap_xep[tk] = sorted(nguoi_nhan)
            self._ke_vao_sap_xep[tk] = sorted(nguoi_gui)

    def co_tai_khoan(self, tk):
        return tk in self.ke_ra

    def ke_tiep(self, tk, chieu="ra"):
        """Các tài khoản kề với tk: chieu="ra" là những người tk chuyển tiền tới,
        chieu="vao" là những người đã chuyển tiền cho tk."""
        if chieu == "ra":
            return self._ke_ra_sap_xep[tk]
        return self._ke_vao_sap_xep[tk]

    def giao_dich_giua(self, gui, nhan):
        """Mọi giao dịch từ tài khoản gui sang tài khoản nhan (theo thứ tự thời gian). Tra dict: O(1)."""
        return self.theo_cap.get((gui, nhan), [])

    def cap_canh(self):
        """dict (gửi, nhận) -> list giao dịch của cặp đó, xếp theo mã tài khoản gửi."""
        cap = {}
        for tk in self.tai_khoan:
            for gd in self.ke_ra[tk]:
                khoa = (gd["gui"], gd["nhan"])
                cap[khoa] = self.theo_cap[khoa]
        return cap


class HangDoi:
    """Hàng đợi (vào trước ra trước) bằng deque: thêm và lấy đều O(1). Dùng cho BFS."""

    def __init__(self, phan_tu=()):
        self._du_lieu = deque(phan_tu)

    def them(self, x):
        self._du_lieu.append(x)          # thêm vào cuối hàng

    def lay(self):
        return self._du_lieu.popleft()   # lấy ở đầu hàng

    def __len__(self):
        return len(self._du_lieu)

    def danh_sach(self):
        return list(self._du_lieu)


class NganXep:
    """Ngăn xếp (vào sau ra trước) bằng list: thêm và lấy ở cuối đều O(1). Dùng cho DFS."""

    def __init__(self, phan_tu=()):
        self._du_lieu = list(phan_tu)

    def day(self, x):
        self._du_lieu.append(x)          # đẩy lên đỉnh

    def lay(self):
        return self._du_lieu.pop()       # lấy ở đỉnh

    def __len__(self):
        return len(self._du_lieu)


def tao_do_thi(giao_dich):
    return DoThiGiaoDich(giao_dich)


def yeu_cau_do_thi(G):
    """Chặn mọi chức năng tra cứu khi chưa nạp dữ liệu."""
    if G is None:
        return ket_qua(False, EX_CHUA_CO_DO_THI, "Chưa có dữ liệu. Hãy nạp tệp giao dịch trước.")
    return None


def _kiem_tra_tai_khoan(G, ma):
    """Trả về thông báo lỗi nếu tài khoản không có trong dữ liệu, ngược lại trả về None."""
    if not G.co_tai_khoan(ma):
        return ket_qua(False, EX_TK_KHONG_TON_TAI, f"Không tìm thấy tài khoản {ma} trong dữ liệu đã nạp.")
    return None


# =============================================================================
# 3. GIẢI THUẬT
# =============================================================================

# ---------- 3.1 BFS thường --------------------------------------------------
def bfs(G, goc, k=None, dich=None, chieu="ra", ghi_nhat_ky=False, khong_di_qua=None):
    """BFS từ tài khoản `goc`, dùng hàng đợi. Độ phức tạp O(V + E).

    k           : chỉ đi tiếp từ những tài khoản cách gốc chưa tới k bước (chức năng 2)
    dich        : dừng ngay khi lấy `dich` ra khỏi hàng đợi (chức năng 3)
    chieu       : "ra" đi theo chiều tiền chuyển đi, "vao" đi ngược chiều
    khong_di_qua: tới được tài khoản này thì dừng ở đó, không đi tiếp từ nó
    ghi_nhat_ky : ghi lại từng lượt lấy ra / đưa vào hàng đợi (để minh họa trong báo cáo)

    Trả về dict gồm:
        khoang_cach[tk] : số bước ít nhất từ gốc tới tk
        cha[tk]         : tài khoản đứng ngay trước tk trên đường ngắn nhất
        nhat_ky         : các lượt duyệt (nếu có ghi)
    """
    khoang_cach = {goc: 0}
    cha = {goc: None}
    hang_doi = HangDoi([goc])
    nhat_ky = []

    while len(hang_doi) > 0:
        u = hang_doi.lay()
        if dich is not None and u == dich:
            break
        vua_them = []
        con_duoc_di_tiep = (k is None) or (khoang_cach[u] < k)
        if u == khong_di_qua:
            con_duoc_di_tiep = False
        if con_duoc_di_tiep:
            for v in G.ke_tiep(u, chieu):
                if v not in khoang_cach:              # v chưa được thăm
                    khoang_cach[v] = khoang_cach[u] + 1
                    cha[v] = u
                    hang_doi.them(v)
                    vua_them.append(v)
        if ghi_nhat_ky:
            nhat_ky.append({"lay_ra": u, "muc": khoang_cach[u], "them_vao": vua_them})

    return {"khoang_cach": khoang_cach, "cha": cha, "nhat_ky": nhat_ky}


def dung_duong(cha, dich):
    """Lần ngược theo `cha` từ đích về gốc, rồi đảo lại để có đường đi từ gốc tới đích."""
    duong = []
    tk = dich
    while tk is not None:
        duong.append(tk)
        tk = cha[tk]
    duong.reverse()
    return duong


# ---------- 3.2 BFS theo thứ tự thời gian -----------------------------------
def _giao_dich_tu_luc(G, gui, nhan, moc):
    """Các giao dịch gui -> nhan xảy ra không sớm hơn mốc thời gian `moc`.
    moc = None nghĩa là không có ràng buộc (dùng cho tài khoản gốc)."""
    ket = []
    for gd in G.giao_dich_giua(gui, nhan):
        if moc is None or gd["thoi_gian"] >= moc:
            ket.append(gd)
    return ket


def bfs_thoi_gian(G, goc, k=None):
    """BFS theo từng lớp, có xét THỨ TỰ THỜI GIAN. Độ phức tạp O(k · (V + E)).

    Chỉ đi tiếp chặng u -> v bằng giao dịch xảy ra KHÔNG SỚM HƠN lúc tiền tới u.
    Mỗi tài khoản ghi "lúc sớm nhất tiền tới được" (den).

    Khác BFS thường đúng một điểm: tài khoản đã thăm vẫn được đưa lại vào lớp sau nếu
    tìm thấy cách tới SỚM HƠN, vì tới sớm hơn thì có nhiều giao dịch hợp lệ để đi tiếp hơn.
    Số bước ít nhất của một tài khoản là lớp đầu tiên nó được tới.

    Trả về dict gồm:
        buoc[tk]                 : số bước ít nhất (theo đúng thứ tự thời gian)
        den[tk]                  : lúc sớm nhất tiền tới tk
        trang_thai[(tk, lop)]    : (tài khoản đứng trước, lúc tới) — để dựng lại đường đi
        nhat_ky                  : các lượt lấy ra / đưa vào hàng đợi
    """
    den = {goc: None}                          # None: tiền "có sẵn" ở gốc
    buoc = {goc: 0}
    trang_thai = {(goc, 0): (None, None)}
    nhat_ky = []
    lop_hien_tai = [goc]
    so_lop = 0

    while len(lop_hien_tai) > 0 and (k is None or so_lop < k):
        so_lop += 1
        # Mọi tài khoản trong lớp này dùng mốc thời gian đã có sau lớp trước
        den_sau_lop_truoc = dict(den)
        hang_doi = HangDoi(lop_hien_tai)
        lop_moi = []
        da_vao_lop_moi = set()                  # để kiểm tra trùng trong O(1)

        while len(hang_doi) > 0:
            u = hang_doi.lay()
            moc = den_sau_lop_truoc[u]
            vua_them = []
            for v in G.ke_tiep(u, "ra"):
                if v == goc:
                    continue
                hop_le = _giao_dich_tu_luc(G, u, v, moc)
                if len(hop_le) == 0:
                    continue                    # không có giao dịch nào xảy ra sau lúc tiền tới u
                luc_toi_v = hop_le[0]["thoi_gian"]   # giao dịch đã sắp theo thời gian: cái đầu là sớm nhất
                toi_som_hon = (v not in den) or (luc_toi_v < den[v])
                if toi_som_hon:
                    den[v] = luc_toi_v
                    trang_thai[(v, so_lop)] = (u, luc_toi_v)
                    if v not in buoc:
                        buoc[v] = so_lop
                    if v not in da_vao_lop_moi:
                        da_vao_lop_moi.add(v)
                        lop_moi.append(v)
                        vua_them.append(v)
            nhat_ky.append({"lay_ra": u, "muc": so_lop - 1, "them_vao": vua_them})

        lop_hien_tai = lop_moi

    return {"buoc": buoc, "den": den, "trang_thai": trang_thai, "nhat_ky": nhat_ky}


def dung_duong_thoi_gian(G, ket_qua_bfs, dich):
    """Dựng lại tuyến ít chặng nhất (đúng thứ tự thời gian) tới `dich`,
    kèm các giao dịch hợp lệ ở từng chặng. Trả về (đường đi, các chặng)."""
    trang_thai = ket_qua_bfs["trang_thai"]
    tk = dich
    lop = ket_qua_bfs["buoc"][dich]
    duong = [dich]
    luc_toi_nguoi_gui = []
    while lop > 0:
        truoc, luc = trang_thai[(tk, lop)]
        luc_toi_truoc = trang_thai[(truoc, lop - 1)][1]   # lúc tiền tới tài khoản đứng trước
        luc_toi_nguoi_gui.append(luc_toi_truoc)
        duong.append(truoc)
        tk = truoc
        lop = lop - 1
    duong.reverse()
    luc_toi_nguoi_gui.reverse()

    cac_chang = []
    for i in range(len(duong) - 1):
        gd = _giao_dich_tu_luc(G, duong[i], duong[i + 1], luc_toi_nguoi_gui[i])
        cac_chang.append({"chang": i + 1, "gui": duong[i], "nhan": duong[i + 1], "giao_dich": gd})
    return duong, cac_chang


# ---------- 3.3 Lọc khoảng thời gian xét -----------------------------------
def _doc_ngay(gia_tri):
    """Đọc ngày dạng YYYY-MM-DD (từ ô chọn ngày của giao diện). Sai hoặc trống thì trả về None."""
    if isinstance(gia_tri, date):
        return gia_tri
    if not gia_tri:
        return None
    try:
        return date.fromisoformat(str(gia_tri).strip()[:10])
    except ValueError:
        return None


def loc_theo_khoang(G, tu=None, den=None):
    """Chỉ giữ các giao dịch có NGÀY nằm trong [tu, den] (tính cả hai đầu) rồi dựng lại đồ thị.
    Bỏ trống một đầu nghĩa là không giới hạn đầu đó. Mọi chức năng tra cứu dùng đồ thị
    trả về này, nên BFS, DFS, thống kê và sơ đồ đều chỉ thấy giao dịch trong khoảng.
    Lọc mất O(E), dựng lại danh sách kề mất O(E log E). Không lọc gì thì trả lại chính G."""
    tu = _doc_ngay(tu)
    den = _doc_ngay(den)
    if tu is not None and den is not None and tu > den:
        tu, den = den, tu                      # người dùng chọn ngược thì tự đổi lại

    tat_ca = list(G.giao_dich.values())
    duoc_chon = []
    ngay_dau = None
    ngay_cuoi = None
    for gd in tat_ca:
        ngay = gd["thoi_gian"].date()
        if ngay_dau is None or ngay < ngay_dau:
            ngay_dau = ngay
        if ngay_cuoi is None or ngay > ngay_cuoi:
            ngay_cuoi = ngay
        sau_ngay_dau = (tu is None) or (ngay >= tu)
        truoc_ngay_cuoi = (den is None) or (ngay <= den)
        if sau_ngay_dau and truoc_ngay_cuoi:
            duoc_chon.append(gd)

    if len(duoc_chon) == len(tat_ca):
        do_thi = G
    else:
        do_thi = DoThiGiaoDich(duoc_chon)
    return {"do_thi": do_thi, "tu": tu, "den": den, "ngay_dau": ngay_dau, "ngay_cuoi": ngay_cuoi,
            "so_gd_xet": len(duoc_chon), "so_gd_tong": len(tat_ca)}


# ---------- 3.4 Chức năng 2: tài khoản liên quan -----------------------------
def _sap_theo_buoc_roi_ma(so_buoc, danh_sach_tk):
    """Sắp tài khoản theo số bước tăng dần, cùng số bước thì theo mã."""
    def khoa(tk):
        return (so_buoc[tk], tk)
    return sorted(danh_sach_tk, key=khoa)


def _tong_tien(cac_giao_dich):
    tong = 0
    for gd in cac_giao_dich:
        tong += gd["so_tien"]
    return tong


def _doc_so_buoc(k):
    """Đọc số bước k người dùng chọn.
    Số nguyên >= 1 là giới hạn số bước. 0, None, "" hoặc "tat_ca" nghĩa là KHÔNG giới hạn (trả về None).
    Giá trị không đọc được thì dùng mặc định 3 bước."""
    if k is None or k == "" or k == "tat_ca":
        return None
    try:
        k = int(k)
    except (TypeError, ValueError):
        return K_MAC_DINH
    if k <= KHONG_GIOI_HAN:
        return None
    return k


def tim_lien_he(G, goc, k=K_MAC_DINH, theo_thoi_gian=False):
    """Chức năng 2 – Những tài khoản có quan hệ chuyển tiền từ `goc` trong tối đa k bước (BFS).
    k = 0 (hoặc None): không giới hạn số bước, BFS đi tới khi hàng đợi rỗng.
    theo_thoi_gian=True: chỉ giữ những đường mà các giao dịch nối tiếp nhau theo thời gian."""
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan
    goc = chuan_hoa_ma(goc)
    if goc == "":
        return ket_qua(False, None, "Chưa chọn tài khoản.")
    loi = _kiem_tra_tai_khoan(G, goc)
    if loi:
        return loi
    k = _doc_so_buoc(k)                        # None = không giới hạn

    if theo_thoi_gian:
        return _tim_lien_he_theo_thoi_gian(G, goc, k)

    r = bfs(G, goc, k=k, ghi_nhat_ky=True)
    khoang_cach = r["khoang_cach"]
    cha = r["cha"]
    cac_tk = []
    for tk in khoang_cach:
        if tk != goc:
            cac_tk.append(tk)
    cac_tk = _sap_theo_buoc_roi_ma(khoang_cach, cac_tk)

    lien_he = []
    canh_cay = []
    for tk in cac_tk:
        chang_cuoi = G.giao_dich_giua(cha[tk], tk)
        lien_he.append({
            "tai_khoan": tk,
            "so_buoc": khoang_cach[tk],
            "qua": cha[tk],
            "duong_di": dung_duong(cha, tk),
            "so_gd_chang_cuoi": len(chang_cuoi),
            "tien_chang_cuoi": _tong_tien(chang_cuoi),
        })
        canh_cay.append([cha[tk], tk])          # cạnh của cây BFS: cha -> tk
    return ket_qua(True, None, "", goc=goc, k=k, xa_nhat=_buoc_xa_nhat(lien_he), theo_thoi_gian=False,
                   lien_he=lien_he, canh_cay=canh_cay, nhat_ky=r["nhat_ky"])


def _buoc_xa_nhat(lien_he):
    """Số bước của tài khoản xa nhất tìm được (0 nếu không có tài khoản nào)."""
    xa_nhat = 0
    for x in lien_he:
        xa_nhat = max(xa_nhat, x["so_buoc"])
    return xa_nhat


def _tim_lien_he_theo_thoi_gian(G, goc, k):
    r = bfs_thoi_gian(G, goc, k=k)
    cac_tk = []
    for tk in r["buoc"]:
        if tk != goc:
            cac_tk.append(tk)
    cac_tk = _sap_theo_buoc_roi_ma(r["buoc"], cac_tk)

    lien_he = []
    canh_cay = []
    for tk in cac_tk:
        duong, cac_chang = dung_duong_thoi_gian(G, r, tk)
        chang_cuoi = cac_chang[-1]["giao_dich"]
        lop_dau_tien = r["buoc"][tk]
        lien_he.append({
            "tai_khoan": tk,
            "so_buoc": lop_dau_tien,
            "qua": duong[-2],
            "duong_di": duong,
            "so_gd_chang_cuoi": len(chang_cuoi),
            "tien_chang_cuoi": _tong_tien(chang_cuoi),
            "tien_toi_luc": r["trang_thai"][(tk, lop_dau_tien)][1],   # lúc tiền tới, theo đúng tuyến đang hiện
        })
        canh_cay.append([duong[-2], tk])

    # Những tài khoản BFS thường tới được nhưng xét thời gian thì không: báo cho người dùng biết
    bo_qua_thoi_gian = bfs(G, goc, k=k)["khoang_cach"]
    bi_loai = []
    for tk in bo_qua_thoi_gian:
        if tk != goc and tk not in r["buoc"]:
            bi_loai.append(tk)
    bi_loai.sort()

    return ket_qua(True, None, "", goc=goc, k=k, xa_nhat=_buoc_xa_nhat(lien_he), theo_thoi_gian=True,
                   lien_he=lien_he, bi_loai=bi_loai,
                   canh_cay=canh_cay, nhat_ky=r["nhat_ky"])


# ---------- 3.5 Chức năng 3: đường đi A -> B ---------------------------------
def _cac_chang_tren_duong(G, duong):
    """Với mỗi chặng (duong[i] -> duong[i+1]) lấy mọi giao dịch giữa hai tài khoản."""
    cac_chang = []
    for i in range(len(duong) - 1):
        gd = G.giao_dich_giua(duong[i], duong[i + 1])
        cac_chang.append({"chang": i + 1, "gui": duong[i], "nhan": duong[i + 1], "giao_dich": gd})
    return cac_chang


def _dem_giao_dich(cac_chang):
    tong = 0
    for chang in cac_chang:
        tong += len(chang["giao_dich"])
    return tong


def tim_duong_di(G, a, b, theo_thoi_gian=False):
    """Chức năng 3 – Tuyến ít chặng nhất từ A tới B (BFS dừng khi gặp B) và giao dịch từng chặng.
    theo_thoi_gian=True: chỉ nhận tuyến mà các giao dịch nối tiếp nhau theo thời gian."""
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan
    a = chuan_hoa_ma(a)
    b = chuan_hoa_ma(b)
    if a == "" or b == "":
        return ket_qua(False, None, "Hãy chọn đủ hai tài khoản.")
    for tk in (a, b):
        loi = _kiem_tra_tai_khoan(G, tk)
        if loi:
            return loi
    if a == b:
        return ket_qua(False, None, "Hai tài khoản đang giống nhau. Hãy chọn một tài khoản đích khác.", a=a, b=b)

    if theo_thoi_gian:
        return _tim_duong_di_theo_thoi_gian(G, a, b)

    r = bfs(G, a, dich=b)
    if b not in r["khoang_cach"]:
        co_duong_nguoc = a in bfs(G, b, dich=a)["khoang_cach"]
        return ket_qua(False, None, f"Không có đường chuyển tiền nào từ {a} đến {b} trong dữ liệu.",
                       a=a, b=b, khong_co_duong=True, co_duong_nguoc=co_duong_nguoc)
    duong = dung_duong(r["cha"], b)
    cac_chang = _cac_chang_tren_duong(G, duong)

    # Bức tranh đầy đủ: mọi tài khoản nằm trên MỘT tuyến nào đó từ A tới B (tính cả tuyến có đoạn đi vòng).
    # Dùng hai lần BFS: xuôi từ A (A chuyển tới được ai) và ngược từ B (ai chuyển tới được B).
    # Lần xuôi dừng ở B, lần ngược dừng ở A: tài khoản chỉ tới được SAU KHI đã qua B thì không tính.
    tu_a = bfs(G, a, khong_di_qua=b)["khoang_cach"]
    toi_b = bfs(G, b, chieu="vao", khong_di_qua=a)["khoang_cach"]
    moi_tuyen = []
    for tk in tu_a:
        if tk in toi_b:
            moi_tuyen.append(tk)
    moi_tuyen = _sap_theo_buoc_roi_ma(tu_a, moi_tuyen)
    buoc_tu_a = {}
    for tk in moi_tuyen:
        buoc_tu_a[tk] = tu_a[tk]

    return ket_qua(True, None, "", a=a, b=b, theo_thoi_gian=False, duong_di=duong, cac_chang=cac_chang,
                   so_giao_dich=_dem_giao_dich(cac_chang), moi_tuyen=moi_tuyen, buoc_tu_a=buoc_tu_a)


def _tim_duong_di_theo_thoi_gian(G, a, b):
    r = bfs_thoi_gian(G, a)
    if b not in r["buoc"]:
        thong_bao = f"Không có tuyến nào từ {a} đến {b} mà các giao dịch xảy ra đúng thứ tự thời gian."
        bo_qua_thoi_gian = bfs(G, a, dich=b)["khoang_cach"]
        if b in bo_qua_thoi_gian:
            thong_bao += (f" Nếu bỏ qua thời gian thì hai tài khoản có nối với nhau qua {bo_qua_thoi_gian[b]} chặng, "
                          "nhưng các giao dịch trên đó không xảy ra nối tiếp nhau theo thời gian.")
        return ket_qua(False, None, thong_bao, a=a, b=b, khong_co_duong=True, co_duong_nguoc=False,
                       theo_thoi_gian=True)

    duong, cac_chang = dung_duong_thoi_gian(G, r, b)
    buoc_tu_a = {}
    for i in range(len(duong)):
        buoc_tu_a[duong[i]] = i
    return ket_qua(True, None, "", a=a, b=b, theo_thoi_gian=True, duong_di=duong, cac_chang=cac_chang,
                   so_giao_dich=_dem_giao_dich(cac_chang), moi_tuyen=duong, buoc_tu_a=buoc_tu_a)


# ---------- 3.6 Chức năng 4: nhóm tài khoản bằng DFS -----------------------
def _khoa_nhom(nhom):
    """Nhóm đông hơn đứng trước; bằng nhau thì nhóm có mã nhỏ nhất nhỏ hơn đứng trước."""
    thu_tu = nhom[0]
    return (-len(thu_tu), min(thu_tu))


def nhom_lien_ket(G):
    """Chức năng 4 – Chia tài khoản thành các nhóm liên kết bằng DFS (ngăn xếp). O(V + E).
    Hai tài khoản có giao dịch với nhau (ai gửi ai nhận cũng được) thì cùng nhóm.
    Trong lý thuyết đồ thị, mỗi nhóm là một thành phần liên thông yếu."""
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan

    da_tham = set()
    cac_nhom = []                  # mỗi phần tử: (thứ tự DFS ghé thăm, các bước đi của DFS)
    for bat_dau in G.tai_khoan:
        if bat_dau in da_tham:
            continue
        # Mỗi phần tử trong ngăn xếp là (tài khoản, tài khoản đã dẫn DFS tới nó)
        ngan_xep = NganXep([(bat_dau, None)])
        thu_tu = []
        canh_dfs = []
        while len(ngan_xep) > 0:
            u, den_tu = ngan_xep.lay()
            if u in da_tham:
                continue
            da_tham.add(u)
            thu_tu.append(u)
            if den_tu is not None:
                canh_dfs.append((den_tu, u))       # DFS đi từ `den_tu` sang `u`

            # Láng giềng: cả người u chuyển tới lẫn người chuyển cho u
            lang_gieng = set(G.ke_tiep(u, "ra"))
            for v in G.ke_tiep(u, "vao"):
                lang_gieng.add(v)
            lang_gieng = sorted(lang_gieng)
            # Đẩy theo thứ tự ngược để mã nhỏ nhất nằm trên đỉnh, được lấy ra trước
            for v in reversed(lang_gieng):
                if v not in da_tham:
                    ngan_xep.day((v, u))
        cac_nhom.append((thu_tu, canh_dfs))

    cac_nhom.sort(key=_khoa_nhom)

    # Đếm giao dịch của từng nhóm trong MỘT lượt duyệt: hai đầu của một giao dịch luôn cùng nhóm
    nhom_cua = {}                  # tài khoản -> vị trí nhóm của nó
    for i in range(len(cac_nhom)):
        for tk in cac_nhom[i][0]:
            nhom_cua[tk] = i
    so_giao_dich = [0] * len(cac_nhom)
    for gd in G.giao_dich.values():
        so_giao_dich[nhom_cua[gd["gui"]]] += 1

    nhom = []
    so_thu_tu = 0
    for thu_tu, canh_dfs in cac_nhom:
        so_thu_tu += 1
        nhom.append({
            "ma_nhom": f"N{so_thu_tu:02d}",
            "ten": f"Nhóm {so_thu_tu}",
            "tai_khoan": sorted(thu_tu),
            "thu_tu_dfs": thu_tu,
            "canh_dfs": canh_dfs,
            "so_giao_dich": so_giao_dich[so_thu_tu - 1],
        })
    return ket_qua(True, None, "", nhom=nhom)


# ---------- 3.7 Chức năng 5: thống kê -----------------------------------------
def thong_ke(G, sap_xep="ma", tu_khoa=""):
    """Chức năng 5 – Đếm số giao dịch nhận/gửi, tổng tiền và số đối tác của từng tài khoản.
    Cộng dồn vào dict trong MỘT lượt duyệt giao dịch: O(E).
    sap_xep: "ma" (theo mã) | "nhan" (nhận nhiều trước) | "gui" (gửi nhiều trước)."""
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan

    bang = {}
    doi_tac = {}
    for tk in G.tai_khoan:
        bang[tk] = {"tai_khoan": tk, "so_gd_nhan": 0, "so_gd_gui": 0, "tien_nhan": 0, "tien_gui": 0}
        doi_tac[tk] = set()

    tong_tien = 0
    for gd in G.giao_dich.values():
        gui = gd["gui"]
        nhan = gd["nhan"]
        bang[gui]["so_gd_gui"] += 1
        bang[gui]["tien_gui"] += gd["so_tien"]
        doi_tac[gui].add(nhan)
        bang[nhan]["so_gd_nhan"] += 1
        bang[nhan]["tien_nhan"] += gd["so_tien"]
        doi_tac[nhan].add(gui)
        tong_tien += gd["so_tien"]

    dong = []
    max_so_gd = 1
    for tk in G.tai_khoan:
        bang[tk]["so_doi_tac"] = len(doi_tac[tk])
        dong.append(bang[tk])
    if len(dong) > 0:
        max_so_gd = 0
        for d in dong:
            max_so_gd = max(max_so_gd, d["so_gd_nhan"], d["so_gd_gui"])

    tu_khoa = chuan_hoa_ma(tu_khoa)
    if tu_khoa != "":
        dong_loc = []
        for d in dong:
            if tu_khoa in d["tai_khoan"]:
                dong_loc.append(d)
        dong = dong_loc

    def khoa_nhan_nhieu(d):
        return (-d["so_gd_nhan"], d["tai_khoan"])

    def khoa_gui_nhieu(d):
        return (-d["so_gd_gui"], d["tai_khoan"])

    def khoa_ma(d):
        return d["tai_khoan"]

    if sap_xep == "nhan":
        dong.sort(key=khoa_nhan_nhieu)
    elif sap_xep == "gui":
        dong.sort(key=khoa_gui_nhieu)
    else:
        dong.sort(key=khoa_ma)
    return ket_qua(True, None, "", dong=dong, max_so_gd=max_so_gd, tong_so_gd=len(G.giao_dich), tong_tien=tong_tien)


# ---------- 3.8 Chức năng 6: bảng giao dịch gốc --------------------------------
def loc_giao_dich(G, tai_khoan=None, cap=None):
    """Chức năng 6 – Bảng giao dịch gốc, lọc theo một tài khoản hoặc một cặp (gửi, nhận)."""
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan
    if cap:
        ds = G.giao_dich_giua(cap[0], cap[1])
    elif tai_khoan and G.co_tai_khoan(tai_khoan):
        ds = G.ke_ra[tai_khoan] + G.ke_vao[tai_khoan]
        ds = sorted(ds, key=_khoa_thoi_gian_roi_ma)
    else:
        ds = list(G.giao_dich.values())
    return ket_qua(True, None, "", giao_dich=ds)


# ---------- 3.9 Gợi ý tài khoản ban đầu cho giao diện ----------------------------
def chon_mac_dinh(G):
    """Gợi ý tài khoản mặc định cho giao diện sau khi nạp dữ liệu.
    Gốc / A : tài khoản chuyển tiền tới nhiều tài khoản khác nhất (bằng nhau thì lấy mã nhỏ hơn).
    B       : trong những tài khoản A tới được, chọn ở bước min(3, xa nhất), nhận nhiều giao dịch nhất."""
    goc = None
    for tk in G.tai_khoan:                         # tai_khoan đã sắp theo mã nên gặp trước là mã nhỏ hơn
        if goc is None or len(G.ke_tiep(tk)) > len(G.ke_tiep(goc)):
            goc = tk

    khoang_cach = bfs(G, goc)["khoang_cach"]
    toi_duoc = []
    for tk in khoang_cach:
        if tk != goc:
            toi_duoc.append(tk)

    if len(toi_duoc) == 0:
        b = goc
        for tk in G.tai_khoan:
            if tk != goc:
                b = tk
                break
        return {"goc": goc, "a": goc, "b": b}

    xa_nhat = 0
    for tk in toi_duoc:
        xa_nhat = max(xa_nhat, khoang_cach[tk])
    buoc_chon = min(3, xa_nhat)
    b = None
    for tk in sorted(toi_duoc):
        if khoang_cach[tk] != buoc_chon:
            continue
        if b is None or len(G.ke_vao[tk]) > len(G.ke_vao[b]):
            b = tk
    return {"goc": goc, "a": goc, "b": b}


# =============================================================================
# 4. BỐ CỤC SƠ ĐỒ (chỉ để vẽ, không thuộc phần giải thuật chính)
# =============================================================================
# Cách làm: mô phỏng lực (thuật toán Fruchterman–Reingold). Mọi cặp tài khoản ĐẨY nhau ra,
# tài khoản có giao dịch với nhau thì HÚT nhau lại. Lặp nhiều lần, mỗi lần dịch chuyển ít đi
# ("nguội dần") cho tới khi các vòng tròn đứng yên ở vị trí dễ nhìn.

def _bo_cuc_mot_nhom(nut, canh, seed, vong_lap=300):
    n = len(nut)
    if n == 1:
        return {nut[0]: [0.0, 0.0]}
    if n == 2:
        return {nut[0]: [-0.6, 0.0], nut[1]: [0.6, 0.0]}

    ngau_nhien = random.Random(seed)
    vi_tri = {}
    for i in range(n):                       # ban đầu xếp các nút quanh một vòng tròn
        goc_quay = 2 * math.pi * i / n
        x = math.cos(goc_quay) + ngau_nhien.uniform(-0.05, 0.05)
        y = math.sin(goc_quay) + ngau_nhien.uniform(-0.05, 0.05)
        vi_tri[nut[i]] = [x, y]

    khoang_ly_tuong = math.sqrt(4.0 / n)
    nhiet_do = 0.25                           # bước dịch chuyển lớn nhất, giảm dần sau mỗi vòng
    ke = {}
    for u in nut:
        ke[u] = set()
    for a, b in canh:
        ke[a].add(b)
        ke[b].add(a)

    for _ in range(vong_lap):
        luc = {}
        for u in nut:
            luc[u] = [0.0, 0.0]
        # Lực đẩy giữa mọi cặp
        for i in range(n):
            u = nut[i]
            for j in range(i + 1, n):
                v = nut[j]
                dx = vi_tri[u][0] - vi_tri[v][0]
                dy = vi_tri[u][1] - vi_tri[v][1]
                d = math.hypot(dx, dy) or 0.01
                f = khoang_ly_tuong * khoang_ly_tuong / d
                luc[u][0] += dx / d * f
                luc[u][1] += dy / d * f
                luc[v][0] -= dx / d * f
                luc[v][1] -= dy / d * f
        # Lực hút giữa hai tài khoản có giao dịch, và lực kéo nhẹ về tâm
        for u in nut:
            for v in sorted(ke[u]):          # thứ tự cố định để lần nào vẽ cũng giống nhau
                if u < v:                     # mỗi cặp chỉ tính một lần
                    dx = vi_tri[u][0] - vi_tri[v][0]
                    dy = vi_tri[u][1] - vi_tri[v][1]
                    d = math.hypot(dx, dy) or 0.01
                    f = d * d / khoang_ly_tuong
                    luc[u][0] -= dx / d * f
                    luc[u][1] -= dy / d * f
                    luc[v][0] += dx / d * f
                    luc[v][1] += dy / d * f
            luc[u][0] -= 0.05 * vi_tri[u][0]
            luc[u][1] -= 0.05 * vi_tri[u][1]
        # Dịch chuyển theo lực, nhưng không quá nhiet_do
        for u in nut:
            do_lon = math.hypot(luc[u][0], luc[u][1]) or 0.01
            buoc = min(do_lon, nhiet_do)
            vi_tri[u][0] += luc[u][0] / do_lon * buoc
            vi_tri[u][1] += luc[u][1] / do_lon * buoc
        nhiet_do *= 0.985

    # Đưa về khung [-1, 1] quanh tâm
    xs = []
    ys = []
    for p in vi_tri.values():
        xs.append(p[0])
        ys.append(p[1])
    tam_x = (max(xs) + min(xs)) / 2
    tam_y = (max(ys) + min(ys)) / 2
    ban_kinh = max(max(xs) - min(xs), max(ys) - min(ys)) / 2 or 1
    ket = {}
    for u, p in vi_tri.items():
        ket[u] = [(p[0] - tam_x) / ban_kinh, (p[1] - tam_y) / ban_kinh]
    return ket


def _gian_cach_nut(vi_tri, khoang_toi_thieu):
    """Đẩy các nút đứng quá gần nhau ra xa cho tới khi mọi cặp cách nhau ít nhất khoang_toi_thieu."""
    cac_nut = list(vi_tri)
    for _ in range(300):
        con_gan = False
        for i in range(len(cac_nut)):
            a = cac_nut[i]
            for j in range(i + 1, len(cac_nut)):
                b = cac_nut[j]
                dx = vi_tri[b][0] - vi_tri[a][0]
                dy = vi_tri[b][1] - vi_tri[a][1]
                d = math.hypot(dx, dy) or 1e-3
                if d < khoang_toi_thieu:
                    day_ra = (khoang_toi_thieu - d) / 2
                    vi_tri[a][0] -= dx / d * day_ra
                    vi_tri[a][1] -= dy / d * day_ra
                    vi_tri[b][0] += dx / d * day_ra
                    vi_tri[b][1] += dy / d * day_ra
                    con_gan = True
        if not con_gan:
            break
    return vi_tri


def bo_cuc(G, khoang_toi_thieu=0.8):
    """Tọa độ (x, y) cho từng tài khoản: mỗi nhóm liên kết bố cục riêng rồi xếp cạnh nhau.
    Nhóm lớn nhất đứng một cột bên trái, các nhóm nhỏ xếp thành cột bên phải."""
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan
    cac_nhom = nhom_lien_ket(G)["nhom"]
    nhom_cua = {}
    for i in range(len(cac_nhom)):
        for tk in cac_nhom[i]["tai_khoan"]:
            nhom_cua[tk] = i
    canh_cua_nhom = [[] for _ in cac_nhom]     # các cặp (gửi, nhận) của từng nhóm
    for (a, b) in G.cap_canh():
        canh_cua_nhom[nhom_cua[a]].append((a, b))

    toa_do = {}
    x_cot = 0.0        # vị trí x của cột đang xếp
    chieu_cao = 0.0    # chiều cao nhóm lớn nhất, dùng làm chiều cao mỗi cột
    y_trong_cot = 0.0  # đã xếp tới đâu trong cột hiện tại
    rong_cot = 0.0     # nhóm rộng nhất trong cột hiện tại

    for thu_tu_nhom in range(len(cac_nhom)):
        thanh_vien = cac_nhom[thu_tu_nhom]["tai_khoan"]

        if len(thanh_vien) > 120:
            # Nhóm quá lớn: xếp thành lưới cho nhanh
            so_cot = math.ceil(math.sqrt(len(thanh_vien)))
            vi_tri = {}
            for j in range(len(thanh_vien)):
                vi_tri[thanh_vien[j]] = [(j % so_cot) * khoang_toi_thieu, (j // so_cot) * khoang_toi_thieu]
        else:
            vi_tri = _bo_cuc_mot_nhom(thanh_vien, canh_cua_nhom[thu_tu_nhom], seed=7 + thu_tu_nhom)
            if len(thanh_vien) <= 2:
                ty_le = 0.55
            else:
                ty_le = 0.78 * math.sqrt(len(thanh_vien))
            for u in vi_tri:
                vi_tri[u] = [vi_tri[u][0] * ty_le, vi_tri[u][1] * ty_le]
            vi_tri = _gian_cach_nut(vi_tri, khoang_toi_thieu)

        xs = []
        ys = []
        for p in vi_tri.values():
            xs.append(p[0])
            ys.append(p[1])
        rong = max(xs) - min(xs)
        cao = max(ys) - min(ys)

        if thu_tu_nhom == 0:
            chieu_cao = max(cao, 1.2)
            for u, p in vi_tri.items():
                toa_do[u] = [round(p[0] - min(xs), 3), round(p[1] - min(ys), 3)]
            x_cot = rong + 1.6
            y_trong_cot = 0.0
            rong_cot = 0.0
        else:
            het_cho = (y_trong_cot + cao > chieu_cao + 0.01) and (y_trong_cot > 0)
            if het_cho:                             # cột đầy thì sang cột mới
                x_cot += rong_cot + 1.2
                y_trong_cot = 0.0
                rong_cot = 0.0
            for u, p in vi_tri.items():
                toa_do[u] = [round(x_cot + p[0] - min(xs), 3), round(y_trong_cot + p[1] - min(ys), 3)]
            y_trong_cot += cao + 1.2
            rong_cot = max(rong_cot, rong)
    return ket_qua(True, None, "", vi_tri=toa_do)


# =============================================================================
# 5. PHƯƠNG ÁN CƠ SỞ (cố ý dùng cấu trúc dữ liệu kém hơn để so sánh)
# =============================================================================

def bfs_hang_doi_list(G, goc):
    """BFS dùng list.pop(0) làm hàng đợi: mỗi lần lấy ra tốn O(V) -> tổng O(V² + E).
    Ở quy mô đề tài list.pop(0) vẫn nhanh vì Python dịch bộ nhớ bằng C;
    khác biệt chỉ rõ khi V lên hàng trăm nghìn."""
    khoang_cach = {goc: 0}
    hang_doi = [goc]
    while len(hang_doi) > 0:
        u = hang_doi.pop(0)
        for v in G.ke_tiep(u):
            if v not in khoang_cach:
                khoang_cach[v] = khoang_cach[u] + 1
                hang_doi.append(v)
    return khoang_cach


def bfs_danh_sach_canh(canh, goc):
    """BFS khi KHÔNG có danh sách kề: mỗi tài khoản phải quét lại toàn bộ danh sách cạnh -> O(V·E)."""
    khoang_cach = {goc: 0}
    hang_doi = deque([goc])
    while len(hang_doi) > 0:
        u = hang_doi.popleft()
        ke = set()
        for a, b in canh:                    # quét hết danh sách cạnh để tìm người u chuyển tới
            if a == u:
                ke.add(b)
        for v in sorted(ke):
            if v not in khoang_cach:
                khoang_cach[v] = khoang_cach[u] + 1
                hang_doi.append(v)
    return khoang_cach


def thong_ke_quet_lap(G):
    """Thống kê bằng cách quét lại toàn bộ giao dịch cho TỪNG tài khoản -> O(V·E)."""
    tat_ca = list(G.giao_dich.values())
    ket = {}
    for tk in G.tai_khoan:
        so_nhan = 0
        so_gui = 0
        for gd in tat_ca:
            if gd["nhan"] == tk:
                so_nhan += 1
            if gd["gui"] == tk:
                so_gui += 1
        ket[tk] = (so_nhan, so_gui)
    return ket


def tim_trung_bang_list(ma_ds):
    """Đếm mã trùng bằng list (kiểm tra `in` mất O(n)) -> O(n²)."""
    da_gap = []
    so_trung = 0
    for ma in ma_ds:
        if ma in da_gap:
            so_trung += 1
        else:
            da_gap.append(ma)
    return so_trung


def tim_trung_bang_set(ma_ds):
    """Đếm mã trùng bằng set (bảng băm) -> O(n) trung bình."""
    da_gap = set()
    so_trung = 0
    for ma in ma_ds:
        if ma in da_gap:
            so_trung += 1
        else:
            da_gap.add(ma)
    return so_trung


# =============================================================================
# 6. THỰC NGHIỆM ĐO THỜI GIAN
# =============================================================================

def sinh_du_lieu(n, seed=42, so_tai_khoan=None):
    """Sinh n giao dịch mô phỏng (dùng cho đo hiệu năng). Cùng seed thì cùng dữ liệu.
    Mặc định số tài khoản = max(10, n // 5)."""
    ngau_nhien = random.Random(seed)
    if so_tai_khoan is None:
        so_tai_khoan = max(10, n // 5)

    cac_tai_khoan = []
    for i in range(1, so_tai_khoan + 1):
        cac_tai_khoan.append(f"TK{i:04d}")

    moc_bat_dau = datetime(2026, 11, 1, 8, 0)
    danh_sach = []
    for i in range(1, n + 1):
        gui = ngau_nhien.choice(cac_tai_khoan)
        nhan = ngau_nhien.choice(cac_tai_khoan)
        while nhan == gui:                       # không tự chuyển cho chính mình
            nhan = ngau_nhien.choice(cac_tai_khoan)
        thoi_diem = moc_bat_dau + timedelta(minutes=7 * i)
        danh_sach.append({
            "ma_giao_dich": f"GD{i:06d}",
            "tai_khoan_gui": gui,
            "tai_khoan_nhan": nhan,
            "so_tien": ngau_nhien.randrange(100_000, 50_000_000, 100_000),
            "thoi_gian": thoi_diem.strftime("%d/%m/%Y %H:%M"),
        })
    return danh_sach


def do_thoi_gian(ham, *tham_so, lap=5, **tham_so_ten):
    """Chạy hàm `lap` lần, trả về thời gian trung vị (giây) để giảm nhiễu."""
    cac_lan = []
    for _ in range(lap):
        bat_dau = time.perf_counter()
        ham(*tham_so, **tham_so_ten)
        cac_lan.append(time.perf_counter() - bat_dau)
    return statistics.median(cac_lan)


def thuc_nghiem(cac_n=(100, 1_000, 10_000), seed=42, lap=5, gioi_han_co_so=10_000):
    """So sánh phương án cơ sở với phương án dùng cấu trúc dữ liệu phù hợp ở nhiều quy mô n.
    Mỗi cặp phương án được kiểm tra CÙNG KẾT QUẢ trước khi đo.
    Phương án O(V·E) / O(n²) chỉ đo khi n <= gioi_han_co_so để không treo máy."""
    bang = []
    for n in cac_n:
        du_lieu_tho = sinh_du_lieu(n, seed)
        hop_le, _ = kiem_tra_hop_le(du_lieu_tho)
        G = DoThiGiaoDich(hop_le)
        goc = G.tai_khoan[0]

        canh = []
        for gd in G.giao_dich.values():
            canh.append((gd["gui"], gd["nhan"]))
        # Danh sách mã có cố ý lặp lại 10% để đếm mã trùng
        ma = []
        for gd in du_lieu_tho:
            ma.append(gd["ma_giao_dich"])
        for gd in du_lieu_tho[: n // 10]:
            ma.append(gd["ma_giao_dich"])

        cung_ket_qua = tim_trung_bang_set(ma) == n // 10
        dong = {
            "n": n,
            "so_tai_khoan": len(G.tai_khoan),
            "so_canh": len(canh),
            "bfs_danh_sach_ke_s": do_thoi_gian(bfs, G, goc, lap=lap),
            "trung_set_s": do_thoi_gian(tim_trung_bang_set, ma, lap=lap),
            "thong_ke_dict_s": do_thoi_gian(thong_ke, G, lap=lap),
        }
        if n <= gioi_han_co_so:
            if bfs(G, goc)["khoang_cach"] != bfs_danh_sach_canh(canh, goc):
                cung_ket_qua = False
            thong_ke_dict = {}
            for d in thong_ke(G)["dong"]:
                thong_ke_dict[d["tai_khoan"]] = (d["so_gd_nhan"], d["so_gd_gui"])
            if thong_ke_dict != thong_ke_quet_lap(G):
                cung_ket_qua = False
            if tim_trung_bang_list(ma) != n // 10:
                cung_ket_qua = False
            dong["bfs_quet_canh_s"] = do_thoi_gian(bfs_danh_sach_canh, canh, goc, lap=lap)
            dong["trung_list_s"] = do_thoi_gian(tim_trung_bang_list, ma, lap=lap)
            dong["thong_ke_quet_lap_s"] = do_thoi_gian(thong_ke_quet_lap, G, lap=lap)
        dong["cung_ket_qua"] = bool(cung_ket_qua)
        bang.append(dong)
    return bang
