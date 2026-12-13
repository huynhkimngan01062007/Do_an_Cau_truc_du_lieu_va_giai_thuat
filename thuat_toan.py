"""thuat_toan.py — TẦNG GIẢI THUẬT · Đề tài 30: Mô hình hóa và tra cứu quan hệ chuyển tiền.

Quy tắc (theo mẫu chuẩn Project cuối kỳ CTDL&GT): mọi cấu trúc dữ liệu và giải thuật
nằm ở file này; app.py (Streamlit) chỉ gọi hàm và hiển thị kết quả. Notebook Colab
import lại đúng file này để báo cáo, kiểm thử và đo hiệu năng trên cùng một mã nguồn.

Mô hình: mỗi tài khoản là một ĐỈNH, mỗi giao dịch chuyển tiền là một CẠNH CÓ HƯỚNG
(tài khoản gửi -> tài khoản nhận). Đồ thị lưu bằng DANH SÁCH KỀ (dict + list).
BFS và DFS do nhóm tự cài đặt, không dùng thư viện đồ thị.

Dữ liệu chỉ là MÔ PHỎNG — không dùng số tài khoản hay thông tin khách hàng thật.
"""
from __future__ import annotations

import csv
import io
import math
import random
import re
import statistics
import time
import zipfile
from collections import deque
from datetime import date, datetime, timedelta

# ---------------------------------------------------------------- 0. HẰNG SỐ & KẾT QUẢ
COT_BAT_BUOC = {
    "ma_giao_dich": "Mã giao dịch (IN-02)",
    "tai_khoan_gui": "Tài khoản gửi (IN-03)",
    "tai_khoan_nhan": "Tài khoản nhận (IN-04)",
    "so_tien": "Số tiền (IN-05)",
    "thoi_gian": "Thời gian giao dịch (IN-06)",
}
DINH_DANG_THOI_GIAN = ("%d/%m/%Y %H:%M", "%d/%m/%Y %H:%M:%S", "%Y-%m-%d %H:%M",
                       "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S")
K_MAC_DINH, K_TOI_DA = 3, 6
GIOI_HAN_DONG = 50_000
DUOI_CSV = (".csv", ".txt")
DUOI_EXCEL = (".xlsx", ".xlsm")

# Mã thông báo dùng chung (C-05)
EX_TEP = "EX-01"          # tệp không đọc được / sai cấu trúc
EX_CHUA_CO_DO_THI = "EX-04"
EX_TK_KHONG_TON_TAI = "EX-05"


def ket_qua(ok: bool, ma_loi: str | None = None, thong_bao: str = "", **du_lieu) -> dict:
    """Phong bì kết quả thống nhất: {ok, ma_loi, thong_bao, ...dữ liệu}."""
    return {"ok": ok, "ma_loi": ma_loi, "thong_bao": thong_bao, **du_lieu}


def format_vnd(so_tien) -> str:
    return f"{so_tien:,.0f}".replace(",", ".") + " ₫"


