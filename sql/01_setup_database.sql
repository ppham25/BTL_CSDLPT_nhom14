-- Mục đích: tạo 4 database/site, tạo bảng, insert dữ liệu mẫu, tạo view tổng hợp.

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP DATABASE IF EXISTS db_hn;
DROP DATABASE IF EXISTS db_dn;
DROP DATABASE IF EXISTS db_hcm;
DROP DATABASE IF EXISTS db_center;

CREATE DATABASE db_hn CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE db_dn CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE db_hcm CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE db_center CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;

-- =====================================================
-- SITE TRUNG TÂM
-- =====================================================
USE db_center;

CREATE TABLE CoSo_primary (
    MaCoSo VARCHAR(10) PRIMARY KEY,
    TenCoSo VARCHAR(100) NOT NULL,
    DiaChi VARCHAR(200),
    SoDienThoai VARCHAR(20)
);

CREATE TABLE HocPhan_primary (
    MaHP VARCHAR(10) PRIMARY KEY,
    TenHP VARCHAR(100) NOT NULL,
    SoTinChi INT NOT NULL,
    KhoaPhuTrach VARCHAR(100),
    MaHPTienQuyet VARCHAR(10)
);

INSERT INTO CoSo_primary VALUES
('HN', 'Cơ sở Hà Nội', 'Hà Nội', '0241111111'),
('DN', 'Cơ sở Đà Nẵng', 'Đà Nẵng', '0236111111'),
('HCM', 'Cơ sở TP.HCM', 'TP.HCM', '0281111111');

INSERT INTO HocPhan_primary VALUES
('HP01', 'Cơ sở dữ liệu', 3, 'Công nghệ thông tin', NULL),
('HP02', 'Cơ sở dữ liệu phân tán', 3, 'Công nghệ thông tin', 'HP01'),
('HP03', 'Lập trình Python', 3, 'Công nghệ thông tin', NULL),
('HP04', 'Mạng máy tính', 3, 'Công nghệ thông tin', NULL),
('HP05', 'Kỹ thuật phần mềm', 3, 'Công nghệ phần mềm', NULL);

-- =====================================================
-- SITE HÀ NỘI
-- =====================================================
USE db_hn;

CREATE TABLE CoSo_copy LIKE db_center.CoSo_primary;
CREATE TABLE HocPhan_copy LIKE db_center.HocPhan_primary;

CREATE TABLE SinhVien (
    MaSV VARCHAR(10) PRIMARY KEY,
    HoTen VARCHAR(100) NOT NULL,
    NgaySinh DATE,
    Email VARCHAR(100),
    Khoa VARCHAR(100),
    MaCoSo VARCHAR(10) NOT NULL
);

CREATE TABLE GiangVien (
    MaGV VARCHAR(10) PRIMARY KEY,
    HoTen VARCHAR(100) NOT NULL,
    HocVi VARCHAR(50),
    Email VARCHAR(100),
    MaCoSo VARCHAR(10) NOT NULL
);

CREATE TABLE PhongHoc (
    MaPhong VARCHAR(10) PRIMARY KEY,
    TenPhong VARCHAR(100) NOT NULL,
    SucChua INT NOT NULL,
    ToaNha VARCHAR(50),
    MaCoSo VARCHAR(10) NOT NULL
);

CREATE TABLE LopHocPhan (
    MaLHP VARCHAR(10) PRIMARY KEY,
    MaHP VARCHAR(10) NOT NULL,
    MaGV VARCHAR(10) NOT NULL,
    MaCoSo VARCHAR(10) NOT NULL,
    HocKy INT NOT NULL,
    NamHoc INT NOT NULL,
    SiSoToiDa INT NOT NULL,
    DaDangKy INT NOT NULL DEFAULT 0,
    Thu VARCHAR(20),
    TietBD INT,
    TietKT INT,
    MaPhong VARCHAR(10)
);

