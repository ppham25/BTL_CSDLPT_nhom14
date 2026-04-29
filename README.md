# Demo CSDL phân tán - Hệ thống đăng ký học phần nhiều cơ sở

B23DCCN666 _ Phạm Thị Thu Phương
B23DCCN932 _ Lương Duy Vinh
B23DCCN \_ Vũ Quốc Hiếu

- MySQL
- Python
- Streamlit
- pandas
- mysql-connector-python

## Cấu trúc

```text
sql/
├── 01_setup_database.sql
├── 02_distributed_queries.sql
├── 03_concurrency_demo.sql
└── 04_advanced_demo.sql

app.py
requirements.txt
```

## Cách chạy

### Bước 1: Tạo database và dữ liệu mẫu

Mở MySQL Workbench, chạy:

```sql
sql/01_setup_database.sql
```

### Bước 2: Chạy app

```bash
pip install -r requirements.txt
streamlit run app.py
```

### Bước 3: Demo theo thứ tự

1. Quản lý dữ liệu theo site
2. Nghiệp vụ đăng ký/hủy/tra cứu
3. Truy vấn phân tán
4. Kiểm thử lớp đầy, đăng ký trùng, đồng thời
5. Nhật ký thao tác

- 5 truy vấn phân tán: mở `sql/02_distributed_queries.sql`
- Transaction/khóa đồng thời: mở `sql/03_concurrency_demo.sql`
- Nâng cao replication: mở `sql/04_advanced_demo.sql`
