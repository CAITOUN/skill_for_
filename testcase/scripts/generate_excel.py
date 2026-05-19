"""Generate test case output files from JSON data.

Supports: xlsx (Excel), csv, json
Usage:
    python generate_excel.py <json_file> <output_file> [--format xlsx|csv|json] [--template <json>] [--headers h1,h2,...]
"""

import json
import sys
import os

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
    from openpyxl.utils import get_column_letter
except ImportError:
    sys.exit("需要安装 openpyxl: pip install openpyxl")

# Default styles
HEADER_FONT = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
HEADER_FILL_CASE = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FILL_POINT = PatternFill(start_color="548235", end_color="548235", fill_type="solid")
BODY_FONT = Font(name="微软雅黑", size=10)
BODY_ALIGNMENT = Alignment(vertical="top", wrap_text=True)
HEADER_ALIGNMENT = Alignment(horizontal="center", vertical="center", wrap_text=True)
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)

# Priority colors
PRIORITY_FILLS = {
    "P0": PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"),  # Red-ish
    "P1": PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid"),  # Yellow-ish
    "P2": PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"),  # Green-ish
    "P3": PatternFill(start_color="D9E2F3", end_color="D9E2F3", fill_type="solid"),  # Blue-ish
}


def load_json(filepath: str) -> dict:
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def load_template(template_path: str) -> dict:
    if template_path and os.path.exists(template_path):
        return load_json(template_path)
    return {}


def build_headers(input_data: dict, template: dict, custom_headers: list | None) -> list:
    if custom_headers:
        return custom_headers
    if template.get("headers"):
        return template["headers"]
    if input_data.get("data") and len(input_data["data"]) > 0:
        return list(input_data["data"][0].keys())
    return ["模块", "功能点", "用例标题", "前置条件", "测试步骤", "预期结果", "用例类型", "优先级"]


def get_column_widths(headers: list, template: dict) -> dict:
    default_widths = {
        "模块": 15, "功能点": 25, "测试点描述": 45,
        "用例标题": 30, "前置条件": 25, "测试步骤": 40,
        "预期结果": 40, "用例类型": 12, "优先级": 8, "对应方法": 18,
    }
    if template.get("column_widths"):
        return template["column_widths"]
    return {h: default_widths.get(h, 20) for h in headers}


def generate_excel(
    output_path: str,
    headers: list,
    data: list[dict],
    title: str,
    mode: str,
    template: dict,
):
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31] if len(title) > 31 else title  # Excel sheet name limit

    # Title row
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    title_cell = ws.cell(row=1, column=1, value=f"{title} - {'测试点' if mode == 'test_point' else '测试用例'}")
    title_cell.font = Font(name="微软雅黑", size=14, bold=True)
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 35

    # Header row
    header_fill = HEADER_FILL_POINT if mode == "test_point" else HEADER_FILL_CASE
    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=2, column=col_idx, value=header)
        cell.font = HEADER_FONT
        cell.fill = header_fill
        cell.alignment = HEADER_ALIGNMENT
        cell.border = THIN_BORDER
    ws.row_dimensions[2].height = 28

    # Column widths
    col_widths = get_column_widths(headers, template)
    for col_idx, header in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = col_widths.get(header, 20)

    # Data rows
    for row_idx, row_data in enumerate(data, start=3):
        max_lines = 1
        for col_idx, header in enumerate(headers, start=1):
            value = row_data.get(header, "")
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.font = BODY_FONT
            cell.alignment = BODY_ALIGNMENT
            cell.border = THIN_BORDER

            # Priority coloring
            if header == "优先级" and value in PRIORITY_FILLS:
                cell.fill = PRIORITY_FILLS[value]
                cell.alignment = Alignment(horizontal="center", vertical="top")

            # Count lines for row height
            if isinstance(value, str):
                lines = value.count("\n") + 1
                max_lines = max(max_lines, lines)

        ws.row_dimensions[row_idx].height = max(18, min(max_lines * 16, 200))

    # Freeze panes (title + header)
    ws.freeze_panes = "A3"

    # Auto-filter
    ws.auto_filter.ref = f"A2:{get_column_letter(len(headers))}{len(data) + 2}"

    wb.save(output_path)


def generate_csv(output_path: str, headers: list, data: list[dict]):
    import csv
    with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in data:
            writer.writerow({h: row.get(h, "") for h in headers})


def generate_json(output_path: str, headers: list, data: list[dict], title: str, mode: str):
    output = {
        "title": title,
        "mode": mode,
        "total": len(data),
        "headers": headers,
        "data": data,
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)


def main():
    if len(sys.argv) < 3:
        sys.exit(
            "Usage: python generate_excel.py <json_file> <output_file> "
            "[--format xlsx|csv|json] [--template <json>] [--headers h1,h2,...]"
        )

    json_path = sys.argv[1]
    output_path = sys.argv[2]

    if not os.path.exists(json_path):
        sys.exit(f"JSON 文件不存在: {json_path}")

    # Parse optional arguments
    template_path = None
    custom_headers = None
    output_format = "xlsx"
    args = sys.argv[3:]
    i = 0
    while i < len(args):
        if args[i] == "--template" and i + 1 < len(args):
            template_path = args[i + 1]
            i += 2
        elif args[i] == "--headers" and i + 1 < len(args):
            custom_headers = [h.strip() for h in args[i + 1].split(",")]
            i += 2
        elif args[i] == "--format" and i + 1 < len(args):
            output_format = args[i + 1].lower()
            i += 2
        else:
            i += 1

    if output_format not in ("xlsx", "csv", "json"):
        sys.exit(f"不支持的格式: {output_format}\n支持的格式: xlsx, csv, json")

    input_data = load_json(json_path)
    template = load_template(template_path) if template_path else {}

    headers = build_headers(input_data, template, custom_headers)
    data = input_data.get("data", [])
    title = input_data.get("title", "TestCases")
    mode = input_data.get("mode", "full_case")

    if not data:
        sys.exit("JSON 中没有测试用例数据 (data 字段为空)")

    fmt_labels = {"xlsx": "Excel", "csv": "CSV", "json": "JSON"}

    if output_format == "xlsx":
        generate_excel(output_path, headers, data, title, mode, template)
    elif output_format == "csv":
        generate_csv(output_path, headers, data)
    elif output_format == "json":
        generate_json(output_path, headers, data, title, mode)

    print(f"{fmt_labels[output_format]} 已生成: {output_path}")
    print(f"  模式: {mode}")
    print(f"  用例数: {len(data)}")
    print(f"  列: {', '.join(headers)}")


if __name__ == "__main__":
    main()
