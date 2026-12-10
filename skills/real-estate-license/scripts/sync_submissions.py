#!/usr/bin/env python3
"""CNB Issue 投稿 → 专家资产自动更新（审核门控）。

机械动作自动化：抓取 Issue → 解析锚点 → 校验来源 → 写入资产 → 升版本
→ 双仓推送 → 回评关单。人工只保留一个闸门：核验后给 Issue 加「已审核」标签。

用法：
  python3 sync_submissions.py --scan                  # 列出待审核投稿
  python3 sync_submissions.py --draft                 # 生成待审草稿（不写入资产）
  python3 sync_submissions.py --apply --issue 12 --yes
  python3 sync_submissions.py --apply --all --yes
  python3 sync_submissions.py --apply --issue 12 --yes --no-push --no-close

安全规则：无「已审核」标签不写入；来源字段缺失不写入；纠错类只生成补丁不覆盖原文。
"""
import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

CNB = shutil.which("cnb") or "cnb"
GIT = shutil.which("git") or "git"
ROOT = Path(__file__).resolve().parents[3]
REFS = ROOT / "skills" / "real-estate-license" / "references"
DATA_PY = ROOT / "skills" / "real-estate-license" / "scripts" / "data.py"
PLUGIN_JSON = ROOT / ".codebuddy-plugin" / "plugin.json"
CNB_REPO = "real-estate-experts-2026/real-estate-license-expert-2026"
LABEL_PENDING = "待审核"
LABEL_APPROVED = "已审核"
LABEL_DONE = "已入库"

TYPE_LABELS = {"city": "城市参数", "pitfall": "卡点", "case": "案例", "correction": "纠错"}
REQUIRED = {
    "city": ["contributor", "date", "city", "policy_basis", "evidence_level"],
    "pitfall": ["contributor", "date", "city_type", "title", "phenomenon", "workaround", "source"],
    "case": ["contributor", "date", "alias", "city_area", "project_type", "permit_type", "path", "reusable", "source_note"],
    "correction": ["contributor", "date", "target", "corrected", "basis"],
}
SOURCE_FIELD = {"city": "policy_basis", "pitfall": "source", "case": "source_note", "correction": "basis"}
PLACEHOLDERS = ("【填】", "例如 ", "待补", "未填", "n/a")
MARK_CITY = "# BEGIN COMMUNITY CITY PARAMS"
END_CITY = "# END COMMUNITY CITY PARAMS"


def today():
    return dt.date.today().isoformat()


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def cnb_json(*args):
    p = run([CNB, *args, "-v"])
    if p.returncode != 0:
        raise RuntimeError(f"CNB 命令失败: {' '.join(args)}\n{p.stderr[:600]}")
    out = p.stdout
    i, j = out.find("{"), out.rfind("}")
    if i < 0 or j <= i:
        raise RuntimeError("CNB CLI 未返回 JSON: " + out[:300])
    return json.loads(out[i:j + 1])


def list_issues():
    d = cnb_json("issues", "list-issues", "--repo", CNB_REPO, "--state", "open",
                 "--labels", LABEL_PENDING, "--page-size", "100")
    return d.get("data") or []


def get_issue(number):
    return cnb_json("issues", "get-issue", "--repo", CNB_REPO, "--number", str(number)).get("data") or {}


def clean_value(raw):
    lines = []
    for line in (raw or "").splitlines():
        s = line.strip()
        if not s or s.startswith("<!--") or s.startswith("#"):
            continue
        if s.startswith("**") and s.endswith("**") and len(s) > 4:
            continue
        lines.append(s)
    return "\n".join(lines).strip()


def parse_body(body):
    m = re.search(r"<!--\s*SUBMISSION-TYPE:\s*(\w+)\s*-->", body or "")
    if not m or m.group(1) not in TYPE_LABELS:
        return None, {}
    kind = m.group(1)
    pattern = re.compile(r"<!--\s*FIELD:(\w+)\s*-->(.*?)(?=<!--\s*FIELD:|<!--\s*END-SUBMISSION|\Z)", re.S)
    fields = {}
    for f in pattern.finditer(body):
        v = clean_value(f.group(2))
        if v:
            fields[f.group(1)] = v
    return kind, fields


def validate(kind, fields):
    errors = []
    for key in REQUIRED.get(kind, []):
        v = fields.get(key, "").strip()
        if not v or all(tok in v for tok in PLACEHOLDERS):
            errors.append(f"必填缺失：{key}")
    src = fields.get(SOURCE_FIELD.get(kind, ""), "").strip()
    if not src:
        errors.append(f"来源缺失：{SOURCE_FIELD.get(kind)}")
    elif "未找到来源" in src and fields.get("evidence_level") == "官方文件":
        errors.append("标「未找到来源」但证据等级为「官方文件」")
    return errors