# ---------------------------------------------------------------- 1. DỮ LIỆU
def sinh_du_lieu(n: int, seed: int = 42, so_tai_khoan: int | None = None) -> list[dict]:
    """Sinh n giao dịch chuyển tiền mô phỏng giữa các tài khoản, tái lập được nhờ seed.

    Mặc định số tài khoản = max(10, n // 5) để đồ thị có độ dày vừa phải.
    """
    rng = random.Random(seed)
    m = so_tai_khoan or max(10, n // 5)
    tk = [f"TK{i:04d}" for i in range(1, m + 1)]
    goc = datetime(2026, 11, 1, 8, 0)
    ds = []
    for i in range(1, n + 1):
        gui = rng.choice(tk)
        nhan = rng.choice(tk)
        while nhan == gui:
            nhan = rng.choice(tk)
        ds.append({
            "ma_giao_dich": f"GD{i:06d}",
            "tai_khoan_gui": gui,
            "tai_khoan_nhan": nhan,
            "so_tien": rng.randrange(100_000, 50_000_000, 100_000),
            "thoi_gian": (goc + timedelta(minutes=7 * i)).strftime("%d/%m/%Y %H:%M"),
        })
    return ds


def _doc_thoi_gian(chuoi: str):
    for dd in DINH_DANG_THOI_GIAN:
        try:
            return datetime.strptime(chuoi, dd)
        except ValueError:
            pass
    return None


def _doc_so_tien(chuoi: str):
    """Số nguyên VND > 0. Chấp nhận 48500000, 48.500.000 hoặc 48,500,000."""
    s = str(chuoi).replace(" ", "")
    if re.fullmatch(r"\d+", s) or re.fullmatch(r"\d{1,3}([.,]\d{3})+", s):
        return int(re.sub(r"[.,]", "", s))
    return None


def kiem_tra_hop_le(dong_tho: list[dict], so_dong_that: list[int] | None = None) -> tuple[list[dict], list[dict]]:
    """Kiểm tra từng dòng (đã có tên cột chuẩn). Trả về (giao dịch hợp lệ, danh sách lỗi).

    Dùng chung cho tệp CSV và tệp Excel: quy tắc kiểm tra chỉ nằm ở một chỗ.
    Mã giao dịch trùng được phát hiện bằng dict (bảng băm) -> O(1) trung bình mỗi dòng.
    so_dong_that: số dòng thật trong tệp của từng phần tử (mặc định: dòng 1 là tiêu đề).
    Mỗi lỗi: {"dong": số dòng trong tệp, "ma_giao_dich", "ly_do"}.
    """
    hop_le, loi, da_gap = [], [], {}
    for chi_so, dong in enumerate(dong_tho):
        so_dong = so_dong_that[chi_so] if so_dong_that else chi_so + 2  # dòng 1 là tiêu đề
        ma = str(dong.get("ma_giao_dich") or "").strip()
        gui = str(dong.get("tai_khoan_gui") or "").strip().upper()
        nhan = str(dong.get("tai_khoan_nhan") or "").strip().upper()
        tien_raw = str(dong.get("so_tien") or "").strip()
        tg_raw = str(dong.get("thoi_gian") or "").strip()

        ly_do = []
        if not ma:
            ly_do.append("Mã giao dịch trống")
        elif ma in da_gap:
            ly_do.append(f"Mã giao dịch {ma} trùng với dòng {da_gap[ma]}")
        if not gui:
            ly_do.append("Thiếu tài khoản gửi")
        if not nhan:
            ly_do.append("Thiếu tài khoản nhận")
        if gui and nhan and gui == nhan:
            ly_do.append("Tài khoản nhận trùng tài khoản gửi")
        so_tien = _doc_so_tien(tien_raw)
        if so_tien is None or so_tien <= 0:
            ly_do.append(f"Số tiền không hợp lệ ('{tien_raw}')")
        thoi_gian = _doc_thoi_gian(tg_raw)
        if thoi_gian is None:
            ly_do.append(f"Thời gian không hợp lệ ('{tg_raw}')")

        if ma and ma not in da_gap:
            da_gap[ma] = so_dong
        if ly_do:
            loi.append({"dong": so_dong, "ma_giao_dich": ma or "(trống)", "ly_do": "; ".join(ly_do)})
        else:
            hop_le.append({"ma": ma, "gui": gui, "nhan": nhan, "so_tien": so_tien, "thoi_gian": thoi_gian})
    return hop_le, loi


def _ket_qua_rong(ten_tep, loai_tep, **them):
    return dict(ten_tep=ten_tep, loai_tep=loai_tep, tong_dong=0, giao_dich=[], loi=[],
                dau_phan_cach=None, trang_tinh=None, **them)


def _xu_ly_bang(tieu_de: list[str], dong_tho: list[dict], so_dong_that: list[int], ten_tep: str,
                loai_tep: str, **them) -> dict:
    """Bước chung sau khi đã đọc tệp thành (tiêu đề, các dòng): kiểm tra cột rồi kiểm tra từng dòng."""
    thong_tin = dict(ten_tep=ten_tep, loai_tep=loai_tep, dau_phan_cach=None, trang_tinh=None)
    thong_tin.update(them)
    rong = dict(tong_dong=0, giao_dich=[], loi=[], **thong_tin)
    thieu = [ten for cot, ten in COT_BAT_BUOC.items() if cot not in tieu_de]
    if thieu:
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} thiếu cột bắt buộc: " + ", ".join(thieu) + ".", **rong)
    if len(dong_tho) > GIOI_HAN_DONG:
        return ket_qua(False, EX_TEP, f"Tệp vượt giới hạn {GIOI_HAN_DONG:,} dòng.", **rong)
    if not dong_tho:
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} mới có dòng tên cột, chưa có giao dịch nào: hãy điền giao dịch từ dòng 2.", **rong)

    hop_le, loi = kiem_tra_hop_le(dong_tho, so_dong_that)
    if not hop_le:
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} không có dòng giao dịch hợp lệ nào.",
                       **{**rong, "tong_dong": len(dong_tho), "loi": loi})
    return ket_qua(True, None, "", **{**rong, "tong_dong": len(dong_tho), "giao_dich": hop_le, "loi": loi})


def doc_csv(noi_dung, ten_tep: str = "tep.csv") -> dict:
    """UC-01 -> OUT-01. Đọc CSV (bytes hoặc str), tự nhận dấu phân cách ',' hoặc ';'.

    Nhận bytes để tự thử bảng mã: UTF-8 (có/không BOM), Windows-1258 (Excel tiếng Việt), Latin-1.
    Trả về ket_qua(ok, ..., ten_tep, loai_tep, tong_dong, giao_dich, loi, dau_phan_cach, trang_tinh).
    """
    if isinstance(noi_dung, bytes):
        for ma_hoa in ("utf-8-sig", "cp1258", "latin-1"):
            try:
                noi_dung = noi_dung.decode(ma_hoa)
                break
            except UnicodeDecodeError:
                continue
    noi_dung = noi_dung.lstrip("\ufeff")
    if not noi_dung.strip():
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} rỗng, không có dòng tiêu đề.", **_ket_qua_rong(ten_tep, "CSV"))

    dong_dau = noi_dung.splitlines()[0]
    phan_cach = ";" if dong_dau.count(";") > dong_dau.count(",") else ","
    doc = csv.DictReader(io.StringIO(noi_dung), delimiter=phan_cach)
    tieu_de = [(c or "").strip().lower() for c in (doc.fieldnames or [])]
    doc.fieldnames = tieu_de
    dong_tho, so_dong = [], []
    for dong in doc:                      # DictReader tự bỏ qua dòng trống
        dong_tho.append(dong)
        so_dong.append(doc.line_num)      # số dòng thật trong tệp, để báo lỗi đúng chỗ
        if len(dong_tho) > GIOI_HAN_DONG:
            break
    return _xu_ly_bang(tieu_de, dong_tho, so_dong, ten_tep, "CSV", dau_phan_cach=phan_cach)


