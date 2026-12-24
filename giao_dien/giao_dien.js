/* giao_dien.js — TẦNG HIỂN THỊ (Streamlit custom component v2)
 * Chỉ dựng giao diện từ kết quả Python gửi sang (thuat_toan.py) và gửi thao tác của người dùng về Python.
 * KHÔNG chứa giải thuật: BFS, DFS, thống kê, đọc và kiểm tra tệp CSV/Excel, bố cục sơ đồ đều chạy ở thuat_toan.py.
 */
const TPL_MAIN_SRC = "\n<div style=\"min-height: 1080px; display: flex; flex-wrap: wrap; font-family: 'Be Vietnam Pro', system-ui, sans-serif; color: #1E2430; background: #F5F7FA\">\n\n<nav aria-label=\"Chức năng\" style=\"flex: 1 1 260px; max-width: 280px; box-sizing: border-box; background: #FFFFFF; border-right: 1px solid #E3E8EF; padding: 24px 16px; display: flex; flex-direction: column; gap: 20px\">\n  <div style=\"display: flex; align-items: center; gap: 12px; padding: 0 8px\">\n    <div style=\"width: 40px; height: 40px; border-radius: 12px; background: #2F6FED; display: flex; align-items: center; justify-content: center\">\n      <svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#FFFFFF\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 3a2 2 0 1 1 0 4a2 2 0 1 1 0-4zM5 17a2 2 0 1 1 0 4a2 2 0 1 1 0-4zM19 17a2 2 0 1 1 0 4a2 2 0 1 1 0-4zM11 7l-5 10M13 7l5 10M7 19h10\"></path></svg>\n    </div>\n    <div style=\"display: flex; flex-direction: column; gap: 2px\">\n      <span style=\"font-size: 16px; font-weight: 700; line-height: 1.25\">Tra cứu chuyển tiền</span>\n      <span style=\"font-size: 12px; color: #5A6475\">Đề tài 30 · BAF713</span>\n    </div>\n  </div>\n\n  <div style=\"display: flex; align-items: center; gap: 10px; padding: 12px; border-radius: 12px; background: {{sess.bg}}\">\n    <span style=\"width: 10px; height: 10px; border-radius: 50%; background: {{sess.dot}}; flex: none\"></span>\n    <span style=\"display: flex; flex-direction: column; gap: 2px; min-width: 0\">\n      <span style=\"font-size: 13px; font-weight: 600\">{{sess.title}}</span>\n      <span style=\"font-size: 12px; color: #5A6475\">{{sess.sub}}</span>\n    </span>\n  </div>\n\n  <sc-if value=\"{{kg.has}}\" hint-placeholder-val=\"{{ true }}\">\n    <div style=\"display: flex; flex-direction: column; gap: 8px; padding: 12px; border-radius: 12px; border: 1px solid {{kg.bd}}; background: {{kg.bg}}\">\n      <span style=\"font-size: 13px; font-weight: 600\">Khoảng thời gian xét</span>\n      <div style=\"display: flex; gap: 6px\">\n        <label style=\"flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; gap: 3px; font-size: 12px; color: #5A6475\">Từ ngày<input type=\"date\" value=\"{{kg.tu}}\" min=\"{{kg.min}}\" max=\"{{kg.max}}\" onChange=\"{{kg.setTu}}\" aria-label=\"Từ ngày\" style=\"min-height: 36px; padding: 0 6px; border-radius: 8px; border: 1.5px solid #CBD3DE; font-size: 12.5px; font-family: inherit; color: #1E2430; background: #FFFFFF; min-width: 0\"/></label>\n        <label style=\"flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; gap: 3px; font-size: 12px; color: #5A6475\">Đến ngày<input type=\"date\" value=\"{{kg.den}}\" min=\"{{kg.min}}\" max=\"{{kg.max}}\" onChange=\"{{kg.setDen}}\" aria-label=\"Đến ngày\" style=\"min-height: 36px; padding: 0 6px; border-radius: 8px; border: 1.5px solid #CBD3DE; font-size: 12.5px; font-family: inherit; color: #1E2430; background: #FFFFFF; min-width: 0\"/></label>\n      </div>\n      <span style=\"font-size: 12px; line-height: 1.45; color: {{kg.fg}}\">{{kg.note}}</span>\n      <sc-if value=\"{{kg.loc}}\" hint-placeholder-val=\"{{ false }}\"><button onClick=\"{{kg.reset}}\" style=\"align-self: flex-start; min-height: 32px; padding: 0 12px; border-radius: 8px; border: 1.5px solid #9DB8F2; background: #FFFFFF; color: #1D4FC4; font-size: 12.5px; font-weight: 600\">Xem toàn bộ tệp</button></sc-if>\n    </div>\n  </sc-if>\n\n  <div style=\"display: flex; flex-direction: column; gap: 2px\">\n    <sc-for list=\"{{nav}}\" as=\"it\" hint-placeholder-count=\"8\">\n      <sc-if value=\"{{it.isHead}}\" hint-placeholder-val=\"{{ false }}\">\n        <div style=\"font-size: 12px; font-weight: 600; color: #5A6475; padding: 14px 12px 6px\">{{it.label}}</div>\n      </sc-if>\n      <sc-if value=\"{{it.isItem}}\" hint-placeholder-val=\"{{ true }}\">\n        <button onClick=\"{{it.go}}\" aria-current=\"{{it.current}}\" style=\"display: flex; align-items: center; gap: 12px; min-height: 46px; padding: 0 12px; border-radius: 10px; border: 0; text-align: left; background: {{it.bg}}; color: {{it.fg}}\">\n          <svg width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.9\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"{{it.icon}}\"></path></svg>\n          <span style=\"flex: 1; font-size: 14px; font-weight: {{it.weight}}\">{{it.label}}</span>\n          <sc-if value=\"{{it.hasAlgo}}\" hint-placeholder-val=\"{{ false }}\"><span style=\"font-size: 11px; font-weight: 700; padding: 3px 7px; border-radius: 6px; background: #FDEEE3; color: #9A3412\">{{it.algo}}</span></sc-if>\n        </button>\n      </sc-if>\n    </sc-for>\n  </div>\n\n</nav>\n\n<main style=\"flex: 999 1 560px; min-width: 0; box-sizing: border-box; padding: 32px 40px 56px; display: flex; flex-direction: column; gap: 20px\">\n  <header style=\"display: flex; flex-direction: column; gap: 8px; max-width: 900px\">\n    <div style=\"display: flex; flex-wrap: wrap; align-items: center; gap: 12px\">\n      <h1 style=\"margin: 0; font-size: 30px; line-height: 1.25; font-weight: 700\">{{cur.title}}</h1>\n      <sc-if value=\"{{dangXuLy}}\" hint-placeholder-val=\"{{ false }}\"><span role=\"status\" style=\"display: flex; align-items: center; gap: 8px; padding: 6px 12px; border-radius: 999px; background: #EEF4FF; color: #1D4FC4; font-size: 13px; font-weight: 600\"><span class=\"xoay\"></span>Đang xử lý…</span></sc-if>\n    </div>\n    <p style=\"margin: 0; font-size: 16px; color: #4A5465; line-height: 1.6\">{{cur.desc}}</p>\n  </header>\n\n  \n  <sc-if value=\"{{showEx04}}\" hint-placeholder-val=\"{{ false }}\">\n    <section class=\"card\" style=\"padding: 48px 32px; display: flex; flex-direction: column; align-items: center; gap: 14px; text-align: center\">\n      <div style=\"width: 64px; height: 64px; border-radius: 20px; background: #EEF4FF; display: flex; align-items: center; justify-content: center\">\n        <svg width=\"30\" height=\"30\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#2F6FED\" stroke-width=\"1.8\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 16V4M7 9l5-5 5 5M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3\"></path></svg>\n      </div>\n      <h2 style=\"margin: 0; font-size: 20px\">Chưa có dữ liệu để tra cứu</h2>\n      <p style=\"margin: 0; font-size: 15px; color: #4A5465; max-width: 440px; line-height: 1.6\">Hãy nạp tệp giao dịch trước. Sau khi nạp xong, bạn quay lại đây và dùng ngay.</p>\n      <button onClick=\"{{goNap}}\" style=\"min-height: 48px; padding: 0 22px; border-radius: 12px; border: 0; background: #2F6FED; color: #FFFFFF; font-size: 15px; font-weight: 600\">Nạp dữ liệu ngay</button>\n    </section>\n  </sc-if>\n\n  \n  <sc-if value=\"{{is.nap}}\" hint-placeholder-val=\"{{ true }}\">\n    <div style=\"display: flex; flex-wrap: wrap; gap: 20px; align-items: stretch\">\n      <section class=\"card\" style=\"flex: 1 1 420px; min-width: 0; padding: 24px; display: flex; flex-direction: column; gap: 16px\">\n        <h2 style=\"margin: 0; font-size: 18px\">Chọn tệp giao dịch</h2>\n        <input id=\"tep-csv\" type=\"file\" accept=\".csv,.xlsx,.xlsm,text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet\" onChange=\"{{chonTep}}\" style=\"position: absolute; width: 1px; height: 1px; opacity: 0; pointer-events: none\"/>\n        <label for=\"tep-csv\" onDragOver=\"{{keoQua}}\" onDragLeave=\"{{keoRa}}\" onDrop=\"{{thaTep}}\" style=\"border: 2px dashed {{keo.bd}}; border-radius: 14px; padding: 26px 20px; display: flex; flex-direction: column; align-items: center; gap: 8px; background: {{keo.bg}}; text-align: center; cursor: pointer\">\n          <svg width=\"34\" height=\"34\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#2F6FED\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 16V4M7 9l5-5 5 5M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3\"></path></svg>\n          <span style=\"font-size: 15px; font-weight: 600\">Kéo thả tệp CSV hoặc Excel vào đây</span>\n          <span style=\"font-size: 13px; color: #5A6475\">hoặc bấm để chọn tệp trên máy</span>\n          <span style=\"display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: 8px; margin-top: 4px\">\n            <span style=\"display: flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; background: #E7F6EC; color: #1F7A45; font-size: 12px; font-weight: 600\"><svg width=\"14\" height=\"14\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M4 4h16v16H4zM4 10h16M4 15h16M10 4v16\"></path></svg>Excel .xlsx</span>\n            <span style=\"display: flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; background: #FFF1E6; color: #B4500B; font-size: 12px; font-weight: 600\"><svg width=\"14\" height=\"14\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9zM14 3v6h6M8 13h8M8 17h5\"></path></svg>CSV .csv</span>\n            <span style=\"font-size: 12px; color: #5A6475\">tối đa 5 MB</span>\n          </span>\n        </label>\n        <sc-if value=\"{{loiTep.has}}\" hint-placeholder-val=\"{{ false }}\">\n          <div role=\"alert\" style=\"display: flex; gap: 10px; align-items: flex-start; padding: 12px 14px; border-radius: 12px; background: #FDECEA; border: 1px solid #F5C2BC; color: #8C1D13; font-size: 13px; line-height: 1.5\">\n            <svg width=\"18\" height=\"18\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#B42318\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\" style=\"flex: none; margin-top: 1px\"><path d=\"M12 8v5M12 16.5v.5M10.3 3.9 2.4 18a2 2 0 0 0 1.7 3h15.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z\"></path></svg>\n            <span>{{loiTep.msg}}</span>\n          </div>\n        </sc-if>\n        <div style=\"font-size: 13px; font-weight: 600; color: #5A6475\">Hoặc dùng thử một tệp mẫu (tải về để xem, sửa rồi nạp lại)</div>\n        <div style=\"display: flex; flex-direction: column; gap: 10px\">\n          <sc-for list=\"{{files}}\" as=\"f\" hint-placeholder-count=\"3\">\n            <div style=\"display: flex; flex-direction: column; gap: 10px; padding: 12px 14px; border-radius: 12px; background: {{f.bg}}; border: 1.5px solid {{f.bd}}\">\n              <div style=\"display: flex; flex-wrap: wrap; align-items: center; gap: 10px\">\n                <span style=\"flex: 1 1 170px; display: flex; flex-direction: column; gap: 4px; min-width: 0\">\n                  <span style=\"display: flex; flex-wrap: wrap; align-items: center; gap: 8px\">\n                    <span style=\"font-size: 14px; font-weight: 600; overflow-wrap: anywhere\">{{f.name}}</span>\n                    <span style=\"font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 999px; background: {{f.tagBg}}; color: {{f.tagFg}}\">{{f.tag}}</span>\n                  </span>\n                  <span style=\"font-size: 13px; color: #5A6475\">{{f.note}}</span>\n                </span>\n                <button onClick=\"{{f.pick}}\" style=\"min-height: 40px; padding: 0 14px; border-radius: 10px; border: 1.5px solid #2F6FED; background: {{f.btnBg}}; color: {{f.btnFg}}; font-size: 13px; font-weight: 600; flex: none\">{{f.btn}}</button>\n              </div>\n              <div style=\"display: flex; flex-wrap: wrap; align-items: center; gap: 6px; padding-top: 8px; border-top: 1px dashed #E3E8EF\">\n                <span style=\"font-size: 12px; color: #5A6475; margin-right: 2px\">Tải tệp mẫu về máy:</span>\n                <a href=\"{{f.urlX}}\" download=\"{{f.nameX}}\" target=\"_blank\" rel=\"noopener\" aria-label=\"Tải {{f.nameX}}\" style=\"min-height: 30px; padding: 0 9px; border-radius: 8px; border: 1.5px solid #BFE3CC; background: #FFFFFF; color: #1F7A45; display: flex; align-items: center; gap: 5px; text-decoration: none; font-size: 12px; font-weight: 600\">\n                  <svg width=\"14\" height=\"14\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 4v11M7 10l5 5 5-5M5 20h14\"></path></svg>Excel\n                </a>\n                <a href=\"{{f.urlC}}\" download=\"{{f.nameC}}\" target=\"_blank\" rel=\"noopener\" aria-label=\"Tải {{f.nameC}}\" style=\"min-height: 30px; padding: 0 9px; border-radius: 8px; border: 1.5px solid #F3D2B8; background: #FFFFFF; color: #B4500B; display: flex; align-items: center; gap: 5px; text-decoration: none; font-size: 12px; font-weight: 600\">\n                  <svg width=\"14\" height=\"14\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 4v11M7 10l5 5 5-5M5 20h14\"></path></svg>CSV\n                </a>\n              </div>\n            </div>\n          </sc-for>\n        </div>\n      </section>\n      <section class=\"card\" style=\"flex: 1 1 460px; min-width: 0; padding: 24px; display: flex; flex-direction: column; gap: 14px\">\n        <div style=\"display: flex; flex-direction: column; gap: 4px\">\n          <h2 style=\"margin: 0; font-size: 18px\">Tệp cần có 5 cột sau</h2>\n          <span style=\"font-size: 13px; color: #5A6475; line-height: 1.5\">Áp dụng cho cả tệp Excel và tệp CSV: dòng 1 là tên cột (viết đúng như dưới đây), mỗi dòng sau là một giao dịch.</span>\n        </div>\n        <sc-if value=\"{{khung.has}}\" hint-placeholder-val=\"{{ true }}\">\n          <div style=\"display: flex; flex-wrap: wrap; align-items: center; gap: 12px; padding: 14px 16px; border-radius: 12px; background: #F3F7FF; border: 1px solid #CFDDFB\">\n            <div style=\"width: 38px; height: 38px; border-radius: 10px; background: #FFFFFF; border: 1px solid #CFDDFB; display: flex; align-items: center; justify-content: center; flex: none\">\n              <svg width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"#2F6FED\" stroke-width=\"1.9\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M4 4h16v16H4zM4 9h16M9 9v11M14 9v11\"></path></svg>\n            </div>\n            <span style=\"flex: 1 1 200px; display: flex; flex-direction: column; gap: 2px; min-width: 0\">\n              <span style=\"font-size: 14px; font-weight: 700; color: #1E2430\">Tải khung dữ liệu có sẵn</span>\n              <span style=\"font-size: 12.5px; color: #4A5465; line-height: 1.5\">Đã có sẵn 5 cột đúng tên. Bạn chỉ cần điền giao dịch từ dòng 2, lưu lại rồi nạp vào bên trái.</span>\n            </span>\n            <span style=\"display: flex; gap: 8px; flex: none\">\n              <a href=\"{{khung.x}}\" download=\"khung_nhap_lieu.xlsx\" target=\"_blank\" rel=\"noopener\" aria-label=\"Tải khung Excel khung_nhap_lieu.xlsx\" style=\"min-height: 38px; padding: 0 12px; border-radius: 10px; border: 0; background: #1F7A45; color: #FFFFFF; display: flex; align-items: center; gap: 6px; text-decoration: none; font-size: 13px; font-weight: 600\">\n                <svg width=\"15\" height=\"15\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 4v11M7 10l5 5 5-5M5 20h14\"></path></svg>Khung Excel\n              </a>\n              <a href=\"{{khung.c}}\" download=\"khung_nhap_lieu.csv\" target=\"_blank\" rel=\"noopener\" aria-label=\"Tải khung CSV khung_nhap_lieu.csv\" style=\"min-height: 38px; padding: 0 12px; border-radius: 10px; border: 1.5px solid #F3D2B8; background: #FFFFFF; color: #B4500B; display: flex; align-items: center; gap: 6px; text-decoration: none; font-size: 13px; font-weight: 600\">\n                <svg width=\"15\" height=\"15\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 4v11M7 10l5 5 5-5M5 20h14\"></path></svg>Khung CSV\n              </a>\n            </span>\n          </div>\n        </sc-if>\n        <div role=\"tablist\" aria-label=\"Loại tệp\" style=\"display: flex; gap: 4px; padding: 4px; border-radius: 12px; background: #F0F3F7; align-self: flex-start\">\n          <sc-for list=\"{{csvTabs}}\" as=\"t\" hint-placeholder-count=\"2\"><button role=\"tab\" aria-selected=\"{{t.on}}\" onClick=\"{{t.pick}}\" style=\"min-height: 38px; padding: 0 14px; border-radius: 9px; border: 0; font-size: 13px; font-weight: 600; background: {{t.bg}}; color: {{t.fg}}; box-shadow: {{t.sh}}\">{{t.label}}</button></sc-for>\n        </div>\n        <sc-if value=\"{{csvTable}}\" hint-placeholder-val=\"{{ true }}\">\n          <div style=\"border: 1px solid #DCE2EA; border-radius: 12px; overflow: hidden\">\n            <div style=\"overflow-x: auto\"><table style=\"border-collapse: collapse; font-size: 12px; min-width: 100%\"><thead><tr><th style=\"padding: 4px 8px; background: #F0F3F7; color: #5A6475; font-size: 11px; font-weight: 600; text-align: center; border: 1px solid #DCE2EA\"></th><th style=\"padding: 4px 8px; background: #F0F3F7; color: #5A6475; font-size: 11px; font-weight: 600; text-align: center; border: 1px solid #DCE2EA\">A</th><th style=\"padding: 4px 8px; background: #F0F3F7; color: #5A6475; font-size: 11px; font-weight: 600; text-align: center; border: 1px solid #DCE2EA\">B</th><th style=\"padding: 4px 8px; background: #F0F3F7; color: #5A6475; font-size: 11px; font-weight: 600; text-align: center; border: 1px solid #DCE2EA\">C</th><th style=\"padding: 4px 8px; background: #F0F3F7; color: #5A6475; font-size: 11px; font-weight: 600; text-align: center; border: 1px solid #DCE2EA\">D</th><th style=\"padding: 4px 8px; background: #F0F3F7; color: #5A6475; font-size: 11px; font-weight: 600; text-align: center; border: 1px solid #DCE2EA\">E</th></tr></thead><tbody><tr><td style=\"padding: 5px 4px; background: #F0F3F7; color: #5A6475; font-size: 11px; text-align: center; border: 1px solid #DCE2EA; width: 22px\">1</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left; font-weight: 700; color: #1D4FC4; background: #F7FAFF\">ma_giao_dich</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left; font-weight: 700; color: #1D4FC4; background: #F7FAFF\">tai_khoan_gui</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left; font-weight: 700; color: #1D4FC4; background: #F7FAFF\">tai_khoan_nhan</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left; font-weight: 700; color: #1D4FC4; background: #F7FAFF\">so_tien</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left; font-weight: 700; color: #1D4FC4; background: #F7FAFF\">thoi_gian</td></tr><tr><td style=\"padding: 5px 4px; background: #F0F3F7; color: #5A6475; font-size: 11px; text-align: center; border: 1px solid #DCE2EA; width: 22px\">2</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left\">GD000101</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left\">TK0045</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left\">TK0187</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: right\">48.500.000</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: right\">01/11/2026 14:54</td></tr><tr><td style=\"padding: 5px 4px; background: #F0F3F7; color: #5A6475; font-size: 11px; text-align: center; border: 1px solid #DCE2EA; width: 22px\">3</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left\">GD000102</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left\">TK0045</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left\">TK0203</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: right\">15.000.000</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: right\">01/11/2026 19:39</td></tr><tr><td style=\"padding: 5px 4px; background: #F0F3F7; color: #5A6475; font-size: 11px; text-align: center; border: 1px solid #DCE2EA; width: 22px\">4</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left\">GD000103</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left\">TK0045</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: left\">TK0264</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: right\">22.000.000</td><td style=\"padding: 5px 7px; border: 1px solid #E3E8EF; white-space: nowrap; text-align: right\">01/11/2026 22:42</td></tr><tr><td style=\"padding: 5px 4px; background: #F0F3F7; color: #5A6475; font-size: 11px; text-align: center; border: 1px solid #DCE2EA; width: 22px\">…</td><td colspan=\"5\" style=\"padding: 6px 10px; border: 1px solid #E3E8EF; color: #5A6475; text-align: center\">…</td></tr></tbody></table></div>\n            <div style=\"display: flex; align-items: center; gap: 2px; padding: 0 8px; background: #F0F3F7; border-top: 1px solid #DCE2EA; font-size: 12px\">\n              <span style=\"padding: 6px 12px; background: #FFFFFF; color: #1F7A45; font-weight: 600; border-bottom: 2px solid #1F7A45\">GiaoDich</span>\n            </div>\n          </div>\n          <div style=\"display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: #4A5465; line-height: 1.5\">\n            <span>• Lưu với đuôi <b>.xlsx</b>. Ứng dụng đọc trang tính đầu tiên có đủ 5 cột, các trang tính khác được bỏ qua.</span>\n            <span>• Ô <b>so_tien</b> để kiểu số (hiển thị 48.500.000 hay 48500000 đều được).</span>\n            <span>• Ô <b>thoi_gian</b> để kiểu ngày giờ của Excel, hoặc gõ dạng 01/11/2026 14:54.</span>\n            <span>• Tệp <b>.xls</b> (Excel 97–2003) hoặc có đặt mật khẩu: mở bằng Excel rồi lưu lại thành .xlsx.</span>\n          </div>\n        </sc-if>\n        <sc-if value=\"{{csvText}}\" hint-placeholder-val=\"{{ false }}\">\n          <div style=\"border-radius: 12px; background: #17202E; padding: 14px 0; overflow-x: auto\">\n            <sc-for list=\"{{csvLines}}\" as=\"ln\" hint-placeholder-count=\"5\">\n              <div style=\"display: flex; gap: 14px; padding: 2px 16px; font-family: ui-monospace, Consolas, Menlo, monospace; font-size: 12px; line-height: 1.75; white-space: pre\">\n                <span style=\"width: 16px; text-align: right; color: #7D8BA0; flex: none\">{{ln.n}}</span>\n                <span><sc-for list=\"{{ln.parts}}\" as=\"pt\" hint-placeholder-count=\"5\"><span style=\"color: {{pt.c}}; font-weight: {{pt.w}}\">{{pt.t}}</span></sc-for></span>\n              </div>\n            </sc-for>\n          </div>\n          <div style=\"display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: #4A5465; line-height: 1.5\">\n            <span>• Tệp CSV là văn bản thuần: mỗi dòng một giao dịch, các giá trị cách nhau bằng <b style=\"color: #C2410C\">dấu phẩy</b> hoặc <b style=\"color: #C2410C\">dấu chấm phẩy</b> (ứng dụng tự nhận).</span>\n            <span>• Soạn bằng Excel thì chọn <b>Lưu thành › CSV UTF-8</b> hoặc <b>CSV (Comma delimited)</b> đều được.</span>\n          </div>\n        </sc-if>\n        <div style=\"display: flex; flex-direction: column; gap: 6px; font-size: 13px; color: #4A5465; line-height: 1.5\">\n          <span style=\"font-weight: 600; color: #1E2430\">Với cả hai loại tệp, một dòng bị bỏ qua nếu:</span>\n          <span>• Mã giao dịch trống hoặc trùng với dòng khác</span>\n          <span>• Thiếu tài khoản gửi/nhận, hoặc tài khoản gửi trùng tài khoản nhận</span>\n          <span>• Số tiền không phải số nguyên lớn hơn 0</span>\n          <span>• Thời gian không đúng dạng ngày giờ (vd 14/11/2026 21:05)</span>\n        </div>\n      </section>\n    </div>\n\n    <sc-if value=\"{{nap.has}}\" hint-placeholder-val=\"{{ false }}\">\n      <section class=\"card\" role=\"status\" style=\"padding: 24px; display: flex; flex-direction: column; gap: 18px; border-color: {{nap.bd}}\">\n        <div style=\"display: flex; gap: 16px; align-items: flex-start\">\n          <div style=\"width: 48px; height: 48px; border-radius: 14px; background: {{nap.iconBg}}; display: flex; align-items: center; justify-content: center; flex: none\">\n            <svg width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"{{nap.iconFg}}\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"{{nap.icon}}\"></path></svg>\n          </div>\n          <div style=\"display: flex; flex-direction: column; gap: 4px\">\n            <h2 style=\"margin: 0; font-size: 20px\">{{nap.title}}</h2>\n            <p style=\"margin: 0; font-size: 15px; color: #4A5465; line-height: 1.6\">{{nap.msg}}</p>\n            <sc-if value=\"{{nap.hasSrc}}\" hint-placeholder-val=\"{{ true }}\"><span style=\"align-self: flex-start; margin-top: 4px; font-size: 12px; font-weight: 600; padding: 4px 10px; border-radius: 999px; background: {{nap.srcBg}}; color: {{nap.srcFg}}\">{{nap.src}}</span></sc-if>\n          </div>\n        </div>\n        <sc-if value=\"{{nap.showStats}}\" hint-placeholder-val=\"{{ true }}\">\n          <div style=\"display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px\">\n            <sc-for list=\"{{nap.stats}}\" as=\"s\" hint-placeholder-count=\"4\">\n              <div style=\"padding: 16px; border-radius: 12px; background: #F5F7FA; display: flex; flex-direction: column; gap: 4px\">\n                <span style=\"font-size: 28px; font-weight: 700; color: {{s.color}}\">{{s.v}}</span>\n                <span style=\"font-size: 13px; color: #4A5465\">{{s.k}}</span>\n              </div>\n            </sc-for>\n          </div>\n        </sc-if>\n        <sc-if value=\"{{nap.hasErr}}\" hint-placeholder-val=\"{{ false }}\">\n          <details open=\"{{ true }}\">\n            <summary>Xem {{nap.errCount}} dòng bị bỏ qua và lý do</summary>\n            <div style=\"overflow-x: auto; margin-top: 10px; border: 1px solid #E3E8EF; border-radius: 12px\"><table class=\"tbl\">\n              <thead><tr><th>Dòng</th><th>Mã giao dịch</th><th>Lý do bỏ qua</th></tr></thead>\n              <tbody><sc-for list=\"{{nap.errors}}\" as=\"e\" hint-placeholder-count=\"4\"><tr><td>{{e.dong}}</td><td style=\"font-weight: 600\">{{e.ma}}</td><td style=\"white-space: normal; min-width: 260px\">{{e.lyDo}}</td></tr></sc-for></tbody>\n            </table></div>\n          </details>\n        </sc-if>\n      </section>\n    </sc-if>\n\n    <sc-if value=\"{{ready}}\" hint-placeholder-val=\"{{ false }}\">\n      <section style=\"display: flex; flex-direction: column; gap: 12px\">\n        <h2 style=\"margin: 0; font-size: 20px\">Bạn muốn làm gì tiếp?</h2>\n        <div style=\"display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 14px\">\n          <sc-for list=\"{{tasks}}\" as=\"t\" hint-placeholder-count=\"5\">\n            <button onClick=\"{{t.go}}\" class=\"card\" style=\"padding: 18px; display: flex; flex-direction: column; gap: 10px; text-align: left; min-height: 150px\">\n              <span style=\"width: 40px; height: 40px; border-radius: 12px; background: #EEF4FF; color: #2F6FED; display: flex; align-items: center; justify-content: center\">\n                <svg width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.9\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"{{t.icon}}\"></path></svg>\n              </span>\n              <span style=\"font-size: 15px; font-weight: 700; color: #1E2430\">{{t.label}}</span>\n              <span style=\"font-size: 13px; color: #4A5465; line-height: 1.5\">{{t.short}}</span>\n            </button>\n          </sc-for>\n        </div>\n      </section>\n    </sc-if>\n  </sc-if>\n\n  \n  <sc-if value=\"{{is.lienhe}}\" hint-placeholder-val=\"{{ false }}\">\n    <section class=\"card\" style=\"padding: 22px 24px; display: flex; flex-wrap: wrap; gap: 24px\">\n      <div style=\"flex: 1 1 300px; display: flex; flex-direction: column; gap: 8px; min-width: 0\">\n        <label for=\"inp-src\" style=\"font-size: 14px; font-weight: 600\">Tài khoản cần tra cứu</label>\n        <div style=\"display: flex; gap: 8px\">\n          <input id=\"inp-src\" class=\"inp\" value=\"{{src}}\" onChange=\"{{setSrc}}\" placeholder=\"Gõ mã, ví dụ TK0045\" autocomplete=\"off\"/>\n          <sc-if value=\"{{fSrc.typed}}\" hint-placeholder-val=\"{{ true }}\"><button onClick=\"{{clrSrc}}\" aria-label=\"Xóa ô tài khoản\" class=\"chip\" style=\"min-height: 48px; border-radius: 12px\">Đổi</button></sc-if>\n        </div>\n        <span style=\"font-size: 13px; font-weight: 600; color: {{fSrc.stColor}}\">{{fSrc.status}}</span>\n        <sc-if value=\"{{fSrc.hasSug}}\" hint-placeholder-val=\"{{ true }}\">\n          <div style=\"display: flex; flex-direction: column; gap: 6px; min-width: 0\"><span style=\"font-size: 12.5px; color: #5A6475\">{{fSrc.sugLabel}}</span><div style=\"display: flex; gap: 6px; overflow-x: auto; padding-bottom: 6px; scrollbar-width: thin\"><sc-for list=\"{{fSrc.sug}}\" as=\"o\" hint-placeholder-count=\"8\"><button onClick=\"{{o.pick}}\" aria-label=\"{{o.aria}}\" style=\"flex: none; display: flex; align-items: baseline; gap: 6px; min-height: 36px; padding: 0 12px; border-radius: 999px; border: 1px solid #D5DCE6; background: #FFFFFF; white-space: nowrap\"><span style=\"font-size: 14px; font-weight: 600; color: #1E2430\">{{o.id}}</span><span style=\"font-size: 11.5px; color: #7A8596\">{{o.n}}</span></button></sc-for></div></div>\n        </sc-if>\n      </div>\n      <div style=\"flex: 1 1 300px; display: flex; flex-direction: column; gap: 8px\">\n        <span id=\"lbl-k\" style=\"font-size: 14px; font-weight: 600\">Xét trong phạm vi</span>\n        <div role=\"group\" aria-labelledby=\"lbl-k\" style=\"display: flex; gap: 6px; flex-wrap: wrap\">\n          <sc-for list=\"{{kOpts}}\" as=\"o\" hint-placeholder-count=\"7\"><button onClick=\"{{o.pick}}\" aria-pressed=\"{{o.on}}\" style=\"min-width: 64px; min-height: 48px; padding: 0 12px; border-radius: 12px; font-size: 14px; font-weight: 600; background: {{o.bg}}; color: {{o.fg}}; border: 1.5px solid {{o.bd}}\">{{o.label}}</button></sc-for>\n        </div>\n        <span style=\"font-size: 13px; color: #5A6475\">Mặc định 3 bước. Chọn “Tất cả” để xét mọi bước, không giới hạn.</span>\n      </div>\n      <div style=\"flex: 1 1 100%; display: flex; flex-wrap: wrap; align-items: center; gap: 10px; padding-top: 4px; border-top: 1px solid #EEF1F5\">\n        <span id=\"lbl-tg\" style=\"font-size: 14px; font-weight: 600\">Thời gian giao dịch</span>\n        <div role=\"tablist\" aria-labelledby=\"lbl-tg\" style=\"display: flex; gap: 4px; padding: 4px; border-radius: 12px; background: #F0F3F7\"><sc-for list=\"{{tgTabs}}\" as=\"t\" hint-placeholder-count=\"2\"><button role=\"tab\" aria-selected=\"{{t.on}}\" onClick=\"{{t.pick}}\" style=\"min-height: 36px; padding: 0 14px; border-radius: 9px; border: 0; font-size: 13px; font-weight: 600; background: {{t.bg}}; color: {{t.fg}}; box-shadow: {{t.sh}}\">{{t.label}}</button></sc-for></div>\n        <span style=\"font-size: 13px; color: #5A6475; flex: 1 1 260px\">{{tgGhiChu}}</span>\n      </div>\n    </section>\n\n    <sc-if value=\"{{lh.ok}}\" hint-placeholder-val=\"{{ true }}\">\n      <div class=\"card\" style=\"padding: 16px 22px; display: flex; flex-direction: column; gap: 10px\">\n        <div style=\"display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between\">\n          <p style=\"margin: 0; font-size: 17px; line-height: 1.5\">{{lh.sentence}}</p>\n          <sc-if value=\"{{lh.hist.has}}\" hint-placeholder-val=\"{{ true }}\">\n            <button onClick=\"{{lh.hist.goBack}}\" style=\"min-height: 40px; padding: 0 14px; border-radius: 10px; border: 1.5px solid #2F6FED; background: #FFFFFF; color: #2F6FED; font-size: 14px; font-weight: 600; display: flex; align-items: center; gap: 6px\">\n              <svg width=\"16\" height=\"16\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2.2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M15 6l-6 6 6 6\"></path></svg>{{lh.hist.back}}\n            </button>\n          </sc-if>\n        </div>\n        <sc-if value=\"{{lh.hist.has}}\" hint-placeholder-val=\"{{ true }}\">\n          <div style=\"display: flex; flex-wrap: wrap; gap: 6px; align-items: center; font-size: 13px; color: #5A6475\">\n            <span>Đã xem:</span>\n            <sc-for list=\"{{lh.hist.trail}}\" as=\"h\" hint-placeholder-count=\"2\"><button onClick=\"{{h.pick}}\" aria-label=\"Quay lại {{h.id}}\" style=\"min-height: 30px; padding: 0 10px; border-radius: 999px; border: 1px solid #D5DCE6; background: #FFFFFF; color: #1E2430; font-size: 13px; font-weight: 600\">{{h.id}}</button><span aria-hidden=\"true\">›</span></sc-for>\n            <span style=\"padding: 4px 10px; border-radius: 999px; background: #1D4FC4; color: #FFFFFF; font-size: 13px; font-weight: 700\">{{lh.hist.cur}}</span>\n          </div>\n        </sc-if>\n      </div>\n      <div style=\"display: flex; flex-wrap: wrap; gap: 20px; align-items: flex-start\">\n        <section style=\"flex: 1 1 760px; min-width: 0; display: flex; flex-direction: column; gap: 10px; overflow-x: auto\">\n          <div role=\"tablist\" aria-label=\"Cách xem sơ đồ\" style=\"display: flex; gap: 4px; padding: 4px; border-radius: 12px; background: #F0F3F7; align-self: flex-start\"><sc-for list=\"{{cheDoTabs}}\" as=\"t\" hint-placeholder-count=\"2\"><button role=\"tab\" aria-selected=\"{{t.on}}\" onClick=\"{{t.pick}}\" style=\"min-height: 36px; padding: 0 14px; border-radius: 9px; border: 0; font-size: 13px; font-weight: 600; background: {{t.bg}}; color: {{t.fg}}; box-shadow: {{t.sh}}\">{{t.label}}</button></sc-for></div>\n          <div class=\"card\" style=\"padding: 8px; overflow: hidden; display: flex; justify-content: center\"><dc-import name=\"GraphView\" nodes=\"{{lh.g.nodes}}\" edges=\"{{lh.g.edges}}\" w=\"{{ 760 }}\" h=\"{{ 540 }}\" on-node=\"{{lh.onNode}}\" hint-size=\"760px,540px\"></dc-import></div>\n          <div style=\"display: flex; flex-wrap: wrap; gap: 14px; font-size: 13px; color: #4A5465\">\n            <span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 14px; height: 14px; border-radius: 50%; background: #1D4FC4\"></span>Tài khoản đang tra cứu</span>\n            <span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 14px; height: 14px; border-radius: 50%; background: #C2410C\"></span>Tài khoản có quan hệ</span>\n            <span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 18px; height: 3px; background: #C2410C\"></span>Giao dịch BFS đi qua (đường ít chặng nhất)</span>\n            <sc-if value=\"{{full}}\" hint-placeholder-val=\"{{ true }}\"><span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 18px; height: 2px; background: #9AA6B8\"></span>Giao dịch thật khác, tới tài khoản BFS đã tìm ra rồi</span></sc-if>\n            <span>Cột từ trái sang phải: bước 1, 2, 3… tính từ tài khoản đang tra cứu</span>\n          </div>\n          <p style=\"margin: 0; font-size: 13.5px; line-height: 1.55; color: #1E2430; background: #F5F7FA; border: 1px solid #E3E8EF; border-radius: 10px; padding: 10px 12px\">{{lh.ghiChu}}</p>\n        </section>\n        <section class=\"card\" style=\"flex: 1 1 280px; min-width: 0; padding: 12px 16px 16px; display: flex; flex-direction: column; gap: 4px\">\n          <span style=\"font-size: 12.5px; color: #5A6475; line-height: 1.5\">Mỗi ô ghi đường nối từ {{lh.src}} tới tài khoản đó, kèm số giao dịch và số tiền ở chặng cuối. Bấm một ô (hoặc vòng tròn trên sơ đồ) để tra cứu tiếp từ tài khoản đó.</span>\n          <sc-if value=\"{{lh.empty}}\" hint-placeholder-val=\"{{ false }}\"><p style=\"margin: 6px 0 0; font-size: 14px; color: #4A5465\">Không có tài khoản nào nhận tiền từ {{lh.src}} trong phạm vi này.</p></sc-if>\n          <sc-for list=\"{{lh.steps}}\" as=\"sg\" hint-placeholder-count=\"2\">\n            <div style=\"padding: 10px 0 6px; font-size: 12.5px; font-weight: 700; color: #5A6475\">{{sg.title}}</div>\n            <div style=\"display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 6px\">\n              <sc-for list=\"{{sg.rows}}\" as=\"r\" hint-placeholder-count=\"3\">\n                <button onClick=\"{{r.pick}}\" aria-label=\"Tra cứu tiếp từ {{r.tk}}\" style=\"display: flex; flex-direction: column; align-items: flex-start; gap: 2px; padding: 7px 12px; border-radius: 10px; border: 1px solid #E3E8EF; background: #FFFFFF; text-align: left; min-height: 0\">\n                  <span style=\"display: flex; align-items: baseline; justify-content: space-between; gap: 8px; width: 100%\">\n                    <span style=\"font-size: 14px; font-weight: 700; color: #1E2430\">{{r.tk}}</span>\n                    <span style=\"font-size: 12px; font-weight: 600; color: #9A3412; white-space: nowrap\">{{r.tien}}</span>\n                  </span>\n                  <span style=\"font-size: 12px; color: #5A6475; line-height: 1.45\">{{r.path}}</span>\n                </button>\n              </sc-for>\n            </div>\n          </sc-for>\n        </section>\n      </div>\n      <details class=\"card\" style=\"padding: 14px 22px\">\n        <summary>Xem cách BFS duyệt từng lượt (dùng cho báo cáo)</summary>\n        <div style=\"overflow-x: auto; margin-top: 10px\"><table class=\"tbl\">\n          <thead><tr><th>Lượt</th><th>Lấy ra khỏi hàng đợi</th><th>Ở bước</th><th>Đưa thêm vào hàng đợi</th></tr></thead>\n          <tbody><sc-for list=\"{{lh.log}}\" as=\"l\" hint-placeholder-count=\"4\"><tr><td>{{l.i}}</td><td style=\"font-weight: 600\">{{l.u}}</td><td>{{l.d}}</td><td>{{l.add}}</td></tr></sc-for></tbody>\n        </table></div>\n      </details>\n    </sc-if>\n  </sc-if>\n\n  \n  <sc-if value=\"{{is.duongdi}}\" hint-placeholder-val=\"{{ false }}\">\n    <section class=\"card\" style=\"padding: 22px 24px; display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start\">\n      <div style=\"flex: 1 1 280px; display: flex; flex-direction: column; gap: 8px; min-width: 0\">\n        <label for=\"inp-a\" style=\"font-size: 14px; font-weight: 600\">Tiền đi từ tài khoản</label>\n        <input id=\"inp-a\" class=\"inp\" value=\"{{a}}\" onChange=\"{{setA}}\" placeholder=\"Gõ mã, ví dụ TK0045\" autocomplete=\"off\"/>\n        <span style=\"font-size: 13px; font-weight: 600; color: {{fA.stColor}}\">{{fA.status}}</span>\n        <sc-if value=\"{{fA.hasSug}}\" hint-placeholder-val=\"{{ false }}\"><div style=\"display: flex; flex-direction: column; gap: 6px; min-width: 0\"><span style=\"font-size: 12.5px; color: #5A6475\">{{fA.sugLabel}}</span><div style=\"display: flex; gap: 6px; overflow-x: auto; padding-bottom: 6px; scrollbar-width: thin\"><sc-for list=\"{{fA.sug}}\" as=\"o\" hint-placeholder-count=\"6\"><button onClick=\"{{o.pick}}\" aria-label=\"{{o.aria}}\" style=\"flex: none; display: flex; align-items: baseline; gap: 6px; min-height: 36px; padding: 0 12px; border-radius: 999px; border: 1px solid #D5DCE6; background: #FFFFFF; white-space: nowrap\"><span style=\"font-size: 14px; font-weight: 600; color: #1E2430\">{{o.id}}</span><span style=\"font-size: 11.5px; color: #7A8596\">{{o.n}}</span></button></sc-for></div></div></sc-if>\n      </div>\n      <button onClick=\"{{swap}}\" aria-label=\"Đổi chỗ hai tài khoản\" title=\"Đổi chỗ\" style=\"margin-top: 30px; width: 48px; height: 48px; border-radius: 12px; border: 1.5px solid #CBD3DE; background: #FFFFFF; color: #1D4FC4; display: flex; align-items: center; justify-content: center; flex: none\">\n        <svg width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M7 4v16M3 8l4-4 4 4M17 20V4M13 16l4 4 4-4\"></path></svg>\n      </button>\n      <div style=\"flex: 1 1 280px; display: flex; flex-direction: column; gap: 8px; min-width: 0\">\n        <label for=\"inp-b\" style=\"font-size: 14px; font-weight: 600\">Có đến được tài khoản</label>\n        <input id=\"inp-b\" class=\"inp\" value=\"{{b}}\" onChange=\"{{setB}}\" placeholder=\"Gõ mã, ví dụ TK0912\" autocomplete=\"off\"/>\n        <span style=\"font-size: 13px; font-weight: 600; color: {{fB.stColor}}\">{{fB.status}}</span>\n        <sc-if value=\"{{fB.hasSug}}\" hint-placeholder-val=\"{{ false }}\"><div style=\"display: flex; flex-direction: column; gap: 6px; min-width: 0\"><span style=\"font-size: 12.5px; color: #5A6475\">{{fB.sugLabel}}</span><div style=\"display: flex; gap: 6px; overflow-x: auto; padding-bottom: 6px; scrollbar-width: thin\"><sc-for list=\"{{fB.sug}}\" as=\"o\" hint-placeholder-count=\"6\"><button onClick=\"{{o.pick}}\" aria-label=\"{{o.aria}}\" style=\"flex: none; display: flex; align-items: baseline; gap: 6px; min-height: 36px; padding: 0 12px; border-radius: 999px; border: 1px solid #D5DCE6; background: #FFFFFF; white-space: nowrap\"><span style=\"font-size: 14px; font-weight: 600; color: #1E2430\">{{o.id}}</span><span style=\"font-size: 11.5px; color: #7A8596\">{{o.n}}</span></button></sc-for></div></div></sc-if>\n      </div>\n      <div style=\"flex: 1 1 100%; display: flex; flex-wrap: wrap; align-items: center; gap: 10px; padding-top: 4px; border-top: 1px solid #EEF1F5\">\n        <span id=\"lbl-tg\" style=\"font-size: 14px; font-weight: 600\">Thời gian giao dịch</span>\n        <div role=\"tablist\" aria-labelledby=\"lbl-tg\" style=\"display: flex; gap: 4px; padding: 4px; border-radius: 12px; background: #F0F3F7\"><sc-for list=\"{{tgTabs}}\" as=\"t\" hint-placeholder-count=\"2\"><button role=\"tab\" aria-selected=\"{{t.on}}\" onClick=\"{{t.pick}}\" style=\"min-height: 36px; padding: 0 14px; border-radius: 9px; border: 0; font-size: 13px; font-weight: 600; background: {{t.bg}}; color: {{t.fg}}; box-shadow: {{t.sh}}\">{{t.label}}</button></sc-for></div>\n        <span style=\"font-size: 13px; color: #5A6475; flex: 1 1 260px\">{{tgGhiChu}}</span>\n      </div>\n    </section>\n\n    <sc-if value=\"{{dd.err}}\" hint-placeholder-val=\"{{ false }}\">\n      <div role=\"alert\" class=\"card\" style=\"padding: 16px 18px; border-color: {{dd.bd}}; background: {{dd.bg}}; font-size: 15px; color: {{dd.fg}}; line-height: 1.55\">{{dd.msg}}</div>\n    </sc-if>\n\n    <sc-if value=\"{{dd.ok}}\" hint-placeholder-val=\"{{ true }}\">\n      <div class=\"card\" style=\"padding: 18px 22px\"><p style=\"margin: 0; font-size: 17px; line-height: 1.5\">{{dd.sentence}}</p></div>\n    </sc-if>\n    <div style=\"display: flex; flex-wrap: wrap; gap: 20px; align-items: flex-start\">\n      <sc-if value=\"{{dd.ok}}\" hint-placeholder-val=\"{{ true }}\">\n        <section class=\"card\" style=\"flex: 1 1 380px; min-width: 0; padding: 22px; display: flex; flex-direction: column\">\n          <sc-for list=\"{{dd.timeline}}\" as=\"t\" hint-placeholder-count=\"5\">\n            <sc-if value=\"{{t.isNode}}\" hint-placeholder-val=\"{{ true }}\">\n              <div style=\"display: flex; align-items: center; gap: 14px\">\n                <span style=\"width: 40px; height: 40px; border-radius: 50%; background: {{t.bg}}; color: #FFFFFF; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 700; flex: none\">{{t.n}}</span>\n                <span style=\"font-size: 16px; font-weight: 700\">{{t.tk}}</span>\n                <span style=\"font-size: 12px; font-weight: 600; padding: 3px 10px; border-radius: 999px; background: #F5F7FA; color: #4A5465\">{{t.role}}</span>\n              </div>\n            </sc-if>\n            <sc-if value=\"{{t.isHop}}\" hint-placeholder-val=\"{{ true }}\">\n              <div style=\"display: flex; gap: 14px\">\n                <span style=\"width: 40px; display: flex; justify-content: center; flex: none\"><span style=\"width: 3px; background: #F2B48C; border-radius: 2px\"></span></span>\n                <div style=\"flex: 1; margin: 8px 0; padding: 12px 14px; border-radius: 12px; background: #FFF8F3; border: 1px solid #F7D6BF; display: flex; flex-direction: column; gap: 8px\">\n                  <span style=\"font-size: 13px; font-weight: 600; color: #9A3412\">Chặng {{t.chang}} · {{t.count}} giao dịch</span>\n                  <sc-for list=\"{{t.txs}}\" as=\"x\" hint-placeholder-count=\"1\">\n                    <div style=\"display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 14px; align-items: baseline\">\n                      <span style=\"font-weight: 700\">{{x.tien}}</span>\n                      <span style=\"color: #4A5465\">{{x.tg}}</span>\n                      <span style=\"color: #5A6475; font-size: 13px\">Mã {{x.ma}}</span>\n                    </div>\n                  </sc-for>\n                </div>\n              </div>\n            </sc-if>\n          </sc-for>\n          <p style=\"margin: 14px 0 0; font-size: 13px; color: #5A6475; line-height: 1.55\">{{dd.chuThich}}</p>\n        </section>\n      </sc-if>\n      <sc-if value=\"{{dd.showGraph}}\" hint-placeholder-val=\"{{ true }}\">\n        <section style=\"flex: 0 1 600px; min-width: 0; display: flex; flex-direction: column; gap: 10px; overflow-x: auto\">\n          <div role=\"tablist\" aria-label=\"Cách xem sơ đồ\" style=\"display: flex; gap: 4px; padding: 4px; border-radius: 12px; background: #F0F3F7; align-self: flex-start\"><sc-for list=\"{{cheDoTabs}}\" as=\"t\" hint-placeholder-count=\"2\"><button role=\"tab\" aria-selected=\"{{t.on}}\" onClick=\"{{t.pick}}\" style=\"min-height: 36px; padding: 0 14px; border-radius: 9px; border: 0; font-size: 13px; font-weight: 600; background: {{t.bg}}; color: {{t.fg}}; box-shadow: {{t.sh}}\">{{t.label}}</button></sc-for></div>\n          <div class=\"card\" style=\"padding: 6px; overflow: hidden\"><dc-import name=\"GraphView\" nodes=\"{{dd.g.nodes}}\" edges=\"{{dd.g.edges}}\" w=\"{{ 586 }}\" h=\"{{ 420 }}\" on-node=\"{{dd.onNode}}\" hint-size=\"586px,420px\"></dc-import></div>\n          <div style=\"display: flex; flex-wrap: wrap; gap: 14px; font-size: 13px; color: #4A5465\">\n            <span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 14px; height: 14px; border-radius: 50%; background: #1D4FC4\"></span>Điểm đầu và điểm cuối</span>\n            <span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 14px; height: 14px; border-radius: 50%; background: #C2410C\"></span>Tài khoản trung gian</span>\n            <sc-if value=\"{{full}}\" hint-placeholder-val=\"{{ true }}\"><span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 14px; height: 14px; border-radius: 50%; background: #E3ECFD; border: 1.5px solid #8FB0F0\"></span>Tài khoản trên tuyến khác</span></sc-if>\n            <span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 18px; height: 3px; background: #C2410C\"></span>Đường ít chặng nhất BFS tìm được</span>\n            <sc-if value=\"{{full}}\" hint-placeholder-val=\"{{ true }}\"><span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 18px; height: 2px; background: #9AA6B8\"></span>Giao dịch thật khác, không nằm trên đường ít chặng nhất</span></sc-if>\n          </div>\n          <p style=\"margin: 0; font-size: 13.5px; line-height: 1.55; color: #1E2430; background: #F5F7FA; border: 1px solid #E3E8EF; border-radius: 10px; padding: 10px 12px\">{{dd.ghiChu}}</p>\n        </section>\n      </sc-if>\n    </div>\n  </sc-if>\n\n  \n  <sc-if value=\"{{is.nhom}}\" hint-placeholder-val=\"{{ false }}\">\n    <div style=\"display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap: 14px\">\n      <sc-for list=\"{{nh.groups}}\" as=\"gr\" hint-placeholder-count=\"4\">\n        <button onClick=\"{{gr.pick}}\" aria-pressed=\"{{gr.on}}\" style=\"padding: 18px; border-radius: 16px; text-align: left; background: {{gr.bg}}; border: 2px solid {{gr.bd}}; display: flex; flex-direction: column; gap: 8px\">\n          <span style=\"font-size: 13px; font-weight: 600; color: #5A6475\">{{gr.name}}</span>\n          <span style=\"font-size: 24px; font-weight: 700; color: #1E2430\">{{gr.n}} tài khoản</span>\n          <span style=\"font-size: 13px; color: #4A5465\">{{gr.tx}} giao dịch trong nhóm</span>\n          <span style=\"height: 6px; border-radius: 3px; background: #EEF1F5; overflow: hidden\"><span style=\"display: block; height: 6px; width: {{gr.pct}}%; background: {{gr.bar}}\"></span></span>\n        </button>\n      </sc-for>\n    </div>\n    <div style=\"display: flex; flex-wrap: wrap; gap: 20px; align-items: flex-start\">\n      <section class=\"card\" style=\"flex: 1 1 360px; min-width: 0; padding: 22px; display: flex; flex-direction: column; gap: 14px\">\n        <h2 style=\"margin: 0; font-size: 18px\">Thành viên {{nh.sel.name}}</h2>\n        <p style=\"margin: 0; font-size: 13px; color: #5A6475\">Bấm một tài khoản để xem các tài khoản liên quan của nó.</p>\n        <div style=\"display: flex; flex-wrap: wrap; gap: 8px\"><sc-for list=\"{{nh.sel.members}}\" as=\"m\" hint-placeholder-count=\"6\"><button class=\"chip\" onClick=\"{{m.pick}}\">{{m.id}}</button></sc-for></div>\n        <details>\n          <summary>Thứ tự DFS duyệt nhóm này (dùng cho báo cáo)</summary>\n          <p style=\"margin: 8px 0 0; font-size: 14px; line-height: 1.8; color: #1E2430\">{{nh.sel.order}}</p>\n          <p style=\"margin: 6px 0 0; font-size: 13px; color: #5A6475; line-height: 1.55\">DFS dùng ngăn xếp, xét cả chiều gửi lẫn chiều nhận.</p>\n        </details>\n      </section>\n      <section style=\"flex: 1 1 720px; min-width: 0; display: flex; flex-direction: column; gap: 10px; overflow-x: auto\">\n        <div role=\"tablist\" aria-label=\"Cách xem sơ đồ\" style=\"display: flex; gap: 4px; padding: 4px; border-radius: 12px; background: #F0F3F7; align-self: flex-start\"><sc-for list=\"{{cheDoTabs}}\" as=\"t\" hint-placeholder-count=\"2\"><button role=\"tab\" aria-selected=\"{{t.on}}\" onClick=\"{{t.pick}}\" style=\"min-height: 36px; padding: 0 14px; border-radius: 9px; border: 0; font-size: 13px; font-weight: 600; background: {{t.bg}}; color: {{t.fg}}; box-shadow: {{t.sh}}\">{{t.label}}</button></sc-for></div>\n        <div class=\"card\" style=\"padding: 6px; overflow: hidden; display: flex; justify-content: center\"><dc-import name=\"GraphView\" nodes=\"{{nh.g.nodes}}\" edges=\"{{nh.g.edges}}\" w=\"{{ 720 }}\" h=\"{{ 440 }}\" on-node=\"{{nh.onNode}}\" hint-size=\"720px,440px\"></dc-import></div>\n        <div style=\"display: flex; flex-wrap: wrap; gap: 14px; font-size: 13px; color: #4A5465\">\n          <span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 18px; height: 18px; border-radius: 9px; background: #1E2430; color: #FFFFFF; font-size: 10px; font-weight: 700; display: inline-flex; align-items: center; justify-content: center\">1</span>Thứ tự DFS ghé thăm</span>\n          <span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 18px; height: 3px; background: #2F6FED\"></span>Bước đi của DFS (mũi tên theo chiều tiền thật, DFS không xét chiều)</span>\n          <sc-if value=\"{{full}}\" hint-placeholder-val=\"{{ true }}\"><span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 18px; height: 2px; background: #9AA6B8\"></span>Giao dịch thật khác, giữa hai tài khoản DFS đã gom rồi</span></sc-if>\n          <span>Cột từ trái sang phải: độ sâu DFS tính từ tài khoản số 1</span>\n        </div>\n        <p style=\"margin: 0; font-size: 13.5px; line-height: 1.55; color: #1E2430; background: #F5F7FA; border: 1px solid #E3E8EF; border-radius: 10px; padding: 10px 12px\">{{nh.ghiChu}}</p>\n      </section>\n    </div>\n  </sc-if>\n\n  \n  <sc-if value=\"{{is.thongke}}\" hint-placeholder-val=\"{{ false }}\">\n    <section class=\"card\" style=\"padding: 20px 22px; display: flex; flex-direction: column; gap: 14px\">\n      <div style=\"display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between\">\n        <div style=\"flex: 0 1 300px; min-width: 220px\">\n          <label for=\"inp-q\" style=\"position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0)\">Tìm tài khoản</label>\n          <input id=\"inp-q\" class=\"inp\" value=\"{{q}}\" onChange=\"{{setQ}}\" placeholder=\"Tìm tài khoản…\" autocomplete=\"off\" style=\"height: 44px; font-weight: 500\"/>\n        </div>\n        <div role=\"group\" aria-label=\"Sắp xếp\" style=\"display: flex; gap: 6px; flex-wrap: wrap; align-items: center\">\n          <span style=\"font-size: 13px; color: #5A6475; margin-right: 4px\">Sắp xếp:</span>\n          <sc-for list=\"{{tk.sorts}}\" as=\"s\" hint-placeholder-count=\"3\"><button onClick=\"{{s.pick}}\" aria-pressed=\"{{s.on}}\" style=\"min-height: 40px; padding: 0 14px; border-radius: 999px; font-size: 13px; font-weight: 600; background: {{s.bg}}; color: {{s.fg}}; border: 1.5px solid {{s.bd}}\">{{s.label}}</button></sc-for>\n        </div>\n      </div>\n      <div style=\"overflow-x: auto\"><table class=\"tbl\">\n        <thead><tr><th>Tài khoản</th><th>Số GD nhận</th><th>Số GD gửi</th><th style=\"text-align: right\">Tổng tiền nhận</th><th style=\"text-align: right\">Tổng tiền gửi</th><th style=\"text-align: right\">Số đối tác</th></tr></thead>\n        <tbody>\n          <sc-for list=\"{{tk.rows}}\" as=\"r\" hint-placeholder-count=\"8\"><tr>\n            <td style=\"font-weight: 700\">{{r.tk}}</td>\n            <td><span style=\"display: flex; align-items: center; gap: 8px\"><span style=\"width: 18px; text-align: right\">{{r.nIn}}</span><span style=\"width: 90px; height: 8px; border-radius: 4px; background: #EEF1F5; overflow: hidden\"><span style=\"display: block; height: 8px; width: {{r.pIn}}%; background: #2F6FED\"></span></span></span></td>\n            <td><span style=\"display: flex; align-items: center; gap: 8px\"><span style=\"width: 18px; text-align: right\">{{r.nOut}}</span><span style=\"width: 90px; height: 8px; border-radius: 4px; background: #EEF1F5; overflow: hidden\"><span style=\"display: block; height: 8px; width: {{r.pOut}}%; background: #C2410C\"></span></span></span></td>\n            <td style=\"text-align: right\">{{r.sIn}}</td><td style=\"text-align: right\">{{r.sOut}}</td><td style=\"text-align: right\">{{r.partners}}</td>\n          </tr></sc-for>\n        </tbody>\n      </table></div>\n      <sc-if value=\"{{tk.none}}\" hint-placeholder-val=\"{{ false }}\"><p style=\"margin: 0; font-size: 14px; color: #4A5465\">Không có tài khoản nào khớp “{{q}}”.</p></sc-if>\n      <p style=\"margin: 0; font-size: 13px; color: #5A6475; line-height: 1.55\">Tổng tiền đã chuyển: <b style=\"color: #1E2430\">{{tk.total}}</b>. Số giao dịch đếm theo từng bản ghi: A gửi B hai lần thì A có 2 giao dịch gửi.</p>\n    </section>\n  </sc-if>\n\n  \n  <sc-if value=\"{{is.dothi}}\" hint-placeholder-val=\"{{ false }}\">\n    <section class=\"card\" style=\"padding: 6px; overflow-x: auto\">\n      <dc-import name=\"GraphView\" nodes=\"{{dt.g.nodes}}\" edges=\"{{dt.g.edges}}\" w=\"{{ 1050 }}\" h=\"{{ 520 }}\" labels=\"{{ true }}\" on-node=\"{{dt.onNode}}\" on-edge=\"{{dt.onEdge}}\" hint-size=\"1050px,520px\"></dc-import>\n    </section>\n    <div style=\"display: flex; flex-wrap: wrap; gap: 18px; font-size: 13px; color: #4A5465\">\n      <span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 14px; height: 14px; border-radius: 50%; background: #E3ECFD; border: 2px solid #8FB0F0\"></span>Tài khoản</span>\n      <span>→ Mũi tên: chiều chuyển tiền</span>\n      <span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"min-width: 20px; height: 20px; border-radius: 999px; border: 1.5px solid #B5C0CF; font-size: 11px; font-weight: 700; display: flex; align-items: center; justify-content: center\">2</span>Số giao dịch giữa hai tài khoản</span>\n      <span style=\"display: flex; align-items: center; gap: 6px\"><span style=\"width: 14px; height: 14px; border-radius: 50%; background: #1D4FC4\"></span>Đang chọn</span>\n    </div>\n    <section class=\"card\" style=\"padding: 20px 22px; display: flex; flex-direction: column; gap: 12px\">\n      <div style=\"display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between\">\n        <h2 style=\"margin: 0; font-size: 18px\">Bảng giao dịch gốc</h2>\n        <div style=\"display: flex; gap: 8px; align-items: center; flex-wrap: wrap\">\n          <span style=\"font-size: 14px; color: #4A5465\">{{dt.label}}</span>\n          <sc-if value=\"{{dt.filtered}}\" hint-placeholder-val=\"{{ false }}\"><button class=\"chip\" onClick=\"{{dt.clear}}\">Bỏ lọc ✕</button></sc-if>\n        </div>\n      </div>\n      <div style=\"overflow: auto; max-height: 380px\"><table class=\"tbl\">\n        <thead><tr><th>Mã giao dịch</th><th>Người gửi</th><th>Người nhận</th><th style=\"text-align: right\">Số tiền</th><th>Thời điểm</th></tr></thead>\n        <tbody><sc-for list=\"{{dt.rows}}\" as=\"r\" hint-placeholder-count=\"8\"><tr><td style=\"color: #4A5465\">{{r.ma}}</td><td style=\"font-weight: 600\">{{r.gui}}</td><td style=\"font-weight: 600\">{{r.nhan}}</td><td style=\"text-align: right; font-weight: 600\">{{r.tien}}</td><td style=\"color: #4A5465\">{{r.tg}}</td></tr></sc-for></tbody>\n      </table></div>\n    </section>\n  </sc-if>\n  \n  <sc-if value=\"{{is.hieunang}}\" hint-placeholder-val=\"{{ false }}\">\n    <section class=\"card\" style=\"padding: 22px 24px; display: flex; flex-wrap: wrap; gap: 16px; align-items: center; justify-content: space-between\">\n      <div style=\"display: flex; flex-direction: column; gap: 4px; max-width: 640px\">\n        <span style=\"font-size: 15px; font-weight: 600\">Dữ liệu mô phỏng {{hn.quyMo}} giao dịch, cùng seed = 42, mỗi phép đo lấy trung vị 5 lần chạy.</span>\n        <span style=\"font-size: 13px; color: #5A6475\">Mỗi cặp phương án được kiểm tra cho cùng kết quả trước khi đo. Lần chạy mất khoảng 15–30 giây.</span>\n      </div>\n      <button onClick=\"{{hn.chay}}\" style=\"min-height: 48px; padding: 0 22px; border-radius: 12px; border: 0; background: {{hn.btnBg}}; color: #FFFFFF; font-size: 15px; font-weight: 600\">{{hn.btn}}</button>\n    </section>\n    <sc-if value=\"{{hn.co}}\" hint-placeholder-val=\"{{ false }}\">\n      <section class=\"card\" style=\"padding: 20px 22px; display: flex; flex-direction: column; gap: 14px\">\n        <div style=\"display: flex; flex-wrap: wrap; gap: 10px; align-items: baseline; justify-content: space-between\">\n          <h2 style=\"margin: 0; font-size: 18px\">Thời gian chạy (mili giây)</h2>\n          <span style=\"font-size: 13px; font-weight: 600; color: {{hn.cungMau}}\">{{hn.cung}}</span>\n        </div>\n        <div style=\"overflow-x: auto\"><table class=\"tbl\">\n          <thead><tr><th>Thao tác</th><th>Cách làm</th><th>Big-O</th><sc-for list=\"{{hn.cot}}\" as=\"c\" hint-placeholder-count=\"3\"><th style=\"text-align: right\">{{c}}</th></sc-for></tr></thead>\n          <tbody><sc-for list=\"{{hn.dong}}\" as=\"r\" hint-placeholder-count=\"6\"><tr>\n            <td style=\"font-weight: 600\">{{r.thaoTac}}</td>\n            <td><span style=\"display: flex; align-items: center; gap: 8px\"><span style=\"width: 10px; height: 10px; border-radius: 50%; background: {{r.mau}}\"></span>{{r.cach}}</span></td>\n            <td>{{r.bigO}}</td>\n            <sc-for list=\"{{r.gt}}\" as=\"v\" hint-placeholder-count=\"3\"><td style=\"text-align: right; font-weight: {{r.dam}}\">{{v}}</td></sc-for>\n          </tr></sc-for></tbody>\n        </table></div>\n        <div style=\"display: flex; flex-wrap: wrap; gap: 10px\">\n          <sc-for list=\"{{hn.nhanh}}\" as=\"x\" hint-placeholder-count=\"3\"><span style=\"padding: 8px 12px; border-radius: 10px; background: #EAF7EF; color: #1F5C38; font-size: 13px\">{{x}}</span></sc-for>\n        </div>\n        <p style=\"margin: 0; font-size: 13px; color: #5A6475; line-height: 1.55\">Khi n tăng 10 lần, phương án O(n) hoặc O(V+E) chậm đi khoảng 10–20 lần (gần tuyến tính), còn phương án O(n²) hoặc O(V·E) chậm đi khoảng 100 lần hoặc hơn. Số đo thay đổi theo máy chạy; tỉ lệ giữa các quy mô mới là điều cần so với lý thuyết.</p>\n      </section>\n    </sc-if>\n  </sc-if>\n\n  \n  <sc-if value=\"{{is.venhom}}\" hint-placeholder-val=\"{{ false }}\">\n    <section class=\"card\" style=\"padding: 20px 22px; display: flex; flex-direction: column; gap: 12px\">\n      <h2 style=\"margin: 0; font-size: 18px\">{{nhom.ten}} · {{nhom.deTai}}</h2>\n      <div style=\"overflow-x: auto\"><table class=\"tbl\">\n        <thead><tr><th>MSSV</th><th>Họ tên</th><th>Vai trò</th><th>Phần phụ trách</th><th style=\"text-align: right\">% đóng góp</th></tr></thead>\n        <tbody><sc-for list=\"{{nhom.thanhVien}}\" as=\"m\" hint-placeholder-count=\"4\"><tr><td>{{m.mssv}}</td><td style=\"font-weight: 600\">{{m.ho_ten}}</td><td>{{m.vai_tro}}</td><td style=\"white-space: normal\">{{m.phan_cong}}</td><td style=\"text-align: right\">{{m.dong_gop}}</td></tr></sc-for></tbody>\n      </table></div>\n      <p style=\"margin: 0; font-size: 14px; line-height: 1.55; color: #3A4454\">{{nhom.viecChung}}</p>\n      <div style=\"display: flex; flex-wrap: wrap; gap: 8px\"><sc-for list=\"{{nhom.lienKet}}\" as=\"l\" hint-placeholder-count=\"3\"><a class=\"chip\" href=\"{{l.url}}\" target=\"_blank\" rel=\"noopener\" style=\"display: flex; align-items: center; text-decoration: none\">{{l.ten}}</a></sc-for></div>\n    </section>\n    <section class=\"card\" style=\"padding: 20px 22px; display: flex; flex-direction: column; gap: 12px\">\n      <h2 style=\"margin: 0; font-size: 18px\">Khai báo sử dụng AI</h2>\n      <div style=\"overflow-x: auto\"><table class=\"tbl\">\n        <thead><tr><th>Công cụ</th><th>Mục đích</th><th>Phần có hỗ trợ</th></tr></thead>\n        <tbody><sc-for list=\"{{nhom.ai}}\" as=\"a\" hint-placeholder-count=\"2\"><tr><td style=\"font-weight: 600\">{{a.cong_cu}}</td><td style=\"white-space: normal\">{{a.muc_dich}}</td><td style=\"white-space: normal\">{{a.phan}}</td></tr></sc-for></tbody>\n      </table></div>\n    </section>\n  </sc-if>\n</main>\n</div>\n";
const TPL_GRAPH_SRC = "\n<div role=\"img\" aria-label=\"Sơ đồ mạng lưới: mỗi vòng tròn là một tài khoản, mũi tên chỉ chiều chuyển tiền\" style=\"position: relative; width: {{w}}px; height: {{h}}px; background: #FBFCFE; border-radius: 16px; overflow: hidden; font-family: 'Be Vietnam Pro', system-ui, sans-serif; box-sizing: border-box; background-image: radial-gradient(#E3E8EF 1px, transparent 1px); background-size: 22px 22px\">\n  <sc-for list=\"{{edges}}\" as=\"e\" hint-placeholder-count=\"0\">\n    <div style=\"position: absolute; left: {{e.x}}px; top: {{e.y}}px; width: {{e.len}}px; height: {{e.th}}px; background: {{e.color}}; transform-origin: 0 50%; transform: rotate({{e.deg}}deg); border-radius: 3px; pointer-events: none\"></div>\n    <div style=\"position: absolute; left: {{e.ax}}px; top: {{e.ay}}px; width: 0; height: 0; border-left: 11px solid {{e.mau}}; border-top: 6px solid transparent; border-bottom: 6px solid transparent; transform-origin: 11px 6px; transform: rotate({{e.degMui}}deg); pointer-events: none\"></div>\n  </sc-for>\n  <sc-if value=\"{{labels}}\" hint-placeholder-val=\"{{ false }}\">\n    <sc-for list=\"{{edges}}\" as=\"e\" hint-placeholder-count=\"0\">\n      <button onClick=\"{{e.pick}}\" aria-label=\"{{e.aria}}\" title=\"{{e.aria}}\" style=\"position: absolute; left: {{e.mx}}px; top: {{e.my}}px; transform: translate(-50%, -50%); min-width: 24px; height: 24px; padding: 0 6px; border-radius: 999px; border: 1.5px solid {{e.lbd}}; background: {{e.lbg}}; color: {{e.lfg}}; font-family: inherit; font-size: 11px; font-weight: 700; line-height: 20px; cursor: pointer; box-shadow: 0 1px 2px rgba(20, 30, 50, 0.08)\">{{e.count}}</button>\n    </sc-for>\n  </sc-if>\n  <sc-for list=\"{{nodes}}\" as=\"n\" hint-placeholder-count=\"0\">\n    <button onClick=\"{{n.pick}}\" aria-label=\"Tài khoản {{n.id}}\" title=\"{{n.id}}\" style=\"position: absolute; left: {{n.left}}px; top: {{n.top}}px; width: 44px; height: 44px; border-radius: 50%; border: 2px solid {{n.bd}}; background: {{n.bg}}; color: {{n.fg}}; box-shadow: {{n.ring}}; font-family: inherit; padding: 0; cursor: pointer; display: flex; flex-direction: column; align-items: center; justify-content: center; line-height: 1\">\n      <span style=\"font-size: 8px; font-weight: 600; letter-spacing: 0.06em; opacity: 0.8\">TK</span>\n      <span style=\"font-size: 12px; font-weight: 700; margin-top: 2px\">{{n.short}}</span>\n      <sc-if value=\"{{n.hasBadge}}\" hint-placeholder-val=\"{{ false }}\"><span style=\"position: absolute; top: -7px; right: -9px; min-width: 20px; height: 20px; padding: 0 5px; border-radius: 10px; background: #1E2430; color: #FFFFFF; font-size: 11px; font-weight: 700; line-height: 20px; box-sizing: border-box\">{{n.badge}}</span></sc-if>\n    </button>\n  </sc-for>\n  <sc-if value=\"{{empty}}\" hint-placeholder-val=\"{{ false }}\">\n    <div style=\"position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-size: 14px; color: #5A6475\">Chưa có tài khoản để hiển thị</div>\n  </sc-if>\n</div>\n";

