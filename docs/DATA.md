# 数据契约 / Data Contract

## 中文

`reading-arc` 使用本地 JSON 文件保存数据。顶层字段：

- `items`: 阅读条目数组。
- `weekly_plans`: 周计划数组。

### Item 字段

- `id`: 整数，唯一。
- `title`: 标题。
- `kind`: `book` 或 `article`。
- `author`: 作者，可为空。
- `url`: 链接，可为空。
- `tags`: 字符串数组。
- `status`: `todo`、`reading`、`done`、`paused`。
- `progress`: 0 到 100 的整数。
- `notes`: 备注。
- `added_at`: ISO 日期。
- `updated_at`: ISO 日期。

### Weekly Plan 字段

- `week`: ISO 周，例如 `2026-W24`。
- `theme`: 周主题。
- `item_ids`: 条目 ID 数组。
- `goal`: 本周目标。
- `created_at`: ISO 日期。

运行 `reading-arc --data reading_arc.json check` 可以检查重复 ID、无效字段和缺失引用。

## English

`reading-arc` stores data in a local JSON file. Top-level fields:

- `items`: reading items.
- `weekly_plans`: weekly plans.

### Item Fields

- `id`: unique integer.
- `title`: title.
- `kind`: `book` or `article`.
- `author`: optional author.
- `url`: optional URL.
- `tags`: string array.
- `status`: `todo`, `reading`, `done`, or `paused`.
- `progress`: integer from 0 to 100.
- `notes`: notes.
- `added_at`: ISO date.
- `updated_at`: ISO date.

### Weekly Plan Fields

- `week`: ISO week such as `2026-W24`.
- `theme`: weekly theme.
- `item_ids`: item IDs.
- `goal`: weekly goal.
- `created_at`: ISO date.

Run `reading-arc --data reading_arc.json check` to validate duplicate IDs, invalid fields, and missing references.
