# -*- coding: utf-8 -*-
"""合规自查：按项目条件 + 城市 + 取证时点，输出红线、新老规判定、定金上限与五段式结果。

用法：
    python3 compliance_audit.py --city 苏州 --permit-date 2026-10-01 --deposit-ratio 0.05
    python3 compliance_audit.py --city 武汉 --type industrial --split --five-section
    python3 compliance_audit.py --city 北京 --permit-date 2026-07-01 --json
    python3 compliance_audit.py --json

关键判定：
  - 新老划断以 2026-08-28 为界，基准是建设工程规划许可证取得日。
  - 城市参数只做分档，国家底线对所有城市适用。
  - 工业厂房分割与商品房预售体系不同，绝不套用住宅逻辑。
  - 未提供工规证日期时不做新老规判定，明确提示补充。
"""
from __future__ import annotations
import argparse, json, sys
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data import (  # noqa: E402
    REDLINES, POLICIES, SOURCE_NOTE, VERSION,
    CUTOFF_DATE, CUTOFF_BASIS, NATIONAL_BASELINE,
    CITY_PARAMS, INDUSTRIAL_SPLIT, RESIDENTIAL_NODES, MILESTONES,
)

# 条件 -> 命中红线索引（对应 REDLINES 下标，用户实操经验）
TRIGGERS = {
    "split": [2, 3],           # 分割销售：批文前置、用途命名
    "unfinished": [],          # 未竣工：现售路径不适用
    "no_qualification": [0],   # 无资质
    "first_registration": [1], # 首登：略图重做
}


def parse_date(value: str | None):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise SystemExit(f"日期格式错误：{value}（应为 YYYY-MM-DD）")


def decide_era(permit_date) -> tuple[str, str, str]:
    """返回 (判定, 类别, 提示)。"""
    if permit_date is None:
        return ("无法判定", "未提供工规证日期",
                "新旧规判定须以建设工程规划许可证取得日为基准；请补 --permit-date，不凭空假设。")
    if permit_date.isoformat() < CUTOFF_DATE:
        return ("老项目", f"{permit_date.isoformat()} 早于 {CUTOFF_DATE}",
                f"按原政策执行（{CUTOFF_BASIS}）。城市参数表中的定金/封顶/解监为新规口径，不直接套用。")
    return ("新项目", f"{permit_date.isoformat()} 不早于 {CUTOFF_DATE}",
            "按新规：封顶预售 + 全额资金监管 + 现房优先 + 定金分档。")


def check_deposit(ratio: float | None, cap: int | None, cap_display: str) -> tuple[str, bool]:
    """返回 (结论, 是否命中红线)。"""
    if ratio is None:
        return ("未提供拟收定金比例，未做上限比对（不假设）。", False)
    if cap is None:
        return (f"拟收 {ratio*100:g}%；该市未设统一上限，须核验属地执行口径。", False)
    if ratio * 100 > cap + 1e-9:
        return (f"拟收 {ratio*100:g}% 超过该市上限 {cap_display}，须下调。", True)
    return (f"拟收 {ratio*100:g}% 未超该市上限 {cap_display}。", False)


