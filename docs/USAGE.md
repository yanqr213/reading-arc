# 使用指南 / Usage Guide

## 中文

### 基本工作流

```bash
reading-arc --data reading_arc.json add "技术与文明" --kind book --tags "技术史,现代性"
reading-arc --data reading_arc.json progress 1 30 --notes "读完第一章"
reading-arc --data reading_arc.json plan 2026-W24 "技术系统" --items 1 --goal "写一页札记"
reading-arc --data reading_arc.json export --output reading_plan.md
```

### 常用命令

- `add`: 添加书籍或文章。
- `edit`: 修改标题、作者、标签、状态、进度、备注等字段。
- `remove`: 删除条目，并从周计划中移除引用。
- `list`: 按类型、状态、标签或关键词筛选。
- `progress`: 快速更新进度。
- `plan`: 创建每周计划。
- `show-plan`: 查看全部或某一周计划。
- `stats`: 查看阅读库统计。
- `check`: 检查数据一致性。
- `export`: 导出 Markdown。

### 退出码

- `0`: 命令成功，或数据检查通过。
- `1`: `check` 发现数据问题。
- `2`: 命令行参数错误，由 `argparse` 返回。

## English

### Basic Workflow

```bash
reading-arc --data reading_arc.json add "Technics and Civilization" --kind book --tags "technology-history,modernity"
reading-arc --data reading_arc.json progress 1 30 --notes "Finished chapter one"
reading-arc --data reading_arc.json plan 2026-W24 "Technical systems" --items 1 --goal "Write a one-page note"
reading-arc --data reading_arc.json export --output reading_plan.md
```

### Commands

- `add`: add a book or article.
- `edit`: update title, author, tags, status, progress, notes, and related fields.
- `remove`: delete an item and remove it from weekly plans.
- `list`: filter by kind, status, tag, or search query.
- `progress`: update progress quickly.
- `plan`: create a weekly plan.
- `show-plan`: display weekly plans.
- `stats`: show library statistics.
- `check`: validate data consistency.
- `export`: export Markdown.

### Exit Codes

- `0`: success.
- `1`: `check` found data consistency issues.
- `2`: invalid CLI usage from `argparse`.
