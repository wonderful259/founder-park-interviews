# scripts

本目录是生成公开库所用的脚本（MIT）。公开仓库只保存最终结果，不包含微信后台原始 JSON、浏览器状态、Excel 数据和工作日志。

## 文件

- `wechat_md.py`：公众号 HTML → Markdown 转换与基础清理。
- `promo_clean.py`：清理历史模板尾注（招群、报名二维码、活动推广）。
- `build_library.py`：读取本地归档 `FP_ARCHIVE`（默认 `/tmp/fp-archive`，含 `fp-all-publish-parsed.json`、`bodies/*.html.gz`），生成 Markdown、图片与 `manifest.json`。数据未随仓库提供时，此脚本不能单独复跑。
- `selection_config.py`：2023-03-14 至 2025 年人工核对后的收录清单与元数据（2023-03-14 之前按负责人意见排除）。
- `make_selection.py`：把 `selection_config.py` 解析成 `selection_history.json`。
- `extra_2026.json`：2026 年 47 篇内部主表之外补充的访谈、圆桌、演讲与闭门会记录。
- `interviews_curated_2026.py`：2026 年内部 47 篇主表的核对信息。
- `finalize_docs.py`：生成 `manifest.json` 的统计、`llms.txt`、`llms-full.txt`、`README.md`。
- `make_inclusion_log.py`：生成 2,148 篇文章的收录/排除清单。
- `validate.py`：字段、路径、图片、模板残留与隐私正则校验。
- `apply_promo_clean.py` / `cleanup_assets.py` / `refresh_manifest.py`：对已有 Markdown 做补救清理、清理未引用图片、刷新 manifest 中的图片数与字符数。

## 复跑顺序

```bash
python3 scripts/make_selection.py     # 如修改了 selection_config.py
python3 scripts/build_library.py      # 需要本地 FP_ARCHIVE 归档
python3 scripts/apply_promo_clean.py  # 仅对已有 Markdown 做补救清理时使用
python3 scripts/cleanup_assets.py
python3 scripts/refresh_manifest.py
python3 scripts/validate.py
python3 scripts/make_inclusion_log.py
python3 scripts/finalize_docs.py
```

`make_inclusion_log.py` 默认读取工作区的 `FP_2026年创业者采访清单_20261229_dsh.xlsx`，可用环境变量 `FP_2026_XLSX` 指定路径。
