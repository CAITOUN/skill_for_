"""Parse XMind mind map files into structured markdown text.

XMind files are ZIP archives containing:
  - content.json (XMind 2020+)
  - content.xml  (XMind 8 / legacy)
  - metadata.json

Usage: python parse_xmind.py <file_path>
Output: indented markdown tree to stdout
"""

import sys
import os
import json
import zipfile
import xml.etree.ElementTree as ET
from io import BytesIO


def parse_xmind(filepath: str) -> str:
    parts = []

    with zipfile.ZipFile(filepath, "r") as zf:
        # Try XMind 2020+ (JSON format)
        if "content.json" in zf.namelist():
            content = json.loads(zf.read("content.json").decode("utf-8"))
            parts = _parse_json_sheet(content)

        # Try XMind 8 / legacy (XML format)
        elif "content.xml" in zf.namelist():
            xml_data = zf.read("content.xml")
            parts = _parse_xml_sheet(xml_data)

        else:
            sys.exit(
                "无法识别的 XMind 格式: 未找到 content.json 或 content.xml\n"
                f"文件内容: {zf.namelist()}"
            )

    return "\n\n".join(parts)


def _parse_json_sheet(content: dict) -> list[str]:
    """Parse XMind 2020+ JSON format."""
    parts = []

    for sheet in content:
        title = sheet.get("title", "XMind")
        parts.append(f"# {title}")

        root_topic = sheet.get("rootTopic", {})
        if root_topic:
            parts.append(_render_json_topic(root_topic, level=2))

        # Legend / relationships
        relationships = sheet.get("relationships", [])
        if relationships:
            parts.append("\n## 关系线")
            for rel in relationships:
                t1 = rel.get("end1Id", "?")
                t2 = rel.get("end2Id", "?")
                title_rel = rel.get("title", "")
                parts.append(f"- {t1} → {t2}: {title_rel}")

    return parts


def _render_json_topic(topic: dict, level: int) -> str:
    """Recursively render a topic and its children as markdown."""
    prefix = "#" * level
    title = topic.get("title", "")
    lines = [f"{prefix} {title}"]

    # Notes
    notes = topic.get("notes", {})
    if notes:
        note_text = notes.get("plain", {})
        if note_text and note_text.get("content"):
            lines.append(f"> {note_text['content']}")

    # Labels / markers
    labels = topic.get("labels", [])
    if labels:
        lines.append(f"标签: {', '.join(labels)}")

    # Children
    children = topic.get("children", {})
    for child_group in children.get("attached", []):
        lines.append(_render_json_topic(child_group, level + 1))

    return "\n".join(lines)


def _parse_xml_sheet(xml_data: bytes) -> list[str]:
    """Parse XMind 8 / legacy XML format."""
    ns = {
        "xmap": "urn:xmind:xmap:xmlns:content:2.0",
        "fo": "http://www.w3.org/1999/XSL/Format",
    }

    root = ET.fromstring(xml_data)
    parts = []

    for sheet in root.findall(".//xmap:sheet", ns) or root.findall(".//sheet"):
        title = sheet.get("title", "XMind")
        parts.append(f"# {title}")

        # Find root topic
        for topic in sheet.findall(".//xmap:topic", ns) or sheet.findall(".//topic"):
            if topic.get("type") == "root" or _is_root(topic, sheet):
                parts.append(_render_xml_topic(topic, level=2, ns=ns))
                break

    return parts


def _is_root(topic, sheet) -> bool:
    """Heuristic: root topic is the first topic or has no parent."""
    parent = topic.getparent() if hasattr(topic, "getparent") else None
    return parent is not None and parent.tag == "sheet"


def _render_xml_topic(topic, level: int, ns: dict) -> str:
    """Recursively render an XML topic as markdown."""
    prefix = "#" * level
    title = topic.findtext("xmap:title", default="", namespaces=ns) or topic.get("title", "")
    lines = [f"{prefix} {title}"]

    # Notes
    notes = topic.find("xmap:notes", ns)
    if notes is not None:
        note_text = notes.findtext("xmap:plain", default="", namespaces=ns)
        if note_text:
            lines.append(f"> {note_text}")

    # Labels
    labels = topic.find("xmap:labels", ns)
    if labels is not None:
        label_list = [l.text or "" for l in labels.findall("xmap:label", ns)]
        if label_list:
            lines.append(f"标签: {', '.join(label_list)}")

    # Children
    children = topic.find("xmap:children", ns)
    if children is not None:
        for child in children.findall("xmap:topics", ns):
            for sub in child.findall("xmap:topic", ns):
                lines.append(_render_xml_topic(sub, level + 1, ns))
    # Fallback: direct children
    for child in topic.findall("xmap:topic", ns) or topic.findall("topic"):
        lines.append(_render_xml_topic(child, level + 1, ns))

    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python parse_xmind.py <file_path>")

    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        sys.exit(f"文件不存在: {filepath}")

    if not filepath.lower().endswith(".xmind"):
        sys.exit("不支持的文件格式，仅支持 .xmind")

    try:
        text = parse_xmind(filepath)
        print(text)
    except Exception as e:
        sys.exit(f"XMind 解析失败: {e}")


if __name__ == "__main__":
    main()