def build_result(a) -> dict:
    flags = {"split": a.split, "unfinished": a.unfinished,
             "no_qualification": a.no_qualification, "first_registration": a.first_registration}
    permit_date = parse_date(a.permit_date)
    era, era_basis, era_note = decide_era(permit_date)

    city = a.city
    known_city = city in CITY_PARAMS and CITY_PARAMS[city][8]
    template_only = city in CITY_PARAMS and not CITY_PARAMS[city][8]
    ptype = a.type
    if ptype == "industrial":
        era, era_basis, era_note = (
            "不适用", "工业厂房分割不走商品房预售许可",
            "商品住房 8-28 新老划断不适用于工业厂房；以宗地出让合同与属地分割政策为准。")
    if city and city == "武汉":
        note = SOURCE_NOTE
    elif template_only:
        note = "33 城官方办事指南模板（检索日 2026-12-14）；该城新版细则参数未找到来源，不参与判定"
    elif not city:
        note = SOURCE_NOTE
    else:
        note = "用户实操填报（2026-12-09），非官方条文；以项目所在地住建/自然资源部门现行规定为准"
    result = {
        "数据版本": VERSION, "说明": note,
        "项目条件": {k: ("是" if v else "否/未指定") for k, v in flags.items()},
        "城市": city or "未指定（未查城市参数）",
        "项目类型": "商品住房" if ptype == "residential" else "工业厂房（分割销售）",
        "工规证取得日": permit_date.isoformat() if permit_date else "未提供",
        "新老规判定": {"结论": era, "依据": era_basis, "提示": era_note},
        "国家底线": NATIONAL_BASELINE,
    }

    # 红线命中：用户实操经验（原有逻辑）
    hits = sorted({i for k, v in TRIGGERS.items() if flags[k] for i in v})
    redlines = [{"坑点": REDLINES[i][0], "现象": REDLINES[i][1], "原因": REDLINES[i][2],
                 "规避办法": REDLINES[i][3], "来源": REDLINES[i][4], "类别": "用户实操"} for i in hits]

    checks = [{"核验项": n, "填报": v, "来源": s, "状态": "需核验"} for n, v, s, need in POLICIES if need]

    if ptype == "industrial":
        # 工业厂房：走分割参数，不套用住宅预售逻辑
        result["路径定性"] = "工业厂房分割销售，不走商品房预售许可（政策框架第5节）；以宗地出让合同与投资发展监管协议为准。"
        if known_city:
            ratio_txt, min_unit, limit, src = INDUSTRIAL_SPLIT[city][:4]
            result["工业分割参数"] = {
                "城市": city, "分割比例": ratio_txt, "最小单元": min_unit,
                "关键限制": limit, "来源": src, "状态": "需核验属地最新口径",
            }
            checks.insert(0, {"核验项": f"{city}工业分割比例/最小单元/限制", "填报": f"{ratio_txt}；{min_unit}；{limit}",
                              "来源": src, "状态": "需核验"})
        else:
            result["工业分割参数"] = {"状态": "未指定城市或城市不在参数表，不做城市参数判定"}
        if a.deposit_ratio is not None:
            result["定金提示"] = "工业厂房分割不适用商品住房现房定金规则，已忽略 --deposit-ratio。"
        redlines.append({"坑点": "工业厂房套用住宅预售逻辑", "现象": "按商品房预售许可思路办理工业厂房分割",
                         "原因": "两者制度线不同", "规避办法": "先查是否允许分割、比例、最小单元、是否禁预售；绝不套用住宅预售逻辑",
                         "来源": "政策框架第5节 / 武政办〔2014〕208号", "类别": "政策框架"})
    else:
        # 商品住房：城市分档 + 划断判定
        if known_city:
            detail, cap_desc, cap_num, cap_display, transition, release, regulator, src = CITY_PARAMS[city][:8]
            deposit_note, deposit_hit = check_deposit(a.deposit_ratio, cap_num, cap_display)
            if era == "老项目":
                deposit_note += "（该上限为新规口径，老项目按原政策，不直接套用，仅作参考）"
                if deposit_hit:
                    deposit_hit = False
                    deposit_note += " 已降级为提示，不计入老项目红线。"
            result["城市参数"] = {
                "城市": city, "细则": detail, "封顶认定": cap_desc,
                "现房定金上限": cap_display, "在途过渡期": transition,
                "解监时点": release, "资金监管机构": regulator, "来源": src,
                "状态": "需核验属地最新细则",
            }
            result["定金比对"] = deposit_note
            if deposit_hit:
                redlines.append({"坑点": "现房定金超过属地上限", "现象": deposit_note,
                                 "原因": f"{city}上限 {cap_display}（政策框架第2/3/4节）",
                                 "规避办法": "下调至属地上限内，并确认定金进入监管账户",
                                 "来源": src, "类别": "政策框架"})
            if era == "老项目":
                result["适用性提示"] = (
                    "上述城市参数（封顶认定/定金/解监/过渡期）为新规口径；老项目按原政策，"
                    f"在途过渡期 {transition} 仅为属地口径参考，须核验。")
            elif era == "无法判定":
                result["适用性提示"] = "补 --permit-date 后才能判断定金/封顶/解监参数是否适用。"
            checks.insert(0, {"核验项": f"{city}定金上限/封顶认定/解监时点/过渡期",
                              "填报": f"{cap_display}；{transition}；{release}",
                              "来源": src, "状态": "需核验"})
        elif template_only:
            result["城市参数"] = {
                "状态": "[需核验] 该城已纳入 33 城官方办事指南模板，但无 2026 新版定金/封顶/解监细则参数；不参与判定",
                "查询方式": "python3 scripts/city_permit_query.py --city %s --matter presale --with-url" % city,
            }
            result["定金比对"] = "无城市参数，未做上限比对；不以其他城市参数或通用做法补齐。"
            checks.insert(0, {"核验项": f"{city}定金上限/封顶认定/解监时点/过渡期",
                              "填报": "未找到来源", "来源": "city-permit-templates.md", "状态": "需核验"})
        else:
            result["城市参数"] = {"状态": "未指定城市或城市不在 33 城清单，只输出国家底线"}
            result["定金比对"] = "无城市参数，未做上限比对。"
        if a.unfinished:
            result["路径提示"] = "未竣工验收：走预售许可（须先达到封顶认定）；已竣工且完成首次登记方可走现售备案。"
        if a.split:
            result["路径提示"] = result.get("路径提示", "") + " 商品住房项目涉及分割销售的，另查属地规定，勿直接套工业分割参数。"

    result["命中红线"] = redlines
    result["待核验项"] = checks
    return result


