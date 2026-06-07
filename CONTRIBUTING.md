# 贡献指南 / Contributing

## 中文

感谢改进 `reading-arc`。

本地验证：

```bash
python -m compileall -q reading_arc.py tests
python -m unittest discover -s tests
python reading_arc.py --data examples/reading_arc.example.json check
```

原则：

- 保持零运行时依赖，除非收益非常明确。
- 数据格式变更必须更新 `docs/DATA.md`。
- 新命令或新字段必须有测试。
- CLI 输出应保持适合终端和文档引用。

## English

Thanks for improving `reading-arc`.

Local checks:

```bash
python -m compileall -q reading_arc.py tests
python -m unittest discover -s tests
python reading_arc.py --data examples/reading_arc.example.json check
```

Principles:

- Keep runtime dependencies at zero unless the benefit is clear.
- Update `docs/DATA.md` for data-format changes.
- Add tests for new commands or fields.
- Keep CLI output readable in terminals and docs.
