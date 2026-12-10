# -*- coding: utf-8 -*-
"""材料清单生成器：按项目画像过滤并输出 Markdown 清单。

用法：
    python3 checklist_gen.py --split            # 仅分割销售项目适用的材料
    python3 checklist_gen.py --output out.md    # 输出到文件
    python3 checklist_gen.py --json             # 输出 JSON
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data import MATERIALS, SOURCE_NOTE, VERSION  # noqa: E402

SPLIT_RELATED = {"物业方案", "房产测绘成果报告", "武汉平台要求的特有材料"}


def build(split: bool) -> list[dict]:
    rows = []
    for name, dept, req, reject, src, need_check in MATERIALS:
        if split is False and name in SPLIT_RELATED:
            continue
        rows.append({
            "材料": name, "出具部门": dept, "关键要求": req,
            "常见退回点": reject, "来源": src,
            "需核验": "是" if need_check else "否",
        })
    return rows


def to_markdown(rows: list[dict], split: bool) -> str:
    scope = "分割销售项目" if split else "全部项目（不含分割销售专用项）"
    lines = [
        f"# 现售备案材料清单 · {scope}", "",
        f"> 数据版本 {VERSION}。{SOURCE_NOTE}", "",
        "| # | 材料 | 出具部门 | 关键要求 | 常见退回点 | 来源 |",
        "|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(rows, 1):
        cells = [r["材料"], r["出具部门"], r["关键要求"] or "—", r["常见退回点"] or "—", r["来源"]]
        cells = [c.replace("|", "\\|") for c in cells]
        lines.append(f"| {i} | " + " | ".join(cells) + " |")
    lines += ["", f"共 {len(rows)} 项。具体以武汉市住房和城市更新局现行要求为准。"]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="generate spot-sale filing material checklist")
    ap.add_argument("--split", action="store_true", help="include split-sale specific materials")
    ap.add_argument("--json", action="store_true", help="output JSON instead of Markdown")
    ap.add_argument("--output", help="write to file instead of stdout")
    a = ap.parse_args()
    rows = build(a.split)
    text = json.dumps(rows, ensure_ascii=False, indent=2) if a.json else to_markdown(rows, a.split)
    if a.output:
        Path(a.output).write_text(text, encoding="utf-8")
        print(f"written: {a.output} ({len(rows)} items)")
    else:
        print(text)


if __name__ == "__main__":
    main()