const ICON = {
  nap: 'M12 16V4M7 9l5-5 5 5M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3',
  lienhe: 'M11 4a7 7 0 1 1 0 14a7 7 0 1 1 0-14zM20 20l-4-4',
  duongdi: 'M6 15a2 2 0 1 1 0 4a2 2 0 1 1 0-4zM18 5a2 2 0 1 1 0 4a2 2 0 1 1 0-4zM6 15v-4a4 4 0 0 1 4-4h6',
  nhom: 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
  thongke: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
  dothi: 'M12 3a2 2 0 1 1 0 4a2 2 0 1 1 0-4zM5 17a2 2 0 1 1 0 4a2 2 0 1 1 0-4zM19 17a2 2 0 1 1 0 4a2 2 0 1 1 0-4zM11 7l-5 10M13 7l5 10M7 19h10',
  hieunang: 'M13 3 4 14h7l-1 7 9-11h-7l1-7z',
  venhom: 'M16 19v-1a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v1M9 10a3 3 0 1 0 0-6a3 3 0 0 0 0 6zM22 19v-1a4 4 0 0 0-3-3.9M16 4.1a4 4 0 0 1 0 7.8'
};
const SCREENS = [
  { head: 'Bắt đầu' },
  { id: 'nap', label: 'Nạp dữ liệu', title: 'Nạp dữ liệu giao dịch', desc: 'Chọn tệp CSV hoặc Excel chứa các giao dịch chuyển tiền để bắt đầu.' },
  { head: 'Tra cứu' },
  { id: 'lienhe', label: 'Tài khoản liên quan', algo: 'BFS', short: 'Xem một tài khoản có quan hệ chuyển tiền tới những đâu, trong mấy bước.', title: 'Tiền từ tài khoản này đi đến đâu?', desc: 'Chọn một tài khoản để xem những tài khoản có quan hệ chuyển tiền từ nó, trực tiếp hoặc qua trung gian.' },
  { id: 'duongdi', label: 'Đường đi của tiền', algo: 'BFS', short: 'Tìm tuyến ít chặng nhất nối hai tài khoản.', title: 'Tiền đi từ A đến B bằng đường nào?', desc: 'Tìm tuyến có ít chặng nhất giữa hai tài khoản, kèm số tiền và thời điểm của từng giao dịch.' },
  { head: 'Phân tích' },
  { id: 'nhom', label: 'Nhóm tài khoản', algo: 'DFS', short: 'Gom các tài khoản có liên hệ với nhau thành từng nhóm.', title: 'Các nhóm tài khoản liên kết', desc: 'Những tài khoản có chuyển tiền qua lại với nhau, dù trực tiếp hay gián tiếp, được gom chung một nhóm.' },
  { id: 'thongke', label: 'Thống kê', short: 'Đếm số giao dịch nhận, gửi và tổng tiền của từng tài khoản.', title: 'Thống kê nhận và gửi tiền', desc: 'Số giao dịch và tổng tiền mỗi tài khoản đã nhận, đã gửi.' },
  { id: 'dothi', label: 'Sơ đồ mạng lưới', short: 'Xem toàn bộ quan hệ chuyển tiền trên một sơ đồ.', title: 'Sơ đồ mạng lưới chuyển tiền', desc: 'Toàn bộ tài khoản và chiều chuyển tiền giữa chúng. Bấm vào tài khoản hoặc con số trên mũi tên để lọc bảng bên dưới.' },
  { head: 'Báo cáo' },
  { id: 'hieunang', label: 'Hiệu năng', title: 'Hiệu năng cấu trúc dữ liệu', desc: 'So sánh phương án cơ sở với phương án dùng cấu trúc dữ liệu phù hợp ở 3 quy mô dữ liệu.' },
  { id: 'venhom', label: 'Về nhóm & khai báo AI', title: 'Về nhóm và khai báo sử dụng AI', desc: 'Thành viên, phân công, liên kết sản phẩm và khai báo công cụ AI đã dùng.' }
];
const KHONG_CAN_DU_LIEU = ['nap', 'hieunang', 'venhom'];
const FILES = {
  mau: { name: 'giao_dich_mau', note: '37 giao dịch giữa 28 tài khoản', tag: 'Hợp lệ', tagBg: '#E7F6EC', tagFg: '#1F7A45' },
  loi: { name: 'giao_dich_co_loi', note: '10 dòng, trong đó 7 dòng lỗi', tag: 'Có dòng lỗi', tagBg: '#FFF4DB', tagFg: '#8A5A00' },
  thieu: { name: 'giao_dich_thieu_cot', note: 'Thiếu cột tài khoản nhận', tag: 'Thiếu cột', tagBg: '#FDECEA', tagFg: '#B42318' }
};
const DUOI_NHAN = ['.csv', '.txt', '.xlsx', '.xlsm'];
const GIOI_HAN_MB = 5;
const CSV_VD = ['ma_giao_dich,tai_khoan_gui,tai_khoan_nhan,so_tien,thoi_gian', 'GD000101,TK0045,TK0187,48500000,01/11/2026 14:54', 'GD000102,TK0045,TK0203,15000000,01/11/2026 19:39', 'GD000103,TK0045,TK0264,22000000,01/11/2026 22:42', '...'];
const ICO_OK = 'M5 12.5l4.5 4.5L19 7.5';
const ICO_WARN = 'M12 8v5M12 16.5v.5M10.3 3.9 2.4 18a2 2 0 0 0 1.7 3h15.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z';
const ICO_ERR = 'M6 6l12 12M18 6 6 18';
const money = (n) => Number(n).toLocaleString('vi-VN') + ' ₫';
const ms = (s) => s == null ? '—' : (s * 1000).toLocaleString('vi-VN', { maximumFractionDigits: s * 1000 < 10 ? 3 : 1 });

