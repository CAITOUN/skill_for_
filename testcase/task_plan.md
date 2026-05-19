# Task Plan: 测试用例 Skill 开发

## Goal
开发一个 Claude Code skill，从需求文档中基于黑盒测试方法自动生成软件测试用例，支持测试点和完整用例两种模式，默认输出 Excel 格式。

## Current Phase
Phase 10

## Phases

### Phase 1-5: MVP (已完成)
- [x] 需求对齐、架构设计、核心实现、测试验证、MVP 交付
- **Status:** complete

### Phase 6: PDF & XMind 输入支持
- [x] PDF 解析（pdfplumber，文本+表格）
- [x] XMind 解析（JSON+XML，主题树结构）
- [x] 集成到 parse_input.py
- [x] 更新 skill.md 输入格式表
- **Status:** complete

### Phase 7: 扩展黑盒方法
- [x] 判定表法（条件组合→化简→用例）
- [x] 状态迁移法（状态图→路径覆盖）
- [x] 正交实验法（正交表→最小覆盖）
- [x] 更新 reference/blackbox_methods.md 和 skill.md
- **Status:** complete

### Phase 8: 多格式输出
- [x] CSV 输出
- [x] JSON 输出
- [x] TAPD/Jira 导入指引
- [x] 更新 generate_excel.py 支持 --format
- [x] 更新 skill.md 输出选项
- **Status:** complete

### Phase 9: 用例评审增强
- [x] 用例去重检测
- [x] 覆盖度统计（模块/方法/优先级/类型）
- [x] 字段完整性检查
- [x] 覆盖风险识别
- [x] 更新 skill.md 回顾校验流程
- **Status:** complete

### Phase 10: v0.2 交付
- [ ] 全量验收测试
- [ ] 文件清理和最终审查
- [ ] 交付 v0.2
- **Status:** in_progress

## Notes
- 全功能已实现完毕，进入最终验收
