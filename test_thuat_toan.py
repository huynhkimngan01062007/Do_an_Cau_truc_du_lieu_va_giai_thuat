"""Kiểm thử tự động — chạy: python -m unittest -v test_thuat_toan.py
Mỗi chức năng tối thiểu 1 ca thường + 1 ca biên. Bảng kiểm thử trong báo cáo lấy từ file này."""
import os
import unittest

import thuat_toan as tt

THU_MUC = os.path.dirname(os.path.abspath(__file__))
MAU = os.path.join(THU_MUC, "du_lieu_mau")

try:
    import networkx as nx
except ImportError:  # networkx chỉ dùng để ĐỐI CHIẾU, không phải thuật toán chính
    nx = None


def doc(ten):
    with open(os.path.join(MAU, ten), "rb") as f:
        return tt.doc_csv(f.read(), ten)


class KiemThu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kq = doc("giao_dich_mau.csv")
        cls.G = tt.tao_do_thi(cls.kq["giao_dich"])

    # ---- UC-01 Nạp CSV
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

    def test_uc01_bien_thieu_cot_rong_chi_tieu_de(self):
        self.assertEqual(doc("giao_dich_thieu_cot.csv")["ma_loi"], tt.EX_TEP)
        self.assertFalse(tt.doc_csv("")["ok"])
        self.assertFalse(tt.doc_csv("ma_giao_dich,tai_khoan_gui,tai_khoan_nhan,so_tien,thoi_gian\n")["ok"])

    def test_uc01_dau_cham_phay_tu_excel(self):
        with open(os.path.join(MAU, "giao_dich_mau.csv"), encoding="utf-8") as f:
            kq = tt.doc_csv(f.read().replace(",", ";"))
        self.assertTrue(kq["ok"])
        self.assertEqual((kq["dau_phan_cach"], len(kq["giao_dich"])), (";", 37))

    # ---- UC-02 Tìm liên hệ trong k bước (BFS)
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

    # ---- UC-03 Đường đi A -> B (BFS)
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

    # ---- UC-04 Phân nhóm (DFS)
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

    # ---- UC-05 Thống kê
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

    # ---- UC-06 Bảng gốc và bố cục sơ đồ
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
