# Đề tài 30 – Mô hình hóa và tra cứu quan hệ chuyển tiền giữa các tài khoản

BAF713 – Cấu trúc dữ liệu & Giải thuật tài chính · BAF713_2611_1_D01_Nhom08

Ứng dụng Streamlit tra cứu quan hệ chuyển tiền: mỗi tài khoản là một đỉnh, mỗi giao dịch là một cạnh có hướng, đồ thị lưu bằng danh sách kề (dict + list). BFS tìm tài khoản liên hệ trong k bước và tuyến ít chặng nhất A → B; DFS phân nhóm tài khoản liên kết. Dữ liệu chỉ là mô phỏng.

- Bản chạy trên mạng: https://nhom08-detai30.streamlit.app/
- Notebook trên Google Colab: https://colab.research.google.com/drive/1EpClWXLLU23LBCZxZPmzqJUBTQ1-5-cY

## Chạy trên máy

```bash
pip install -r requirements.txt
python -m unittest -v test_thuat_toan.py   # 28 ca kiểm thử
streamlit run app.py
```

## Chạy trên Google Colab

Mở `BAF713_2611_1_D01_Nhom08_Mo_hinh_hoa_va_tra_cuu_quan_he_chuyen_tien_giua_cac_tai_khoan.ipynb` trên Colab → *Runtime → Run all*. Notebook tự ghi ra mọi tệp bên dưới bằng `%%writefile`, chạy kiểm thử, thực nghiệm hiệu năng, rồi ô cuối Phần 8 mở ứng dụng qua đường hầm cloudflared (link `https://…trycloudflare.com`).

## Triển khai Streamlit Community Cloud

Đẩy cả thư mục này lên một repo GitHub → share.streamlit.io → *New app* → chọn repo, file chính `app.py`.

## Cấu trúc

| Tệp | Vai trò |
|---|---|
| `thuat_toan.py` | Tầng giải thuật: đọc tệp CSV và Excel (.xlsx), danh sách kề, BFS, DFS, thống kê, bố cục sơ đồ, thực nghiệm. Đầu tệp có mục lục 6 phần. Nguồn sự thật duy nhất. |
| `app.py` | Tầng giao diện Streamlit: nhận thao tác, gọi `thuat_toan.py`, gửi kết quả cho giao diện. Không chứa giải thuật. |
| `thong_tin_nhom.py` | Thành viên, phân công, liên kết và khai báo AI hiện ở màn "Về nhóm". Nhóm chỉ sửa tệp này khi có thay đổi. |
| `giao_dien/giao_dien.js`, `giao_dien.css` | Component hai chiều (`st.components.v2`) hiển thị đúng thiết kế mockup; chỉ dựng giao diện, không tính toán. |
| `test_thuat_toan.py` | Kiểm thử tự động: mỗi chức năng một ca thường và một ca biên, đối chiếu networkx. |
| `du_lieu_mau/` | 3 tệp mẫu (mỗi tệp có bản .csv và .xlsx): hợp lệ, có dòng lỗi, thiếu cột; khung nhập liệu trống khung_nhap_lieu (.xlsx, .csv). |
| `BAF713_2611_1_D01_Nhom08_Mo_hinh_hoa_va_tra_cuu_quan_he_chuyen_tien_giua_cac_tai_khoan.ipynb` | Notebook nộp bài theo mẫu 10 phần, chạy được từ đầu đến cuối trên Colab. |
| `requirements.txt`, `.streamlit/config.toml` | Thư viện cần cài; màu nền và giới hạn tệp tải lên của Streamlit. |

## Nhóm 8 – lớp BAF713_2611_1_D01

1. Huỳnh Kim Ngân – 031041250052 (nhóm trưởng)
2. Nguyễn Thuỳ Thiên Lan – 031041250036
3. Thái Hoàng Thu Huệ – 031041250023
4. Nguyễn Diệu Ngân – 031041250054
5. Nguyễn Ngọc Trà Mi – 031041250046