// ---- Thành phần sơ đồ (chỉ vẽ: nhận tọa độ do thuat_toan.bo_cuc() tính)
class DCLogic { constructor(props) { this.props = props || {}; } }
const GraphComponent = (() => {

const NODE = {
  base: { bg: '#E3ECFD', bd: '#8FB0F0', fg: '#1D3F8F', ring: '0 1px 3px rgba(20, 30, 50, 0.10)' },
  sel: { bg: '#1D4FC4', bd: '#1D4FC4', fg: '#FFFFFF', ring: '0 0 0 5px rgba(47, 111, 237, 0.22)' },
  hi: { bg: '#C2410C', bd: '#9A3412', fg: '#FFFFFF', ring: '0 2px 6px rgba(194, 65, 12, 0.25)' },
  dim: { bg: '#F1F3F6', bd: '#CBD3DE', fg: '#4A5465', ring: 'none' }
};
const EDGE = {
  base: { c: '#9AA6B8', th: 2, lbg: '#FFFFFF', lbd: '#B5C0CF', lfg: '#1E2430' },
  hi: { c: '#C2410C', th: 3.5, lbg: '#C2410C', lbd: '#9A3412', lfg: '#FFFFFF' },
  dfs: { c: '#2F6FED', th: 3.5, lbg: '#2F6FED', lbd: '#1D4FC4', lfg: '#FFFFFF' },
  dim: { c: '#D7DDE5', th: 1.6, lbg: '#F4F6F9', lbd: '#DDE2EA', lfg: '#5A6475' }
};
const SAMPLE = {
  nodes: [['TK0045', 0, 0, 'sel'], ['TK0187', 2, -0.4, 'hi'], ['TK0233', 4, 0.6, 'hi'], ['TK0391', 3, 2.4, 'base'], ['TK0912', 0.8, 2.2, 'base']].map(([id, x, y, tone]) => ({ id, x, y, tone })),
  edges: [['TK0045', 'TK0187', 2, 'hi'], ['TK0187', 'TK0233', 2, 'hi'], ['TK0233', 'TK0391', 1, 'base'], ['TK0391', 'TK0912', 1, 'base'], ['TK0912', 'TK0045', 1, 'dim']].map(([a, b, count, tone]) => ({ a, b, count, tone }))
};
const r1 = (v) => Math.round(v * 10) / 10;

// ---- Mũi tên cong: dùng khi đường thẳng từ A tới B đi đè lên một tài khoản khác nằm giữa
const CACH_NUT = 25;      // gần tâm một tài khoản hơn mức này là coi như đè lên nó
const PHINH_NGUOC = 30;   // độ cong của mũi tên chiều ngược lại khi hai tài khoản chuyển qua lại
const SO_DOAN = 16;       // đường cong vẽ bằng 16 đoạn thẳng ngắn nối nhau

// Điểm ở vị trí t (0..1) trên đường cong nối A với B, phình ra `phinh` px về một bên
function diemCong(A, B, phinh, t) {
  const dx = B[0] - A[0], dy = B[1] - A[1], d = Math.hypot(dx, dy) || 1;
  const lech = 4 * t * (1 - t) * phinh;      // bằng 0 ở hai đầu, lớn nhất ở giữa
  return [A[0] + dx * t - dy / d * lech, A[1] + dy * t + dx / d * lech];
}

// Khoảng cách nhỏ nhất từ đường cong tới các tài khoản khác
function khoangHo(A, B, phinh, cacNutKhac) {
  let nhoNhat = Infinity;
  for (let i = 0; i <= 24; i++) {
    const [x, y] = diemCong(A, B, phinh, i / 24);
    for (const [nx, ny] of cacNutKhac) nhoNhat = Math.min(nhoNhat, Math.hypot(nx - x, ny - y));
  }
  return nhoNhat;
}

// Nên cong về phía dưới - bên trái, vì số thứ tự DFS nằm ở góc trên - bên phải của mỗi vòng tròn
function phiaNenCong(A, B) {
  return (B[0] - A[0]) + (B[1] - A[1]) >= 0 ? 1 : -1;
}

// Chọn độ phình nhỏ nhất đủ tránh các tài khoản khác và không ra ngoài khung; 0 nghĩa là vẽ thẳng
function chonDoPhinh(A, B, cacNutKhac, w, h) {
  if (khoangHo(A, B, 0, cacNutKhac) >= CACH_NUT) return 0;
  let totNhat = 0, hoTotNhat = 0;
  const phia = phiaNenCong(A, B);
  for (const doLon of [40, 55, 70, 90, 110]) {
    for (const phinh of [phia * doLon, -phia * doLon]) {
      const [gx, gy] = diemCong(A, B, phinh, 0.5);
      if (gx < 12 || gy < 12 || gx > w - 12 || gy > h - 12) continue;
      const ho = khoangHo(A, B, phinh, cacNutKhac);
      if (ho >= CACH_NUT + 5) return phinh;
      if (ho > hoTotNhat) { hoTotNhat = ho; totNhat = phinh; }
    }
  }
  return totNhat;
}

class Component extends DCLogic {
  renderVals() {
    const w = this.props.w ?? 900, h = this.props.h ?? 430, pad = 40;
    const demo = !this.props.nodes;
    const nodes = this.props.nodes ?? SAMPLE.nodes, edges = this.props.edges ?? SAMPLE.edges;
    if (!nodes.length) return { w, h, edges: [], nodes: [], labels: false, empty: true };
    const xs = nodes.map((n) => n.x), ys = nodes.map((n) => n.y);
    const minX = Math.min(...xs), minY = Math.min(...ys);
    const spanX = Math.max(...xs) - minX || 1, spanY = Math.max(...ys) - minY || 1;
    const k = Math.min((w - 2 * pad) / spanX, (h - 2 * pad) / spanY, 120);
    const offX = (w - spanX * k) / 2, offY = (h - spanY * k) / 2;
    const P = {};
    nodes.forEach((n) => { P[n.id] = [offX + (n.x - minX) * k, offY + (n.y - minY) * k]; });
    const pairs = new Set(edges.map((e) => e.a + '|' + e.b));
    const coNhan = demo ? true : !!this.props.labels;
    const E = edges.filter((e) => P[e.a] && P[e.b]).flatMap((e) => {
      const [x0, y0] = P[e.a], [x1, y1] = P[e.b];
      if (!coNhan) {
        const cacNutKhac = nodes.filter((n) => n.id !== e.a && n.id !== e.b).map((n) => P[n.id]);
        let phinh = chonDoPhinh(P[e.a], P[e.b], cacNutKhac, w, h);
        // Hai tài khoản chuyển qua lại cho nhau: mũi tên của thuật toán vẽ thẳng, mũi tên chiều ngược lại vẽ cong
        const nguoc = edges.find((x) => x.a === e.b && x.b === e.a);
        if (!phinh && nguoc) {
          const net = (EDGE[e.tone] || EDGE.base).th, netNguoc = (EDGE[nguoc.tone] || EDGE.base).th;
          const laChieuPhu = net < netNguoc || (net === netNguoc && e.a > e.b);
          if (laChieuPhu) phinh = PHINH_NGUOC * phiaNenCong(P[e.a], P[e.b]);
        }
        if (phinh) return this.muiTenCong(P[e.a], P[e.b], phinh, EDGE[e.tone] || EDGE.base);
      }
      const dx = x1 - x0, dy = y1 - y0, d = Math.hypot(dx, dy) || 1;
      const off = coNhan && pairs.has(e.b + '|' + e.a) ? 6 : 0, ox = -dy / d * off, oy = dx / d * off;
      const r = 23, sx = x0 + dx / d * r + ox, sy = y0 + dy / d * r + oy, ex = x1 - dx / d * (r + 1) + ox, ey = y1 - dy / d * (r + 1) + oy;
      const t = EDGE[e.tone] || EDGE.base;
      return { x: r1(sx), y: r1(sy - t.th / 2), len: r1(Math.max(0, Math.hypot(ex - sx, ey - sy) - 9)), th: t.th, color: t.c,
        mau: t.c, degMui: r1(Math.atan2(dy, dx) * 180 / Math.PI),
        deg: r1(Math.atan2(dy, dx) * 180 / Math.PI), ax: r1(ex - 11), ay: r1(ey - 6), mx: r1((sx + ex) / 2), my: r1((sy + ey) / 2),
        count: e.count, aria: e.a + ' chuyển đến ' + e.b + ': ' + e.count + ' giao dịch', lbg: t.lbg, lbd: t.lbd, lfg: t.lfg,
        pick: () => { if (this.props.onEdge) this.props.onEdge(e.a, e.b); } };
    });
    // vẽ cạnh mờ trước, cạnh nổi bật sau để không bị che
    E.sort((p, q) => p.th - q.th);
    const N = nodes.map((n) => {
      const t = NODE[n.tone] || NODE.base;
      return { ...t, id: n.id, short: n.id.replace(/^TK/, ''), hasBadge: n.badge != null, badge: n.badge ?? '', left: r1(P[n.id][0] - 22), top: r1(P[n.id][1] - 22), pick: () => { if (this.props.onNode) this.props.onNode(n.id); } };
    });
    return { w, h, edges: E, nodes: N, labels: coNhan, empty: false };
  }

  // Mũi tên cong = nhiều đoạn thẳng ngắn, chỉ đoạn cuối có đầu mũi tên
  muiTenCong(A, B, phinh, t) {
    const diem = [];
    for (let i = 0; i <= SO_DOAN * 3; i++) {
      const p = diemCong(A, B, phinh, i / (SO_DOAN * 3));
      const ngoaiA = Math.hypot(p[0] - A[0], p[1] - A[1]) >= 23, ngoaiB = Math.hypot(p[0] - B[0], p[1] - B[1]) >= 33;
      if (ngoaiA && ngoaiB) diem.push(p);      // bỏ phần nằm dưới vòng tròn và dưới đầu mũi tên
    }
    // đầu mũi tên chạm mép vòng tròn B, hướng theo đoạn cuối của đường cong
    const cuoi = diem[diem.length - 1], d = Math.hypot(B[0] - cuoi[0], B[1] - cuoi[1]) || 1;
    const ex = B[0] - (B[0] - cuoi[0]) / d * 24, ey = B[1] - (B[1] - cuoi[1]) / d * 24;
    const goc = r1(Math.atan2(B[1] - cuoi[1], B[0] - cuoi[0]) * 180 / Math.PI);
    return diem.slice(1).map((q, i) => {
      const p = diem[i], laCuoi = i === diem.length - 2;
      return { x: r1(p[0]), y: r1(p[1] - t.th / 2), len: r1(Math.hypot(q[0] - p[0], q[1] - p[1]) + 0.8), th: t.th, color: t.c,
        deg: r1(Math.atan2(q[1] - p[1], q[0] - p[0]) * 180 / Math.PI), mau: laCuoi ? t.c : 'transparent', degMui: goc, ax: r1(ex - 11), ay: r1(ey - 6) };
    });
  }
}

return Component;
})();