CREATE TABLE DangKy (
    MaSV VARCHAR(10),
    MaLHP VARCHAR(10),
    ThoiDiemDangKy DATETIME,
    TrangThai VARCHAR(50),
    DiemQT FLOAT NULL,
    DiemCK FLOAT NULL,
    DiemTK FLOAT NULL,
    PRIMARY KEY (MaSV, MaLHP)
);

CREATE TABLE NhatKyThaoTac (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    ThoiGian DATETIME,
    HanhDong VARCHAR(100),
    MaSV VARCHAR(10),
    MaLHP VARCHAR(10),
    KetQua VARCHAR(100),
    GhiChu VARCHAR(255)
);

INSERT INTO CoSo_copy SELECT * FROM db_center.CoSo_primary;
INSERT INTO HocPhan_copy SELECT * FROM db_center.HocPhan_primary;

INSERT INTO SinhVien VALUES
('SVHN01', 'Nguyễn Văn An', '2004-01-10', 'anhn01@gmail.com', 'CNTT', 'HN'),
('SVHN02', 'Trần Thị Bình', '2004-03-15', 'binhhn02@gmail.com', 'CNTT', 'HN'),
('SVHN03', 'Lê Minh Cường', '2003-07-20', 'cuonghn03@gmail.com', 'KTPM', 'HN'),
('SVHN04', 'Phạm Thu Hà', '2004-12-01', 'hahn04@gmail.com', 'CNTT', 'HN');

INSERT INTO GiangVien VALUES
('GVHN01', 'PGS. Nguyễn Hải', 'PGS.TS', 'haihn@gmail.com', 'HN'),
('GVHN02', 'ThS. Phạm Lan', 'ThS', 'lanhn@gmail.com', 'HN');

INSERT INTO PhongHoc VALUES
('PHHN01', 'A101', 60, 'A', 'HN'),
('PHHN02', 'B202', 40, 'B', 'HN');

INSERT INTO LopHocPhan VALUES
('LHPHN01', 'HP01', 'GVHN01', 'HN', 1, 2026, 3, 1, 'Thứ 2', 1, 3, 'PHHN01'),
('LHPHN02', 'HP02', 'GVHN01', 'HN', 1, 2026, 2, 2, 'Thứ 3', 4, 6, 'PHHN02'),
('LHPHN03', 'HP03', 'GVHN02', 'HN', 1, 2026, 1, 0, 'Thứ 5', 1, 3, 'PHHN01');

INSERT INTO DangKy VALUES
('SVHN01', 'LHPHN01', NOW(), 'Đã đăng ký', NULL, NULL, NULL),
('SVHN02', 'LHPHN02', NOW(), 'Đã đăng ký', NULL, NULL, NULL),
('SVHN03', 'LHPHN02', NOW(), 'Đã đăng ký', NULL, NULL, NULL);

-- =====================================================
-- SITE ĐÀ NẴNG
-- =====================================================
USE db_dn;

CREATE TABLE CoSo_copy LIKE db_hn.CoSo_copy;
CREATE TABLE HocPhan_copy LIKE db_hn.HocPhan_copy;
CREATE TABLE SinhVien LIKE db_hn.SinhVien;
CREATE TABLE GiangVien LIKE db_hn.GiangVien;
CREATE TABLE PhongHoc LIKE db_hn.PhongHoc;
CREATE TABLE LopHocPhan LIKE db_hn.LopHocPhan;
CREATE TABLE DangKy LIKE db_hn.DangKy;
CREATE TABLE NhatKyThaoTac LIKE db_hn.NhatKyThaoTac;

INSERT INTO CoSo_copy SELECT * FROM db_center.CoSo_primary;
INSERT INTO HocPhan_copy SELECT * FROM db_center.HocPhan_primary;

