# reading-arc

中文 | [English](#english)

`reading-arc` 是一个零依赖的科技人文阅读计划 CLI，用来维护书籍/文章清单、主题标签、阅读进度和每周计划。它适合研究者、开发者、内容团队和自学者管理长期阅读项目，并导出可分享的 Markdown 阅读计划。

它不是云服务，不上传数据，不需要账号；所有数据都保存在本地 JSON 文件中。

## 功能

- 管理书籍和文章：添加、编辑、删除、搜索、筛选。
- 使用标签组织技术、人文、社会科学、商业和跨学科主题。
- 跟踪 `todo`、`reading`、`done`、`paused` 状态和 0-100% 进度。
- 创建 ISO 周计划，例如 `2026-W24`。
- 自动在删除条目时清理周计划引用。
- 检查数据一致性，发现重复 ID、无效状态、坏周格式、缺失引用。
- 输出阅读库统计：状态分布、类型分布、平均进度、高频标签。
- 导出完整 Markdown 计划，适合放进笔记、GitHub、Notion 或周报。
- Python 3.10+ 标准库实现，无运行时依赖。

## 快速开始

直接运行源码：

```bash
python reading_arc.py --help
python reading_arc.py --data examples/reading_arc.example.json list
python reading_arc.py --data examples/reading_arc.example.json stats
```

安装成本地命令：

```bash
python -m pip install -e .
reading-arc --data examples/reading_arc.example.json list
```

添加一本书：

```bash
reading-arc --data reading_arc.json add "技术与文明" \
  --kind book \
  --author "Lewis Mumford" \
  --tags "技术史,城市,现代性"
```

添加文章：

```bash
reading-arc --data reading_arc.json add "The Cathedral and the Bazaar" \
  --kind article \
  --author "Eric S. Raymond" \
  --tags "开源,协作,软件文化" \
  --url "http://www.catb.org/~esr/writings/cathedral-bazaar/"
```

更新进度：

```bash
reading-arc --data reading_arc.json progress 1 60 --notes "读完技术系统章节"
```

编辑条目：

```bash
reading-arc --data reading_arc.json edit 1 --status reading --tags "技术史,城市,现代性,基础书"
```

创建周计划：

```bash
reading-arc --data reading_arc.json plan 2026-W24 "技术系统与公共生活" \
  --items 1,2 \
  --goal "读完指定章节并写一页札记"
```

检查和导出：

```bash
reading-arc --data reading_arc.json check
reading-arc --data reading_arc.json export --output reading_plan.md
```

## 数据格式

数据文件是普通 JSON：

```json
{
  "items": [
    {
      "id": 1,
      "title": "The Timeless Way of Building",
      "kind": "book",
      "author": "Christopher Alexander",
      "url": "",
      "tags": ["architecture", "systems"],
      "status": "reading",
      "progress": 45,
      "notes": "Pattern language background.",
      "added_at": "2026-06-07",
      "updated_at": "2026-06-07"
    }
  ],
  "weekly_plans": [
    {
      "week": "2026-W24",
      "theme": "Systems and public life",
      "item_ids": [1],
      "goal": "Read two chapters and write notes.",
      "created_at": "2026-06-07"
    }
  ]
}
```

更多说明见 [docs/USAGE.md](docs/USAGE.md) 和 [docs/DATA.md](docs/DATA.md)。

## 测试

```bash
python -m compileall -q reading_arc.py tests
python -m unittest discover -s tests
python reading_arc.py --data examples/reading_arc.example.json check
```

## 限制

- 当前是单用户本地 JSON 工具，不做同步、权限或冲突合并。
- 不抓取书籍元数据，也不自动下载网页内容。
- Markdown 导出面向阅读计划和周报，不是完整知识库系统。

## 许可

MIT License

---

## English

`reading-arc` is a zero-dependency CLI for technology-humanities reading plans. It helps you maintain books, articles, topic tags, progress, weekly plans, and Markdown exports for long-running reading projects.

It is not a cloud service. It does not upload data or require accounts. Everything is stored in local JSON files.

## Features

- Manage books and articles: add, edit, remove, search, and filter.
- Organize interdisciplinary topics with tags.
- Track `todo`, `reading`, `done`, and `paused` states plus 0-100% progress.
- Create ISO-week plans such as `2026-W24`.
- Clean weekly-plan references when an item is removed.
- Validate data consistency: duplicate IDs, invalid states, bad week formats, missing references.
- Show library stats: status distribution, kind distribution, average progress, top tags.
- Export a complete Markdown reading plan for notes, GitHub, Notion, or weekly reports.
- Built with the Python 3.10+ standard library and no runtime dependencies.

## Quick Start

Run from source:

```bash
python reading_arc.py --help
python reading_arc.py --data examples/reading_arc.example.json list
python reading_arc.py --data examples/reading_arc.example.json stats
```

Install as a local command:

```bash
python -m pip install -e .
reading-arc --data examples/reading_arc.example.json list
```

Add a book:

```bash
reading-arc --data reading_arc.json add "Technics and Civilization" \
  --kind book \
  --author "Lewis Mumford" \
  --tags "technology-history,cities,modernity"
```

Update progress:

```bash
reading-arc --data reading_arc.json progress 1 60 --notes "Finished the chapter on technical systems."
```

Create a weekly plan:

```bash
reading-arc --data reading_arc.json plan 2026-W24 "Technical systems and public life" \
  --items 1,2 \
  --goal "Finish selected chapters and write a one-page note."
```

Validate and export:

```bash
reading-arc --data reading_arc.json check
reading-arc --data reading_arc.json export --output reading_plan.md
```

## Data Format

The data file is plain JSON with `items` and `weekly_plans`. See [docs/DATA.md](docs/DATA.md) for the full contract.

## Tests

```bash
python -m compileall -q reading_arc.py tests
python -m unittest discover -s tests
python reading_arc.py --data examples/reading_arc.example.json check
```

## Limits

- Local single-user JSON storage only.
- No metadata scraping or webpage downloading.
- Markdown export is designed for planning and reporting, not as a full knowledge-base system.

## License

MIT License
