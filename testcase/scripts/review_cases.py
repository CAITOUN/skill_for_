"""Review generated test cases for quality, dedup, and coverage.

Usage: python review_cases.py <json_file>
Output: review report to stdout (markdown format)
"""

import json
import sys
import os
from collections import Counter


def load_cases(filepath: str) -> dict:
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def find_duplicates(data: list[dict], title_key: str) -> list[dict]:
    """Find near-duplicate cases by title similarity."""
    seen = {}
    duplicates = []
    for case in data:
        title = case.get(title_key, "").strip().lower()
        # Normalize: remove spacing and punctuation
        normalized = "".join(c for c in title if c.isalnum())
        if normalized in seen:
            duplicates.append({
                "original": seen[normalized],
                "duplicate": case.get(title_key, ""),
                "original_idx": data.index(seen[normalized]) + 1,
                "dup_idx": data.index(case) + 1,
            })
        else:
            seen[normalized] = case
    return duplicates


def coverage_stats(data: list[dict], mode: str) -> dict:
    """Calculate coverage statistics."""
    stats = {
        "total": len(data),
        "by_module": Counter(),
        "by_priority": Counter(),
        "by_method": Counter(),
        "by_type": Counter(),
        "module_feature": {},
    }

    for case in data:
        module = case.get("模块", "未分类")
        priority = case.get("优先级", "未标注")
        feature = case.get("功能点", "未分类")

        stats["by_module"][module] += 1
        stats["by_priority"][priority] += 1

        if "用例类型" in case:
            stats["by_type"][case["用例类型"]] += 1

        method = case.get("对应方法", "")
        if method:
            stats["by_method"][method] += 1

        if module not in stats["module_feature"]:
            stats["module_feature"][module] = set()
        stats["module_feature"][module].add(feature)

    return stats


def check_completeness(data: list[dict], mode: str) -> list[str]:
    """Check for missing required fields or incomplete data."""
    issues = []

    if mode == "full_case":
        required = ["模块", "功能点", "用例标题", "前置条件", "测试步骤", "预期结果", "用例类型", "优先级"]
    else:
        required = ["模块", "功能点", "测试点描述", "对应方法", "优先级"]

    for i, case in enumerate(data, start=1):
        for field in required:
            value = case.get(field, "")
            if not value:
                issues.append(f"第{i}条: '{field}' 为空")

    # Check for overly short descriptions
    for i, case in enumerate(data, start=1):
        title = case.get("用例标题") or case.get("测试点描述", "")
        if len(title) < 4:
            issues.append(f"第{i}条: 标题过短 ({title!r})")

    return issues


def estimate_risk(method_coverage: dict, module_coverage: dict, mode: str) -> list[str]:
    """Identify coverage risks."""
    risks = []

    # Method coverage only applies to test point mode
    if mode == "test_point":
        core_methods = {"等价类划分", "边界值分析", "场景法"}
        used = set(method_coverage.keys())
        missing = core_methods - used
        if missing:
            risks.append(f"核心方法未覆盖: {', '.join(missing)}")

    # Modules with very few cases
    for module, count in module_coverage.items():
        if count < 2:
            risks.append(f"模块 '{module}' 用例数过少 ({count}条)，可能覆盖不足")

    return risks


def generate_report(
    filepath: str,
    data: list[dict],
    mode: str,
    duplicates: list,
    stats: dict,
    issues: list,
    risks: list,
):
    """Generate a markdown review report."""
    total = stats["total"]

    print("# 用例评审报告\n")
    print(f"**文件**: `{filepath}`")
    print(f"**模式**: {'完整用例' if mode == 'full_case' else '测试点'}")
    print(f"**总数**: {total} 条\n")

    # Coverage summary
    print("## 1. 覆盖度统计\n")

    # Module distribution
    print("### 模块分布")
    print("| 模块 | 用例数 | 功能点数 |")
    print("|------|--------|----------|")
    for mod, count in stats["by_module"].most_common():
        features = stats["module_feature"].get(mod, set())
        print(f"| {mod} | {count} | {len(features)} |")

    # Method distribution (test point mode)
    if stats["by_method"]:
        print("\n### 方法分布")
        print("| 方法 | 用例数 | 占比 |")
        print("|------|--------|------|")
        for method, count in stats["by_method"].most_common():
            pct = count / total * 100 if total > 0 else 0
            print(f"| {method} | {count} | {pct:.0f}% |")

    # Priority distribution
    print("\n### 优先级分布")
    print("| 优先级 | 用例数 | 占比 |")
    print("|--------|--------|------|")
    for p in ["P0", "P1", "P2", "P3"]:
        count = stats["by_priority"].get(p, 0)
        pct = count / total * 100 if total > 0 else 0
        bar = "█" * int(pct / 5)
        print(f"| {p} | {count} | {pct:.0f}% {bar} |")

    # Type distribution (full case mode)
    if stats["by_type"]:
        print("\n### 用例类型分布")
        print("| 类型 | 数量 |")
        print("|------|------|")
        for t, count in stats["by_type"].most_common():
            print(f"| {t} | {count} |")

    # Duplicates
    print(f"\n## 2. 重复检测\n")
    if duplicates:
        print(f"发现 {len(duplicates)} 组疑似重复:\n")
        for d in duplicates:
            print(f"- #{d['original_idx']} 与 #{d['dup_idx']}: '{d['original'].get('用例标题', d['original'].get('测试点描述', ''))}'")
    else:
        print("未发现疑似重复用例。")

    # Completeness issues
    print(f"\n## 3. 完整性检查\n")
    if issues:
        print(f"发现 {len(issues)} 个问题:\n")
        for issue in issues:
            print(f"- {issue}")
    else:
        print("未发现完整性问题。")

    # Risks
    print(f"\n## 4. 覆盖风险\n")
    if risks:
        for risk in risks:
            print(f"- [RISK] {risk}")
    else:
        print("未发现明显覆盖风险。")

    print(f"\n---\n评审完成。")


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python review_cases.py <json_file>")

    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        sys.exit(f"文件不存在: {filepath}")

    data_wrapper = load_cases(filepath)
    data = data_wrapper.get("data", [])
    mode = data_wrapper.get("mode", "full_case")

    if not data:
        sys.exit("JSON 中没有测试用例数据")

    title_key = "用例标题" if mode == "full_case" else "测试点描述"
    duplicates = find_duplicates(data, title_key)
    stats = coverage_stats(data, mode)
    issues = check_completeness(data, mode)
    risks = estimate_risk(stats["by_method"], stats["by_module"], mode)

    generate_report(filepath, data, mode, duplicates, stats, issues, risks)


if __name__ == "__main__":
    main()