// ---- Bộ dựng giao diện tối giản: {{giá trị}}, sc-if, sc-for, dc-import, sự kiện
const parseTpl = (src) => {
  const doc = new DOMParser().parseFromString('<root>' + src + '</root>', 'application/xml');
  const err = doc.querySelector('parsererror');
  if (err) throw new Error(err.textContent);
  return doc.documentElement;
};
const TPL = { main: parseTpl(TPL_MAIN_SRC), graph: parseTpl(TPL_GRAPH_SRC) };
const SVGNS = 'http://www.w3.org/2000/svg';
const WHOLE = /^\s*\{\{([^}]*)\}\}\s*$/;
function lookup(path, scope) {
  path = path.trim();
  if (path === 'true') return true;
  if (path === 'false') return false;
  if (/^-?\d+(\.\d+)?$/.test(path)) return Number(path);
  const segs = path.split('.');
  let v;
  for (let i = scope.length - 1; i >= 0; i--) if (scope[i] && segs[0] in scope[i]) { v = scope[i][segs[0]]; break; }
  for (let j = 1; j < segs.length && v != null; j++) v = v[segs[j]];
  return v;
}
const interp = (str, scope) => str.replace(/\{\{([^}]*)\}\}/g, (_, p) => { const v = lookup(p, scope); return v == null ? '' : String(v); });
const attrVal = (str, scope) => { const m = str.match(WHOLE); return m ? lookup(m[1], scope) : interp(str, scope); };
function renderChildren(node, scope, parent, svg) { for (const ch of node.childNodes) renderNode(ch, scope, parent, svg); }
function renderNode(n, scope, parent, svg) {
  if (n.nodeType === 3) { parent.appendChild(document.createTextNode(interp(n.nodeValue, scope))); return; }
  if (n.nodeType !== 1) return;
  const tag = n.tagName;
  if (tag === 'sc-if') { if (attrVal(n.getAttribute('value') || '', scope)) renderChildren(n, scope, parent, svg); return; }
  if (tag === 'sc-for') {
    const list = attrVal(n.getAttribute('list') || '', scope) || [];
    const as = n.getAttribute('as') || 'item';
    list.forEach((it, i) => renderChildren(n, [...scope, { [as]: it, $index: i }], parent, svg));
    return;
  }
  if (tag === 'dc-import') {
    const props = {};
    for (const a of n.attributes) {
      if (a.name === 'name' || a.name.startsWith('hint-')) continue;
      props[a.name.replace(/-([a-z])/g, (_, c) => c.toUpperCase())] = attrVal(a.value, scope);
    }
    renderChildren(TPL.graph, [new GraphComponent(props).renderVals()], parent, svg);
    return;
  }
  const isSvg = svg || tag === 'svg';
  const el = isSvg ? document.createElementNS(SVGNS, tag) : document.createElement(tag);
  for (const a of n.attributes) {
    const name = a.name;
    if (/^on[A-Z]/.test(name)) {
      const fn = attrVal(a.value, scope);
      if (typeof fn === 'function') { let ev = name.slice(2).toLowerCase(); if (ev === 'change' && tag === 'input' && n.getAttribute('type') !== 'file') ev = 'input'; el.addEventListener(ev, fn); }
      continue;
    }
    const v = attrVal(a.value, scope);
    if (name === 'value' && tag === 'input') { const s = v == null ? '' : String(v); el.setAttribute('value', s); el.value = s; continue; }
    if (v === true) { el.setAttribute(name, ''); continue; }
    if (v === false || v == null) continue;
    el.setAttribute(name, String(v));
  }
  renderChildren(n, scope, el, isSvg);
  parent.appendChild(el);
}

