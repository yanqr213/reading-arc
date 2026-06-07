#!/usr/bin/env python3
"""reading-arc: a tiny CLI for technology-humanities reading plans."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any


APP_NAME = "reading-arc"
DEFAULT_DATA = {
    "items": [],
    "weekly_plans": [],
}
VALID_KINDS = {"book", "article"}
VALID_STATUSES = {"todo", "reading", "done", "paused"}
WEEK_RE = re.compile(r"^\d{4}-W\d{2}$")


@dataclass
class Store:
    path: Path
    data: dict[str, Any]


def parse_tags(raw: str | None) -> list[str]:
    if not raw:
        return []
    seen: set[str] = set()
    tags: list[str] = []
    for part in raw.replace("，", ",").split(","):
        tag = part.strip()
        if tag and tag not in seen:
            seen.add(tag)
            tags.append(tag)
    return tags


def today() -> str:
    return date.today().isoformat()


def load_store(path: str | Path) -> Store:
    data_path = Path(path)
    if not data_path.exists():
        return Store(data_path, json.loads(json.dumps(DEFAULT_DATA)))
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"数据文件不是有效 JSON: {data_path} ({exc})") from exc

    data.setdefault("items", [])
    data.setdefault("weekly_plans", [])
    normalize_store(data)
    return Store(data_path, data)


def save_store(store: Store) -> None:
    store.path.parent.mkdir(parents=True, exist_ok=True)
    store.path.write_text(
        json.dumps(store.data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def next_id(items: list[dict[str, Any]]) -> int:
    return max((int(item.get("id", 0)) for item in items), default=0) + 1


def find_item(store: Store, item_id: int) -> dict[str, Any]:
    for item in store.data["items"]:
        if int(item["id"]) == item_id:
            return item
    raise SystemExit(f"未找到条目 #{item_id}")


def normalize_status(status: str) -> str:
    if status not in VALID_STATUSES:
        raise SystemExit(f"状态必须是: {', '.join(sorted(VALID_STATUSES))}")
    return status


def normalize_week(week: str) -> str:
    if not WEEK_RE.match(week):
        raise SystemExit("周计划必须使用 ISO 周格式，例如 2026-W24")
    year, week_number = week.split("-W", 1)
    try:
        datetime.strptime(f"{year} {week_number} 1", "%G %V %u")
    except ValueError as exc:
        raise SystemExit(f"无效 ISO 周: {week}") from exc
    return week


def normalize_store(data: dict[str, Any]) -> None:
    for item in data.get("items", []):
        item.setdefault("kind", "book")
        item.setdefault("author", "")
        item.setdefault("url", "")
        item.setdefault("tags", [])
        item.setdefault("status", "todo")
        item.setdefault("progress", 0)
        item.setdefault("notes", "")
        item.setdefault("added_at", today())
        item.setdefault("updated_at", item.get("added_at", today()))
    for plan in data.get("weekly_plans", []):
        plan.setdefault("goal", "")
        plan.setdefault("item_ids", [])
        plan.setdefault("created_at", today())


def validate_store(store: Store) -> list[str]:
    issues: list[str] = []
    seen_ids: set[int] = set()
    item_ids: set[int] = set()

    for item in store.data["items"]:
        try:
            item_id = int(item["id"])
        except (KeyError, TypeError, ValueError):
            issues.append(f"item has invalid id: {item!r}")
            continue
        if item_id in seen_ids:
            issues.append(f"duplicate item id: {item_id}")
        seen_ids.add(item_id)
        item_ids.add(item_id)

        if item.get("kind") not in VALID_KINDS:
            issues.append(f"item #{item_id} has invalid kind: {item.get('kind')}")
        if item.get("status") not in VALID_STATUSES:
            issues.append(f"item #{item_id} has invalid status: {item.get('status')}")
        progress = item.get("progress")
        if not isinstance(progress, int) or progress < 0 or progress > 100:
            issues.append(f"item #{item_id} has invalid progress: {progress}")

    for plan in store.data["weekly_plans"]:
        week = plan.get("week", "")
        try:
            normalize_week(str(week))
        except SystemExit:
            issues.append(f"plan has invalid week: {week}")
        for raw_id in plan.get("item_ids", []):
            try:
                item_id = int(raw_id)
            except (TypeError, ValueError):
                issues.append(f"plan {week} references invalid item id: {raw_id}")
                continue
            if item_id not in item_ids:
                issues.append(f"plan {week} references missing item #{item_id}")

    return issues


def add_item(args: argparse.Namespace) -> int:
    store = load_store(args.data)
    item = {
        "id": next_id(store.data["items"]),
        "title": args.title,
        "kind": args.kind,
        "author": args.author or "",
        "url": args.url or "",
        "tags": parse_tags(args.tags),
        "status": normalize_status(args.status),
        "progress": max(0, min(100, args.progress)),
        "notes": args.notes or "",
        "added_at": today(),
        "updated_at": today(),
    }
    store.data["items"].append(item)
    save_store(store)
    print(f"已添加 #{item['id']}: {item['title']}")
    return 0


def list_items(args: argparse.Namespace) -> int:
    store = load_store(args.data)
    items = store.data["items"]
    if args.kind:
        items = [item for item in items if item.get("kind") == args.kind]
    if args.tag:
        items = [item for item in items if args.tag in item.get("tags", [])]
    if args.status:
        items = [item for item in items if item.get("status") == args.status]
    if args.query:
        query = args.query.lower()
        items = [
            item
            for item in items
            if query in item.get("title", "").lower()
            or query in item.get("author", "").lower()
            or query in item.get("notes", "").lower()
        ]

    if not items:
        print("暂无匹配条目。")
        return 0

    for item in sorted(items, key=lambda row: int(row["id"])):
        tags = ", ".join(item.get("tags", [])) or "-"
        progress = f"{item.get('progress', 0)}%"
        print(
            f"#{item['id']} [{item['kind']}] {item['title']} "
            f"({item['status']}, {progress}) tags: {tags}"
        )
    return 0


def edit_item(args: argparse.Namespace) -> int:
    store = load_store(args.data)
    item = find_item(store, args.id)
    if args.title is not None:
        item["title"] = args.title
    if args.kind is not None:
        item["kind"] = args.kind
    if args.author is not None:
        item["author"] = args.author
    if args.url is not None:
        item["url"] = args.url
    if args.tags is not None:
        item["tags"] = parse_tags(args.tags)
    if args.status is not None:
        item["status"] = normalize_status(args.status)
    if args.progress is not None:
        item["progress"] = max(0, min(100, args.progress))
    if args.notes is not None:
        item["notes"] = args.notes
    if item["progress"] >= 100:
        item["status"] = "done"
    item["updated_at"] = today()
    save_store(store)
    print(f"已编辑 #{item['id']}: {item['title']}")
    return 0


def remove_item(args: argparse.Namespace) -> int:
    store = load_store(args.data)
    item = find_item(store, args.id)
    store.data["items"] = [
        row for row in store.data["items"] if int(row["id"]) != int(args.id)
    ]
    for plan in store.data["weekly_plans"]:
        plan["item_ids"] = [
            item_id for item_id in plan.get("item_ids", []) if int(item_id) != int(args.id)
        ]
    save_store(store)
    print(f"已删除 #{item['id']}: {item['title']}")
    return 0


def update_progress(args: argparse.Namespace) -> int:
    store = load_store(args.data)
    item = find_item(store, args.id)
    item["progress"] = max(0, min(100, args.progress))
    if args.status:
        item["status"] = normalize_status(args.status)
    elif item["progress"] >= 100:
        item["status"] = "done"
    elif item["progress"] > 0 and item.get("status") == "todo":
        item["status"] = "reading"
    if args.notes:
        item["notes"] = args.notes
    item["updated_at"] = today()
    save_store(store)
    print(f"已更新 #{item['id']}: {item['title']} -> {item['progress']}%")
    return 0


def add_plan(args: argparse.Namespace) -> int:
    store = load_store(args.data)
    week = normalize_week(args.week)
    item_ids = [int(raw.strip()) for raw in args.items.split(",") if raw.strip()]
    for item_id in item_ids:
        find_item(store, item_id)

    plan = {
        "week": week,
        "theme": args.theme,
        "item_ids": item_ids,
        "goal": args.goal or "",
        "created_at": today(),
    }
    store.data["weekly_plans"].append(plan)
    save_store(store)
    print(f"已添加周计划 {plan['week']}: {plan['theme']}")
    return 0


def show_plan(args: argparse.Namespace) -> int:
    store = load_store(args.data)
    plans = store.data["weekly_plans"]
    if args.week:
        plans = [plan for plan in plans if plan.get("week") == args.week]
    if not plans:
        print("暂无匹配周计划。")
        return 0

    titles = {int(item["id"]): item["title"] for item in store.data["items"]}
    for plan in plans:
        print(f"{plan['week']} | {plan['theme']}")
        if plan.get("goal"):
            print(f"  目标: {plan['goal']}")
        for item_id in plan.get("item_ids", []):
            print(f"  - #{item_id} {titles.get(int(item_id), '已删除条目')}")
    return 0


def show_stats(args: argparse.Namespace) -> int:
    store = load_store(args.data)
    items = store.data["items"]
    status_counts = {status: 0 for status in sorted(VALID_STATUSES)}
    kind_counts = {kind: 0 for kind in sorted(VALID_KINDS)}
    tag_counts: dict[str, int] = {}
    for item in items:
        status_counts[item.get("status", "todo")] = status_counts.get(item.get("status", "todo"), 0) + 1
        kind_counts[item.get("kind", "book")] = kind_counts.get(item.get("kind", "book"), 0) + 1
        for tag in item.get("tags", []):
            tag_counts[tag] = tag_counts.get(tag, 0) + 1

    avg_progress = (
        sum(int(item.get("progress", 0)) for item in items) / len(items)
        if items
        else 0.0
    )
    print(f"条目总数: {len(items)}")
    print(f"周计划数: {len(store.data['weekly_plans'])}")
    print(f"平均进度: {avg_progress:.1f}%")
    print("状态: " + ", ".join(f"{key}={value}" for key, value in sorted(status_counts.items())))
    print("类型: " + ", ".join(f"{key}={value}" for key, value in sorted(kind_counts.items())))
    top_tags = sorted(tag_counts.items(), key=lambda item: (-item[1], item[0]))[: args.top_tags]
    if top_tags:
        print("高频标签: " + ", ".join(f"{tag}({count})" for tag, count in top_tags))
    return 0


def check_store(args: argparse.Namespace) -> int:
    store = load_store(args.data)
    issues = validate_store(store)
    if not issues:
        print("数据检查通过。")
        return 0
    for issue in issues:
        print(f"ERROR: {issue}", file=sys.stderr)
    return 1


def markdown_for_item(item: dict[str, Any]) -> str:
    tags = " ".join(f"#{tag}" for tag in item.get("tags", [])) or "-"
    link = f" [{item['url']}]({item['url']})" if item.get("url") else ""
    author = f" - {item['author']}" if item.get("author") else ""
    notes = f"\n  - 备注: {item['notes']}" if item.get("notes") else ""
    return (
        f"- **#{item['id']} {item['title']}**{author}{link}\n"
        f"  - 类型: {item['kind']} | 状态: {item['status']} | 进度: {item['progress']}%\n"
        f"  - 标签: {tags}{notes}"
    )


def export_markdown(args: argparse.Namespace) -> int:
    store = load_store(args.data)
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "# Reading Arc 阅读计划",
        "",
        f"> 导出时间: {generated_at}",
        "",
        "## 阅读条目",
        "",
    ]

    if store.data["items"]:
        lines.extend(markdown_for_item(item) for item in store.data["items"])
    else:
        lines.append("_暂无阅读条目。_")

    lines.extend(["", "## 每周计划", ""])
    titles = {int(item["id"]): item["title"] for item in store.data["items"]}
    if store.data["weekly_plans"]:
        for plan in store.data["weekly_plans"]:
            lines.append(f"### {plan['week']} - {plan['theme']}")
            if plan.get("goal"):
                lines.append(f"- 目标: {plan['goal']}")
            for item_id in plan.get("item_ids", []):
                lines.append(f"- #{item_id} {titles.get(int(item_id), '已删除条目')}")
            lines.append("")
    else:
        lines.append("_暂无周计划。_")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"已导出 Markdown: {output}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=APP_NAME,
        description="科技人文阅读计划管理 CLI",
    )
    parser.add_argument(
        "--data",
        default="reading_arc.json",
        help="数据文件路径，默认 reading_arc.json",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add = subparsers.add_parser("add", help="添加一本书或一篇文章")
    add.add_argument("title", help="标题")
    add.add_argument("--kind", choices=["book", "article"], default="book")
    add.add_argument("--author", default="")
    add.add_argument("--url", default="")
    add.add_argument("--tags", default="", help="逗号分隔的主题标签")
    add.add_argument("--status", default="todo", help="todo/reading/done/paused")
    add.add_argument("--progress", type=int, default=0)
    add.add_argument("--notes", default="")
    add.set_defaults(func=add_item)

    list_cmd = subparsers.add_parser("list", help="列出阅读条目")
    list_cmd.add_argument("--kind", choices=sorted(VALID_KINDS), help="按类型筛选")
    list_cmd.add_argument("--tag", help="按标签筛选")
    list_cmd.add_argument("--status", help="按状态筛选")
    list_cmd.add_argument("--query", help="按标题、作者或备注搜索")
    list_cmd.set_defaults(func=list_items)

    edit = subparsers.add_parser("edit", help="编辑阅读条目")
    edit.add_argument("id", type=int)
    edit.add_argument("--title")
    edit.add_argument("--kind", choices=sorted(VALID_KINDS))
    edit.add_argument("--author")
    edit.add_argument("--url")
    edit.add_argument("--tags", help="替换为逗号分隔的主题标签")
    edit.add_argument("--status")
    edit.add_argument("--progress", type=int)
    edit.add_argument("--notes")
    edit.set_defaults(func=edit_item)

    remove = subparsers.add_parser("remove", help="删除阅读条目并从周计划中移除引用")
    remove.add_argument("id", type=int)
    remove.set_defaults(func=remove_item)

    progress = subparsers.add_parser("progress", help="更新阅读进度")
    progress.add_argument("id", type=int)
    progress.add_argument("progress", type=int)
    progress.add_argument("--status", help="todo/reading/done/paused")
    progress.add_argument("--notes", default="")
    progress.set_defaults(func=update_progress)

    plan = subparsers.add_parser("plan", help="添加每周计划")
    plan.add_argument("week", help="ISO 周，例如 2026-W24")
    plan.add_argument("theme", help="本周主题")
    plan.add_argument("--items", required=True, help="逗号分隔的条目 ID")
    plan.add_argument("--goal", default="")
    plan.set_defaults(func=add_plan)

    show = subparsers.add_parser("show-plan", help="查看每周计划")
    show.add_argument("--week", help="按 ISO 周筛选")
    show.set_defaults(func=show_plan)

    stats = subparsers.add_parser("stats", help="显示阅读库统计")
    stats.add_argument("--top-tags", type=int, default=8)
    stats.set_defaults(func=show_stats)

    check = subparsers.add_parser("check", help="检查数据文件一致性")
    check.set_defaults(func=check_store)

    export = subparsers.add_parser("export", help="导出 Markdown")
    export.add_argument("--output", default="reading_arc.md")
    export.set_defaults(func=export_markdown)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
