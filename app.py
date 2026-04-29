import threading
import time
from datetime import date

import mysql.connector
import pandas as pd
import streamlit as st

# =========================
# CẤU HÌNH MYSQL
# =========================
MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "HocSQL2026@",  
}

DATABASES = {
    "HN": "db_hn",
    "DN": "db_dn",
    "HCM": "db_hcm",
    "CENTER": "db_center",
}

SITE_LABELS = {
    "HN": "Site Hà Nội",
    "DN": "Site Đà Nẵng",
    "HCM": "Site TP.HCM",
    "CENTER": "Site Trung tâm",
}

LOCAL_TABLES = ["SinhVien", "GiangVien", "PhongHoc", "LopHocPhan", "DangKy", "CoSo_copy", "HocPhan_copy", "NhatKyThaoTac"]
CENTER_TABLES = ["CoSo_primary", "HocPhan_primary", "vw_thong_ke_dang_ky_theo_co_so", "vw_ty_le_lap_day_toan_he_thong", "vw_ket_qua_dang_ky_toan_he_thong", "vw_nhat_ky_toan_he_thong"]


def get_connection(site: str):
    return mysql.connector.connect(
        host=MYSQL_CONFIG["host"],
        user=MYSQL_CONFIG["user"],
        password=MYSQL_CONFIG["password"],
        database=DATABASES[site],
        autocommit=False,
    )


def query(site: str, sql: str, params=None) -> pd.DataFrame:
    conn = get_connection(site)
    try:
        return pd.read_sql(sql, conn, params=params)
    finally:
        conn.close()


def friendly_db_error(e: Exception) -> str:
    """Chuyển lỗi MySQL kỹ thuật thành thông báo dễ hiểu trên giao diện."""
    if isinstance(e, mysql.connector.IntegrityError):
        if getattr(e, "errno", None) == 1062:
            return "Mã đã tồn tại, không thể thêm trùng khóa chính."
        if getattr(e, "errno", None) == 1452:
            return "Dữ liệu tham chiếu không tồn tại, vui lòng kiểm tra mã liên quan."
        if getattr(e, "errno", None) == 1048:
            return "Có trường bắt buộc đang bị bỏ trống."
        return f"Lỗi ràng buộc dữ liệu: {e}"
    if isinstance(e, mysql.connector.ProgrammingError):
        return f"Lỗi câu lệnh SQL hoặc tên bảng/cột: {e}"
    if isinstance(e, mysql.connector.Error):
        return f"Lỗi MySQL: {e}"
    return f"Lỗi thao tác dữ liệu: {e}"


def execute(site: str, sql: str, params=None):
    conn = get_connection(site)
    cur = conn.cursor()
    try:
        cur.execute(sql, params or ())
        conn.commit()
        return True, "Thao tác thành công."
    except Exception as e:
        conn.rollback()
        return False, friendly_db_error(e)
    finally:
        cur.close()
        conn.close()


def execute_or_notice(site: str, sql: str, params=None, success_message: str = "Thao tác thành công.", notice_key: str = "global") -> bool:
    ok, msg = execute(site, sql, params)
    set_notice(notice_key, success_message if ok else msg, "success" if ok else "error")
    return ok


def sync_query_params(**kwargs):
    """Đồng bộ tab/menu lên URL nhưng không gây rerun thừa.
    Nếu set query_params liên tục, Streamlit có thể rerun ngay sau khi flash được tạo,
    làm thông báo thành công/thất bại bị mất hoặc khó nhìn thấy.
    """
    for key, value in kwargs.items():
        if value is None:
            continue
        value = str(value)
        if st.query_params.get(key) != value:
            st.query_params[key] = value


def init_state_from_query_param(key: str, options):
    value = st.query_params.get(key)
    if value in options and key not in st.session_state:
        st.session_state[key] = value