def summarize(number, kind, fields, errors):
    city = fields.get("city") or fields.get("city_type") or fields.get("city_area") or "-"
    return {"issue": number, "type": TYPE_LABELS.get(kind, "未知"), "city": city,
            "contributor": fields.get("contributor", "-"), "fields": len(fields),
            "valid": not errors, "errors": errors}


def draft_file(number, kind, fields):
    d = ROOT / "contributions" / "_inbox"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"issue-{number}.md"
    lines = [f"# Issue #{number} · {TYPE_LABELS[kind]}（待审核草稿）", "",
             f"> 贡献者：{fields.get('contributor', '-')} ｜ 核验日期：{fields.get('date', '-')}", ""]
    for k, v in fields.items():
        lines += [f"## {k}", "", v, ""]
    lines += ["---", "", "审核通过后执行：",
              f"`python3 skills/real-estate-license/scripts/sync_submissions.py --apply --issue {number} --yes`", ""]
    p.write_text("\n".join(lines), encoding="utf-8")
    return p


def bump_version():
    raw = PLUGIN_JSON.read_text(encoding="utf-8")
    data = json.loads(raw)
    old = data["version"]
    major, minor, patch = (int(x) for x in old.split("."))
    new = f"{major}.{minor}.{patch + 1}"
    PLUGIN_JSON.write_text(raw.replace(f'"version": "{old}"', f'"version": "{new}"'), encoding="utf-8")
    t = DATA_PY.read_text(encoding="utf-8")
    if f'VERSION = "{old}"' in t:
        DATA_PY.write_text(t.replace(f'VERSION = "{old}"', f'VERSION = "{new}"'), encoding="utf-8")
    return old, new