def render_five(result: dict) -> list[str]:
    """五段式：结论 → 依据 → 红线 → 节点 → 核验。"""
    L = ["# 五段式合规自查", "", f"> 数据版本 {result['数据版本']}。{result['说明']}", ""]
    era = result["新老规判定"]
    L += ["## ① 结论", "",
          f"- 城市/类型：{result['城市']} · {result['项目类型']}",
          f"- 工规证取得日：{result['工规证取得日']}",
          f"- 新老规：{era['结论']}（{era['依据']}）",
          f"- 提示：{era['提示']}"]
    if "路径定性" in result:
        L.append(f"- 路径定性：{result['路径定性']}")
    if "路径提示" in result:
        L.append(f"- 路径：{result['路径提示']}")
    if "定金比对" in result:
        L.append(f"- 定金：{result['定金比对']}")
    if "适用性提示" in result:
        L.append(f"- 适用性：{result['适用性提示']}")
    L.append("")

    L += ["## ② 依据", "", "| 层级 | 内容 | 来源 |", "|---|---|---|"]
    base = result["国家底线"]
    for k in ("预售门槛", "资金监管", "现售性质", "新老划断", "定性红线"):
        L.append(f"| 国家底线·{k} | {base[k]} | {base['来源']} `[官方]` |")
    if "城市参数" in result and "城市" in result["城市参数"]:
        cp = result["城市参数"]
        for k in ("细则", "封顶认定", "现房定金上限", "在途过渡期", "解监时点", "资金监管机构"):
            L.append(f"| {cp['城市']}·{k} | {cp[k]} | {cp['来源']} `[政策框架·需核验]` |")
    if "工业分割参数" in result and "城市" in result["工业分割参数"]:
        ip = result["工业分割参数"]
        for k in ("分割比例", "最小单元", "关键限制"):
            L.append(f"| {ip['城市']}工业分割·{k} | {ip[k]} | {ip['来源']} `[政策框架·需核验]` |")
    L.append("")

    L += ["## ③ 红线", ""]
    if result["命中红线"]:
        for i, r in enumerate(result["命中红线"], 1):
            L += [f"### {i}. {r['坑点']} `[{r['类别']}]`",
                  f"- 现象：{r['现象']}", f"- 原因：{r['原因']}",
                  f"- 规避：{r['规避办法']}", f"- 来源：{r['来源']}", ""]
    else:
        L += ["本次条件未命中已知红线；不代表无风险，仍需按清单逐项核对。", ""]

    nodes = RESIDENTIAL_NODES if result["项目类型"] == "商品住房" else [(x[0], x[1], x[4]) for x in MILESTONES]
    L += ["## ④ 节点", "", "| 节点 | 动作 | 相对日/来源 |", "|---|---|---|"]
    if result["项目类型"] == "商品住房":
        for name, action, src in nodes:
            L.append(f"| {name} | {action} | {src} |")
    else:
        for name, action, src in nodes:
            L.append(f"| {name} | {action} | {src} |")
    L += ["", "> 住宅节点为定性路径、非法定时限；工业节点相对日以受理日为 0，系用户实测，非法定时限。", ""]

    L += ["## ⑤ 核验", "", "| 核验项 | 填报/参数 | 来源 | 状态 |", "|---|---|---|---|"]
    for c in result["待核验项"]:
        L.append(f"| {c['核验项']} | {c['填报']} | {c['来源']} | {c['状态']} |")
    L += ["", "以上城市参数来自 2026-12-09 政策梳理，政策仍在密集落地；"
         "以项目所在地住建/自然资源部门现行文件与窗口口径为准，不编造条款号、比例、天数。"]
    return L