// ---- Trạng thái giao diện (giữ qua các lần Python chạy lại)
const G = window.__deTai30 || (window.__deTai30 = {
  ui: { screen: 'nap', src: 'TK0045', k: 3, a: 'TK0045', b: 'TK0912', grp: 0, sapXep: 'ma', tuKhoa: '', loc: null, csvView: 'excel', keo: false, cheDo: 'daydu', theoTg: false, tuNgay: '', denNgay: '' },
  seq: 0, daGui: 0, tep: null, chayHn: 0, datLai: null, hen: null, kq: {}, csvUrl: {}, xlsxUrl: {}, khungUrl: {}, loiTep: '', lsTk: [], setStateValue: null, root: null
});

function guiYeuCau() {
  const u = G.ui;
  G.seq += 1;
  const yc = { seq: G.seq, src: u.src, k: u.k, a: u.a, b: u.b, theoTg: u.theoTg, tuNgay: u.tuNgay, denNgay: u.denNgay, sapXep: u.sapXep, tuKhoa: u.tuKhoa, loc: u.loc, chayHn: G.chayHn, tep: G.tep };
  G.daGui = G.seq;
  if (G.setStateValue) G.setStateValue('yeu_cau', yc);
  if (G.tep && G.tep.b64) G.tep = { nonce: G.tep.nonce };  // nội dung tệp chỉ gửi một lần
  ve();
}
function guiSau(ms_) { clearTimeout(G.hen); G.hen = setTimeout(guiYeuCau, ms_); }
function dat(patch, gui) { Object.assign(G.ui, patch); if (gui === 'ngay') guiYeuCau(); else if (gui === 'cho') { ve(); guiSau(350); } else ve(); }
// Chỉ kiểm tra loại và kích thước tệp để báo sớm; việc đọc và kiểm tra nội dung do thuat_toan.doc_tep() làm.
function napTep(file) {
  if (!file) return;
  const ten = file.name || '', duoi = ten.includes('.') ? ten.slice(ten.lastIndexOf('.')).toLowerCase() : '';
  let loi = '';
  if (duoi === '.xls') loi = 'Tệp ' + ten + ' là Excel đời cũ (.xls). Hãy mở bằng Excel rồi chọn Lưu thành › Excel Workbook (.xlsx), sau đó nạp lại.';
  else if (!DUOI_NHAN.includes(duoi)) loi = 'Không nhận tệp ' + ten + '. Ứng dụng chỉ đọc tệp Excel (.xlsx) hoặc CSV (.csv).';
  else if (file.size > GIOI_HAN_MB * 1024 * 1024) loi = 'Tệp ' + ten + ' lớn hơn ' + GIOI_HAN_MB + ' MB.';
  if (loi) { G.loiTep = loi; dat({ keo: false }); return; }
  G.loiTep = '';
  const r = new FileReader();
  r.onload = () => {
    const u8 = new Uint8Array(r.result); let bin = '';
    for (let i = 0; i < u8.length; i += 0x8000) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
    G.tep = { nonce: Date.now(), ten, b64: btoa(bin) }; dat({ keo: false }); guiYeuCau();
  };
  r.onerror = () => { G.loiTep = 'Không đọc được tệp ' + ten + ' trên máy.'; dat({ keo: false }); };
  r.readAsArrayBuffer(file);
}

