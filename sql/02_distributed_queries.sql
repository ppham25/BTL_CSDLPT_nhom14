-- Mục đích: chứa riêng 5 truy vấn phân tán theo yêu cầu của thầy.


-- 1. Thống kê số lượt đăng ký học phần theo từng cơ sở
SELECT * FROM db_center.vw_thong_ke_dang_ky_theo_co_so;

-- 2. Tìm học phần có nhiều sinh viên đăng ký nhất toàn trường
SELECT hp.MaHP, hp.TenHP, SUM(t.SoLuong) AS TongDangKy
FROM (
    SELECT lhp.MaHP, COUNT(*) AS SoLuong
    FROM db_hn.DangKy dk
    JOIN db_hn.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
    WHERE dk.TrangThai = 'Đã đăng ký'
    GROUP BY lhp.MaHP

    UNION ALL

    SELECT lhp.MaHP, COUNT(*)
    FROM db_dn.DangKy dk
    JOIN db_dn.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
    WHERE dk.TrangThai = 'Đã đăng ký'
    GROUP BY lhp.MaHP

    UNION ALL

    SELECT lhp.MaHP, COUNT(*)
    FROM db_hcm.DangKy dk
    JOIN db_hcm.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
    WHERE dk.TrangThai = 'Đã đăng ký'
    GROUP BY lhp.MaHP
) t
JOIN db_center.HocPhan_primary hp ON t.MaHP = hp.MaHP
GROUP BY hp.MaHP, hp.TenHP
ORDER BY TongDangKy DESC
LIMIT 1;

-- 3. Thống kê số sinh viên đăng ký theo từng học phần toàn trường
SELECT hp.MaHP, hp.TenHP, SUM(t.SoLuong) AS TongSoDangKy
FROM (
    SELECT lhp.MaHP, COUNT(*) AS SoLuong
    FROM db_hn.DangKy dk
    JOIN db_hn.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
    WHERE dk.TrangThai = 'Đã đăng ký'
    GROUP BY lhp.MaHP

    UNION ALL

    SELECT lhp.MaHP, COUNT(*)
    FROM db_dn.DangKy dk
    JOIN db_dn.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
    WHERE dk.TrangThai = 'Đã đăng ký'
    GROUP BY lhp.MaHP

    UNION ALL

    SELECT lhp.MaHP, COUNT(*)
    FROM db_hcm.DangKy dk
    JOIN db_hcm.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
    WHERE dk.TrangThai = 'Đã đăng ký'
    GROUP BY lhp.MaHP
) t
JOIN db_center.HocPhan_primary hp ON t.MaHP = hp.MaHP
GROUP BY hp.MaHP, hp.TenHP
ORDER BY hp.MaHP;

-- 4. Tỷ lệ lấp đầy của các lớp học phần trên toàn hệ thống
SELECT * FROM db_center.vw_ty_le_lap_day_toan_he_thong;

-- 5. Thống kê số lớp mở theo khoa phụ trách
SELECT hp.KhoaPhuTrach, SUM(t.SoLop) AS TongSoLop
FROM (
    SELECT MaHP, COUNT(*) AS SoLop FROM db_hn.LopHocPhan GROUP BY MaHP
    UNION ALL
    SELECT MaHP, COUNT(*) FROM db_dn.LopHocPhan GROUP BY MaHP
    UNION ALL
    SELECT MaHP, COUNT(*) FROM db_hcm.LopHocPhan GROUP BY MaHP
) t
JOIN db_center.HocPhan_primary hp ON t.MaHP = hp.MaHP
GROUP BY hp.KhoaPhuTrach;
