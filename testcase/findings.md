# Findings & Decisions

## Requirements
- 从需求文档生成测试用例（冒烟用例 + 功能用例）
- 基于黑盒测试方法（等价类、边界值、场景法为核心）
- 联网搜索补充功能场景，生成后回顾校验真实性
- 模板驱动的用例生成，默认输出 Excel
- 支持自定义表头，测试点和完整用例双模式
- 输入格式分级：Tier1(md/txt) Tier2(docx/html) Tier3(pdf/xmind)

## Research Findings
- Claude Code skill 通过 Skill 工具触发，核心是 skill.md 中的行为指令
- LLM 做分析推理（理解需求、应用测试方法），脚本做机械任务（文件 I/O、Excel 生成）
- openpyxl 支持丰富的 Excel 格式设置（冻结窗格、筛选、条件着色）
- python-docx 可解析 Word 文档（段落、表格、标题层级）
- 脚本测试通过：parse_input.py 正常提取文本，generate_excel.py 正常生成 Excel
- 自定义表头功能可正常工作

## Technical Decisions
| Decision | Rationale |
|----------|-----------|
| MVP 输入：Markdown + 纯文本 | 解析简单，覆盖 80% 场景 |
| Tier2 输入：docx + HTML | 常见需求文档格式，库支持好 |
| Tier3 输入：PDF + XMind | 复杂度较高，后续迭代 |
| 黑盒核心方法：等价类+边界值+场景法 | 覆盖最高频的测试设计需求 |
| 输出引擎：openpyxl | Excel 是测试团队通用语言 |
| 架构：LLM 为主 + 脚本为辅 | 黑盒分析是推理任务，脚本做文件 I/O |
| 联网搜索定位：场景法阶段 + 回顾校验 | 聚焦搜索时机，避免过度搜索导致发散 |

## Field Definitions

### 测试点字段
| 字段 | 说明 |
|------|------|
| 模块 | 功能所属模块 |
| 功能点 | 具体功能描述 |
| 测试点描述 | 测试点的简要说明 |
| 对应方法 | 等价类/边界值/场景法 |
| 优先级 | P0/P1/P2/P3 |

### 完整用例字段
| 字段 | 说明 |
|------|------|
| 模块 | 功能所属模块 |
| 功能点 | 具体功能描述 |
| 用例标题 | 用例简要标题 |
| 前置条件 | 执行用例前需满足的条件 |
| 测试步骤 | 详细操作步骤 |
| 预期结果 | 每个步骤的预期结果 |
| 用例类型 | 冒烟用例/功能用例 |
| 优先级 | P0/P1/P2/P3 |

## Issues Encountered
| Issue | Resolution |
|-------|------------|
|       |           |

## Resources
- planning-with-files skill: `C:\Users\a1491\.claude\skills\planning-with-files\`
- skill-creator skill 可用于指导 skill 创建
- openpyxl docs: https://openpyxl.readthedocs.io/

---
*Update this file after every 2 view/browser/search operations*