def _chuan_hoa_o(gia_tri) -> str:
    """Đưa giá trị một ô Excel về chuỗi giống như khi đọc từ CSV.

    Ô số 48500000.0 -> "48500000"; ô ngày giờ -> "dd/mm/yyyy hh:mm"; ô trống -> "".
    """
    if gia_tri is None:
        return ""
    if isinstance(gia_tri, bool):
        return str(gia_tri)
    if isinstance(gia_tri, datetime):
        return gia_tri.strftime("%d/%m/%Y %H:%M:%S" if gia_tri.second else "%d/%m/%Y %H:%M")
    if isinstance(gia_tri, date):
        return gia_tri.strftime("%d/%m/%Y 00:00")
    if isinstance(gia_tri, float) and gia_tri.is_integer():
        return str(int(gia_tri))
    return str(gia_tri).strip()


def doc_excel(noi_dung: bytes, ten_tep: str = "tep.xlsx") -> dict:
    """UC-01 -> OUT-01. Đọc tệp Excel .xlsx (bytes) bằng openpyxl.

    Lấy trang tính đầu tiên có đủ 5 cột bắt buộc; dòng không trống đầu tiên là dòng tiêu đề.
    Mọi ô được chuẩn hóa bằng _chuan_hoa_o rồi kiểm tra bằng đúng hàm kiem_tra_hop_le như CSV.
    """
    try:
        from openpyxl import load_workbook
    except ImportError:
        return ket_qua(False, EX_TEP, "Máy chưa cài thư viện openpyxl nên chưa đọc được tệp Excel.",
                       **_ket_qua_rong(ten_tep, "Excel"))
    try:
        wb = load_workbook(io.BytesIO(noi_dung), read_only=True, data_only=True)
    except (zipfile.BadZipFile, KeyError, ValueError, OSError) as e:
        return ket_qua(False, EX_TEP, f"Không mở được tệp Excel {ten_tep}: tệp bị hỏng hoặc không đúng định dạng .xlsx.",
                       **_ket_qua_rong(ten_tep, "Excel", chi_tiet=type(e).__name__))
    except Exception as e:  # openpyxl có thể ném nhiều loại lỗi khác nhau với tệp hỏng
        return ket_qua(False, EX_TEP, f"Không mở được tệp Excel {ten_tep}: tệp bị hỏng hoặc không đúng định dạng .xlsx.",
                       **_ket_qua_rong(ten_tep, "Excel", chi_tiet=type(e).__name__))

    try:
        ung_vien = None                     # (tên trang, tiêu đề, các dòng, số dòng)
        for ws in wb.worksheets:
            tieu_de, dong_tho, so_dong = None, [], []
            for so, hang in enumerate(ws.iter_rows(values_only=True), start=1):
                o = [_chuan_hoa_o(v) for v in hang]
                if not any(o):
                    continue                # bỏ qua dòng trống
                if tieu_de is None:
                    tieu_de = [x.lower() for x in o]
                    continue
                dong_tho.append(dict(zip(tieu_de, o)))
                so_dong.append(so)
                if len(dong_tho) > GIOI_HAN_DONG:
                    break
            if tieu_de is None:
                continue                    # trang tính trống
            du_cot = all(cot in tieu_de for cot in COT_BAT_BUOC)
            if ung_vien is None or (du_cot and not ung_vien[4]):
                ung_vien = (ws.title, tieu_de, dong_tho, so_dong, du_cot)
            if du_cot:
                break
    finally:
        wb.close()

    if ung_vien is None:
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} không có dữ liệu ở trang tính nào.",
                       **_ket_qua_rong(ten_tep, "Excel"))
    ten_trang, tieu_de, dong_tho, so_dong, _ = ung_vien
    return _xu_ly_bang(tieu_de, dong_tho, so_dong, ten_tep, "Excel", trang_tinh=ten_trang)