// ---- Dựng giá trị cho khuôn giao diện từ kết quả Python
function xayView() {
  const s = G.ui, kq = G.kq || {};
  const dl = kq.du_lieu || null;
  const coDL = !!dl;
  const go = (id) => () => dat({ screen: id });
  const cur = SCREENS.find((x) => x.id === s.screen);
  const nav = SCREENS.map((x) => {
    if (x.head) return { isHead: true, isItem: false, label: x.head };
    const on = x.id === s.screen;
    return { isHead: false, isItem: true, label: x.label, icon: ICON[x.id], algo: x.algo || '', hasAlgo: !!x.algo, go: go(x.id), current: on ? 'page' : 'false',
      bg: on ? '#EAF1FE' : 'transparent', fg: on ? '#1D4FC4' : '#3A4352', weight: on ? 700 : 500 };
  });
  const is = {}; SCREENS.forEach((x) => { if (x.id) is[x.id] = x.id === s.screen && (KHONG_CAN_DU_LIEU.includes(x.id) || coDL); });
  const sess = coDL
    ? { title: 'Đã nạp ' + dl.ten_tep, sub: (dl.loai_tep && dl.loai_tep.loai ? dl.loai_tep.loai + ' · ' : '') + (dl.so_tk_tong || dl.so_tk) + ' tài khoản · ' + (dl.so_gd_tong || dl.so_gd) + ' giao dịch', bg: '#EAF7EF', dot: '#1F7A45' }
    : { title: 'Chưa nạp dữ liệu', sub: 'Bắt đầu ở mục Nạp dữ liệu', bg: '#F5F7FA', dot: '#9AA6B8' };

  // ---- Khoảng thời gian xét (Python lọc bằng thuat_toan.loc_theo_khoang; ở đây chỉ hiển thị và gửi ngày đã chọn)
  const kh = coDL && dl.khoang;
  const dd_mm = (iso) => iso ? iso.slice(8, 10) + '/' + iso.slice(5, 7) + '/' + iso.slice(0, 4) : '';
  const dangLoc = !!(kh && (kh.tu || kh.den));
  const kg = kh ? { has: true, loc: dangLoc, min: kh.ngay_dau, max: kh.ngay_cuoi,
      tu: s.tuNgay || kh.tu || '', den: s.denNgay || kh.den || '',
      setTu: (e) => dat({ tuNgay: e.target.value }, 'ngay'), setDen: (e) => dat({ denNgay: e.target.value }, 'ngay'),
      reset: () => dat({ tuNgay: '', denNgay: '' }, 'ngay'),
      note: !dangLoc ? 'Đang xét toàn bộ tệp: ' + dd_mm(kh.ngay_dau) + ' – ' + dd_mm(kh.ngay_cuoi) + ' (' + kh.so_gd_tong + ' giao dịch).'
        : kh.so_gd_xet ? 'Đang xét ' + kh.so_gd_xet + '/' + kh.so_gd_tong + ' giao dịch, ' + (kh.tu ? 'từ ' + dd_mm(kh.tu) : 'từ đầu tệp') + (kh.den ? ' đến hết ' + dd_mm(kh.den) : ' đến cuối tệp') + '. Mọi màn hình chỉ dùng các giao dịch này.'
        : 'Không có giao dịch nào trong khoảng này. Hãy chọn lại ngày.',
      fg: dangLoc ? (kh.so_gd_xet ? '#1D4FC4' : '#B42318') : '#5A6475', bd: dangLoc ? '#9DB8F2' : '#E3E8EF', bg: dangLoc ? '#F3F7FF' : '#FFFFFF' }
    : { has: false };

  // ---- Nạp dữ liệu (kết quả do thuat_toan.doc_tep trả về)
  const nap0 = kq.nap;
  const files = Object.keys(FILES).map((k) => { const on = nap0 && nap0.nguon === k;
    return { ...FILES[k], nameC: FILES[k].name + '.csv', nameX: FILES[k].name + '.xlsx', urlC: G.csvUrl[k] || '#', urlX: G.xlsxUrl[k] || '#',
      pick: () => { G.loiTep = ''; G.tep = { nonce: Date.now(), mau: k }; guiYeuCau(); },
      bg: on ? '#F3F7FF' : '#FFFFFF', bd: on ? '#2F6FED' : '#E3E8EF', btn: on ? 'Đang dùng' : 'Dùng tệp này', btnBg: on ? '#2F6FED' : '#FFFFFF', btnFg: on ? '#FFFFFF' : '#1D4FC4' }; });
  let nap = { has: false };
  if (nap0) {
    const laExcel = nap0.loai_tep === 'Excel';
    const srcTxt = !nap0.loai_tep ? '' : laExcel ? 'Tệp Excel' + (nap0.trang_tinh ? ' · trang tính ' + nap0.trang_tinh : '')
      : nap0.loai_tep === 'CSV' ? 'Tệp CSV · phân cách bằng ' + (nap0.dau_phan_cach === ';' ? 'dấu chấm phẩy (;)' : 'dấu phẩy (,)') : '';
    const src = { hasSrc: !!srcTxt, src: srcTxt, srcBg: laExcel ? '#E7F6EC' : '#FFF1E6', srcFg: laExcel ? '#1F7A45' : '#B4500B' };
    const loi = (nap0.loi || []).map((e) => ({ dong: e.dong, ma: e.ma_giao_dich, lyDo: e.ly_do }));
    const stats = [{ k: 'Dòng đọc được', v: nap0.tong_dong, color: '#1E2430' }, { k: 'Dòng hợp lệ', v: nap0.so_hop_le, color: '#1F7A45' },
      { k: 'Dòng bị bỏ qua', v: nap0.so_loi, color: nap0.so_loi ? '#B42318' : '#1E2430' }, { k: 'Tài khoản', v: nap0.so_tk, color: '#1E2430' }];
    if (nap0.ok && !nap0.so_loi) nap = { has: true, showStats: true, hasErr: false, title: 'Dữ liệu đã sẵn sàng', msg: 'Mọi dòng đều hợp lệ. Bạn có thể bắt đầu tra cứu ngay.', bd: '#BFE3CC', iconBg: '#E7F6EC', iconFg: '#1F7A45', icon: ICO_OK, stats, errors: [], ...src };
    else if (nap0.ok) nap = { has: true, showStats: true, hasErr: true, errCount: nap0.so_loi, title: 'Đã nạp, nhưng có dòng bị bỏ qua', msg: 'Các dòng lỗi không được dùng. Ứng dụng vẫn tra cứu được với những dòng hợp lệ còn lại.', bd: '#F1D7A0', iconBg: '#FFF4DB', iconFg: '#8A5A00', icon: ICO_WARN, stats, errors: loi, ...src };
    else nap = { has: true, showStats: false, hasErr: loi.length > 0, errCount: loi.length, title: 'Không dùng được tệp này', msg: nap0.thong_bao + ' Hãy sửa tệp rồi nạp lại.' + (coDL ? ' Dữ liệu đã nạp trước đó vẫn được giữ nguyên.' : '') + (nap0.ma_loi ? ' (' + nap0.ma_loi + ')' : ''), bd: '#F5C2BC', iconBg: '#FDECEA', iconFg: '#B42318', icon: ICO_ERR, stats: [], errors: loi, ...src };
  }
  if (G.loiTep) nap = { has: false };  // tệp vừa chọn bị từ chối: chỉ hiện thông báo ở khung chọn tệp
  const tasks = SCREENS.filter((x) => x.id && x.short).map((x) => ({ label: x.label, short: x.short, icon: ICON[x.id], go: go(x.id) }));
  const csvLines = CSV_VD.map((line, i) => ({ n: i + 1, parts: line.split(/(,)/).map((t) => ({ t, c: t === ',' ? '#F59E5B' : (i === 0 ? '#8FB8FF' : '#E8EDF4'), w: t === ',' || i === 0 ? 700 : 400 })) }));
  const csvTabs = [['excel', 'Tệp Excel (.xlsx)'], ['csv', 'Tệp CSV']].map(([id, label]) => { const on = s.csvView === id;
    return { label, on: on ? 'true' : 'false', pick: () => dat({ csvView: id }), bg: on ? '#FFFFFF' : 'transparent', fg: on ? '#1E2430' : '#4A5465', sh: on ? '0 1px 3px rgba(20, 30, 50, 0.12)' : 'none' }; });

  const base = { csvLines, csvTabs, csvText: s.csvView === 'csv', csvTable: s.csvView === 'excel', loiTep: { has: !!G.loiTep, msg: G.loiTep || '' }, khung: { has: !!(G.khungUrl.xlsx || G.khungUrl.csv), x: G.khungUrl.xlsx || '#', c: G.khungUrl.csv || '#' }, nav, cur, is, sess, files, nap, tasks,
    ready: !!(nap0 && nap0.ok && coDL), showEx04: !KHONG_CAN_DU_LIEU.includes(s.screen) && !coDL, dangXuLy: G.daGui > (kq.da_xu_ly || 0),
    src: s.src, a: s.a, b: s.b, q: s.tuKhoa, goNap: go('nap'),
    keo: { bd: s.keo ? '#2F6FED' : '#B9C6D8', bg: s.keo ? '#EEF4FF' : '#FAFBFD' },
    chonTep: (e) => napTep(e.target.files && e.target.files[0]),
    keoQua: (e) => { e.preventDefault(); if (!s.keo) dat({ keo: true }); },
    keoRa: () => dat({ keo: false }),
    thaTep: (e) => { e.preventDefault(); napTep(e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]); },
    setSrc: (e) => dat({ src: e.target.value }, 'cho'), clrSrc: () => dat({ src: '' }, 'ngay'),
    setA: (e) => dat({ a: e.target.value }, 'cho'), setB: (e) => dat({ b: e.target.value }, 'cho'),
    setQ: (e) => dat({ tuKhoa: e.target.value }, 'cho'), swap: () => dat({ a: s.b, b: s.a }, 'ngay'),
    // 0 = "Tất cả": không giới hạn số bước
    kOpts: [1, 2, 3, 4, 5, 6, 0].map((k) => ({ label: k ? k + ' bước' : 'Tất cả', on: k === s.k ? 'true' : 'false', pick: () => dat({ k }, 'ngay'), bg: k === s.k ? '#2F6FED' : '#FFFFFF', fg: k === s.k ? '#FFFFFF' : '#1E2430', bd: k === s.k ? '#2F6FED' : '#CBD3DE' })),
    fSrc: {}, fA: {}, fB: {}, lh: { ok: false, err: false }, dd: { ok: false, err: false, showGraph: false }, nh: { groups: [], sel: { members: [] } }, tk: { rows: [], sorts: [] }, dt: { rows: [] },
    hn: xayHieuNang(kq.hieu_nang), nhom: xayNhom(kq.thong_tin) };
  if (!coDL) return base;

  const acc = dl.tai_khoan, accSet = new Set(acc), pos = dl.vi_tri;
  // Gợi ý tài khoản: xếp theo số giao dịch liên quan (gửi + nhận), nhiều nhất trước; bằng nhau thì theo mã
  const soGd = dl.so_gd_tk || {};
  const accGoiY = [...acc].sort((x, y) => (soGd[y] || 0) - (soGd[x] || 0) || (x < y ? -1 : 1));
  const ngoaiKhoang = new Set((coDL && dl.tk_ngoai_khoang) || []);  // có trong tệp nhưng không có giao dịch trong khoảng ngày đang xét
  const field = (raw, set) => {
    const v = (raw || '').trim().toUpperCase(), ok = accSet.has(v);
    const pool = v ? accGoiY.filter((x) => x.includes(v) && x !== v) : accGoiY;
    return { typed: !!raw, ok, hasSug: !ok && pool.length > 0, sugLabel: v ? 'Có phải:' : 'Chọn nhanh · ' + pool.length + ' tài khoản, xếp theo số giao dịch liên quan (nhiều nhất trước) · kéo ngang để xem thêm',
      sug: pool.map((id) => ({ id, n: (soGd[id] || 0) + ' GD', aria: id + ', ' + (soGd[id] || 0) + ' giao dịch liên quan', pick: () => set(id) })),
      status: !v ? 'Chưa chọn tài khoản' : ok ? '✓ Có trong dữ liệu' : (ngoaiKhoang.has(v.toUpperCase()) ? 'Không có giao dịch trong khoảng thời gian đang xét' : pool.length ? 'Chưa khớp mã nào, chọn một gợi ý bên dưới' : 'Không tìm thấy tài khoản này trong dữ liệu'),
      stColor: !v ? '#5A6475' : ok ? '#1F7A45' : '#B42318' };
  };
  const view = (ids, nodeTone, edgeTone) => {
    const keep = new Set(ids);
    return { nodes: acc.filter((id) => keep.has(id)).map((id) => ({ id, x: pos[id][0], y: pos[id][1], tone: nodeTone(id) })),
      edges: dl.canh.filter(([a, b]) => keep.has(a) && keep.has(b)).map(([a, b, count]) => ({ a, b, count, tone: edgeTone(a, b) })) };
  };
  const soGdCap = new Map(dl.canh.map(([a, b, c]) => [a + '|' + b, c]));
  // Sơ đồ chỉ vẽ đúng kết quả giải thuật: các tài khoản và các bước đi mà BFS/DFS tạo ra
  const veKetQua = (nodes, edges) => ({ nodes, edges: edges.map(([a, b, tone]) => ({ a, b, count: soGdCap.get(a + '|' + b) || 1, tone })) });
  // Hai cách xem: 'thuattoan' = chỉ bước đi của BFS/DFS; 'daydu' = thêm mọi giao dịch có thật giữa các tài khoản mà thuật toán đã tìm ra (màu xám)
  const full = s.cheDo !== 'thuattoan';
  const cheDoTabs = [['daydu', 'Bức tranh đầy đủ'], ['thuattoan', 'Chỉ bước đi của thuật toán']].map(([id, label]) => { const on = s.cheDo === id;
    return { label, on: on ? 'true' : 'false', pick: () => dat({ cheDo: id }), bg: on ? '#FFFFFF' : 'transparent', fg: on ? '#1E2430' : '#4A5465', sh: on ? '0 1px 3px rgba(20, 30, 50, 0.12)' : 'none' }; });
  // thêm các giao dịch còn lại giữa những tài khoản đang vẽ (thuật toán không cần đi qua nhưng là giao dịch thật)
  const themGiaoDichKhac = (ids, edges) => {
    if (!full) return edges;
    const keep = new Set(ids), da = new Set(edges.map(([a, b]) => a + '|' + b));
    return [...edges, ...dl.canh.filter(([a, b]) => keep.has(a) && keep.has(b) && !da.has(a + '|' + b)).map(([a, b]) => [a, b, 'base'])];
  };
  const soCanhKhac = (ids, edges) => themGiaoDichKhac(ids, edges).length - edges.length;
  base.cheDoTabs = cheDoTabs; base.full = full; base.kg = kg;
  // Thời gian giao dịch: bỏ qua (quan hệ chuyển tiền) hoặc xét thứ tự thời gian (BFS chỉ đi tiếp bằng giao dịch xảy ra sau lúc tiền tới)
  const theoTg = !!s.theoTg;
  base.tgTabs = [[false, 'Bỏ qua thời gian'], [true, 'Theo thứ tự thời gian']].map(([v, label]) => { const on = theoTg === v;
    return { label, on: on ? 'true' : 'false', pick: () => dat({ theoTg: v }, 'ngay'), bg: on ? '#FFFFFF' : 'transparent', fg: on ? '#1E2430' : '#4A5465', sh: on ? '0 1px 3px rgba(20, 30, 50, 0.12)' : 'none' }; });
  base.tgGhiChu = theoTg ? 'Chỉ đi tiếp một chặng khi có giao dịch xảy ra sau lúc tiền tới tài khoản gửi, tức là đường tiền có thể đã thật sự đi.'
    : 'Xem mọi quan hệ chuyển tiền, không quan tâm giao dịch nào xảy ra trước.';
  const ngayGio = (t) => String(t || '').slice(0, 16);
  const nhomDs = (kq.nhom && kq.nhom.nhom) || [];
  const nhomCua = (id) => nhomDs.find((x) => x.tai_khoan.includes(id));

  // ---- Tài khoản liên quan (kết quả thuat_toan.tim_lien_he)
  // Lịch sử tra cứu: mỗi lần chuyển sang tài khoản khác thì nhớ tài khoản đang xem để quay lại được
  const sangTk = (id, them = {}) => {
    const cu = (s.src || '').trim().toUpperCase();
    if (accSet.has(cu) && cu !== id) { G.lsTk = G.lsTk.filter((x) => x !== id); G.lsTk.push(cu); if (G.lsTk.length > 8) G.lsTk.shift(); }
    dat({ src: id, ...them }, 'ngay');
  };
  base.fSrc = field(s.src, (id) => sangTk(id));
  const lh = kq.lien_he;
  if (lh && lh.ok) {
    const steps = [];
    for (let d = 1; d <= (lh.k || lh.xa_nhat); d++) {
      const rows = lh.lien_he.filter((x) => x.so_buoc === d).map((x) => ({ tk: x.tai_khoan,
        // mỗi ô: đường tiền đã đi đầy đủ (gốc → … → tài khoản này) và số tiền ở chặng cuối, giống nhau cho mọi bước
        path: x.duong_di.join(' → ') + (lh.theo_thoi_gian && x.tien_toi_luc ? ' · tiền tới lúc ' + ngayGio(x.tien_toi_luc) : ''), tien: x.so_gd_chang_cuoi + ' GD · ' + money(x.tien_chang_cuoi),
        pick: () => sangTk(x.tai_khoan) }));
      if (rows.length) steps.push({ d, title: d === 1 ? 'Bước 1 · nhận trực tiếp (' + rows.length + ')' : 'Bước ' + d + ' · qua ' + (d - 1) + ' trung gian (' + rows.length + ')', rows });
    }
    const n = lh.lien_he.length;
    // k = null nghĩa là không giới hạn: nói rõ tài khoản xa nhất cách bao nhiêu bước
    const phamVi = lh.k ? 'trong tối đa ' + lh.k + ' bước' : 'khi xét mọi bước (xa nhất ' + lh.xa_nhat + ' bước)';
    base.lh = { ok: true, err: false, src: lh.goc, empty: !n, steps,
      sentence: n ? (lh.theo_thoi_gian ? 'Xét đúng thứ tự thời gian, tiền từ ' + lh.goc + ' có thể đã tới ' + n + ' tài khoản ' + phamVi + '.'
          : lh.goc + ' có quan hệ chuyển tiền tới ' + n + ' tài khoản (trực tiếp hoặc qua trung gian) ' + phamVi + '.') : lh.goc + ' chưa chuyển tiền đến tài khoản nào.',
      log: lh.nhat_ky.map((l, i) => ({ i: i + 1, u: l.lay_ra, d: l.muc, add: l.them_vao.join(', ') || '—' })),
      g: (() => {
        // cột thứ d = các tài khoản cách gốc d bước (đúng các lớp BFS), xếp theo thứ tự tài khoản cha để mũi tên ít cắt nhau
        const lop = [[lh.goc]], hang = { [lh.goc]: 0 };
        for (let d = 1; d <= (lh.k || lh.xa_nhat); d++) {
          const ds = lh.lien_he.filter((x) => x.so_buoc === d)
            .sort((p, q) => (hang[p.duong_di[d - 1]] - hang[q.duong_di[d - 1]]) || (p.tai_khoan < q.tai_khoan ? -1 : 1)).map((x) => x.tai_khoan);
          if (!ds.length) break;
          ds.forEach((id, i) => { hang[id] = i; }); lop.push(ds);
        }
        const cao = Math.max(...lop.map((l) => l.length));
        const nodes = lop.flatMap((l, d) => l.map((id, i) => ({ id, x: d, y: (i - (l.length - 1) / 2) * Math.max(1, 3 / Math.max(cao, 1)), tone: d === 0 ? 'sel' : 'hi' })));
        return veKetQua(nodes, themGiaoDichKhac(lop.flat(), lh.canh_cay.map(([a, b]) => [a, b, 'hi'])));
      })(),
      ghiChu: (() => {
        const ids = [lh.goc, ...lh.lien_he.map((x) => x.tai_khoan)], cay = lh.canh_cay.map(([a, b]) => [a, b, 'hi']);
        const boTg = lh.theo_thoi_gian && lh.bi_loai && lh.bi_loai.length ? ' Bỏ qua thời gian thì còn ' + lh.bi_loai.length + ' tài khoản nữa (' + lh.bi_loai.join(', ') + '), nhưng giao dịch dẫn tới chúng không nối tiếp nhau theo thời gian.' : '';
        if (!full) return 'Chỉ vẽ cây BFS: mỗi tài khoản có đúng một mũi tên đi vào, là giao dịch đưa BFS tới nó lần đầu (đường ít chặng nhất).' + boTg;
        const keep = new Set(ids), nguon = {};
        dl.canh.forEach(([a, b]) => { if (keep.has(a) && keep.has(b) && b !== lh.goc) (nguon[b] = nguon[b] || []).push(a); });
        const hoiTu = Object.keys(nguon).filter((t) => nguon[t].length > 1).sort().map((t) => t + ' (từ ' + nguon[t].sort().join(', ') + ')');
        const m = soCanhKhac(ids, cay);
        // đếm theo mũi tên (một mũi tên = một cặp gửi → nhận, có thể gồm nhiều giao dịch)
        const lyDo = lh.theo_thoi_gian ? 'giao dịch đó xảy ra trước lúc tiền tới, hoặc tài khoản ở đầu mũi tên đã có đường khác tới rồi' : 'tài khoản ở đầu mũi tên đã được tìm ra trước đó rồi';
        return (m ? 'BFS tìm ra ' + n + ' tài khoản bằng ' + cay.length + ' mũi tên cam. Còn ' + m + ' mũi tên xám cũng là giao dịch thật, nhưng BFS không đi theo vì ' + lyDo + '.' : 'Giữa các tài khoản này không có giao dịch nào khác ngoài các mũi tên cam BFS đã đi.')
          + (hoiTu.length ? ' Tài khoản nhận tiền từ nhiều nguồn trong phạm vi: ' + hoiTu.join('; ') + '.' : '') + boTg;
      })(),
      onNode: (id) => sangTk(id) };
    const ls = G.lsTk.filter((x) => accSet.has(x));
    const truoc = ls[ls.length - 1];
    base.lh.hist = { has: ls.length > 0, back: truoc ? 'Quay lại ' + truoc : '',
      goBack: () => { G.lsTk = ls.slice(0, -1); dat({ src: truoc }, 'ngay'); },
      trail: ls.map((id, i) => ({ id, pick: () => { G.lsTk = ls.slice(0, i); dat({ src: id }, 'ngay'); } })), cur: lh.goc };
  }

  // ---- Đường đi A -> B (kết quả thuat_toan.tim_duong_di)
  base.fA = field(s.a, (id) => dat({ a: id }, 'ngay'));
  base.fB = field(s.b, (id) => dat({ b: id }, 'ngay'));
  const dd = kq.duong_di;
  const onB = (id) => dat({ b: id }, 'ngay');
  if (dd && dd.ok) {
    const path = dd.duong_di, timeline = [], on = new Set(path), hop = new Set();
    path.forEach((x, i) => {
      timeline.push({ isNode: true, isHop: false, tk: x, n: i + 1, role: i === 0 ? 'Điểm đầu' : i === path.length - 1 ? 'Điểm cuối' : 'Trung gian', bg: i === 0 || i === path.length - 1 ? '#1D4FC4' : '#C2410C' });
      const c = dd.cac_chang[i];
      if (c) { hop.add(c.gui + '|' + c.nhan); timeline.push({ isNode: false, isHop: true, chang: c.chang, count: c.giao_dich.length, txs: c.giao_dich.map((t) => ({ ma: t.ma, tien: money(t.so_tien), tg: t.thoi_gian })) }); }
    });
    base.dd = { ok: true, err: false, showGraph: true, timeline,
      sentence: dd.theo_thoi_gian ? 'Xét đúng thứ tự thời gian, tiền từ ' + dd.a + ' có thể đã tới ' + dd.b + ' qua ' + (path.length - 1) + ' chặng, gồm ' + dd.so_giao_dich + ' giao dịch.'
        : dd.a + ' nối tới ' + dd.b + ' qua ' + (path.length - 1) + ' chặng, gồm ' + dd.so_giao_dich + ' giao dịch.',
      chuThich: dd.theo_thoi_gian ? 'Mỗi chặng chỉ giữ những giao dịch xảy ra sau lúc tiền tới tài khoản gửi, nên các chặng nối tiếp nhau theo thời gian.'
        : 'Mỗi chặng giữ đủ mọi giao dịch giữa hai tài khoản, không xét thứ tự thời gian. Muốn chỉ giữ đường tiền có thể đã thật sự đi, chọn “Theo thứ tự thời gian”.',
      g: (() => {
        const chang = dd.cac_chang.map((c) => [c.gui, c.nhan, 'hi']);
        const nodes = path.map((id, i) => ({ id, x: i, y: 0, tone: i === 0 || i === path.length - 1 ? 'sel' : 'hi' }));
        if (!full) return veKetQua(nodes, chang);
        // bức tranh đầy đủ: thêm các tài khoản nằm trên tuyến khác từ A tới B (cột = số bước tính từ A), xếp xen kẽ trên/dưới tuyến chính
        const dem = {};
        (dd.moi_tuyen || []).filter((id) => !on.has(id)).forEach((id) => {
          const x = dd.buoc_tu_a[id], j = dem[x] = (dem[x] || 0) + 1;
          nodes.push({ id, x, y: (j % 2 ? 1 : -1) * Math.ceil(j / 2), tone: 'base' });
        });
        return veKetQua(nodes, themGiaoDichKhac(nodes.map((n) => n.id), chang));
      })(),
      ghiChu: (() => {
        const khac = (dd.moi_tuyen || []).filter((id) => !on.has(id));
        if (!full) return 'Chỉ vẽ đường ít chặng nhất mà BFS tìm được.';
        if (dd.theo_thoi_gian) return 'Đang xét thứ tự thời gian: sơ đồ chỉ hiện tuyến ít chặng nhất có các giao dịch nối tiếp nhau theo thời gian.';
        return khac.length ? 'Ngoài đường ít chặng nhất (màu cam), ' + dd.a + ' còn nối tới ' + dd.b + ' qua ' + khac.length + ' tài khoản khác: ' + khac.join(', ') + '. Danh sách này có được nhờ hai lần BFS: xuôi từ ' + dd.a + ' và ngược từ ' + dd.b + ', tính cả tuyến có đoạn đi vòng.'
          : 'Không có tuyến nào đi qua tài khoản khác: ' + dd.a + ' chỉ nối tới ' + dd.b + ' qua các tài khoản trên đường này.';
      })(), onNode: onB };
  } else if (dd && !dd.ma_loi && dd.a && dd.b) {
    const msg = dd.thong_bao + (dd.co_duong_nguoc ? ' Lưu ý: có đường theo chiều ngược lại, từ ' + dd.b + ' đến ' + dd.a + '.' : '');
    const show = false;  // không có đường thì không có kết quả BFS để vẽ
    base.dd = { ok: false, err: true, msg, bg: '#F5F7FA', bd: '#E3E8EF', fg: '#1E2430', showGraph: show,
      g: show ? view([...new Set([...nhomCua(dd.a).tai_khoan, ...nhomCua(dd.b).tai_khoan])], (id) => id === dd.a || id === dd.b ? 'sel' : 'dim', () => 'dim') : null, onNode: onB };
  }

  // ---- Nhóm tài khoản (kết quả thuat_toan.nhom_lien_ket — DFS)
  if (nhomDs.length) {
    const gi = Math.max(0, Math.min(s.grp, nhomDs.length - 1)), sel = nhomDs[gi], maxN = nhomDs[0].tai_khoan.length;
    base.nh = { groups: nhomDs.map((x, i) => ({ name: x.ten, n: x.tai_khoan.length, tx: x.so_giao_dich, pct: Math.round(x.tai_khoan.length / maxN * 100), on: i === gi ? 'true' : 'false',
        pick: () => dat({ grp: i }), bg: i === gi ? '#F3F7FF' : '#FFFFFF', bd: i === gi ? '#2F6FED' : '#E3E8EF', bar: i === gi ? '#2F6FED' : '#9DB8F2' })),
      sel: { name: sel.ten.toLowerCase(), members: sel.tai_khoan.map((id) => ({ id, pick: () => sangTk(id, { screen: 'lienhe' }) })), order: sel.thu_tu_dfs.join(' → ') },
      g: (() => {
        const thuTu = new Map(sel.thu_tu_dfs.map((id, i) => [id, i + 1]));
        // vẽ cây DFS: cột = độ sâu (DFS đi sâu sang phải), mỗi nhánh rẽ ra một hàng mới
        const con = {}; sel.canh_dfs.forEach(([a, b]) => { (con[a] = con[a] || []).push(b); });
        const X = {}, Y = {}; let hangLa = 0;
        const dat_vi_tri = (u, sau) => {
          X[u] = sau;
          const cs = con[u] || [];
          if (!cs.length) { Y[u] = hangLa++; return; }
          cs.forEach((c) => dat_vi_tri(c, sau + 1));
          Y[u] = (Y[cs[0]] + Y[cs[cs.length - 1]]) / 2;
        };
        dat_vi_tri(sel.thu_tu_dfs[0], 0);
        const nodes = sel.thu_tu_dfs.map((id) => ({ id, x: X[id], y: Y[id] * 1.3, tone: thuTu.get(id) === 1 ? 'sel' : 'base', badge: thuTu.get(id) }));
        // DFS không xét chiều; mũi tên vẽ theo chiều tiền thật của giao dịch nối hai tài khoản đó
        return veKetQua(nodes, themGiaoDichKhac(sel.tai_khoan, sel.canh_dfs.map(([a, b]) => soGdCap.has(a + '|' + b) ? [a, b, 'dfs'] : [b, a, 'dfs'])));
      })(),
      ghiChu: (() => {
        const n = sel.tai_khoan.length, m = soCanhKhac(sel.tai_khoan, sel.canh_dfs.map(([a, b]) => soGdCap.has(a + '|' + b) ? [a, b] : [b, a]));
        if (!full) return 'Chỉ vẽ cây DFS: ' + (n - 1) + ' bước đi là đủ để nối cả ' + n + ' tài khoản thành một nhóm.';
        return 'DFS chỉ cần ' + (n - 1) + ' bước đi (mũi tên xanh) để gom đủ ' + n + ' tài khoản' + (m ? '; ' + m + ' mũi tên xám cũng là giao dịch thật, nhưng hai tài khoản ở hai đầu đã được gom vào nhóm rồi nên DFS không đi theo nữa.' : '; nhóm này không có giao dịch nào khác.');
      })(),
      onNode: (id) => sangTk(id, { screen: 'lienhe' }) };
  }

  // ---- Thống kê (kết quả thuat_toan.thong_ke — đã lọc và sắp xếp ở Python)
  const tk = kq.thong_ke;
  if (tk && tk.ok) {
    const mx = Math.max(1, tk.max_so_gd);
    base.tk = { none: !tk.dong.length, total: money(tk.tong_tien),
      sorts: [['ma', 'Mã tài khoản'], ['nhan', 'Nhận nhiều'], ['gui', 'Gửi nhiều']].map(([id, label]) => ({ label, on: s.sapXep === id ? 'true' : 'false', pick: () => dat({ sapXep: id }, 'ngay'),
        bg: s.sapXep === id ? '#1E2430' : '#FFFFFF', fg: s.sapXep === id ? '#FFFFFF' : '#1E2430', bd: s.sapXep === id ? '#1E2430' : '#CBD3DE' })),
      rows: tk.dong.map((r) => ({ tk: r.tai_khoan, nIn: r.so_gd_nhan, nOut: r.so_gd_gui, sIn: money(r.tien_nhan), sOut: money(r.tien_gui), partners: r.so_doi_tac,
        pIn: Math.round(r.so_gd_nhan / mx * 100), pOut: Math.round(r.so_gd_gui / mx * 100) })) };
  }

  // ---- Sơ đồ mạng lưới + bảng gốc (kết quả thuat_toan.loc_giao_dich)
  const loc = s.loc, bg = kq.bang_goc;
  const rows = bg && bg.ok ? bg.giao_dich : [];
  let label = 'Đang hiện tất cả ' + dl.so_gd + ' giao dịch';
  if (loc && loc.cap) label = 'Đang lọc: ' + loc.cap[0] + ' → ' + loc.cap[1] + ' (' + rows.length + ' giao dịch)';
  else if (loc && loc.tk) label = 'Đang lọc: giao dịch của ' + loc.tk + ' (' + rows.length + ')';
  const fe = loc && loc.cap ? loc.cap : [];
  base.dt = { label, filtered: !!loc, rows: rows.map((t) => ({ ma: t.ma, gui: t.gui, nhan: t.nhan, tien: money(t.so_tien), tg: t.thoi_gian })),
    clear: () => dat({ loc: null }, 'ngay'),
    g: view(acc, (id) => ((loc && loc.tk === id) || fe.includes(id)) ? 'sel' : 'base',
      (a, b) => loc && loc.cap ? (loc.cap[0] === a && loc.cap[1] === b ? 'hi' : 'base') : (loc && loc.tk && (a === loc.tk || b === loc.tk) ? 'hi' : 'base')),
    onNode: (id) => dat({ loc: { tk: id } }, 'ngay'), onEdge: (a, b) => dat({ loc: { cap: [a, b] } }, 'ngay') };
  return base;
}

