-- Mục đích: mô phỏng tranh chấp đồng thời khi 2 sinh viên cùng đăng ký 1 lớp chỉ còn 1 chỗ.
-- Cách dùng: chạy phần chuẩn bị trước, sau đó mở 2 tab MySQL riêng để chạy Session 1 và Session 2.

-- =====================================================
-- BƯỚC 0: CHUẨN BỊ DỮ LIỆU
-- =====================================================

USE db_hn;
-- Tắt chế độ Safe Update
SET SQL_SAFE_UPDATES = 0;
ROLLBACK;

DELETE FROM DangKy
WHERE MaLHP = 'LHPHN03';

DELETE FROM NhatKyThaoTac
WHERE MaLHP = 'LHPHN03';

UPDATE LopHocPhan
SET SiSoToiDa = 1, DaDangKy = 0
WHERE MaLHP = 'LHPHN03';

SELECT * FROM LopHocPhan WHERE MaLHP = 'LHPHN03';
SELECT * FROM DangKy WHERE MaLHP = 'LHPHN03';
-- =====================================================
-- SESSION 1: chạy ở tab MySQL thứ nhất
-- =====================================================

USE db_hn;

START TRANSACTION;

SELECT MaLHP, DaDangKy, SiSoToiDa
FROM LopHocPhan
WHERE MaLHP = 'LHPHN03'
FOR UPDATE;

SELECT SLEEP(10);

INSERT INTO DangKy(MaSV, MaLHP, ThoiDiemDangKy, TrangThai)
VALUES ('SVHN02', 'LHPHN03', NOW(), 'Đã đăng ký');

UPDATE LopHocPhan
SET DaDangKy = DaDangKy + 1
WHERE MaLHP = 'LHPHN03';

COMMIT;
SELECT 'SVHN02 đăng ký thành công' AS KetQua;

SELECT *
FROM DangKy
WHERE MaLHP = 'LHPHN03';

-- =====================================================
-- SESSION 2: chạy ở tab MySQL thứ hai khi Session 1 đang SLEEP
-- =====================================================

USE db_hn;

START TRANSACTION;

SELECT 'SESSION 2: SVHN04 bắt đầu đăng ký LHPHN03' AS Buoc;

SELECT MaLHP, DaDangKy, SiSoToiDa
FROM LopHocPhan
WHERE MaLHP = 'LHPHN03'
FOR UPDATE;

SELECT 'SESSION 2: đọc lại sĩ số sau khi Session 1 commit' AS Buoc;

SELECT DaDangKy, SiSoToiDa
FROM LopHocPhan
WHERE MaLHP = 'LHPHN03';

INSERT INTO DangKy(MaSV, MaLHP, ThoiDiemDangKy, TrangThai)
SELECT 'SVHN04', 'LHPHN03', NOW(), 'Đã đăng ký'
FROM LopHocPhan
WHERE MaLHP = 'LHPHN03'
  AND DaDangKy < SiSoToiDa;

SET @so_dong = ROW_COUNT();

SELECT @so_dong AS SoDongDangKyThanhCong;

SELECT 
    CASE 
        WHEN @so_dong = 0
        THEN 'SVHN04 đăng ký thất bại vì lớp đã đầy'
        ELSE 'SVHN04 đăng ký thành công'
    END AS KetQua;

ROLLBACK;

SELECT 'Kết quả cuối cùng sau Session 2' AS GhiChu;

SELECT MaLHP, SiSoToiDa, DaDangKy
FROM LopHocPhan
WHERE MaLHP = 'LHPHN03';

SELECT *
FROM DangKy
WHERE MaLHP = 'LHPHN03';