def doc_tep(noi_dung, ten_tep: str = "tep.csv") -> dict:
    """UC-01: điểm vào chung. Nhận diện loại tệp theo đuôi và nội dung rồi gọi doc_csv hoặc doc_excel.

    - .xlsx / .xlsm (hoặc nội dung bắt đầu bằng 'PK' - định dạng zip của Excel) -> doc_excel
    - .csv / .txt -> doc_csv
    - .xls (Excel 97-2003) hoặc tệp Excel đặt mật khẩu -> báo lưu lại thành .xlsx
    - đuôi khác -> từ chối (EX-01)
    """
    ten = (ten_tep or "tep").lower()
    duoi = ten[ten.rfind("."):] if "." in ten else ""
    dau = noi_dung[:8] if isinstance(noi_dung, bytes) else b""
    if dau.startswith(b"\xd0\xcf\x11\xe0") or duoi == ".xls":
        return ket_qua(False, EX_TEP, f"Tệp {ten_tep} là Excel đời cũ (.xls) hoặc đang được đặt mật khẩu. "
                       "Hãy mở bằng Excel, bỏ mật khẩu nếu có, rồi chọn Lưu thành › Excel Workbook (.xlsx).",
                       **_ket_qua_rong(ten_tep, "Excel"))
    if duoi in DUOI_EXCEL or dau.startswith(b"PK"):
        if not isinstance(noi_dung, bytes):
            return ket_qua(False, EX_TEP, f"Tệp {ten_tep} phải được đọc dạng nhị phân.", **_ket_qua_rong(ten_tep, "Excel"))
        return doc_excel(noi_dung, ten_tep)
    if duoi in DUOI_CSV or duoi == "":
        return doc_csv(noi_dung, ten_tep)
    return ket_qua(False, EX_TEP, f"Không đọc được tệp {ten_tep}: chỉ nhận tệp .csv hoặc .xlsx.",
                   **_ket_qua_rong(ten_tep, duoi.lstrip(".").upper() or "?"))


# ---------------------------------------------------------------- 2. CẤU TRÚC DỮ LIỆU
class DoThiGiaoDich:
    """Đồ thị có hướng lưu bằng DANH SÁCH KỀ.

    ke_ra[tk]   : list giao dịch tk GỬI đi   (cạnh ra)
    ke_vao[tk]  : list giao dịch tk NHẬN về  (cạnh vào)
    giao_dich   : dict mã giao dịch -> bản ghi (hash table, tra cứu O(1))
    Giữ MỌI giao dịch song song giữa cùng một cặp tài khoản (không gộp mất bản ghi).
    """

    def __init__(self, danh_sach_giao_dich: list[dict]):
        self.giao_dich: dict[str, dict] = {}
        self.ke_ra: dict[str, list[dict]] = {}
        self.ke_vao: dict[str, list[dict]] = {}
        for gd in sorted(danh_sach_giao_dich, key=lambda g: (g["thoi_gian"], g["ma"])):
            self.giao_dich[gd["ma"]] = gd
            for tk in (gd["gui"], gd["nhan"]):
                if tk not in self.ke_ra:
                    self.ke_ra[tk] = []
                    self.ke_vao[tk] = []
            self.ke_ra[gd["gui"]].append(gd)
            self.ke_vao[gd["nhan"]].append(gd)
        self.tai_khoan = sorted(self.ke_ra)
        self._ke_ra_sx = {tk: sorted({g["nhan"] for g in self.ke_ra[tk]}) for tk in self.tai_khoan}
        self._ke_vao_sx = {tk: sorted({g["gui"] for g in self.ke_vao[tk]}) for tk in self.tai_khoan}

    def co_tai_khoan(self, tk: str) -> bool:
        return tk in self.ke_ra

    def ke_tiep(self, tk: str, chieu: str = "ra") -> list[str]:
        """Tài khoản kề (không trùng, sắp tăng dần) theo chiều tiền đi hoặc tiền đến."""
        return self._ke_ra_sx[tk] if chieu == "ra" else self._ke_vao_sx[tk]

    def giao_dich_giua(self, gui: str, nhan: str) -> list[dict]:
        return [g for g in self.ke_ra.get(gui, []) if g["nhan"] == nhan]

    def cap_canh(self) -> dict[tuple[str, str], list[dict]]:
        cap: dict[tuple[str, str], list[dict]] = {}
        for tk in self.tai_khoan:
            for g in self.ke_ra[tk]:
                cap.setdefault((g["gui"], g["nhan"]), []).append(g)
        return cap


class HangDoi:
    """Queue FIFO bằng deque: thêm/lấy O(1). Dùng cho BFS."""

    def __init__(self, phan_tu=()):
        self._q = deque(phan_tu)

    def them(self, x):
        self._q.append(x)

    def lay(self):
        return self._q.popleft()

    def __len__(self):
        return len(self._q)

    def danh_sach(self):
        return list(self._q)


class NganXep:
    """Stack LIFO bằng list: append/pop ở cuối O(1). Dùng cho DFS."""

    def __init__(self, phan_tu=()):
        self._s = list(phan_tu)

    def day(self, x):
        self._s.append(x)

    def lay(self):
        return self._s.pop()

    def __len__(self):
        return len(self._s)


def tao_do_thi(giao_dich: list[dict]) -> DoThiGiaoDich:
    return DoThiGiaoDich(giao_dich)


def yeu_cau_do_thi(G) -> dict | None:
    """C-01: chặn mọi chức năng tra cứu khi phiên chưa có đồ thị (EX-04)."""
    if G is None:
        return ket_qua(False, EX_CHUA_CO_DO_THI, "Chưa có dữ liệu. Hãy nạp tệp giao dịch trước.")
    return None


def chuan_hoa_ma(ma) -> str:
    return str(ma or "").strip().upper()