def main() -> None:
    ap = argparse.ArgumentParser(description="compliance self-audit (city-aware)")
    ap.add_argument("--city", help="城市名，如 武汉/北京/苏州；见 data.CITY_PARAMS")
    ap.add_argument("--permit-date", help="建设工程规划许可证取得日 YYYY-MM-DD（新老划断基准）")
    ap.add_argument("--type", choices=["residential", "industrial"], default="residential",
                    help="项目类型：商品住房（默认）/工业厂房")
    ap.add_argument("--deposit-ratio", type=float, help="拟收现房定金比例，0.05 表示 5%%")
    ap.add_argument("--split", action="store_true", help="项目涉及分割销售")
    ap.add_argument("--unfinished", action="store_true", help="项目未竣工验收")
    ap.add_argument("--no-qualification", action="store_true", dest="no_qualification", help="开发商无房地产开发资质")
    ap.add_argument("--first-registration", action="store_true", dest="first_registration", help="处于首次登记阶段")
    ap.add_argument("--five-section", action="store_true", help="输出五段式完整回答")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.city and a.city not in CITY_PARAMS:
        print(f"提示：城市 {a.city} 不在参数表（现有：{'/'.join(CITY_PARAMS)}）；只输出国家底线。", file=sys.stderr)

    result = build_result(a)
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    if a.five_section:
        print("\n".join(render_five(result)))
        return

    lines = ["# 合规自查结果", "", f"> 数据版本 {VERSION}。{result['说明']}", "",
             f"- 城市：{result['城市']}｜类型：{result['项目类型']}｜工规证日：{result['工规证取得日']}",
             f"- 新老规：{result['新老规判定']['结论']}（{result['新老规判定']['依据']}）",
             f"- {result['新老规判定']['提示']}", ""]
    if "城市参数" in result and "城市" in result["城市参数"]:
        cp = result["城市参数"]
        lines += ["## 城市参数（需核验）", "",
                  f"- 细则：{cp['细则']}｜封顶认定：{cp['封顶认定']}｜定金上限：{cp['现房定金上限']}",
                  f"- 过渡期：{cp['在途过渡期']}｜解监：{cp['解监时点']}｜监管机构：{cp['资金监管机构']}",
                  f"- 来源：{cp['来源']}", ""]
    if "工业分割参数" in result and "城市" in result["工业分割参数"]:
        ip = result["工业分割参数"]
        lines += ["## 工业分割参数（需核验）", "",
                  f"- 比例：{ip['分割比例']}｜最小单元：{ip['最小单元']}｜限制：{ip['关键限制']}",
                  f"- 来源：{ip['来源']}", ""]
    for k in ("路径定性", "路径提示", "定金比对", "适用性提示", "定金提示"):
        if k in result:
            lines += [f"## {k}", "", result[k], ""]
    lines += ["## 命中红线（强制前置动作）", ""]
    if result["命中红线"]:
        for i, r in enumerate(result["命中红线"], 1):
            lines += [f"### {i}. {r['坑点']} `[{r['类别']}]`", f"- 现象：{r['现象']}",
                      f"- 原因：{r['原因']}", f"- 规避：{r['规避办法']}", f"- 来源：{r['来源']}", ""]
    else:
        lines += ["本次条件未命中已知红线；不代表无风险，仍需按清单逐项核对。", ""]
    lines += ["## 待核验项", "", "| 核验项 | 填报/参数 | 来源 | 状态 |", "|---|---|---|---|"]
    for c in result["待核验项"]:
        lines.append(f"| {c['核验项']} | {c['填报']} | {c['来源']} | {c['状态']} |")
    lines += ["", "城市参数来自 2026-12-09 政策梳理，须以属地现行细则为准；用户实操填报非官方条文。"]
    print("\n".join(lines))


if __name__ == "__main__":
    main()
