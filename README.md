# CRM Follow-up VPS Demo

Demo thực tiễn: trợ lý nhắc chăm sóc khách hàng chạy 24/24 trên VPS.

## Ý tưởng

- File Excel `data/khach_hang_followup.xlsx` là dữ liệu khách hàng.
- `worker.py` đọc Excel mỗi 10 giây.
- Worker tự tìm khách quá hạn, khách cần gọi hôm nay, khách sắp đến hạn.
- Website trong thư mục `web/` hiển thị dashboard tự cập nhật.

## Chạy demo

Mở terminal 1:

```powershell
cd crm_followup_vps_demo
python worker.py
```

Mở terminal 2:

```powershell
cd crm_followup_vps_demo\web
python -m http.server 8090
```

Mở trình duyệt:

```text
http://localhost:8090
```

## Cách giảng cho học viên

1. Mở file Excel và sửa ngày `next_follow_up`.
2. Chờ vài giây.
3. Refresh website hoặc đợi dashboard tự cập nhật.
4. Giải thích: nếu worker này chạy trên VPS thì nó làm việc liên tục kể cả khi máy cá nhân đã tắt.

## Mở rộng thành ứng dụng thật

- Thay Excel bằng Google Sheets.
- Gửi cảnh báo qua Telegram, Zalo hoặc email.
- Kết nối CRM nội bộ.
- Lưu lịch sử chăm sóc khách hàng.