function xayHieuNang(hn) {
  const dangChay = G.chayHn > ((hn && hn.nonce) || 0);
  const v = { quyMo: '100 / 1.000 / 10.000', co: false, chay: () => { if (!dangChay) { G.chayHn = Date.now(); guiYeuCau(); } },
    btn: dangChay ? 'Đang chạy thực nghiệm…' : (hn ? 'Chạy lại thực nghiệm' : 'Chạy thực nghiệm'), btnBg: dangChay ? '#7FA3EE' : '#2F6FED' };
  if (!hn || !hn.bang) return v;
  const b = hn.bang;
  const CAP = [
    ['Tìm tài khoản liên quan (BFS)', 'Quét danh sách cạnh', 'O(V·E)', 'bfs_quet_canh_s', 'Danh sách kề (dict + list)', 'O(V + E)', 'bfs_danh_sach_ke_s'],
    ['Phát hiện mã giao dịch trùng', 'Kiểm tra trong list', 'O(n²)', 'trung_list_s', 'Kiểm tra trong set', 'O(n) TB', 'trung_set_s'],
    ['Thống kê nhận / gửi', 'Quét lại cho từng tài khoản', 'O(V·E)', 'thong_ke_quet_lap_s', 'Dict cộng dồn một lượt', 'O(E)', 'thong_ke_dict_s']
  ];
  const dong = [];
  const nhanh = [];
  CAP.forEach(([tt, c1, o1, k1, c2, o2, k2]) => {
    dong.push({ thaoTac: tt, cach: c1, bigO: o1, gt: b.map((d) => ms(d[k1])), mau: '#C2410C', dam: 400 });
    dong.push({ thaoTac: '', cach: c2, bigO: o2, gt: b.map((d) => ms(d[k2])), mau: '#2F6FED', dam: 700 });
    const cuoi = b[b.length - 1];
    if (cuoi[k1] && cuoi[k2]) nhanh.push(tt + ': nhanh hơn ×' + Math.round(cuoi[k1] / cuoi[k2]).toLocaleString('vi-VN') + ' ở n = ' + cuoi.n.toLocaleString('vi-VN'));
  });
  const cung = b.every((d) => d.cung_ket_qua);
  return { ...v, co: true, cot: b.map((d) => 'n = ' + d.n.toLocaleString('vi-VN')), dong, nhanh,
    cung: cung ? '✓ Hai phương án cho cùng kết quả ở mọi quy mô' : '✗ Có quy mô cho kết quả khác nhau', cungMau: cung ? '#1F7A45' : '#B42318' };
}

