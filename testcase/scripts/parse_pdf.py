"""Parse PDF requirement documents into plain text.

Usage: python parse_pdf.py <file_path>
Output: plain text with structure preserved to stdout
"""

import sys
import os


def parse_pdf(filepath: str) -> str:
    try:
        import pdfplumber
    except ImportError:
        sys.exit("需要安装 pdfplumber: pip install pdfplumber")

    parts = []

    with pdfplumber.open(filepath) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            page_text = page.extract_text()
            if page_text:
                parts.append(f"## 第{page_num}页\n\n{page_text.strip()}")

            # Extract tables
            tables = page.extract_tables()
            for table_idx, table in enumerate(tables):
                if not table:
                    continue
                rows = []
                for row in table:
                    cells = [str(cell) if cell else "" for cell in row]
                    rows.append(" | ".join(cells))
                if rows:
                    if len(rows) > 1:
                        rows.insert(1, "|".join(["---"] * len(rows[0].split("|"))))
                    parts.append(f"\n### 表格 {table_idx + 1}\n")
                    parts.append("\n".join(rows))

    return "\n\n".join(parts)


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python parse_pdf.py <file_path>")

    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        sys.exit(f"文件不存在: {filepath}")

    if not filepath.lower().endswith(".pdf"):
        sys.exit(f"不支持的文件格式，仅支持 .pdf")

    try:
        text = parse_pdf(filepath)
        print(text)
    except Exception as e:
        sys.exit(f"PDF 解析失败: {e}")


if __name__ == "__main__":
    main()