def append_section(path, section, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        old = path.read_text(encoding="utf-8")
    else:
        old = f"# {section}\n\n> 社区投稿自动写入，内容标注贡献者与来源；以官方规定为准。\n"
    if f"## {section}" not in old:
        old += f"\n## {section}\n"
    path.write_text(old.rstrip() + f"\n\n### {text}\n", encoding="utf-8")
    return path


def apply_city(fields, number, version):
    city = fields.get("city", "未命名城市")
    text = (f"Issue #{number} · {city} · v{version} · {today()}\n\n"
            f"- 贡献者：{fields.get('contributor', '-')} ｜ 适用方向：{fields.get('scope', '-')}\n"
            f"- 政策依据：{fields.get('policy_basis', '-')}\n"
            f"- 官方链接：{fields.get('official_url', '-')}\n"
            f"- 封顶/形象进度：{fields.get('cap_top', '-')} ｜ 定金上限：{fields.get('deposit_cap', '-')}\n"
            f"- 划断基准日：{fields.get('cutoff_date', '-')} ｜ 过渡期：{fields.get('transition_end', '-')}\n"
            f"- 解监时点：{fields.get('release_point', '-')} ｜ 监管机构：{fields.get('regulator', '-')}\n"
            f"- 时限/收费：{fields.get('processing_time', '-')} / {fields.get('fee', '-')}\n"
            f"- 工业分割：{fields.get('industrial_allowed', '-')}；比例 {fields.get('industrial_ratio', '-')}；"
            f"最小单元 {fields.get('industrial_min_area', '-')}；自持 {fields.get('industrial_selfhold', '-')}\n"
            f"- 证据等级：{fields.get('evidence_level', '-')}\n"
            "- 状态：社区投稿，需维护者复核后方可作为结论引用\n")
    target = append_section(REFS / "community-city-params.md", "城市参数投稿", text)

    payload = {k: fields[k] for k in (
        "contributor", "date", "scope", "policy_basis", "official_url", "cap_top",
        "deposit_cap", "cutoff_date", "transition_end", "release_point", "regulator",
        "processing_time", "fee", "industrial_allowed", "industrial_ratio",
        "industrial_min_area", "industrial_selfhold", "evidence_level") if k in fields}
    payload["source_issue"] = f"#{number}"
    payload["status"] = "community-pending-review"
    block = (f"{MARK_CITY}\nCOMMUNITY_CITY_PARAMS = {{\n"
             f"    {json.dumps(city, ensure_ascii=False)}: "
             f"{json.dumps(payload, ensure_ascii=False, indent=4)},\n"
             f"}}\n{END_CITY}")
    t = DATA_PY.read_text(encoding="utf-8")
    if MARK_CITY in t and END_CITY in t:
        t = re.sub(re.escape(MARK_CITY) + r".*?" + re.escape(END_CITY),
                   lambda _: block, t, flags=re.S)
    else:
        t = t.rstrip() + "\n\n" + block + "\n"
    DATA_PY.write_text(t, encoding="utf-8")
    return target


def apply_pitfall(fields, number, version):
    text = (f"Issue #{number} · {fields.get('title', '-')} · v{version} · {today()}\n\n"
            f"- 贡献者：{fields.get('contributor', '-')} ｜ 城市/类型：{fields.get('city_type', '-')}\n"
            f"- 现象：{fields.get('phenomenon', '-')}\n"
            f"- 原因：{fields.get('cause', '-')}\n"
            f"- 规避：{fields.get('workaround', '-')}\n"
            f"- 来源：{fields.get('source', '-')}\n"
            "- 状态：社区投稿，需维护者复核\n")
    return append_section(REFS / "pitfall-log.md", "社区投稿卡点", text)


def apply_case(fields, number, version):
    text = (f"Issue #{number} · {fields.get('alias', '-')} · v{version} · {today()}\n\n"
            f"- 贡献者：{fields.get('contributor', '-')} ｜ 城市/区：{fields.get('city_area', '-')}\n"
            f"- 类型：{fields.get('project_type', '-')} ｜ 取证：{fields.get('permit_type', '-')} ｜ 规模：{fields.get('scale', '-')}\n"
            f"- 办理路径：{fields.get('path', '-')}\n"
            f"- 卡点与解决：{fields.get('blockers', '-')}\n"
            f"- 可复用经验：{fields.get('reusable', '-')}\n"
            f"- 来源与核验：{fields.get('source_note', '-')}\n"
            "- 状态：社区投稿，细节按投稿人意愿脱敏；以官方规定为准\n")
    return append_section(REFS / "case-library.md", "社区案例", text)


def apply_correction(fields, number, version):
    d = ROOT / "contributions" / "_changes"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"issue-{number}.md"
    p.write_text(
        f"# 待确认更正 · Issue #{number}\n\n"
        f"- 贡献者：{fields.get('contributor', '-')}\n"
        f"- 目标：{fields.get('target', '-')}\n"
        f"- 原文：{fields.get('original', '-')}\n"
        f"- 建议改为：{fields.get('corrected', '-')}\n"
        f"- 依据：{fields.get('basis', '-')}\n"
        f"- 生成版本：v{version} ｜ 状态：需维护者确认后手工合并\n", encoding="utf-8")
    return p


def credit(fields, number, kind):
    p = ROOT / "CONTRIBUTORS.md"
    t = p.read_text(encoding="utf-8")
    who = fields.get("contributor", "-").replace("|", "/")
    if who in t:
        return
    marker = "|---|---|---|\n"
    i = t.find(marker)
    if i < 0:
        return
    line = f"| {who} | {TYPE_LABELS[kind]}投稿（Issue #{number}） | {today()} |\n"
    p.write_text(t[:i + len(marker)] + line + t[i + len(marker):], encoding="utf-8")


def changelog(version, kind, number):
    p = REFS / "CHANGELOG.md"
    t = p.read_text(encoding="utf-8")
    block = (f"## v{version} · {today()}\n\n"
             f"**主题：社区投稿自动入库（{TYPE_LABELS[kind]}）**\n\n"
             f"- Issue #{number} 经核验后自动写入资产层、署名并双仓同步。\n"
             f"- 内容均标注贡献者与来源；未核验项不作为结论引用。\n\n")
    anchor = "> 已发布版本不可被小于或等于的版本覆盖（开放平台发布校验要求）。\n"
    i = t.find(anchor)
    if i >= 0:
        t = t[:i + len(anchor)] + "\n" + block + t[i + len(anchor):]
    else:
        t = block + t
    p.write_text(t, encoding="utf-8")


def git_commit_push(version, no_push):
    r = run([GIT, "-C", str(ROOT), "add", "-A"])
    if r.returncode != 0:
        raise RuntimeError("git add 失败: " + r.stderr[:400])
    run([GIT, "-C", str(ROOT), "-c", "user.name=Lin", "-c", "user.email=lin@example.com",
         "commit", "-m", f"chore: apply community submission v{version}"])
    if no_push:
        return "skipped"
    warnings = []
    for remote in ("origin", "github"):
        p = run([GIT, "-C", str(ROOT), "push", remote, "main"])
        if p.returncode != 0:
            # 主仓失败必须中止；镜像失败降级为警告，不阻断知识入库。
            if remote == "github":
                warnings.append("GitHub 镜像推送失败（检查凭据），CNB 主仓已更新")
            else:
                raise RuntimeError(f"push {remote} 失败: {p.stderr[:400]}")
    return "pushed" + ("; warnings: " + " | ".join(warnings) if warnings else "")


def feedback(number, version, kind):
    body = (f"已入库（v{version}）：{TYPE_LABELS[kind]}投稿经核验后已写入资产层，"
            f"贡献者已署名于 CONTRIBUTORS.md，源码已同步 CNB 主仓与 GitHub 镜像。\n\n"
            "如发现入库内容有误，请新开「纠错」Issue 并附依据。")
    cnb_json("issues", "post-issue-comment", "--repo", CNB_REPO, "--number", str(number), "--body", body)
    cnb_json("issues", "post-issue-labels", "--repo", CNB_REPO, "--number", str(number), "--labels", LABEL_DONE)
    for label in (LABEL_PENDING, LABEL_APPROVED):
        cnb_json("issues", "delete-issue-label", "--repo", CNB_REPO, "--number", str(number), "--name", label)
    cnb_json("issues", "close", "--repo", CNB_REPO, "--number", str(number))


def cmd_scan():
    rows = []
    for it in list_issues():
        n = it.get("number")
        try:
            kind, fields = parse_body(get_issue(n).get("body", ""))
            errs = validate(kind, fields) if kind else ["无投稿锚点（可能非模板提交）"]
            rows.append(summarize(n, kind or "unknown", fields, errs))
        except Exception as e:
            rows.append({"issue": n, "error": str(e)[:200]})
    print(json.dumps({"repo": CNB_REPO, "pending": len(rows), "items": rows}, ensure_ascii=False, indent=2))


def cmd_draft():
    out = []
    for it in list_issues():
        n = it.get("number")
        kind, fields = parse_body(get_issue(n).get("body", ""))
        if not kind:
            continue
        errs = validate(kind, fields)
        out.append({"issue": n, "draft": str(draft_file(n, kind, fields)), "valid": not errs, "errors": errs})
    print(json.dumps(out, ensure_ascii=False, indent=2))


def cmd_apply(issues, yes, no_push, no_close):
    done = []
    for n in issues:
        full = get_issue(n)
        labels = [x.get("name") if isinstance(x, dict) else str(x) for x in (full.get("labels") or [])]
        if LABEL_APPROVED not in labels:
            done.append({"issue": n, "status": "skip", "reason": f"缺少「{LABEL_APPROVED}」标签"})
            continue
        kind, fields = parse_body(full.get("body", ""))
        if not kind:
            done.append({"issue": n, "status": "skip", "reason": "无投稿锚点"})
            continue
        errs = validate(kind, fields)
        if errs:
            done.append({"issue": n, "status": "skip", "reason": "校验失败", "errors": errs})
            continue
        if not yes:
            done.append({"issue": n, "status": "skip", "reason": "需 --yes 确认写入"})
            continue
        old, new = bump_version()
        target = {"city": apply_city, "pitfall": apply_pitfall,
                  "case": apply_case, "correction": apply_correction}[kind](fields, n, new)
        credit(fields, n, kind)
        changelog(new, kind, n)
        push = git_commit_push(new, no_push)
        if not no_close:
            feedback(n, new, kind)
        done.append({"issue": n, "status": "applied", "type": TYPE_LABELS[kind],
                     "version": f"{old}->{new}", "target": str(target), "push": push})
    print(json.dumps(done, ensure_ascii=False, indent=2))


def main():
    ap = argparse.ArgumentParser(description="CNB Issue 投稿自动更新专家资产")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--scan", action="store_true", help="列出待审核投稿")
    g.add_argument("--draft", action="store_true", help="生成待审草稿")
    g.add_argument("--apply", action="store_true", help="写入资产并同步")
    ap.add_argument("--issue", type=int, help="指定 Issue 编号")
    ap.add_argument("--all", action="store_true", help="应用全部已审核 Issue")
    ap.add_argument("--yes", action="store_true", help="确认写入")
    ap.add_argument("--no-push", action="store_true", help="不推送双仓")
    ap.add_argument("--no-close", action="store_true", help="不回评/关单")
    a = ap.parse_args()
    try:
        if a.scan:
            cmd_scan()
        elif a.draft:
            cmd_draft()
        else:
            if a.issue:
                nums = [a.issue]
            elif a.all:
                nums = [x.get("number") for x in list_issues()]
            else:
                ap.error("--apply 需 --issue N 或 --all")
            cmd_apply(nums, a.yes, a.no_push, a.no_close)
    except Exception as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
