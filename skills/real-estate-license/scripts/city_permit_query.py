#!/usr/bin/env python3
"""查询 33 城 × 3 事项官方办事指南模板（流程 / 材料 / 完结时限）。

数据源：../references/city-permit-templates.json（与 .md 同构、同一数据对象）。
纯标准库。只做检索与呈现，不推断、不跨城补全、不改写官方表述。
"""
import argparse
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "references" / "city-permit-templates.json"
NA = "未找到来源"


def load():
    with DATA.open(encoding="utf-8") as f:
        return json.load(f)


def fmt(v):
    return NA if v is None or v == "" else str(v)


def src(d, sid):
    """返回 [Sxx] 及对应 URL；无编号则原样返回。"""
    if not sid:
        return ""
    m = {s["id"]: s for s in d["sources"]}
    s = m.get(sid)
    return f"[{sid}] {s['url']}" if s else f"[{sid}]（台账中无此编号）"


def print_header(d, r):
    print(f"# {r['city']} · {r['matter_name_official']}（{r['matter']}）")
    print(f"- 状态：{r['status']}")
    print(f"- 主管部门：{fmt(r['authority'])}")
    print(f"- 指南标题：{fmt(r['guide_title'])}")
    print(f"- 指南 URL：{fmt(r['guide_url'])}")
    print(f"- 检索日期：{d['retrieval_date']}")
    if r["conflict_note"]:
        print(f"- ⚠️ 口径冲突，需窗口核验：{r['conflict_note']}")
    print()


def print_detail(d, r, with_url=False):
    print_header(d, r)
    s = lambda sid: src(d, sid) if with_url else (f"[{sid}]" if sid else "")

    print("## 流程节点")
    if r["process_nodes"]:
        print("| 顺序 | 环节名称 | 办理主体 | 官方表述 | 来源 |")
        print("|---|---|---|---|---|")
        for n in r["process_nodes"]:
            print(f"| {n['seq']} | {fmt(n['node_name'])} | {fmt(n['actor'])} | "
                  f"{fmt(n['official_text'])} | {s(n['source_id'])} |")
    else:
        print(NA)
    print()

    print("## 所需资料")
    if r["materials"]:
        print("| 序号 | 材料官方名称 | 份数 | 原件/复印件 | 是否需盖章 | 来源 |")
        print("|---|---|---|---|---|---|")
        for m in r["materials"]:
            print(f"| {m['seq']} | {fmt(m['material_name'])} | {fmt(m['copies'])} | "
                  f"{fmt(m['original_or_copy'])} | {fmt(m['seal_required'])} | {s(m['source_id'])} |")
    else:
        print(NA)
    print()

    t = r["time_limit"]
    print("## 完结时间")
    print("| 类别 | 值 | 来源 |")
    print("|---|---|---|")
    print(f"| 法定时限 | {fmt(t['statutory'])} | {s(t['source_id'])} |")
    print(f"| 承诺办结时限 | {fmt(t['committed'])} | {s(t['source_id'])} |")
    print(f"| 实操时长（仅官方公开口径） | {fmt(t['actual_duration'])} | {s(t['source_id'])} |")
    print(f"| 起算点 | {fmt(t['start_point'])} | {s(t['source_id'])} |")
    print()
    print(f"## 属地补充\n\n{fmt(r['local_supplement'])}\n")


def cmd_list(d):
    print(f"| 城市 | 事项 | 状态 | 法定时限 | 承诺时限 |")
    print("|---|---|---|---|---|")
    for r in d["records"]:
        t = r["time_limit"]
        print(f"| {r['city']} | {r['matter_name_official']} | {r['status']} | "
              f"{fmt(t['statutory'])} | {fmt(t['committed'])} |")


def cmd_sources(d):
    print("| 编号 | 机构 | 标题 | URL | 发布日期 | 检索日期 | 覆盖字段 |")
    print("|---|---|---|---|---|---|---|")
    for s in d["sources"]:
        print(f"| {s['id']} | {fmt(s['org'])} | {fmt(s['title'])} | {fmt(s['url'])} | "
              f"{fmt(s['publish_date'])} | {fmt(s['retrieval_date'])} | {fmt(s['covered_fields'])} |")


def cmd_gaps(d):
    print("| 城市 | 事项 | 缺失字段 | 已检索入口 | 卡点原因 | 建议核验动作 |")
    print("|---|---|---|---|---|---|")
    for g in d["_gaps"]:
        print(f"| {fmt(g['city'])} | {fmt(g['matter'])} | {fmt(g['missing_fields'])} | "
              f"{fmt(g['searched_entries'])} | {fmt(g['blocker'])} | {fmt(g['suggested_action'])} |")


def cmd_compare(d, matter):
    rows = [r for r in d["records"] if r["matter"] == matter]
    if not rows:
        print(f"无事项 {matter}", file=sys.stderr)
        return 1
    print(f"# 横向时限比对 · {d['matters'][matter]}（仅台账中确有的值）\n")
    print("| 城市 | 法定时限 | 承诺办结时限 | 状态 | 口径冲突 |")
    print("|---|---|---|---|---|")
    for r in rows:
        t = r["time_limit"]
        print(f"| {r['city']} | {fmt(t['statutory'])} | {fmt(t['committed'])} | "
              f"{r['status']} | {fmt(r['conflict_note'])} |")
    return 0


def main():
    p = argparse.ArgumentParser(description="33 城销售许可官方模板查询")
    p.add_argument("--city", help="城市名，如 武汉")
    p.add_argument("--matter", choices=["presale", "spotsale", "industrial"], help="事项代码")
    p.add_argument("--list", action="store_true", help="列出城市 × 事项矩阵与时限")
    p.add_argument("--sources", action="store_true", help="输出来源台账")
    p.add_argument("--gaps", action="store_true", help="输出缺口清单")
    p.add_argument("--compare", choices=["presale", "spotsale", "industrial"], help="横向比对某事项时限")
    p.add_argument("--with-url", action="store_true", help="详情内直接展开来源 URL")
    p.add_argument("--json", action="store_true", help="原样输出对应 JSON 片段")
    a = p.parse_args()
    d = load()

    if a.sources:
        if a.json:
            print(json.dumps(d["sources"], ensure_ascii=False, indent=2))
        else:
            cmd_sources(d)
        return 0
    if a.gaps:
        if a.json:
            print(json.dumps(d["_gaps"], ensure_ascii=False, indent=2))
        else:
            cmd_gaps(d)
        return 0
    if a.compare:
        return cmd_compare(d, a.compare)
    if a.list:
        if a.json:
            print(json.dumps(d["records"], ensure_ascii=False, indent=2))
        else:
            cmd_list(d)
        return 0

    if not a.city or not a.matter:
        p.error("详情查询需同时给 --city 与 --matter（或用 --list/--sources/--gaps/--compare）")
    if a.city not in d["cities"]:
        print(f"城市 {a.city} 不在清单：{', '.join(d['cities'])}", file=sys.stderr)
        return 1
    r = next((x for x in d["records"] if x["city"] == a.city and x["matter"] == a.matter), None)
    if r is None:
        print(f"未找到 {a.city} × {a.matter} 记录", file=sys.stderr)
        return 1
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print_detail(d, r, a.with_url)
    return 0


if __name__ == "__main__":
    sys.exit(main())