# ---------------------------------------------------------------- 3. GIẢI THUẬT
def bfs(G: DoThiGiaoDich, goc: str, k: int | None = None, dich: str | None = None, chieu: str = "ra",
        ghi_nhat_ky: bool = False) -> dict:
    """C-04 bfs_traverse — BFS từ `goc` bằng hàng đợi deque.

    k    : chỉ mở rộng các đỉnh có khoảng cách < k (UC-02 giới hạn số bước)
    dich : dừng ngay khi lấy `dich` ra khỏi hàng đợi (UC-03)
    ghi_nhat_ky: lưu từng lượt lấy ra / đưa vào hàng đợi (minh họa cho báo cáo)
    Trả về {"khoang_cach", "cha", "nhat_ky"}. Độ phức tạp O(V + E).
    """
    khoang_cach = {goc: 0}
    cha = {goc: None}
    q = HangDoi([goc])
    nhat_ky = []
    while len(q):
        u = q.lay()
        if dich is not None and u == dich:
            break
        them = []
        if k is None or khoang_cach[u] < k:
            for v in G.ke_tiep(u, chieu):
                if v not in khoang_cach:
                    khoang_cach[v] = khoang_cach[u] + 1
                    cha[v] = u
                    q.them(v)
                    them.append(v)
        if ghi_nhat_ky:
            nhat_ky.append({"lay_ra": u, "muc": khoang_cach[u], "them_vao": them})
    return {"khoang_cach": khoang_cach, "cha": cha, "nhat_ky": nhat_ky}


def dung_duong(cha: dict, dich: str) -> list[str]:
    """Lần theo đỉnh cha từ đích về gốc để dựng lại tuyến."""
    duong = []
    tk = dich
    while tk is not None:
        duong.append(tk)
        tk = cha[tk]
    return duong[::-1]


def tim_lien_he(G: DoThiGiaoDich, goc, k: int = K_MAC_DINH) -> dict:
    """UC-02 -> OUT-02. Tài khoản nhận tiền từ `goc` trong tối đa k bước (BFS)."""
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan
    goc = chuan_hoa_ma(goc)
    if not goc:
        return ket_qua(False, None, "Chưa chọn tài khoản.")
    if not G.co_tai_khoan(goc):
        return ket_qua(False, EX_TK_KHONG_TON_TAI, f"Không tìm thấy tài khoản {goc} trong dữ liệu đã nạp.")
    k = max(1, min(int(k), K_TOI_DA))
    r = bfs(G, goc, k=k, ghi_nhat_ky=True)
    kc, cha = r["khoang_cach"], r["cha"]
    ds = sorted((tk for tk in kc if tk != goc), key=lambda tk: (kc[tk], tk))
    lien_he = []
    for tk in ds:
        chang = G.giao_dich_giua(cha[tk], tk)
        lien_he.append({
            "tai_khoan": tk, "so_buoc": kc[tk], "qua": cha[tk], "duong_di": dung_duong(cha, tk),
            "so_gd_chang_cuoi": len(chang), "tien_chang_cuoi": sum(g["so_tien"] for g in chang),
        })
    return ket_qua(True, None, "", goc=goc, k=k, lien_he=lien_he,
                   canh_cay=[[cha[tk], tk] for tk in ds],
                   nhat_ky=r["nhat_ky"])


def tim_duong_di(G: DoThiGiaoDich, a, b) -> dict:
    """UC-03 -> OUT-03. Tuyến ít chặng nhất A -> B (BFS dừng ở đích) và giao dịch từng chặng."""
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan
    a, b = chuan_hoa_ma(a), chuan_hoa_ma(b)
    if not a or not b:
        return ket_qua(False, None, "Hãy chọn đủ hai tài khoản.")
    for tk in (a, b):
        if not G.co_tai_khoan(tk):
            return ket_qua(False, EX_TK_KHONG_TON_TAI, f"Không tìm thấy tài khoản {tk} trong dữ liệu đã nạp.")
    if a == b:
        return ket_qua(False, None, "Hai tài khoản đang giống nhau. Hãy chọn một tài khoản đích khác.", a=a, b=b)
    r = bfs(G, a, dich=b)
    if b not in r["khoang_cach"]:
        nguoc = a in bfs(G, b, dich=a)["khoang_cach"]
        return ket_qua(False, None, f"Không có đường chuyển tiền nào từ {a} đến {b} trong dữ liệu.",
                       a=a, b=b, khong_co_duong=True, co_duong_nguoc=nguoc)
    duong = dung_duong(r["cha"], b)
    cac_chang = []
    for i in range(len(duong) - 1):
        gd = G.giao_dich_giua(duong[i], duong[i + 1])
        cac_chang.append({"chang": i + 1, "gui": duong[i], "nhan": duong[i + 1], "giao_dich": gd})
    return ket_qua(True, None, "", a=a, b=b, duong_di=duong, cac_chang=cac_chang,
                   so_giao_dich=sum(len(c["giao_dich"]) for c in cac_chang))