def set_notice(key: str, message: str, level: str = "success"):
    st.session_state[f"notice_message_{key}"] = message
    st.session_state[f"notice_level_{key}"] = level


def show_notice(key: str):
    message = st.session_state.pop(f"notice_message_{key}", None)
    level = st.session_state.pop(f"notice_level_{key}", "success")

    if not message:
        return

    if level == "success":
        st.success(message)
    elif level == "error":
        st.error(message)
    elif level == "warning":
        st.warning(message)
    else:
        st.info(message)


def log_action(site, hanh_dong, ma_sv, ma_lhp, ket_qua, ghi_chu):
    conn = get_connection(site)
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO NhatKyThaoTac(ThoiGian, HanhDong, MaSV, MaLHP, KetQua, GhiChu)
            VALUES (NOW(), %s, %s, %s, %s, %s)
            """,
            (hanh_dong, ma_sv, ma_lhp, ket_qua, ghi_chu),
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()


def register_course(site, ma_sv, ma_lhp, delay=0):
    conn = get_connection(site)
    cur = conn.cursor(dictionary=True)
    try:
        conn.start_transaction()

        cur.execute("SELECT MaSV FROM SinhVien WHERE MaSV = %s", (ma_sv,))
        if cur.fetchone() is None:
            conn.rollback()
            log_action(site, "Đăng ký học phần", ma_sv, ma_lhp, "Thất bại", "Sinh viên không tồn tại")
            return False, "Sinh viên không tồn tại"

        cur.execute(
            """
            SELECT MaLHP, DaDangKy, SiSoToiDa
            FROM LopHocPhan
            WHERE MaLHP = %s
            FOR UPDATE
            """,
            (ma_lhp,),
        )
        lop = cur.fetchone()

        if delay > 0:
            time.sleep(delay)

        if lop is None:
            conn.rollback()
            log_action(site, "Đăng ký học phần", ma_sv, ma_lhp, "Thất bại", "Lớp học phần không tồn tại")
            return False, "Lớp học phần không tồn tại"

        cur.execute("SELECT TrangThai FROM DangKy WHERE MaSV = %s AND MaLHP = %s", (ma_sv, ma_lhp))
        old = cur.fetchone()
        if old and old["TrangThai"] == "Đã đăng ký":
            conn.rollback()
            log_action(site, "Đăng ký học phần", ma_sv, ma_lhp, "Thất bại", "Đăng ký trùng")
            return False, "Sinh viên đã đăng ký lớp này"

        if lop["DaDangKy"] >= lop["SiSoToiDa"]:
            conn.rollback()
            log_action(site, "Đăng ký học phần", ma_sv, ma_lhp, "Thất bại", "Lớp đã đầy, rollback")
            return False, "Lớp đã đầy"

        if old:
            cur.execute(
                """
                UPDATE DangKy
                SET TrangThai = 'Đã đăng ký', ThoiDiemDangKy = NOW()
                WHERE MaSV = %s AND MaLHP = %s
                """,
                (ma_sv, ma_lhp),
            )
        else:
            cur.execute(
                """
                INSERT INTO DangKy(MaSV, MaLHP, ThoiDiemDangKy, TrangThai, DiemQT, DiemCK, DiemTK)
                VALUES (%s, %s, NOW(), 'Đã đăng ký', NULL, NULL, NULL)
                """,
                (ma_sv, ma_lhp),
            )

        cur.execute(
            "UPDATE LopHocPhan SET DaDangKy = DaDangKy + 1 WHERE MaLHP = %s",
            (ma_lhp,),
        )

        cur.execute(
            """
            INSERT INTO NhatKyThaoTac(ThoiGian, HanhDong, MaSV, MaLHP, KetQua, GhiChu)
            VALUES (NOW(), 'Đăng ký học phần', %s, %s, 'Thành công', 'Commit giao dịch')
            """,
            (ma_sv, ma_lhp),
        )

        conn.commit()
        return True, "Đăng ký thành công"

    except Exception as e:
        conn.rollback()
        log_action(site, "Đăng ký học phần", ma_sv, ma_lhp, "Lỗi", str(e))
        return False, friendly_db_error(e)
    finally:
        cur.close()
        conn.close()


def cancel_registration(site, ma_sv, ma_lhp):
    conn = get_connection(site)
    cur = conn.cursor(dictionary=True)
    try:
        conn.start_transaction()

        cur.execute(
            """
            SELECT TrangThai
            FROM DangKy
            WHERE MaSV = %s AND MaLHP = %s
            FOR UPDATE
            """,
            (ma_sv, ma_lhp),
        )
        dk = cur.fetchone()

        if dk is None or dk["TrangThai"] != "Đã đăng ký":
            conn.rollback()
            log_action(site, "Hủy đăng ký học phần", ma_sv, ma_lhp, "Thất bại", "Không có đăng ký hợp lệ để hủy")
            return False, "Không có đăng ký hợp lệ để hủy"

        cur.execute(
            """
            UPDATE DangKy
            SET TrangThai = 'Đã hủy'
            WHERE MaSV = %s AND MaLHP = %s
            """,
            (ma_sv, ma_lhp),
        )

        cur.execute(
            """
            UPDATE LopHocPhan
            SET DaDangKy = CASE WHEN DaDangKy > 0 THEN DaDangKy - 1 ELSE 0 END
            WHERE MaLHP = %s
            """,
            (ma_lhp,),
        )

        cur.execute(
            """
            INSERT INTO NhatKyThaoTac(ThoiGian, HanhDong, MaSV, MaLHP, KetQua, GhiChu)
            VALUES (NOW(), 'Hủy đăng ký học phần', %s, %s, 'Thành công', 'Commit giao dịch')
            """,
            (ma_sv, ma_lhp),
        )

        conn.commit()
        return True, "Hủy đăng ký thành công"

    except Exception as e:
        conn.rollback()
        log_action(site, "Hủy đăng ký học phần", ma_sv, ma_lhp, "Lỗi", str(e))
        return False, friendly_db_error(e)
    finally:
        cur.close()
        conn.close()


# =========================
# GIAO DIỆN
# =========================
MENU_OPTIONS = [
    "Quản lý dữ liệu theo site",
    "Nghiệp vụ đăng ký",
    "Truy vấn phân tán",
    "Kiểm thử & xử lý ngoại lệ",
    "Nhật ký thao tác",
]
BUSINESS_TAB_OPTIONS = ["Đăng ký học phần", "Hủy đăng ký học phần", "Tra cứu kết quả đăng ký"]
QUERY_OPTIONS = [
    "1. Thống kê số lượt đăng ký theo cơ sở",
    "2. Học phần có nhiều lượt đăng ký nhất toàn trường",
    "3. Số sinh viên đăng ký theo từng học phần",
    "4. Tỷ lệ lấp đầy lớp học phần toàn hệ thống",
    "5. Thống kê số lớp mở theo khoa phụ trách",
]
TEST_OPTIONS = [
    "Demo lớp đầy",
    "Demo đăng ký trùng",
    "Demo đồng thời: 2 sinh viên cùng đăng ký 1 lớp còn 1 chỗ",
    
]

st.set_page_config(page_title="Demo CSDL phân tán", layout="wide")

init_state_from_query_param("main_menu", MENU_OPTIONS)
init_state_from_query_param("business_tab", BUSINESS_TAB_OPTIONS)
init_state_from_query_param("dist_query", QUERY_OPTIONS)
init_state_from_query_param("test_scenario", TEST_OPTIONS)
init_state_from_query_param("manage_site", ["HN", "DN", "HCM", "CENTER"])

st.title("Demo CSDL phân tán - Hệ thống đăng ký học phần nhiều cơ sở")

menu = st.sidebar.radio(
    "Chọn chức năng",
    MENU_OPTIONS,
    key="main_menu",
)
sync_query_params(main_menu=menu)

# Hiển thị thông báo sau khi đã đồng bộ query params để tránh bị mất do rerun.


# =========================
# 1. QUẢN LÝ DỮ LIỆU
# =========================
if menu == "Quản lý dữ liệu theo site":
    st.header("Quản lý dữ liệu theo site")

    site = st.selectbox("Chọn site", ["HN", "DN", "HCM", "CENTER"], format_func=lambda x: SITE_LABELS[x], key="manage_site")
    tables = CENTER_TABLES if site == "CENTER" else LOCAL_TABLES
    init_state_from_query_param("manage_table", tables)
    if st.session_state.get("manage_table") not in tables:
        st.session_state["manage_table"] = tables[0]
    table = st.selectbox("Chọn bảng", tables, key="manage_table")
    sync_query_params(main_menu=menu, manage_site=site, manage_table=table)

    col_title, col_refresh = st.columns([5, 1])
    with col_title:
        st.subheader(f"Dữ liệu bảng {table} tại {SITE_LABELS[site]}")
    with col_refresh:
        if st.button("Tải lại", key="refresh_manage"):
            st.rerun()
    st.dataframe(query(site, f"SELECT * FROM {table}"), use_container_width=True)

    st.divider()
    st.subheader("Thêm dữ liệu nhanh")
    show_notice("manage_add")

    if site == "CENTER" and table == "CoSo_primary":
        with st.form("add_coso"):
            ma = st.text_input("MaCoSo")
            ten = st.text_input("TenCoSo")
            diachi = st.text_input("DiaChi")
            sdt = st.text_input("SoDienThoai")
            ok = st.form_submit_button("Thêm cơ sở")
        if ok:
            execute_or_notice("CENTER", "INSERT INTO CoSo_primary VALUES (%s,%s,%s,%s)", (ma, ten, diachi, sdt), "Đã thêm cơ sở vào site trung tâm.", "manage_add")
            st.rerun()

    elif site == "CENTER" and table == "HocPhan_primary":
        with st.form("add_hp"):
            ma = st.text_input("MaHP")
            ten = st.text_input("TenHP")
            stc = st.number_input("SoTinChi", min_value=1, value=3)
            khoa = st.text_input("KhoaPhuTrach")
            tienq = st.text_input("MaHPTienQuyet", value="")
            ok = st.form_submit_button("Thêm học phần")
        if ok:
            execute_or_notice("CENTER", "INSERT INTO HocPhan_primary VALUES (%s,%s,%s,%s,%s)", (ma, ten, stc, khoa, tienq or None), "Đã thêm học phần vào site trung tâm.", "manage_add")
            st.rerun()

    elif site != "CENTER" and table == "SinhVien":
        with st.form("add_sv"):
            ma = st.text_input("MaSV")
            ten = st.text_input("HoTen")
            ns = st.date_input("NgaySinh", value=date(2004, 1, 1))
            email = st.text_input("Email")
            khoa = st.text_input("Khoa", value="CNTT")
            ok = st.form_submit_button("Thêm sinh viên")
        if ok:
            execute_or_notice(site, "INSERT INTO SinhVien VALUES (%s,%s,%s,%s,%s,%s)", (ma, ten, ns, email, khoa, site), "Đã thêm sinh viên.", "manage_add")
            st.rerun()

    elif site != "CENTER" and table == "GiangVien":
        with st.form("add_gv"):
            ma = st.text_input("MaGV")
            ten = st.text_input("HoTen")
            hocvi = st.text_input("HocVi")
            email = st.text_input("Email")
            ok = st.form_submit_button("Thêm giảng viên")
        if ok:
            execute_or_notice(site, "INSERT INTO GiangVien VALUES (%s,%s,%s,%s,%s)", (ma, ten, hocvi, email, site), "Đã thêm giảng viên.", "manage_add")
            st.rerun()

    elif site != "CENTER" and table == "PhongHoc":
        with st.form("add_ph"):
            ma = st.text_input("MaPhong")
            ten = st.text_input("TenPhong")
            succhua = st.number_input("SucChua", min_value=1, value=40)
            toanha = st.text_input("ToaNha")
            ok = st.form_submit_button("Thêm phòng học")
        if ok:
            execute_or_notice(site, "INSERT INTO PhongHoc VALUES (%s,%s,%s,%s,%s)", (ma, ten, succhua, toanha, site), "Đã thêm phòng học.", "manage_add")
            st.rerun()

    elif site != "CENTER" and table == "LopHocPhan":
        hp_df = query(site, "SELECT MaHP, TenHP FROM HocPhan_copy")
        gv_df = query(site, "SELECT MaGV, HoTen FROM GiangVien")
        ph_df = query(site, "SELECT MaPhong, TenPhong FROM PhongHoc")

        with st.form("add_lhp"):
            ma = st.text_input("MaLHP")
            mahp = st.selectbox("MaHP", hp_df["MaHP"].tolist())
            magv = st.selectbox("MaGV", gv_df["MaGV"].tolist())
            hk = st.number_input("HocKy", min_value=1, max_value=3, value=1)
            nam = st.number_input("NamHoc", min_value=2024, value=2026)
            siso = st.number_input("SiSoToiDa", min_value=1, value=30)
            thu = st.text_input("Thu", value="Thứ 2")
            bd = st.number_input("TietBD", min_value=1, value=1)
            kt = st.number_input("TietKT", min_value=1, value=3)
            maphong = st.selectbox("MaPhong", ph_df["MaPhong"].tolist())
            ok = st.form_submit_button("Thêm lớp học phần")
        if ok:
            execute_or_notice(
                site,
                "INSERT INTO LopHocPhan VALUES (%s,%s,%s,%s,%s,%s,%s,0,%s,%s,%s,%s)",
                (ma, mahp, magv, site, hk, nam, siso, thu, bd, kt, maphong),
                "Đã thêm lớp học phần.",
                "manage_add",
            )
            st.rerun()

    else:
        st.info("Bảng này dùng để xem dữ liệu hoặc được cập nhật qua nghiệp vụ.")

# =========================
# 3. NGHIỆP VỤ ĐĂNG KÝ
# =========================
elif menu == "Nghiệp vụ đăng ký":
    st.header("Nghiệp vụ đăng ký học phần")

    business_tab = st.radio(
        "Chọn nghiệp vụ",
        BUSINESS_TAB_OPTIONS,
        horizontal=True,
        key="business_tab",
    )
    sync_query_params(main_menu=menu, business_tab=business_tab)

    if business_tab == "Đăng ký học phần":
        st.subheader("Đăng ký học phần")

        site = st.selectbox("Chọn cơ sở", ["HN", "DN", "HCM"], key="reg_site")
        sv_df = query(site, "SELECT MaSV, HoTen FROM SinhVien")
        lhp_df = query(site, "SELECT MaLHP, MaHP, SiSoToiDa, DaDangKy FROM LopHocPhan")

        ma_sv = st.selectbox(
            "Chọn sinh viên",
            sv_df["MaSV"].tolist(),
            key=f"reg_sv_{site}",
        )
        ma_lhp = st.selectbox(
            "Chọn lớp học phần",
            lhp_df["MaLHP"].tolist(),
            key=f"reg_lhp_{site}",
        )

        if st.button("Đăng ký", key="reg_btn"):
            ok, msg = register_course(site, ma_sv, ma_lhp)
            set_notice("business_action", msg, "success" if ok else "error")
            st.rerun()
        show_notice("business_action")

        st.write("Tình trạng lớp học phần:")
        st.dataframe(query(site, "SELECT * FROM LopHocPhan"), use_container_width=True)

    elif business_tab == "Hủy đăng ký học phần":
        st.subheader("Hủy đăng ký học phần")

        site = st.selectbox("Chọn cơ sở", ["HN", "DN", "HCM"], key="cancel_site")
        dk_df = query(site, "SELECT MaSV, MaLHP, TrangThai FROM DangKy WHERE TrangThai = 'Đã đăng ký'")
        st.dataframe(dk_df, use_container_width=True)

        if not dk_df.empty:
            pair = st.selectbox(
                "Chọn bản ghi cần hủy",
                [f"{r.MaSV} - {r.MaLHP}" for r in dk_df.itertuples()],
                key=f"cancel_pair_{site}",
            )
            ma_sv, ma_lhp = [x.strip() for x in pair.split("-")]
            if st.button("Hủy đăng ký", key="cancel_btn"):
                ok, msg = cancel_registration(site, ma_sv, ma_lhp)
                set_notice("business_action", msg, "success" if ok else "error")
                st.rerun()
            show_notice("business_action")
        else:
            st.info("Không có bản ghi đang đăng ký để hủy.")

    elif business_tab == "Tra cứu kết quả đăng ký":
        st.subheader("Tra cứu kết quả đăng ký toàn hệ thống")
        st.dataframe(
            query("CENTER", "SELECT * FROM vw_ket_qua_dang_ky_toan_he_thong"),
            use_container_width=True,
        )

# =========================
# 4. TRUY VẤN PHÂN TÁN
# =========================
elif menu == "Truy vấn phân tán":
    st.header("Truy vấn phân tán toàn trường")

    q = st.selectbox(
        "Chọn truy vấn",
        QUERY_OPTIONS,
        key="dist_query",
    )
    sync_query_params(main_menu=menu, dist_query=q)

    if q.startswith("1"):
        st.code("Lấy COUNT từ DangKy tại HN, DN, HCM rồi UNION ALL về trung tâm.", language="text")
        st.dataframe(query("CENTER", "SELECT * FROM vw_thong_ke_dang_ky_theo_co_so"), use_container_width=True)

    elif q.startswith("2"):
        st.code("Mỗi site JOIN DangKy với LopHocPhan, GROUP BY MaHP; trung tâm cộng gộp và lấy MAX.", language="text")
        sql = """
        SELECT hp.MaHP, hp.TenHP, SUM(t.SoLuong) AS TongDangKy
        FROM (
            SELECT lhp.MaHP, COUNT(*) AS SoLuong
            FROM db_hn.DangKy dk JOIN db_hn.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
            WHERE dk.TrangThai = 'Đã đăng ký'
            GROUP BY lhp.MaHP
            UNION ALL
            SELECT lhp.MaHP, COUNT(*)
            FROM db_dn.DangKy dk JOIN db_dn.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
            WHERE dk.TrangThai = 'Đã đăng ký'
            GROUP BY lhp.MaHP
            UNION ALL
            SELECT lhp.MaHP, COUNT(*)
            FROM db_hcm.DangKy dk JOIN db_hcm.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
            WHERE dk.TrangThai = 'Đã đăng ký'
            GROUP BY lhp.MaHP
        ) t
        JOIN db_center.HocPhan_primary hp ON t.MaHP = hp.MaHP
        GROUP BY hp.MaHP, hp.TenHP
        ORDER BY TongDangKy DESC
        LIMIT 1
        """
        st.dataframe(query("CENTER", sql), use_container_width=True)

    elif q.startswith("3"):
        st.code("Tổng hợp cục bộ theo MaHP trước, sau đó cộng gộp tại trung tâm.", language="text")
        sql = """
        SELECT hp.MaHP, hp.TenHP, SUM(t.SoLuong) AS TongSoDangKy
        FROM (
            SELECT lhp.MaHP, COUNT(*) AS SoLuong
            FROM db_hn.DangKy dk JOIN db_hn.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
            WHERE dk.TrangThai = 'Đã đăng ký'
            GROUP BY lhp.MaHP
            UNION ALL
            SELECT lhp.MaHP, COUNT(*)
            FROM db_dn.DangKy dk JOIN db_dn.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
            WHERE dk.TrangThai = 'Đã đăng ký'
            GROUP BY lhp.MaHP
            UNION ALL
            SELECT lhp.MaHP, COUNT(*)
            FROM db_hcm.DangKy dk JOIN db_hcm.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
            WHERE dk.TrangThai = 'Đã đăng ký'
            GROUP BY lhp.MaHP
        ) t
        JOIN db_center.HocPhan_primary hp ON t.MaHP = hp.MaHP
        GROUP BY hp.MaHP, hp.TenHP
        ORDER BY hp.MaHP
        """
        st.dataframe(query("CENTER", sql), use_container_width=True)

    elif q.startswith("4"):
        st.code("Mỗi site tính DaDangKy / SiSoToiDa, trung tâm hợp nhất kết quả.", language="text")
        st.dataframe(query("CENTER", "SELECT * FROM vw_ty_le_lap_day_toan_he_thong"), use_container_width=True)

    elif q.startswith("5"):
        st.code("Mỗi site đếm số lớp theo MaHP, trung tâm JOIN HocPhan để nhóm theo KhoaPhuTrach.", language="text")
        sql = """
        SELECT hp.KhoaPhuTrach, SUM(t.SoLop) AS TongSoLop
        FROM (
            SELECT MaHP, COUNT(*) AS SoLop FROM db_hn.LopHocPhan GROUP BY MaHP
            UNION ALL
            SELECT MaHP, COUNT(*) FROM db_dn.LopHocPhan GROUP BY MaHP
            UNION ALL
            SELECT MaHP, COUNT(*) FROM db_hcm.LopHocPhan GROUP BY MaHP
        ) t
        JOIN db_center.HocPhan_primary hp ON t.MaHP = hp.MaHP
        GROUP BY hp.KhoaPhuTrach
        """
        st.dataframe(query("CENTER", sql), use_container_width=True)

# =========================
# 5. KIỂM THỬ NGOẠI LỆ
# =========================
elif menu == "Kiểm thử & xử lý ngoại lệ":
    st.header("Kiểm thử ngoại lệ và xử lý đồng thời")

    test = st.selectbox(
        "Chọn kịch bản kiểm thử",
        TEST_OPTIONS,
        key="test_scenario",
    )
    sync_query_params(main_menu=menu, test_scenario=test)
    show_notice("test_action")

    if test == "Demo lớp đầy":
        st.write("Thiết lập LHPHN03 đã đầy, sau đó thử đăng ký SVHN04.")
        if st.button("Reset lớp thành đã đầy"):
            ok1, msg1 = execute("HN", "UPDATE LopHocPhan SET SiSoToiDa = 1, DaDangKy = 1 WHERE MaLHP = 'LHPHN03'")
            ok2, msg2 = execute("HN", "DELETE FROM DangKy WHERE MaLHP = 'LHPHN03'")
            ok3, msg3 = execute("HN", "INSERT INTO DangKy VALUES ('SVHN01','LHPHN03',NOW(),'Đã đăng ký',NULL,NULL,NULL)")
            ok = ok1 and ok2 and ok3
            set_notice("test_action", "Đã reset lớp LHPHN03 thành trạng thái đầy." if ok else f"Reset lỗi: {msg1 if not ok1 else msg2 if not ok2 else msg3}", "success" if ok else "error")
            st.rerun()

        if st.button("Thử đăng ký SVHN04 vào lớp đã đầy"):
            ok, msg = register_course("HN", "SVHN04", "LHPHN03")
            set_notice("test_action", msg, "success" if ok else "error")
            st.rerun()

        st.dataframe(query("HN", "SELECT * FROM LopHocPhan WHERE MaLHP = 'LHPHN03'"), use_container_width=True)
        st.dataframe(query("HN", "SELECT * FROM DangKy WHERE MaLHP = 'LHPHN03'"), use_container_width=True)

    elif test == "Demo đăng ký trùng":
        st.write("SVHN01 đã đăng ký LHPHN01 trong dữ liệu mẫu. Thử đăng ký lại để kiểm tra rollback.")
        if st.button("Thử đăng ký trùng SVHN01 - LHPHN01"):
            ok, msg = register_course("HN", "SVHN01", "LHPHN01")
            set_notice("test_action", msg, "success" if ok else "error")
            st.rerun()

        st.dataframe(query("HN", "SELECT * FROM DangKy WHERE MaSV = 'SVHN01'"), use_container_width=True)

    elif test == "Demo đồng thời: 2 sinh viên cùng đăng ký 1 lớp còn 1 chỗ":
        st.write("""
        Mô phỏng 2 giao dịch chạy song song bằng thread Python.
        Mỗi giao dịch mở transaction riêng và khóa dòng lớp học phần bằng SELECT ... FOR UPDATE.
        """)

        if st.button("Reset lớp LHPHN03 còn đúng 1 chỗ"):
            ok1, msg1 = execute("HN", "UPDATE LopHocPhan SET SiSoToiDa = 1, DaDangKy = 0 WHERE MaLHP = 'LHPHN03'")
            ok2, msg2 = execute("HN", "DELETE FROM DangKy WHERE MaLHP = 'LHPHN03'")
            ok3, msg3 = execute("HN", "DELETE FROM NhatKyThaoTac WHERE MaLHP = 'LHPHN03'")
            ok = ok1 and ok2 and ok3
            set_notice("test_action", "Đã reset dữ liệu đồng thời." if ok else f"Reset lỗi: {msg1 if not ok1 else msg2 if not ok2 else msg3}", "success" if ok else "error")
            st.rerun()

        if st.button("Chạy mô phỏng đồng thời"):
            results = []

            def worker(ma_sv, delay):
                ok, msg = register_course("HN", ma_sv, "LHPHN03", delay=delay)
                results.append({"Sinh viên": ma_sv, "Kết quả": "Thành công" if ok else "Thất bại", "Thông báo": msg})

            t1 = threading.Thread(target=worker, args=("SVHN01", 5))
            t2 = threading.Thread(target=worker, args=("SVHN04", 0))

            t1.start()
            time.sleep(0.5)
            t2.start()

            t1.join()
            t2.join()

            st.subheader("Kết quả 2 giao dịch đồng thời")
            st.dataframe(pd.DataFrame(results), use_container_width=True)

        st.subheader("Trạng thái lớp sau kiểm thử")
        st.dataframe(query("HN", "SELECT * FROM LopHocPhan WHERE MaLHP = 'LHPHN03'"), use_container_width=True)

        st.subheader("Danh sách đăng ký của lớp")
        st.dataframe(query("HN", "SELECT * FROM DangKy WHERE MaLHP = 'LHPHN03'"), use_container_width=True)

        st.subheader("Nhật ký thao tác liên quan")
        st.dataframe(query("HN", "SELECT * FROM NhatKyThaoTac WHERE MaLHP = 'LHPHN03' ORDER BY ID DESC"), use_container_width=True)

    

# =========================
# 6. NHẬT KÝ
# =========================
elif menu == "Nhật ký thao tác":
    st.header("Nhật ký thao tác toàn hệ thống")
    st.write("Dùng để minh họa commit, rollback, đăng ký trùng, lớp đầy và xử lý đồng thời.")
    st.dataframe(query("CENTER", "SELECT * FROM vw_nhat_ky_toan_he_thong ORDER BY ThoiGian DESC"), use_container_width=True)