INSERT INTO SinhVien VALUES
('SVDN01', 'Hoàng Đức Anh', '2004-02-12', 'anhdn01@gmail.com', 'CNTT', 'DN'),
('SVDN02', 'Vũ Thị Mai', '2004-05-21', 'maidn02@gmail.com', 'KTPM', 'DN'),
('SVDN03', 'Đỗ Quốc Huy', '2003-09-01', 'huydn03@gmail.com', 'CNTT', 'DN');

INSERT INTO GiangVien VALUES
('GVDN01', 'TS. Lê Quốc', 'TS', 'quocdn@gmail.com', 'DN'),
('GVDN02', 'ThS. Nguyễn Hương', 'ThS', 'huongdn@gmail.com', 'DN');

INSERT INTO PhongHoc VALUES
('PHDN01', 'C101', 50, 'C', 'DN'),
('PHDN02', 'D202', 45, 'D', 'DN');

INSERT INTO LopHocPhan VALUES
('LHPDN01', 'HP01', 'GVDN01', 'DN', 1, 2026, 3, 2, 'Thứ 2', 1, 3, 'PHDN01'),
('LHPDN02', 'HP04', 'GVDN02', 'DN', 1, 2026, 2, 1, 'Thứ 4', 4, 6, 'PHDN02');

INSERT INTO DangKy VALUES
('SVDN01', 'LHPDN01', NOW(), 'Đã đăng ký', NULL, NULL, NULL),
('SVDN02', 'LHPDN01', NOW(), 'Đã đăng ký', NULL, NULL, NULL),
('SVDN03', 'LHPDN02', NOW(), 'Đã đăng ký', NULL, NULL, NULL);

-- =====================================================
-- SITE TP.HCM
-- =====================================================
USE db_hcm;

CREATE TABLE CoSo_copy LIKE db_hn.CoSo_copy;
CREATE TABLE HocPhan_copy LIKE db_hn.HocPhan_copy;
CREATE TABLE SinhVien LIKE db_hn.SinhVien;
CREATE TABLE GiangVien LIKE db_hn.GiangVien;
CREATE TABLE PhongHoc LIKE db_hn.PhongHoc;
CREATE TABLE LopHocPhan LIKE db_hn.LopHocPhan;
CREATE TABLE DangKy LIKE db_hn.DangKy;
CREATE TABLE NhatKyThaoTac LIKE db_hn.NhatKyThaoTac;

INSERT INTO CoSo_copy SELECT * FROM db_center.CoSo_primary;
INSERT INTO HocPhan_copy SELECT * FROM db_center.HocPhan_primary;

INSERT INTO SinhVien VALUES
('SVHCM01', 'Phạm Minh Khang', '2004-04-11', 'khanghcm01@gmail.com', 'CNTT', 'HCM'),
('SVHCM02', 'Ngô Thảo Vy', '2004-06-30', 'vyhcm02@gmail.com', 'KTPM', 'HCM'),
('SVHCM03', 'Bùi Gia Bảo', '2003-11-17', 'baohcm03@gmail.com', 'CNTT', 'HCM');

INSERT INTO GiangVien VALUES
('GVHCM01', 'TS. Trần Nam', 'TS', 'namhcm@gmail.com', 'HCM'),
('GVHCM02', 'ThS. Lê Phương', 'ThS', 'phuonghcm@gmail.com', 'HCM');

INSERT INTO PhongHoc VALUES
('PHHCM01', 'E101', 70, 'E', 'HCM'),
('PHHCM02', 'F202', 50, 'F', 'HCM');

INSERT INTO LopHocPhan VALUES
('LPHCM01', 'HP02', 'GVHCM01', 'HCM', 1, 2026, 3, 2, 'Thứ 3', 1, 3, 'PHHCM01'),
('LPHCM02', 'HP05', 'GVHCM02', 'HCM', 1, 2026, 2, 1, 'Thứ 6', 4, 6, 'PHHCM02');

