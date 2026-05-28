from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo


BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_FILE = BASE_DIR / "data" / "khach_hang_followup.xlsx"


def make_rows():
    today = date.today()
    return [
        ["CUS001", "Công ty Sao Việt", "Nguyễn An", "Hà Nội", "Website", "Tự động hóa Excel", 25000000, "Nóng", today - timedelta(days=2), "Quá hạn", "Bình", "Cần gọi lại để chốt lịch demo"],
        ["CUS002", "Nhà sách Minh Tâm", "Trần Bình", "Đà Nẵng", "Zalo", "Báo cáo tự động", 12000000, "Ấm", today, "Cần gọi hôm nay", "Chi", "Đã xin báo giá"],
        ["CUS003", "Phòng HCNS An Phát", "Lê Chi", "TP. Hồ Chí Minh", "Facebook", "Trợ lý AI nội bộ", 36000000, "Nóng", today + timedelta(days=1), "Sắp đến hạn", "An", "Muốn demo cho phòng nhân sự"],
        ["CUS004", "Trung tâm Sao Mai", "Phạm Dũng", "Cần Thơ", "Giới thiệu", "Quản lý học viên", 18000000, "Ấm", today - timedelta(days=1), "Quá hạn", "Hà", "Cần nhắc lịch thanh toán"],
        ["CUS005", "Shop Gia Dụng Xanh", "Đỗ Hà", "Hải Phòng", "Website", "Theo dõi đơn hàng", 9000000, "Lạnh", today + timedelta(days=4), "Đang chăm sóc", "Bình", "Mới nhận tài liệu"],
        ["CUS006", "Công ty Hòa Bình", "Vũ Long", "Bình Dương", "Workshop", "CRM mini", 42000000, "Nóng", today, "Cần gọi hôm nay", "Chi", "Sếp muốn xem dashboard"],
        ["CUS007", "Đại lý Minh Châu", "Hoàng Mai", "Đồng Nai", "Zalo", "Tự động gửi báo cáo", 15000000, "Ấm", today + timedelta(days=2), "Sắp đến hạn", "An", "Hỏi về triển khai trên VPS"],
        ["CUS008", "Công ty Tân Thành", "Bùi Nam", "Hà Nội", "Facebook", "Tự động hóa Excel", 21000000, "Ấm", today - timedelta(days=3), "Quá hạn", "Hà", "Chưa phản hồi sau lần demo"],
        ["CUS009", "Phòng Kế Toán Việt Tín", "Đặng Oanh", "TP. Hồ Chí Minh", "Website", "Đối soát file Excel", 30000000, "Nóng", today + timedelta(days=5), "Đang chăm sóc", "Bình", "Cần gửi mẫu file"],
        ["CUS010", "Trường Ánh Dương", "Nguyễn Phúc", "Đà Nẵng", "Giới thiệu", "Quản lý lớp học", 16000000, "Lạnh", today + timedelta(days=7), "Đang chăm sóc", "An", "Mới liên hệ lần đầu"],
        ["CUS011", "Công ty Phú Quý", "Phạm Quỳnh", "Cần Thơ", "Workshop", "Báo cáo tự động", 28000000, "Ấm", today, "Cần gọi hôm nay", "Chi", "Muốn báo giá gói 3 tháng"],
        ["CUS012", "Kho vận Nam Long", "Trần Sơn", "Bình Dương", "Zalo", "Cảnh báo tồn kho", 33000000, "Nóng", today - timedelta(days=1), "Quá hạn", "An", "Cần ưu tiên vì giá trị cao"],
        ["CUS013", "Spa Miu Miu", "Lê Thảo", "TP. Hồ Chí Minh", "Facebook", "Chăm sóc khách hàng", 11000000, "Ấm", today + timedelta(days=3), "Đang chăm sóc", "Hà", "Muốn gửi tin nhắn tự động"],
        ["CUS014", "Công ty Việt Global", "Đỗ Trang", "Hà Nội", "Website", "Trợ lý AI nội bộ", 50000000, "Nóng", today + timedelta(days=1), "Sắp đến hạn", "Bình", "Cần demo riêng cho ban giám đốc"],
        ["CUS015", "Văn phòng Luật Hòa Tín", "Bùi Uyên", "Đà Nẵng", "Giới thiệu", "Quản lý công việc", 19000000, "Lạnh", today + timedelta(days=6), "Đang chăm sóc", "Chi", "Đang so sánh giải pháp"],
    ]


def main():
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "KhachHang"

    headers = [
        "Mã khách hàng", "Tên công ty", "Người liên hệ", "Tỉnh/Thành",
        "Nguồn khách", "Nhu cầu", "Giá trị cơ hội", "Mức ưu tiên",
        "Ngày cần chăm sóc", "Trạng thái", "Phụ trách", "Ghi chú",
    ]
    ws.append(headers)
    for row in make_rows():
        ws.append(row)

    table = Table(displayName="CustomerFollowupTable", ref=f"A1:L{ws.max_row}")
    style = TableStyleInfo(
        name="TableStyleMedium2",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False,
    )
    table.tableStyleInfo = style
    ws.add_table(table)

    header_fill = PatternFill("solid", fgColor="0F766E")
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="center")

    widths = {
        "A": 12, "B": 24, "C": 18, "D": 14, "E": 14, "F": 22,
        "G": 16, "H": 12, "I": 16, "J": 18, "K": 12, "L": 34,
    }
    for col, width in widths.items():
        ws.column_dimensions[col].width = width
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:L{ws.max_row}"
    for row in ws.iter_rows(min_row=2, min_col=9, max_col=9):
        row[0].number_format = "yyyy-mm-dd"
    for row in ws.iter_rows(min_row=2, min_col=7, max_col=7):
        row[0].number_format = '#,##0 "VND"'

    guide = wb.create_sheet("Hướng dẫn")
    guide["A1"] = "Demo VPS 24/24 - Trợ lý chăm sóc khách hàng"
    guide["A1"].font = Font(size=18, bold=True, color="0F172A")
    guide["A3"] = "Cách demo:"
    guide["A4"] = "1. Sửa cột 'Ngày cần chăm sóc' hoặc 'Trạng thái' trong sheet KhachHang."
    guide["A5"] = "2. Worker Python trên VPS đọc file Excel này mỗi vài giây."
    guide["A6"] = "3. Website tự cập nhật danh sách khách cần gọi, khách quá hạn và giá trị cơ hội."
    guide["A8"] = "Tất cả dữ liệu là demo, không có email, số điện thoại hoặc thông tin riêng tư thật."
    guide.column_dimensions["A"].width = 95

    wb.save(OUTPUT_FILE)
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()
