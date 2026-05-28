import json
import time
from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook


BASE_DIR = Path(__file__).resolve().parent
EXCEL_FILE = BASE_DIR / "data" / "khach_hang_followup.xlsx"
DASHBOARD_FILE = BASE_DIR / "web" / "dashboard.json"
SCAN_INTERVAL_SECONDS = 10

FIELD_MAP = {
    "Mã khách hàng": "customer_id",
    "Tên công ty": "company_name",
    "Người liên hệ": "contact_name",
    "Tỉnh/Thành": "city",
    "Nguồn khách": "source",
    "Nhu cầu": "interest",
    "Giá trị cơ hội": "deal_value_vnd",
    "Mức ưu tiên": "priority",
    "Ngày cần chăm sóc": "next_follow_up",
    "Trạng thái": "status",
    "Phụ trách": "owner",
    "Ghi chú": "note",
}


def read_customers():
    workbook = load_workbook(EXCEL_FILE, data_only=True)
    sheet = workbook["KhachHang"]
    rows = list(sheet.iter_rows(values_only=True))
    headers = list(rows[0])
    customers = []
    for row in rows[1:]:
        raw_item = dict(zip(headers, row))
        item = {
            field_name: raw_item.get(header_name)
            for header_name, field_name in FIELD_MAP.items()
        }
        if item.get("customer_id"):
            customers.append(item)
    return customers


def normalize_customer(customer):
    next_follow_up = customer["next_follow_up"]
    if hasattr(next_follow_up, "date"):
        next_follow_up = next_follow_up.date()

    days_left = (next_follow_up - date.today()).days
    if days_left < 0:
        alert_level = "overdue"
        alert_text = f"Quá hạn {abs(days_left)} ngày"
    elif days_left == 0:
        alert_level = "today"
        alert_text = "Cần gọi hôm nay"
    elif days_left <= 2:
        alert_level = "soon"
        alert_text = f"Còn {days_left} ngày"
    else:
        alert_level = "normal"
        alert_text = f"Còn {days_left} ngày"

    return {
        "customer_id": customer["customer_id"],
        "company_name": customer["company_name"],
        "contact_name": customer["contact_name"],
        "city": customer["city"],
        "source": customer["source"],
        "interest": customer["interest"],
        "deal_value_vnd": int(customer["deal_value_vnd"] or 0),
        "priority": customer["priority"],
        "next_follow_up": next_follow_up.isoformat(),
        "status": customer["status"],
        "owner": customer["owner"],
        "note": customer["note"],
        "days_left": days_left,
        "alert_level": alert_level,
        "alert_text": alert_text,
    }


def build_dashboard(customers):
    normalized = [normalize_customer(customer) for customer in customers]
    action_list = [
        customer for customer in normalized
        if customer["alert_level"] in {"overdue", "today", "soon"}
    ]
    action_list.sort(key=lambda item: (item["days_left"], -item["deal_value_vnd"]))

    overdue = [item for item in normalized if item["alert_level"] == "overdue"]
    today = [item for item in normalized if item["alert_level"] == "today"]
    hot = [item for item in normalized if item["priority"] in {"Hot", "Nóng"}]

    pipeline_value = sum(item["deal_value_vnd"] for item in normalized)
    urgent_value = sum(item["deal_value_vnd"] for item in action_list)
    status_order = ["overdue", "today", "soon", "normal"]
    owner_names = sorted({item["owner"] for item in normalized if item["owner"]})
    sources = sorted({item["source"] for item in normalized if item["source"]})

    status_breakdown = [
        {
            "key": key,
            "label": {
                "overdue": "Quá hạn",
                "today": "Hôm nay",
                "soon": "Sắp đến hạn",
                "normal": "Đang chăm sóc",
            }[key],
            "count": sum(1 for item in normalized if item["alert_level"] == key),
            "value_vnd": sum(item["deal_value_vnd"] for item in normalized if item["alert_level"] == key),
        }
        for key in status_order
    ]

    owner_workload = [
        {
            "owner": owner,
            "need_follow_up": sum(
                1 for item in action_list if item["owner"] == owner
            ),
            "value_vnd": sum(
                item["deal_value_vnd"] for item in action_list if item["owner"] == owner
            ),
        }
        for owner in owner_names
    ]

    source_breakdown = [
        {
            "source": source,
            "count": sum(1 for item in normalized if item["source"] == source),
            "value_vnd": sum(item["deal_value_vnd"] for item in normalized if item["source"] == source),
        }
        for source in sources
    ]

    return {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source_file": "data/khach_hang_followup.xlsx",
        "summary": {
            "total_customers": len(normalized),
            "need_follow_up": len(action_list),
            "overdue": len(overdue),
            "today": len(today),
            "hot_customers": len(hot),
            "pipeline_value_vnd": pipeline_value,
            "urgent_value_vnd": urgent_value,
        },
        "charts": {
            "status_breakdown": status_breakdown,
            "owner_workload": owner_workload,
            "source_breakdown": source_breakdown,
        },
        "action_list": action_list[:8],
        "message": "Worker đang đọc Excel và cập nhật dashboard tự động.",
    }


def run_once():
    customers = read_customers()
    dashboard = build_dashboard(customers)
    DASHBOARD_FILE.write_text(
        json.dumps(dashboard, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(
        f"{dashboard['updated_at']} | "
        f"need_follow_up={dashboard['summary']['need_follow_up']} | "
        f"overdue={dashboard['summary']['overdue']}"
    )


def main():
    while True:
        run_once()
        time.sleep(SCAN_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
