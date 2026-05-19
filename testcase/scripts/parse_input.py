"""Parse requirement documents into plain text.

Supports: .md, .txt, .docx, .html, .pdf, .xmind
Usage: python parse_input.py <file_path>
Output: plain text to stdout
"""

import sys
import os

def parse_docx(filepath: str) -> str:
    try:
        from docx import Document
    except ImportError:
        sys.exit("需要安装 python-docx: pip install python-docx")

    doc = Document(filepath)
    paragraphs = []
    for para in doc.paragraphs:
        if para.text.strip():
            style = para.style.name if para.style else ""
            if "Heading" in style or "heading" in style or "标题" in style:
                level = 1
                for c in style:
                    if c.isdigit():
                        level = int(c)
                        break
                prefix = "#" * level + " "
                paragraphs.append(prefix + para.text.strip())
            else:
                paragraphs.append(para.text.strip())

    # Extract tables
    for table in doc.tables:
        rows = []
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            rows.append(" | ".join(cells))
        if rows:
            if len(rows) > 1:
                rows.insert(1, "|".join(["---"] * len(rows[0].split("|"))))
            paragraphs.append("\n" + "\n".join(rows))

    return "\n\n".join(paragraphs)


def parse_html(filepath: str) -> str:
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        sys.exit("需要安装 beautifulsoup4: pip install beautifulsoup4")

    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


def parse_text(filepath: str) -> str:
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


PARSERS = {
    ".docx": parse_docx,
    ".doc": parse_docx,
    ".html": parse_html,
    ".htm": parse_html,
    ".md": parse_text,
    ".txt": parse_text,
    ".text": parse_text,
    ".pdf": None,   # delegated to parse_pdf.py
    ".xmind": None,  # delegated to parse_xmind.py
}


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python parse_input.py <file_path>")

    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        sys.exit(f"文件不存在: {filepath}")

    ext = os.path.splitext(filepath)[1].lower()
    parser = PARSERS.get(ext)

    if parser is None and ext not in (".pdf", ".xmind"):
        sys.exit(f"不支持的文件格式: {ext}\n支持的格式: {', '.join(PARSERS.keys())}")

    # Delegated parsers (separate scripts for heavy dependencies)
    if ext == ".pdf":
        script = os.path.join(os.path.dirname(__file__), "parse_pdf.py")
        result = os.system(f'python "{script}" "{filepath}"')
        if result != 0:
            sys.exit(1)
        return

    if ext == ".xmind":
        script = os.path.join(os.path.dirname(__file__), "parse_xmind.py")
        result = os.system(f'python "{script}" "{filepath}"')
        if result != 0:
            sys.exit(1)
        return

    try:
        text = parser(filepath)
        print(text)
    except Exception as e:
        sys.exit(f"解析失败: {e}")


if __name__ == "__main__":
    main()
