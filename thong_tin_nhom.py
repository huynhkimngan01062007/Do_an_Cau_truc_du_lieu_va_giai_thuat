"""thong_tin_nhom.py — Thông tin hiện ở màn "Về nhóm & khai báo AI".
Nhóm chỉ cần sửa tệp này khi đổi phân công, thêm liên kết hoặc cập nhật khai báo AI."""

# Liên kết hiện thành nút. Có link video thì thêm một dòng, ví dụ:
#     {"ten": "Video thuyết trình", "url": "https://..."},
LIEN_KET = [
    {"ten": "GitHub", "url": "https://github.com/huynhkimngan01062007/Do_an_Cau_truc_du_lieu_va_giai_thuat"},
    {"ten": "Google Colab", "url": "https://colab.research.google.com/drive/1EpClWXLLU23LBCZxZPmzqJUBTQ1-5-cY"},
]

THANH_VIEN = [
    {
        "mssv": "031041250052",
        "ho_ten": "Huỳnh Kim Ngân",
        "vai_tro": "Nhóm trưởng",
        "phan_cong": "Phân công công việc cho nhóm; tìm tài liệu về BFS và DFS; "
                     "góp ý phần phân tích đề bài; thiết kế giao diện mẫu; viết báo cáo",
        "dong_gop": "20%",
    },
    {
        "mssv": "031041250036",
        "ho_ten": "Nguyễn Thuỳ Thiên Lan",
        "vai_tro": "Thành viên",
        "phan_cong": "Viết tài liệu mô tả hệ thống gồm chức năng, đầu vào và đầu ra; "
                     "làm bài PowerPoint; phối hợp tìm hiểu và hướng dẫn BFS",
        "dong_gop": "20%",
    },
    {
        "mssv": "031041250023",
        "ho_ten": "Thái Hoàng Thu Huệ",
        "vai_tro": "Thành viên",
        "phan_cong": "Tìm hiểu và hướng dẫn DFS cho nhóm; chia ứng dụng thành các module; "
                     "phối hợp viết báo cáo",
        "dong_gop": "20%",
    },
    {
        "mssv": "031041250054",
        "ho_ten": "Nguyễn Diệu Ngân",
        "vai_tro": "Thành viên",
        "phan_cong": "Tìm hiểu và hướng dẫn BFS cho nhóm; phân tích đề bài, xác định bài toán và yêu cầu nộp; "
                     "phối hợp làm video",
        "dong_gop": "20%",
    },
    {
        "mssv": "031041250046",
        "ho_ten": "Nguyễn Ngọc Trà Mi",
        "vai_tro": "Thành viên",
        "phan_cong": "Thiết kế các module dùng chung; làm video; phối hợp tìm hiểu và hướng dẫn DFS",
        "dong_gop": "20%",
    },
]

# Nội dung khai báo AI giống Phần 9 của notebook, sửa ở đây thì nhớ sửa cả notebook.
MO_DAU_KHAI_BAO_AI = ("Nhóm tự phân tích bài toán, thiết kế và viết chương trình. "
                      "AI được dùng làm công cụ hỗ trợ trong quá trình thực hiện, cụ thể như sau:")

KHAI_BAO_AI = [
    {
        "cong_cu": "Claude",
        "muc_dich": "Hỗ trợ trong lúc nhóm viết mã nguồn, giao diện và ca kiểm thử",
        "phan": "Một phần trong thuat_toan.py, app.py, giao_dien/, test_thuat_toan.py",
        "phan_nhom": "Chọn đề tài, phân tích bài toán, viết tài liệu mô tả chức năng và chia module; "
                     "tìm hiểu BFS, DFS và giảng lại cho nhau; viết mã nguồn chương trình; "
                     "thử từng chức năng trên web, phát hiện và xử lý các lỗi.",
    },
]

THONG_TIN_NHOM = {
    "ten_nhom": "Nhóm 8 – Lớp BAF713_2611_1_D01",
    "de_tai": "Đề tài 30",
    "thanh_vien": THANH_VIEN,
    "viec_chung": "Cả nhóm cùng làm: chọn đề tài, thống nhất phạm vi, "
                  "xây dựng ứng dụng với sự hỗ trợ của AI, đưa web lên mạng và kiểm thử.",
    "lien_ket": LIEN_KET,
    "mo_dau_khai_bao_ai": MO_DAU_KHAI_BAO_AI,
    "khai_bao_ai": KHAI_BAO_AI,
}
