import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

import reading_arc


def run_cli(args: list[str]) -> int:
    with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
        return reading_arc.main(args)


class ReadingArcTest(unittest.TestCase):
    def test_add_progress_plan_and_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            data = tmp_path / "data.json"
            output = tmp_path / "out.md"

            self.assertEqual(
                run_cli(
                    [
                        "--data",
                        str(data),
                        "add",
                        "赛博空间的公共性",
                        "--kind",
                        "article",
                        "--tags",
                        "网络社会,公共领域",
                        "--progress",
                        "10",
                    ]
                ),
                0,
            )
            self.assertEqual(
                run_cli(
                    [
                        "--data",
                        str(data),
                        "edit",
                        "1",
                        "--notes",
                        "加入公共领域案例",
                        "--tags",
                        "网络社会,公共领域,技术人文",
                    ]
                ),
                0,
            )
            self.assertEqual(
                run_cli(["--data", str(data), "progress", "1", "100"]),
                0,
            )
            self.assertEqual(
                run_cli(
                    [
                        "--data",
                        str(data),
                        "plan",
                        "2026-W24",
                        "平台与公共性",
                        "--items",
                        "1",
                        "--goal",
                        "读完并写 300 字摘要",
                    ]
                ),
                0,
            )
            self.assertEqual(
                run_cli(
                    ["--data", str(data), "export", "--output", str(output)]
                ),
                0,
            )

            payload = json.loads(data.read_text(encoding="utf-8"))
            self.assertEqual(payload["items"][0]["status"], "done")
            self.assertEqual(payload["items"][0]["notes"], "加入公共领域案例")
            self.assertEqual(payload["weekly_plans"][0]["theme"], "平台与公共性")
            markdown = output.read_text(encoding="utf-8")
            self.assertIn("赛博空间的公共性", markdown)
            self.assertIn("平台与公共性", markdown)

            self.assertEqual(run_cli(["--data", str(data), "check"]), 0)
            self.assertEqual(run_cli(["--data", str(data), "stats"]), 0)

    def test_remove_item_updates_plans(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            data = tmp_path / "data.json"
            self.assertEqual(run_cli(["--data", str(data), "add", "Book A"]), 0)
            self.assertEqual(run_cli(["--data", str(data), "add", "Book B"]), 0)
            self.assertEqual(
                run_cli(
                    ["--data", str(data), "plan", "2026-W24", "Theme", "--items", "1,2"]
                ),
                0,
            )
            self.assertEqual(run_cli(["--data", str(data), "remove", "1"]), 0)

            payload = json.loads(data.read_text(encoding="utf-8"))
            self.assertEqual([item["id"] for item in payload["items"]], [2])
            self.assertEqual(payload["weekly_plans"][0]["item_ids"], [2])

    def test_check_fails_for_broken_plan_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "broken.json"
            data.write_text(
                json.dumps(
                    {
                        "items": [{"id": 1, "title": "A", "kind": "book", "status": "todo", "progress": 0}],
                        "weekly_plans": [{"week": "2026-W24", "theme": "T", "item_ids": [99]}],
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(run_cli(["--data", str(data), "check"]), 1)

    def test_invalid_week_is_rejected(self):
        with self.assertRaises(SystemExit):
            reading_arc.normalize_week("2026-W99")


if __name__ == "__main__":
    unittest.main()
