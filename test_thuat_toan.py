"""Kiểm thử tự động — chạy: python -m unittest -v test_thuat_toan.py
Mỗi chức năng tối thiểu 1 ca thường + 1 ca biên. Bảng kiểm thử trong báo cáo lấy từ file này."""
import io
import os
import unittest
from datetime import datetime

import thuat_toan as tt

THU_MUC = os.path.dirname(os.path.abspath(__file__))
MAU = os.path.join(THU_MUC, "du_lieu_mau")

try:
    import networkx as nx
except ImportError:  # networkx chỉ dùng để ĐỐI CHIẾU, không phải thuật toán chính
    nx = None

try:
    import openpyxl  # noqa: F401
except ImportError:  # chưa cài thì bỏ qua các ca đọc Excel
    openpyxl = None


def doc(ten):
    with open(os.path.join(MAU, ten), "rb") as f:
        return tt.doc_tep(f.read(), ten)


def tao_xlsx(cac_trang):
    """Tạo tệp .xlsx trong bộ nhớ: cac_trang = [(tên trang, [hàng, ...]), ...]."""
    from openpyxl import Workbook
    wb = Workbook()
    wb.remove(wb.active)
    for ten, hang in cac_trang:
        ws = wb.create_sheet(ten)
        for h in hang:
            ws.append(h)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


