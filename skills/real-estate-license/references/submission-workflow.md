# 投稿自动更新流程

> 面向维护者与贡献者。投稿入口在 CNB 主仓；GitHub 为只读镜像。
> 核心原则：**机械动作自动化，价值判断人工化**。脚本只做可回滚的格式化工序，是否采信由人决定。

## 1. 投稿入口

| 入口 | 适用 | 说明 |
|---|---|---|
| CNB Issue 模板（主仓） | 在线投稿，首选 | `.cnb/ISSUE_TEMPLATE/` 四类表单：城市参数 / 卡点 / 案例 / 纠错 |
| GitHub 镜像 Issue | 仅提示 | 模板自动引导回 CNB 主仓；镜像不做自动更新 |
| `contributions/*.md` | 离线填写 | 复制模板填好，发 Issue 正文或邮件给维护者代提交 |

模板在正文中写入机器锚点 `<!-- SUBMISSION-TYPE: ... -->` 与 `<!-- FIELD: ... -->`，
供 `sync_submissions.py` 稳定解析；锚点是 HTML 注释，页面上不可见。

## 2. 状态流转（标签即闸门）

```
投稿创建  →  待审核（模板自动打）
              ↓ 维护者核验：来源是否真实、内容是否属实、是否涉密
             已审核（人工打标签）
              ↓ 运行 sync_submissions.py --apply --issue N --yes
             已入库 + Issue 关闭 + 回评 + 署名 CHANGELOG
```

**没有「已审核」标签，脚本拒绝写入。** 这是唯一的人工闸门，不可通过参数绕过。

## 3. 命令

在专家包根目录执行（需 `cnb` CLI 已登录且有 `repo-issue:rw`、`repo-notes:rw`）：

```bash
S=skills/real-estate-license/scripts/sync_submissions.py

python3 $S --scan                          # 列出待审核投稿及校验结果
python3 $S --draft                         # 生成 contributions/_inbox/issue-N.md 供人工 diff
python3 $S --apply --issue 12 --yes        # 单条入库（会升版本、提交、推送双仓、回评关单）
python3 $S --apply --all --yes             # 批量入库（逐条升版本）
python3 $S --apply --issue 12 --yes --no-push --no-close   # 演练：不推送不关单
```

## 4. 类型与写入目标

| 投稿类型 | 写入位置 | 结构化同步 |
|---|---|---|
| 城市参数 | `references/community-city-params.md` | `scripts/data.py` 追加 `COMMUNITY_CITY_PARAMS`（独立变量，不覆盖原 `CITY_PARAMS`） |
| 卡点 | `references/pitfall-log.md` →「社区投稿卡点」 | 无 |
| 案例 | `references/case-library.md` →「社区案例」 | 无 |
| 纠错 | `contributions/_changes/issue-N.md` | **不自动覆盖原文**，必须人工确认后合并 |

每次入库同时更新：`CONTRIBUTORS.md`（署名）、`CHANGELOG.md`、`plugin.json` 与 `data.py`（版本号 +1）、git commit、CNB + GitHub 双仓推送。

## 5. 校验规则（不满足即拒绝）

1. 必填字段齐全，且不是「【填】/例如/待补/未填」占位。
2. 来源字段非空；填「未找到来源」却标「官方文件」→ 拒绝。
3. 无投稿锚点（非模板提交）→ 拒绝，需维护者用草稿手工整理。
4. 纠错类永远只生成补丁，不自动改既有结论。
5. 入库内容一律带「社区投稿，需维护者复核，以官方规定为准」标记。

## 6. 回滚

```bash
git -C <专家包目录> log --oneline -5
git -C <专家包目录> revert <commit_sha>   # 撤销某条投稿入库
git push origin main && git push github main
```

回滚后需同步下调 `plugin.json` / `data.py` 版本至未被平台占用的下一值（发布版本只能递增），并重新打包。

## 7. 当前状态

- 自动化级别：半自动（人工审核标签 + 脚本执行全部机械动作）。
- 未接入：CNB 定时流水线/webhook 自动触发（当前需人工运行命令）。
- 后续可加：CNB CI 每日 `--scan` 提醒、按城市自动合并参数到 `CITY_PARAMS`、社区投票置信度。