INSERT INTO DangKy VALUES
('SVHCM01', 'LPHCM01', NOW(), 'Đã đăng ký', NULL, NULL, NULL),
('SVHCM02', 'LPHCM01', NOW(), 'Đã đăng ký', NULL, NULL, NULL),
('SVHCM03', 'LPHCM02', NOW(), 'Đã đăng ký', NULL, NULL, NULL);

-- =====================================================
-- VIEW TỔNG HỢP TOÀN HỆ THỐNG
-- =====================================================
CREATE OR REPLACE VIEW db_center.vw_thong_ke_dang_ky_theo_co_so AS
SELECT 'HN' AS CoSo, COUNT(*) AS SoLuotDangKy
FROM db_hn.DangKy WHERE TrangThai = 'Đã đăng ký'
UNION ALL
SELECT 'DN', COUNT(*) FROM db_dn.DangKy WHERE TrangThai = 'Đã đăng ký'
UNION ALL
SELECT 'HCM', COUNT(*) FROM db_hcm.DangKy WHERE TrangThai = 'Đã đăng ký';

CREATE OR REPLACE VIEW db_center.vw_ty_le_lap_day_toan_he_thong AS
SELECT 'HN' AS CoSo, MaLHP, MaHP, DaDangKy, SiSoToiDa,
       ROUND(DaDangKy * 100.0 / SiSoToiDa, 2) AS TyLeLapDay
FROM db_hn.LopHocPhan
UNION ALL
SELECT 'DN', MaLHP, MaHP, DaDangKy, SiSoToiDa,
       ROUND(DaDangKy * 100.0 / SiSoToiDa, 2)
FROM db_dn.LopHocPhan
UNION ALL
SELECT 'HCM', MaLHP, MaHP, DaDangKy, SiSoToiDa,
       ROUND(DaDangKy * 100.0 / SiSoToiDa, 2)
FROM db_hcm.LopHocPhan;

CREATE OR REPLACE VIEW db_center.vw_ket_qua_dang_ky_toan_he_thong AS
SELECT 'HN' AS CoSo, dk.MaSV, sv.HoTen, dk.MaLHP, hp.TenHP, dk.TrangThai
FROM db_hn.DangKy dk
JOIN db_hn.SinhVien sv ON dk.MaSV = sv.MaSV
JOIN db_hn.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
JOIN db_hn.HocPhan_copy hp ON lhp.MaHP = hp.MaHP
UNION ALL
SELECT 'DN', dk.MaSV, sv.HoTen, dk.MaLHP, hp.TenHP, dk.TrangThai
FROM db_dn.DangKy dk
JOIN db_dn.SinhVien sv ON dk.MaSV = sv.MaSV
JOIN db_dn.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
JOIN db_dn.HocPhan_copy hp ON lhp.MaHP = hp.MaHP
UNION ALL
SELECT 'HCM', dk.MaSV, sv.HoTen, dk.MaLHP, hp.TenHP, dk.TrangThai
FROM db_hcm.DangKy dk
JOIN db_hcm.SinhVien sv ON dk.MaSV = sv.MaSV
JOIN db_hcm.LopHocPhan lhp ON dk.MaLHP = lhp.MaLHP
JOIN db_hcm.HocPhan_copy hp ON lhp.MaHP = hp.MaHP;

CREATE OR REPLACE VIEW db_center.vw_nhat_ky_toan_he_thong AS
SELECT 'HN' AS Site, ID, ThoiGian, HanhDong, MaSV, MaLHP, KetQua, GhiChu FROM db_hn.NhatKyThaoTac
UNION ALL
SELECT 'DN', ID, ThoiGian, HanhDong, MaSV, MaLHP, KetQua, GhiChu FROM db_dn.NhatKyThaoTac
UNION ALL
SELECT 'HCM', ID, ThoiGian, HanhDong, MaSV, MaLHP, KetQua, GhiChu FROM db_hcm.NhatKyThaoTac;