def chon_mac_dinh(G: DoThiGiaoDich) -> dict:
    """Gợi ý tài khoản mặc định cho giao diện sau khi nạp dữ liệu.

    Gốc / A: tài khoản gửi tiền đến nhiều đối tác nhất (bằng nhau thì mã nhỏ hơn).
    B: tài khoản A đến được ở min(3, xa nhất) bước, nhận nhiều giao dịch nhất.
    """
    goc = min(G.tai_khoan, key=lambda tk: (-len(G.ke_tiep(tk)), tk))
    kc = bfs(G, goc)["khoang_cach"]
    xa = [tk for tk in kc if tk != goc]
    if xa:
        d = min(3, max(kc[t] for t in xa))
        b = min((t for t in xa if kc[t] == d), key=lambda t: (-len(G.ke_vao[t]), t))
    else:
        b = next((tk for tk in G.tai_khoan if tk != goc), goc)
    return {"goc": goc, "a": goc, "b": b}


def nhom_lien_ket(G: DoThiGiaoDich) -> dict:
    """UC-04 -> OUT-04. Thành phần liên thông yếu bằng DFS (ngăn xếp), bỏ hướng cạnh. O(V + E)."""
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan
    da_tham: set[str] = set()
    cac_nhom = []
    for bat_dau in G.tai_khoan:
        if bat_dau in da_tham:
            continue
        st = NganXep([bat_dau])
        thu_tu = []
        while len(st):
            u = st.lay()
            if u in da_tham:
                continue
            da_tham.add(u)
            thu_tu.append(u)
            lang_gieng = sorted(set(G.ke_tiep(u, "ra")) | set(G.ke_tiep(u, "vao")))
            for v in reversed(lang_gieng):  # đảo để duyệt theo thứ tự tăng dần
                if v not in da_tham:
                    st.day(v)
        cac_nhom.append(thu_tu)
    cac_nhom.sort(key=lambda n: (-len(n), min(n)))
    nhom = []
    for i, thu_tu in enumerate(cac_nhom, start=1):
        tap = set(thu_tu)
        nhom.append({"ma_nhom": f"N{i:02d}", "ten": f"Nhóm {i}", "tai_khoan": sorted(thu_tu),
                     "thu_tu_dfs": thu_tu, "so_giao_dich": sum(1 for g in G.giao_dich.values() if g["gui"] in tap)})
    return ket_qua(True, None, "", nhom=nhom)


def thong_ke(G: DoThiGiaoDich, sap_xep: str = "ma", tu_khoa: str = "") -> dict:
    """UC-05 -> OUT-05. Đếm SỐ BẢN GHI giao dịch nhận/gửi và tổng tiền của từng tài khoản.

    Dùng dict tích lũy trong MỘT lượt duyệt giao dịch: O(E). Không duyệt BFS/DFS.
    sap_xep: "ma" | "nhan" (nhiều GD nhận trước) | "gui" (nhiều GD gửi trước).
    """
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan
    bang = {tk: {"tai_khoan": tk, "so_gd_nhan": 0, "so_gd_gui": 0, "tien_nhan": 0, "tien_gui": 0, "_doi_tac": set()}
            for tk in G.tai_khoan}
    for g in G.giao_dich.values():
        bang[g["gui"]]["so_gd_gui"] += 1
        bang[g["gui"]]["tien_gui"] += g["so_tien"]
        bang[g["gui"]]["_doi_tac"].add(g["nhan"])
        bang[g["nhan"]]["so_gd_nhan"] += 1
        bang[g["nhan"]]["tien_nhan"] += g["so_tien"]
        bang[g["nhan"]]["_doi_tac"].add(g["gui"])
    dong = [{**{k: v for k, v in d.items() if k != "_doi_tac"}, "so_doi_tac": len(d["_doi_tac"])} for d in bang.values()]
    max_so = max([max(d["so_gd_nhan"], d["so_gd_gui"]) for d in dong] or [1])
    tu_khoa = chuan_hoa_ma(tu_khoa)
    if tu_khoa:
        dong = [d for d in dong if tu_khoa in d["tai_khoan"]]
    if sap_xep == "nhan":
        dong.sort(key=lambda d: (-d["so_gd_nhan"], d["tai_khoan"]))
    elif sap_xep == "gui":
        dong.sort(key=lambda d: (-d["so_gd_gui"], d["tai_khoan"]))
    else:
        dong.sort(key=lambda d: d["tai_khoan"])
    return ket_qua(True, None, "", dong=dong, max_so_gd=max_so,
                   tong_so_gd=len(G.giao_dich), tong_tien=sum(g["so_tien"] for g in G.giao_dich.values()))


def loc_giao_dich(G: DoThiGiaoDich, tai_khoan: str | None = None, cap: tuple[str, str] | None = None) -> dict:
    """UC-06 -> OUT-06. Bảng giao dịch gốc, lọc theo một tài khoản hoặc một cặp gửi -> nhận."""
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan
    if cap:
        ds = G.giao_dich_giua(cap[0], cap[1])
    elif tai_khoan and G.co_tai_khoan(tai_khoan):
        ds = sorted(G.ke_ra[tai_khoan] + G.ke_vao[tai_khoan], key=lambda g: (g["thoi_gian"], g["ma"]))
    else:
        ds = list(G.giao_dich.values())
    return ket_qua(True, None, "", giao_dich=ds)