function xayNhom(tt) {
  tt = tt || {};
  return { ten: tt.ten_nhom || '', deTai: tt.de_tai || '', viecChung: tt.viec_chung || '', thanhVien: tt.thanh_vien || [], lienKet: tt.lien_ket || [], ai: tt.khai_bao_ai || [] };
}

// ---- Vẽ lại (giữ con trỏ trong ô nhập và mục đang mở)
function ve() {
  const root = G.root;
  if (!root) return;
  const host = root.getRootNode();
  const act = host.activeElement || document.activeElement;
  const focusId = act && act.id;
  const sel = act && act.tagName === 'INPUT' && typeof act.selectionStart === 'number' ? [act.selectionStart, act.selectionEnd] : null;
  const opened = [...root.querySelectorAll('details')].map((d) => d.open);
  const frag = document.createDocumentFragment();
  renderChildren(TPL.main, [xayView()], frag, false);
  root.replaceChildren(frag);
  const ds = [...root.querySelectorAll('details')];
  if (ds.length === opened.length) ds.forEach((d, i) => { d.open = opened[i]; });
  if (focusId) {
    const el = root.querySelector('#' + focusId);
    if (el) { el.focus(); if (sel && el.setSelectionRange) { try { el.setSelectionRange(sel[0], sel[1]); } catch (e) { /* bỏ qua */ } } }
  }
}

export default function (component) {
  const { data, setStateValue, parentElement } = component;
  G.setStateValue = setStateValue;
  if (!document.getElementById('font-be-vietnam')) {
    const l = document.createElement('link');
    l.id = 'font-be-vietnam'; l.rel = 'stylesheet';
    l.href = 'https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap';
    document.head.appendChild(l);
  }
  let root = parentElement.querySelector('#goc');
  if (!root) { root = document.createElement('div'); root.id = 'goc'; parentElement.appendChild(root); }
  G.root = root;
  G.kq = data || {};
  // Tệp mẫu để tải về (nội dung do Python đọc từ du_lieu_mau/)
  const xlsxBlob = (b64) => { const bin = atob(b64), u8 = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    return URL.createObjectURL(new Blob([u8], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })); };
  const kh = G.kq.khung || {};
  if (!G.khungUrl.csv && kh.csv) G.khungUrl.csv = URL.createObjectURL(new Blob([kh.csv], { type: 'text/csv;charset=utf-8' }));
  if (!G.khungUrl.xlsx && kh.xlsx) G.khungUrl.xlsx = xlsxBlob(kh.xlsx);
  const mau = G.kq.mau_tep || {};
  for (const k in mau) {
    if (!G.csvUrl[k] && mau[k].csv != null) G.csvUrl[k] = URL.createObjectURL(new Blob([mau[k].csv], { type: 'text/csv;charset=utf-8' }));
    if (!G.xlsxUrl[k] && mau[k].xlsx) G.xlsxUrl[k] = xlsxBlob(mau[k].xlsx);
  }
  // Python vừa nạp dữ liệu mới -> đặt lại các ô nhập về gợi ý mặc định
  const dl = G.kq.dat_lai;
  if (dl && dl.nonce !== G.datLai) {
    G.datLai = dl.nonce;
    Object.assign(G.ui, { src: dl.goc, a: dl.a, b: dl.b, grp: 0, loc: null, tuKhoa: '', tuNgay: '', denNgay: '' });
    G.lsTk = [];
  }
  ve();
}