class KiemThu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kq = doc("giao_dich_mau.csv")
        cls.G = tt.tao_do_thi(cls.kq["giao_dich"])

    # ---- Chức năng 1: Nạp tệp CSV
    def test_uc01_tep_hop_le(self):
        self.assertTrue(self.kq["ok"])
        self.assertEqual((self.kq["tong_dong"], len(self.kq["giao_dich"]), len(self.kq["loi"])), (37, 37, 0))
        self.assertEqual(len(self.G.tai_khoan), 28)

    def test_uc01_tep_co_dong_loi(self):
        kq = doc("giao_dich_co_loi.csv")
        self.assertTrue(kq["ok"])
        self.assertEqual((len(kq["giao_dich"]), len(kq["loi"])), (3, 7))
        ly_do = " ".join(e["ly_do"] for e in kq["loi"])
        for y in ("trống", "trùng", "Tài khoản nhận trùng", "Số tiền", "Thời gian", "Thiếu tài khoản nhận"):
            self.assertIn(y, ly_do)
        # gd01 và GD01 là cùng một mã
        dong = {"ma_giao_dich": "GD01", "tai_khoan_gui": "A", "tai_khoan_nhan": "B", "so_tien": "1000",
                "thoi_gian": "01/11/2026 08:00"}
        hop_le, loi = tt.kiem_tra_hop_le([dong, dict(dong, ma_giao_dich="gd01")])
        self.assertEqual((len(hop_le), len(loi)), (1, 1))
        self.assertIn("trùng với dòng 2", loi[0]["ly_do"])

    def test_uc01_bien_thieu_cot_rong_chi_tieu_de(self):
        self.assertEqual(doc("giao_dich_thieu_cot.csv")["ma_loi"], tt.EX_TEP)
        self.assertFalse(tt.doc_csv("")["ok"])
        self.assertFalse(tt.doc_csv("ma_giao_dich,tai_khoan_gui,tai_khoan_nhan,so_tien,thoi_gian\n")["ok"])

    def test_uc01_dau_cham_phay_tu_excel(self):
        with open(os.path.join(MAU, "giao_dich_mau.csv"), encoding="utf-8") as f:
            kq = tt.doc_csv(f.read().replace(",", ";"))
        self.assertTrue(kq["ok"])
        self.assertEqual((kq["dau_phan_cach"], len(kq["giao_dich"])), (";", 37))

    # ---- Chức năng 1: Nạp tệp Excel (.xlsx)
    @unittest.skipIf(openpyxl is None, "chưa cài openpyxl")
    def test_uc01_excel_cung_ket_qua_voi_csv(self):
        for ten in ("giao_dich_mau", "giao_dich_co_loi", "giao_dich_thieu_cot"):
            a, b = doc(ten + ".csv"), doc(ten + ".xlsx")
            self.assertEqual((b["loai_tep"], b["ok"]), ("Excel", a["ok"]))
            self.assertEqual(a["giao_dich"], b["giao_dich"])
            self.assertEqual([(e["dong"], e["ly_do"]) for e in a["loi"]], [(e["dong"], e["ly_do"]) for e in b["loi"]])

    @unittest.skipIf(openpyxl is None, "chưa cài openpyxl")
    def test_uc01_bien_excel_o_so_ngay_gio_trang_tinh_dong_trong(self):
        cot = ["ma_giao_dich", "tai_khoan_gui", "tai_khoan_nhan", "so_tien", "thoi_gian"]
        noi_dung = tao_xlsx([
            ("GhiChu", [["Bảng này không phải dữ liệu"]]),          # trang đầu thiếu cột -> bỏ qua
            ("Data", [cot,
                      ["GD1", "tk01", "TK02", 48500000.0, datetime(2026, 11, 1, 14, 54)],   # ô số thực, ô ngày giờ
                      [None, None, None, None, None],                                      # dòng trống
                      ["GD2", "TK02", "TK03", 1000.5, "01/11/2026 15:00"],                 # số lẻ -> lỗi
                      [3, "TK03", "TK01", "2.000.000", "01/11/2026 15:30:05"],             # mã là số
                      ["GD4", "TK01", "TK03", 123.456, "01/11/2026 16:00"]]),              # không phải 123456
        ])
        kq = tt.doc_tep(noi_dung, "thu.xlsx")
        self.assertTrue(kq["ok"])
        self.assertEqual(kq["trang_tinh"], "Data")
        self.assertEqual([g["ma"] for g in kq["giao_dich"]], ["GD1", "3"])
        self.assertEqual((kq["giao_dich"][0]["gui"], kq["giao_dich"][0]["so_tien"]), ("TK01", 48500000))
        self.assertEqual(kq["giao_dich"][0]["thoi_gian"], datetime(2026, 11, 1, 14, 54))
        self.assertEqual([e["dong"] for e in kq["loi"]], [4, 6])         # số dòng đúng như trong Excel

    def test_uc01_bien_sai_loai_tep_va_tep_hong(self):
        for noi_dung, ten in ((b"%PDF-1.4", "baocao.pdf"), (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "cu.xls"),
                              (b"PK\x03\x04 khong phai excel", "hong.xlsx")):
            kq = tt.doc_tep(noi_dung, ten)
            self.assertFalse(kq["ok"])
            self.assertEqual(kq["ma_loi"], tt.EX_TEP)
        self.assertIn(".xls", tt.doc_tep(b"\xd0\xcf\x11\xe0", "a.xlsx")["thong_bao"])   # tệp đặt mật khẩu

    def test_uc01_csv_bang_ma_windows(self):
        dong = "ma_giao_dich;tai_khoan_gui;tai_khoan_nhan;so_tien;thoi_gian\nGD-Hà-01;TK01;TK02;100000;01/11/2026 14:54\n"
        kq = tt.doc_tep(dong.encode("cp1258"), "excel_vn.csv")
        self.assertTrue(kq["ok"])
        self.assertEqual((kq["loai_tep"], kq["dau_phan_cach"], kq["giao_dich"][0]["ma"]), ("CSV", ";", "GD-Hà-01"))

    # ---- Chức năng 2: Tìm liên hệ trong k bước (BFS)
    def test_uc02_lien_he_k3(self):
        kq = tt.tim_lien_he(self.G, "tk0045", 3)  # chấp nhận chữ thường
        self.assertTrue(kq["ok"])
        self.assertEqual([(x["tai_khoan"], x["so_buoc"]) for x in kq["lien_he"]],
                         [("TK0187", 1), ("TK0203", 1), ("TK0264", 1), ("TK0233", 2), ("TK0450", 2),
                          ("TK0391", 3), ("TK0912", 3)])
        self.assertTrue(all(x["so_buoc"] <= 3 for x in kq["lien_he"]))

    def test_uc02_bien_k1_va_tai_khoan_khong_ton_tai(self):
        self.assertEqual(len(tt.tim_lien_he(self.G, "TK0045", 1)["lien_he"]), 3)
        self.assertEqual(tt.tim_lien_he(self.G, "TK9999", 3)["ma_loi"], tt.EX_TK_KHONG_TON_TAI)
        self.assertEqual(tt.tim_lien_he(None, "TK0045", 3)["ma_loi"], tt.EX_CHUA_CO_DO_THI)
        self.assertEqual(tt.tim_lien_he(self.G, "TK3055", 6)["lien_he"][0]["tai_khoan"], "TK3001")

    def test_uc02_khong_gioi_han_so_buoc(self):
        """Chọn "Tất cả" (k = 0): BFS đi hết, thấy cả chuỗi 8 bước TK0128 -> ... -> TK0733."""
        kq = tt.tim_lien_he(self.G, "TK0128", 0)
        self.assertIsNone(kq["k"])
        self.assertEqual(kq["xa_nhat"], 8)
        cuoi = kq["lien_he"][-1]
        self.assertEqual((cuoi["tai_khoan"], cuoi["so_buoc"]), ("TK0733", 8))
        self.assertEqual(len(kq["lien_he"]), len(tt.bfs(self.G, "TK0128")["khoang_cach"]) - 1)
        self.assertEqual(tt.tim_lien_he(self.G, "TK0128", 10)["k"], 10)          # không còn ép về 6
        self.assertEqual(tt.tim_lien_he(self.G, "TK0128", "tat_ca")["xa_nhat"], 8)
        self.assertEqual(tt.tim_lien_he(self.G, "TK0128", 6)["xa_nhat"], 6)       # chọn 6 bước thì dừng ở bước 6


    # ---- Chức năng 3: Đường đi A -> B (BFS)
    def test_uc03_duong_di_it_chang_nhat(self):
        kq = tt.tim_duong_di(self.G, "TK0045", "TK0912")
        self.assertEqual(kq["duong_di"], ["TK0045", "TK0264", "TK0450", "TK0912"])
        self.assertEqual(kq["so_giao_dich"], 4)  # chặng TK0450 -> TK0912 có 2 giao dịch song song
        self.assertTrue(all(c["giao_dich"] for c in kq["cac_chang"]))

    def test_uc03_bien_khong_co_duong_trung_ab_khac_nhom(self):
        kq = tt.tim_duong_di(self.G, "TK0912", "TK0045")
        self.assertFalse(kq["ok"])
        self.assertTrue(kq["khong_co_duong"])
        self.assertTrue(kq["co_duong_nguoc"])
        self.assertFalse(tt.tim_duong_di(self.G, "TK0045", "TK0045")["ok"])
        self.assertFalse(tt.tim_duong_di(self.G, "TK1102", "TK2010")["co_duong_nguoc"])
        self.assertEqual(tt.tim_duong_di(self.G, "TK0045", "TKXXXX")["ma_loi"], tt.EX_TK_KHONG_TON_TAI)

    def test_uc03_moi_tuyen_tu_a_toi_b(self):
        """Bức tranh đầy đủ của đường đi: mọi tài khoản trên một tuyến A -> B, gồm cả tuyến ngắn nhất."""
        kq = tt.tim_duong_di(self.G, "TK0045", "TK0912")
        self.assertTrue(set(kq["duong_di"]) <= set(kq["moi_tuyen"]))
        for tk in kq["moi_tuyen"]:   # A đến được tk và tk đến được B
            self.assertIn(tk, tt.bfs(self.G, "TK0045")["khoang_cach"])
            self.assertIn("TK0912", tt.bfs(self.G, tk)["khoang_cach"])
        self.assertIn("TK0187", kq["moi_tuyen"])   # tuyến dài hơn qua TK0187 -> TK0233 -> TK0391


    def test_uc03_moi_tuyen_khong_tinh_phan_sau_b(self):
        """TK0391, TK0577, TK0620 chỉ tới được sau khi đã qua TK0233, nên không nằm trên tuyến TK0045 -> TK0233."""
        kq = tt.tim_duong_di(self.G, "TK0045", "TK0233")
        self.assertEqual(kq["moi_tuyen"], ["TK0045", "TK0187", "TK0203", "TK0233"])


    # ---- Xét thời gian: thứ tự giao dịch và khoảng ngày
    def test_bfs_thoi_gian_tren_du_lieu_mau(self):
        """Xét thứ tự thời gian: mỗi chặng phải có giao dịch không sớm hơn lúc tiền tới tài khoản gửi."""
        thuong = tt.tim_lien_he(self.G, "TK0128", 6)
        theo_tg = tt.tim_lien_he(self.G, "TK0128", 6, theo_thoi_gian=True)
        self.assertEqual([x["tai_khoan"] for x in theo_tg["lien_he"]], ["TK0045", "TK0156", "TK0187"])
        self.assertLess(len(theo_tg["lien_he"]), len(thuong["lien_he"]))
        kq = tt.tim_duong_di(self.G, "TK0128", "TK0912", theo_thoi_gian=True)
        self.assertFalse(kq["ok"])
        self.assertIn("thứ tự thời gian", kq["thong_bao"])
        dd = tt.tim_duong_di(self.G, "TK0045", "TK0912", theo_thoi_gian=True)
        moc = None
        for c in dd["cac_chang"]:     # từng chặng nối tiếp nhau theo thời gian
            ts = [g["thoi_gian"] for g in c["giao_dich"] if moc is None or g["thoi_gian"] >= moc]
            self.assertTrue(ts)
            moc = min(ts)


    def test_bfs_thoi_gian_xet_lai_khi_toi_som_hon(self):
        """A->B lúc 10h (1 chặng) nhưng A->C->B tới B lúc 2h (2 chặng); B->D lúc 5h.
        Chỉ đường tới B sớm hơn mới đi tiếp được tới D, nên D cách A 3 chặng."""
        dong = [("A", "B", "10"), ("A", "C", "01"), ("C", "B", "02"), ("B", "D", "05")]
        G = tt.tao_do_thi(tt.kiem_tra_hop_le([
            {"ma_giao_dich": f"GD{i}", "tai_khoan_gui": a, "tai_khoan_nhan": b, "so_tien": "1000000",
             "thoi_gian": f"01/11/2026 {h}:00"} for i, (a, b, h) in enumerate(dong)])[0])
        r = tt.bfs_thoi_gian(G, "A")
        self.assertEqual(r["buoc"], {"A": 0, "B": 1, "C": 1, "D": 3})
        duong, _ = tt.dung_duong_thoi_gian(G, r, "D")
        self.assertEqual(duong, ["A", "C", "B", "D"])
        self.assertEqual(tt.bfs(G, "A")["khoang_cach"]["D"], 2)  # BFS thường: D cách 2 chặng (bỏ qua thời gian)


    def test_loc_theo_khoang_thoi_gian(self):
        """Khoảng ngày xét: chỉ giữ giao dịch có ngày trong [từ, đến]; mọi chức năng dùng đồ thị đã lọc."""
        k = tt.loc_theo_khoang(self.G)                       # không chọn gì: giữ nguyên đồ thị
        self.assertIs(k["do_thi"], self.G)
        self.assertEqual((k["so_gd_xet"], str(k["ngay_dau"]), str(k["ngay_cuoi"])), (37, "2026-11-01", "2026-11-10"))
        k = tt.loc_theo_khoang(self.G, "2026-11-01", "2026-11-03")
        H = k["do_thi"]
        self.assertEqual((k["so_gd_xet"], len(H.tai_khoan)), (10, 8))
        self.assertTrue(all(g["thoi_gian"].day <= 3 for g in H.giao_dich.values()))
        self.assertEqual(len(tt.nhom_lien_ket(H)["nhom"]), 1)
        self.assertEqual(tt.loc_theo_khoang(self.G, "2026-11-03", "2026-11-01")["so_gd_xet"], 10)   # đảo ngày vẫn hiểu
        rong = tt.loc_theo_khoang(self.G, "2026-12-01", "2026-12-31")
        self.assertEqual((rong["so_gd_xet"], len(rong["do_thi"].tai_khoan)), (0, 0))
        self.assertEqual(tt.loc_theo_khoang(self.G, "sai", "")["so_gd_xet"], 37)                   # ngày sai: bỏ qua


    # ---- Chức năng 4: Phân nhóm (DFS)
    def test_uc04_nhom_lien_ket(self):
        nhom = tt.nhom_lien_ket(self.G)["nhom"]
        self.assertEqual([len(n["tai_khoan"]) for n in nhom], [17, 6, 3, 2])
        self.assertEqual(sum(n["so_giao_dich"] for n in nhom), 37)
        self.assertEqual(nhom[0]["thu_tu_dfs"][0], min(nhom[0]["tai_khoan"]))

    def test_uc04_bien_do_thi_mot_canh(self):
        G = tt.tao_do_thi(tt.kiem_tra_hop_le([{"ma_giao_dich": "A", "tai_khoan_gui": "X", "tai_khoan_nhan": "Y",
                                                 "so_tien": "1", "thoi_gian": "01/01/2026 00:00"}])[0])
        self.assertEqual([n["tai_khoan"] for n in tt.nhom_lien_ket(G)["nhom"]], [["X", "Y"]])
        self.assertEqual(tt.nhom_lien_ket(None)["ma_loi"], tt.EX_CHUA_CO_DO_THI)

    def test_uc04_cay_dfs(self):
        """Cây DFS: mỗi nhóm có đúng (số tài khoản − 1) bước đi, mỗi bước là một giao dịch có thật (chiều nào cũng được)."""
        cap = set(self.G.cap_canh())
        for n in tt.nhom_lien_ket(self.G)["nhom"]:
            self.assertEqual(len(n["canh_dfs"]), len(n["tai_khoan"]) - 1)
            da_tham = {n["thu_tu_dfs"][0]}
            for a, b in n["canh_dfs"]:
                self.assertTrue((a, b) in cap or (b, a) in cap)
                self.assertIn(a, da_tham)      # DFS chỉ đi tiếp từ tài khoản đã thăm
                da_tham.add(b)
            self.assertEqual(da_tham, set(n["tai_khoan"]))

    # ---- Chức năng 5: Thống kê
    def test_uc05_dem_ban_ghi_khong_dem_lang_gieng(self):
        tk = {d["tai_khoan"]: d for d in tt.thong_ke(self.G)["dong"]}
        self.assertEqual(tk["TK0045"]["so_gd_gui"], 4)   # gửi TK0187 hai lần -> đếm 2, cộng TK0203, TK0264
        self.assertEqual(tk["TK0045"]["so_doi_tac"], 5)   # 3 tài khoản nhận + 2 tài khoản gửi đến
        kq = tt.thong_ke(self.G)
        self.assertEqual(sum(d["so_gd_nhan"] for d in kq["dong"]), kq["tong_so_gd"])

    def test_uc05_bien_sap_xep_va_tu_khoa_khong_khop(self):
        dong = tt.thong_ke(self.G, "nhan")["dong"]
        self.assertEqual([d["so_gd_nhan"] for d in dong], sorted((d["so_gd_nhan"] for d in dong), reverse=True))
        self.assertEqual(tt.thong_ke(self.G, tu_khoa="ZZZ")["dong"], [])

    # ---- Chức năng 6: Bảng gốc và bố cục sơ đồ
    def test_uc06_loc_giao_dich_va_bo_cuc(self):
        self.assertEqual(len(tt.loc_giao_dich(self.G, cap=("TK0045", "TK0187"))["giao_dich"]), 2)
        self.assertEqual(len(tt.loc_giao_dich(self.G)["giao_dich"]), 37)
        vt = tt.bo_cuc(self.G)["vi_tri"]
        self.assertEqual(set(vt), set(self.G.tai_khoan))
        diem = list(vt.values())
        kc = min(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for i, a in enumerate(diem) for b in diem[i + 1:])
        self.assertGreaterEqual(kc, 0.79)  # các nút không chồng lên nhau

    # ---- Cấu trúc dữ liệu & phương án cơ sở cho cùng kết quả
    def test_ctdl_queue_stack(self):
        q = tt.HangDoi([1, 2]); q.them(3)
        self.assertEqual((q.lay(), len(q)), (1, 2))
        s = tt.NganXep([1]); s.day(2)
        self.assertEqual((s.lay(), s.lay(), len(s)), (2, 1, 0))

    def test_phuong_an_co_so_cung_ket_qua(self):
        G = tt.tao_do_thi(tt.kiem_tra_hop_le(tt.sinh_du_lieu(500, seed=3))[0])
        canh = [(g["gui"], g["nhan"]) for g in G.giao_dich.values()]
        for goc in G.tai_khoan[:5]:
            kc = tt.bfs(G, goc)["khoang_cach"]
            self.assertEqual(kc, tt.bfs_hang_doi_list(G, goc))
            self.assertEqual(kc, tt.bfs_danh_sach_canh(canh, goc))
        ma = ["A", "B", "A", "C", "B"]
        self.assertEqual(tt.tim_trung_bang_set(ma), tt.tim_trung_bang_list(ma))

    def test_thuc_nghiem_chay_duoc(self):
        bang = tt.thuc_nghiem(cac_n=(100, 300), lap=1)
        self.assertEqual([d["n"] for d in bang], [100, 300])
        self.assertTrue(all(d["cung_ket_qua"] for d in bang))

    # ---- Đối chiếu với networkx (nếu có): chỉ tham chiếu, không thay thế thuật toán chính
    @unittest.skipIf(nx is None, "chưa cài networkx")
    def test_doi_chieu_networkx(self):
        D = nx.DiGraph([(g["gui"], g["nhan"]) for g in self.G.giao_dich.values()])
        for tk in self.G.tai_khoan:
            self.assertEqual(tt.bfs(self.G, tk)["khoang_cach"], nx.single_source_shortest_path_length(D, tk))
        nhom = sorted(sorted(n["tai_khoan"]) for n in tt.nhom_lien_ket(self.G)["nhom"])
        self.assertEqual(nhom, sorted(sorted(c) for c in nx.weakly_connected_components(D)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