# ---- Bố cục sơ đồ (UC-06): lực đẩy-hút Fruchterman–Reingold + giãn khoảng cách tối thiểu
def _bo_cuc_mot_nhom(nut: list[str], canh: list[tuple[str, str]], seed: int, vong_lap: int = 300) -> dict:
    n = len(nut)
    if n == 1:
        return {nut[0]: [0.0, 0.0]}
    if n == 2:
        return {nut[0]: [-0.6, 0.0], nut[1]: [0.6, 0.0]}
    rng = random.Random(seed)
    vt = {}
    for i, u in enumerate(nut):
        g = 2 * math.pi * i / n
        vt[u] = [math.cos(g) + rng.uniform(-0.05, 0.05), math.sin(g) + rng.uniform(-0.05, 0.05)]
    k = math.sqrt(4.0 / n)
    nhiet = 0.25
    ke = {u: set() for u in nut}
    for a, b in canh:
        ke[a].add(b)
        ke[b].add(a)
    for _ in range(vong_lap):
        dich = {u: [0.0, 0.0] for u in nut}
        for i, u in enumerate(nut):
            for v in nut[i + 1:]:
                dx, dy = vt[u][0] - vt[v][0], vt[u][1] - vt[v][1]
                d = math.hypot(dx, dy) or 0.01
                f = k * k / d
                dich[u][0] += dx / d * f
                dich[u][1] += dy / d * f
                dich[v][0] -= dx / d * f
                dich[v][1] -= dy / d * f
        for u in nut:
            for v in ke[u]:
                if u < v:
                    dx, dy = vt[u][0] - vt[v][0], vt[u][1] - vt[v][1]
                    d = math.hypot(dx, dy) or 0.01
                    f = d * d / k
                    dich[u][0] -= dx / d * f
                    dich[u][1] -= dy / d * f
                    dich[v][0] += dx / d * f
                    dich[v][1] += dy / d * f
            dich[u][0] -= 0.05 * vt[u][0]
            dich[u][1] -= 0.05 * vt[u][1]
        for u in nut:
            d = math.hypot(*dich[u]) or 0.01
            buoc = min(d, nhiet)
            vt[u][0] += dich[u][0] / d * buoc
            vt[u][1] += dich[u][1] / d * buoc
        nhiet *= 0.985
    xs = [p[0] for p in vt.values()]
    ys = [p[1] for p in vt.values()]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    r = max(max(xs) - min(xs), max(ys) - min(ys)) / 2 or 1
    return {u: [(p[0] - cx) / r, (p[1] - cy) / r] for u, p in vt.items()}


