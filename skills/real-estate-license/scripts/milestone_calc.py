# -*- coding: utf-8 -*-
"""节点倒排计算器：以申请受理日为 0，输出相对时间线 Markdown。

用法：
    python3 milestone_calc.py                 # 全量节点
    python3 milestone_calc.py --parallel      # 仅可并行节点
    python3 milestone_calc.py --anchor 2026-12-20 --output plan.md
"""
from __future__ import annotations
import argparse, json, sys
from datetime import date, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data import MILESTONES, SOURCE_NOTE, VERSION  # noqa: E402


def parse_anchor(s: str):
    y, m, d = map(int, s.split("-"))
    return date(y, m, d)


def main() -> None:
    ap = argparse.ArgumentParser(description="compute milestone timeline")
    ap.add_argument("--parallel", action="store_true", help="only parallelizable milestones")
    ap.add_argument("--anchor", help="受理日 YYYY-MM-DD；给定时计算绝对日期")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--output")
    a = ap.parse_args()
    anchor = parse_anchor(a.anchor) if a.anchor else None
    rows = [m for m in MILESTONES if (not a.parallel or m[3])]
    items = []
    for name, desc, offset, parallel, src in rows:
        item = {
            "节点": name, "说明": desc,
            "相对日": offset,
            "可并行": "是" if parallel else "否",
            "来源": src,
        }
        if anchor:
            item["日期"] = (anchor + timedelta(days=offset)).isoformat()
        items.append(item)
    if a.json:
        text = json.dumps(items, ensure_ascii=False, indent=2)
    else:
        has_date = anchor is not None
        header = "| 节点 | 说明 | " + ("日期 | " if has_date else "") + "相对日 | 可并行 | 来源 |"
        sep = "|---|---|" + ("---|" if has_date else "") + "---|---|---|"
        lines = [
            "# 现售备案节点倒排", "",
            f"> 数据版本 {VERSION}。{SOURCE_NOTE}",
            "> 天数为用户实测/经验相对值，非法定时限；以属地现行规定为准。", "",
            header, sep,
        ]
        for it in items:
            cells = [it["节点"], it["说明"]]
            if has_date:
                cells.append(it["日期"])
            cells += [f"{it['相对日']:+d} 天", it["可并行"], it["来源"]]
            cells = [c.replace("|", "\\|") for c in cells]
            lines.append("| " + " | ".join(cells) + " |")
        lines += ["", f"共 {len(items)} 个节点。"]
        text = "\n".join(lines)
    if a.output:
        Path(a.output).write_text(text, encoding="utf-8")
        print(f"written: {a.output} ({len(items)} nodes)")
    else:
        print(text)


if __name__ == "__main__":
    main()
