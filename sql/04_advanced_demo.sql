-- Mục đích: minh họa nội dung nâng cao.
-- Nhóm chọn: đánh giá ảnh hưởng của replication dữ liệu HocPhan/CoSo và đề xuất xử lý khi site mất kết nối.

-- =====================================================
-- 1. Kiểm tra HocPhan được nhân bản tại các site
-- =====================================================
SELECT 'CENTER - bản gốc' AS ViTri, MaHP, TenHP, SoTinChi, KhoaPhuTrach
FROM db_center.HocPhan_primary
UNION ALL
SELECT 'HN - bản sao', MaHP, TenHP, SoTinChi, KhoaPhuTrach
FROM db_hn.HocPhan_copy
UNION ALL
SELECT 'DN - bản sao', MaHP, TenHP, SoTinChi, KhoaPhuTrach
FROM db_dn.HocPhan_copy
UNION ALL
SELECT 'HCM - bản sao', MaHP, TenHP, SoTinChi, KhoaPhuTrach
FROM db_hcm.HocPhan_copy;

-- =====================================================
-- 2. Lợi ích của replication: JOIN cục bộ tại site Hà Nội
-- Không cần truy cập db_center để lấy tên học phần.
-- =====================================================
SELECT lhp.MaLHP, lhp.MaHP, hp.TenHP, lhp.MaCoSo, lhp.SiSoToiDa, lhp.DaDangKy
FROM db_hn.LopHocPhan lhp
JOIN db_hn.HocPhan_copy hp ON lhp.MaHP = hp.MaHP;

-- =====================================================
-- 3. Minh họa tình huống cập nhật bản gốc nhưng bản sao chưa đồng bộ
-- Sau khi chạy UPDATE dưới đây, bản gốc khác bản sao.
-- =====================================================
UPDATE db_center.HocPhan_primary
SET TenHP = 'Cơ sở dữ liệu phân tán - BẢN MỚI TỪ TRUNG TÂM'
WHERE MaHP = 'HP02';

SELECT 'CENTER' AS ViTri, MaHP, TenHP FROM db_center.HocPhan_primary WHERE MaHP = 'HP02'
UNION ALL
SELECT 'HN_COPY', MaHP, TenHP FROM db_hn.HocPhan_copy WHERE MaHP = 'HP02'
UNION ALL
SELECT 'DN_COPY', MaHP, TenHP FROM db_dn.HocPhan_copy WHERE MaHP = 'HP02'
UNION ALL
SELECT 'HCM_COPY', MaHP, TenHP FROM db_hcm.HocPhan_copy WHERE MaHP = 'HP02';

-- =====================================================
-- 4. Đồng bộ lại bản sao từ site trung tâm
-- =====================================================
UPDATE db_hn.HocPhan_copy hp
JOIN db_center.HocPhan_primary src ON hp.MaHP = src.MaHP
SET hp.TenHP = src.TenHP,
    hp.SoTinChi = src.SoTinChi,
    hp.KhoaPhuTrach = src.KhoaPhuTrach,
    hp.MaHPTienQuyet = src.MaHPTienQuyet;

UPDATE db_dn.HocPhan_copy hp
JOIN db_center.HocPhan_primary src ON hp.MaHP = src.MaHP
SET hp.TenHP = src.TenHP,
    hp.SoTinChi = src.SoTinChi,
    hp.KhoaPhuTrach = src.KhoaPhuTrach,
    hp.MaHPTienQuyet = src.MaHPTienQuyet;

UPDATE db_hcm.HocPhan_copy hp
JOIN db_center.HocPhan_primary src ON hp.MaHP = src.MaHP
SET hp.TenHP = src.TenHP,
    hp.SoTinChi = src.SoTinChi,
    hp.KhoaPhuTrach = src.KhoaPhuTrach,
    hp.MaHPTienQuyet = src.MaHPTienQuyet;

SELECT 'Sau đồng bộ' AS GhiChu;
SELECT 'CENTER' AS ViTri, MaHP, TenHP FROM db_center.HocPhan_primary WHERE MaHP = 'HP02'
UNION ALL
SELECT 'HN_COPY', MaHP, TenHP FROM db_hn.HocPhan_copy WHERE MaHP = 'HP02'
UNION ALL
SELECT 'DN_COPY', MaHP, TenHP FROM db_dn.HocPhan_copy WHERE MaHP = 'HP02'
UNION ALL
SELECT 'HCM_COPY', MaHP, TenHP FROM db_hcm.HocPhan_copy WHERE MaHP = 'HP02';

-- =====================================================
-- 5. Đề xuất khi một site mất kết nối
-- Đây là phần trình bày:
-- - Các site còn lại vẫn xử lý nghiệp vụ cục bộ.
-- - Truy vấn toàn trường đánh dấu site mất kết nối là tạm thời không sẵn sàng.
-- - Các cập nhật danh mục được ghi vào hàng đợi đồng bộ.
-- - Khi site kết nối lại, đồng bộ lại dữ liệu từ db_center.
-- =====================================================