def bo_cuc(G: DoThiGiaoDich, khoang_toi_thieu: float = 0.8) -> dict:
    """Tọa độ (x, y) cho từng tài khoản: mỗi nhóm liên kết bố cục riêng rồi xếp cạnh nhau."""
    chan = yeu_cau_do_thi(G)
    if chan:
        return chan
    nhom = nhom_lien_ket(G)["nhom"]
    cap = G.cap_canh()
    out, x, cao, cot_y, cot_rong = {}, 0.0, 0.0, 0.0, 0.0
    for i, nh in enumerate(nhom):
        tk = nh["tai_khoan"]
        tap = set(tk)
        if len(tk) > 120:  # nhóm quá lớn: xếp lưới để giữ thời gian phản hồi
            cot = math.ceil(math.sqrt(len(tk)))
            loc = {u: [(j % cot) * khoang_toi_thieu, (j // cot) * khoang_toi_thieu] for j, u in enumerate(tk)}
        else:
            loc = _bo_cuc_mot_nhom(tk, [(a, b) for (a, b) in cap if a in tap and b in tap], seed=7 + i)
            R = 0.55 if len(tk) <= 2 else 0.78 * math.sqrt(len(tk))
            loc = {u: [p[0] * R, p[1] * R] for u, p in loc.items()}
            ks = list(loc)
            for _ in range(300):  # đẩy các nút quá gần nhau ra xa
                dich = False
                for a_i, a in enumerate(ks):
                    for b in ks[a_i + 1:]:
                        dx, dy = loc[b][0] - loc[a][0], loc[b][1] - loc[a][1]
                        d = math.hypot(dx, dy) or 1e-3
                        if d < khoang_toi_thieu:
                            m = (khoang_toi_thieu - d) / 2
                            loc[a][0] -= dx / d * m
                            loc[a][1] -= dy / d * m
                            loc[b][0] += dx / d * m
                            loc[b][1] += dy / d * m
                            dich = True
                if not dich:
                    break
        xs = [p[0] for p in loc.values()]
        ys = [p[1] for p in loc.values()]
        rong, cao_nhom = max(xs) - min(xs), max(ys) - min(ys)
        if i == 0:
            cao = max(cao_nhom, 1.2)
            for u, p in loc.items():
                out[u] = [round(p[0] - min(xs), 3), round(p[1] - min(ys), 3)]
            x, cot_y, cot_rong = rong + 1.6, 0.0, 0.0
        else:
            if cot_y + cao_nhom > cao + 0.01 and cot_y > 0:
                x += cot_rong + 1.2
                cot_y, cot_rong = 0.0, 0.0
            for u, p in loc.items():
                out[u] = [round(x + p[0] - min(xs), 3), round(cot_y + p[1] - min(ys), 3)]
            cot_y += cao_nhom + 1.2
            cot_rong = max(cot_rong, rong)
    return ket_qua(True, None, "", vi_tri=out)


# ---------------------------------------------------------------- 4. PHƯƠNG ÁN CƠ SỞ (để so sánh)
def bfs_hang_doi_list(G: DoThiGiaoDich, goc: str) -> dict:
    """BFS dùng list.pop(0) làm hàng đợi: mỗi lần lấy O(V) -> tổng O(V² + E).

    Chỉ dùng để kiểm thử cùng kết quả; ở quy mô đề tài (V vài nghìn) list.pop(0) dịch
    bộ nhớ bằng C nên chưa thấy chậm — khác biệt chỉ rõ khi V lên hàng trăm nghìn.
    """
    kc = {goc: 0}
    q = [goc]
    while q:
        u = q.pop(0)
        for v in G.ke_tiep(u):
            if v not in kc:
                kc[v] = kc[u] + 1
                q.append(v)
    return kc


def bfs_danh_sach_canh(canh: list[tuple[str, str]], goc: str) -> dict:
    """BFS khi KHÔNG có danh sách kề: mỗi đỉnh quét lại toàn bộ danh sách cạnh -> O(V·E)."""
    kc = {goc: 0}
    q = deque([goc])
    while q:
        u = q.popleft()
        for v in sorted({b for a, b in canh if a == u}):
            if v not in kc:
                kc[v] = kc[u] + 1
                q.append(v)
    return kc


def thong_ke_quet_lap(G: DoThiGiaoDich) -> dict:
    """Thống kê bằng cách quét toàn bộ giao dịch cho TỪNG tài khoản -> O(V·E)."""
    ds = list(G.giao_dich.values())
    return {tk: (sum(1 for g in ds if g["nhan"] == tk), sum(1 for g in ds if g["gui"] == tk)) for tk in G.tai_khoan}


def tim_trung_bang_list(ma_ds: list[str]) -> int:
    """Đếm mã trùng bằng list (kiểm tra `in` O(n)) -> O(n²)."""
    da_gap, trung = [], 0
    for m in ma_ds:
        if m in da_gap:
            trung += 1
        else:
            da_gap.append(m)
    return trung


def tim_trung_bang_set(ma_ds: list[str]) -> int:
    """Đếm mã trùng bằng set (hash) -> O(n) trung bình."""
    da_gap, trung = set(), 0
    for m in ma_ds:
        if m in da_gap:
            trung += 1
        else:
            da_gap.add(m)
    return trung


# ---------------------------------------------------------------- 5. THỰC NGHIỆM
def do_thoi_gian(ham, *args, lap: int = 5, **kwargs) -> float:
    """Chạy `lap` lần, trả về trung vị thời gian (giây) để giảm nhiễu."""
    kq = []
    for _ in range(lap):
        bat_dau = time.perf_counter()
        ham(*args, **kwargs)
        kq.append(time.perf_counter() - bat_dau)
    return statistics.median(kq)


def thuc_nghiem(cac_n=(100, 1_000, 10_000), seed: int = 42, lap: int = 5, gioi_han_co_so: int = 10_000) -> list[dict]:
    """So sánh phương án cơ sở với phương án dùng CTDL phù hợp ở nhiều quy mô n (số giao dịch).

    Mỗi cặp phương án được kiểm tra cho CÙNG KẾT QUẢ trước khi đo.
    Phương án O(V·E) / O(n²) chỉ đo khi n <= gioi_han_co_so để không treo máy.
    """
    bang = []
    for n in cac_n:
        tho = sinh_du_lieu(n, seed)
        hop_le, _ = kiem_tra_hop_le(tho)
        G = DoThiGiaoDich(hop_le)
        goc = G.tai_khoan[0]
        canh = [(g["gui"], g["nhan"]) for g in G.giao_dich.values()]
        ma = [g["ma_giao_dich"] for g in tho] + [g["ma_giao_dich"] for g in tho[: n // 10]]

        cung = tim_trung_bang_set(ma) == n // 10
        dong = {"n": n, "so_tai_khoan": len(G.tai_khoan), "so_canh": len(canh),
                "bfs_danh_sach_ke_s": do_thoi_gian(bfs, G, goc, lap=lap),
                "trung_set_s": do_thoi_gian(tim_trung_bang_set, ma, lap=lap),
                "thong_ke_dict_s": do_thoi_gian(thong_ke, G, lap=lap)}
        if n <= gioi_han_co_so:
            cung = cung and bfs(G, goc)["khoang_cach"] == bfs_danh_sach_canh(canh, goc)
            tk_dict = {d["tai_khoan"]: (d["so_gd_nhan"], d["so_gd_gui"]) for d in thong_ke(G)["dong"]}
            cung = cung and tk_dict == thong_ke_quet_lap(G) and tim_trung_bang_list(ma) == n // 10
            dong.update({"bfs_quet_canh_s": do_thoi_gian(bfs_danh_sach_canh, canh, goc, lap=lap),
                         "trung_list_s": do_thoi_gian(tim_trung_bang_list, ma, lap=lap),
                         "thong_ke_quet_lap_s": do_thoi_gian(thong_ke_quet_lap, G, lap=lap)})
        dong["cung_ket_qua"] = bool(cung)
        bang.append(dong)
    return bang
