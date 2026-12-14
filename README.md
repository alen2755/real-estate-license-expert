# 房地产预售/现售许可证办理专家·全国版（办证通 PermitPilot）

专注商住及工业地产**预售许可、现售备案**办理的开源 AI 专家。政策、材料、流程、卡点由地产从业者共建，来源可追溯。

[![license](https://img.shields.io/badge/code-MIT-blue)](LICENSE) [![content](https://img.shields.io/badge/content-CC%20BY--SA%204.0-green)](LICENSE-CONTENT.md)

## 为什么开源

地产人手里有最值钱的属地知识（各地政策差异、真实卡点、材料细节），但大多数人不会改 AI 配置文件。本项目把专家包改造成**人人可贡献的知识流水线**——你只需要会填表，不需要会写代码。

**核心原则**：来源必填、不编造、分场景、可署名。见 `DISCLAIMER.md`。

## 快速开始

1. 将目录放到 WorkBuddy 专家目录：
   ```
   C:\Users\admin\.workbuddy\plugins\marketplaces\my-experts\plugins\real-estate-license-expert/
   ```
2. 注册使其可见：
   ```bash
   python3 scripts/register_expert.py <expert-dir>
   ```
3. 在 WorkBuddy「专家」页搜索「房地产预售/现售许可证办理专家·全国版」。

打包分享：`python3 scripts/package_expert.py <expert-dir>`

> 发布包要求：zip 内根目录名须与 `plugin.json` 的 `name` 一致（当前 `real-estate-license-expert-11city`）。本地源目录沿用旧名，故官方打包脚本产出后需把 zip 内首段路径 `real-estate-license-expert/` 改写为新 name 再上传。

## 能力

- 许可路径判定：预售 vs 现售、商住/工业差异、工业厂房不走商品房预售
- 政策划断：商品住房按 2026-8-28 新老划断；33 城覆盖 + 全国框架
- 条件与材料清单：逐项梳理，带证据等级标记
- **33 城官方办事指南模板**：`references/city-permit-templates.md` + 同构 `.json`（检索日 2026-12-14；首轮 2026-12-13），含统一 schema、99 个逐城实例、94 条白名单来源台账、99 条缺口清单；查询用 `python3 skills/real-estate-license/scripts/city_permit_query.py --city 武汉 --matter presale`。无来源字段固定写「未找到来源」，不臆造
- 合规自查：5 个脚本，按城市 + 工规证日判定新旧规、定金上限、五段式输出；投稿入库脚本自动升版本并双仓同步
- 踩坑红线：来自一线经办的高频退回点与规避动作

使用示例：
- 我有一个商住项目准备申请预售许可证，需要哪些条件、材料？
- 工业地产项目销售需要办什么证？现售备案怎么走？
- 苏州新项目拟收 5% 现房定金，合规吗？

## 参与贡献

**三种方式，不用会 git**：

| 方式 | 适合谁 | 操作 |
|---|---|---|
| CNB Issue 表单 | 所有人（推荐） | 到[主仓投稿页](https://cnb.cool/real-estate-experts-2026/real-estate-license-expert-2026/issues/new/choose)选模板填写；四类：城市参数/卡点/案例/纠错 |
| 离线模板 | 纯业务人员 | 复制 `contributions/*-template.md` 填好，发文字或截图给维护者代提交 |
| PR / 代码 | 会 git | 改 `scripts/data.py` 城市参数 + 官方来源，PR 前跑 `python3 scripts/compliance_audit.py --city <城市> --json` |

- 投稿模板：`contributions/city-template.md`（城市参数）、`pitfall-template.md`（卡点）、`case-template.md`（案例）
- 质量守门：来源必填、无来源标「需核验」、维护者核验后打「已审核」标签（详见 `contributions/README.md`）
- 城市认领：`contributions/CITY-WANTED.md`
- 署名：投稿人写入 `CONTRIBUTORS.md` + 各内容头部

**投稿如何变成更新**：Issue 表单写入机器锚点 → 维护者核验并打「已审核」→ 运行 `python3 skills/real-estate-license/scripts/sync_submissions.py --apply --issue N --yes` → 自动写入资产、更新署名与变更记录、升版本、提交并推送 CNB + GitHub、回评关单。完整规则见 `references/submission-workflow.md`。纠错投稿只生成补丁，不覆盖原文。

## 仓库与许可

- **主仓**：[CNB · real-estate-license-expert-2026](https://cnb.cool/real-estate-experts-2026/real-estate-license-expert-2026)（腾讯系，WorkBuddy 原生连接器支持，国内访问快）
- **镜像**：[GitHub · alen2755/real-estate-license-expert](https://github.com/alen2755/real-estate-license-expert)（只读同步；投稿请回主仓）
- **代码**：MIT（`LICENSE`）｜**知识内容**：CC BY-SA 4.0（`LICENSE-CONTENT.md`）
- 免责声明：`DISCLAIMER.md`｜变更记录：`references/CHANGELOG.md`

## 目录结构

```
real-estate-license-expert/
├── .codebuddy-plugin/plugin.json   # 专家元信息
├── agents/                         # 专家提示词
├── skills/real-estate-license/
│   ├── SKILL.md                    # 资产使用规则
│   ├── references/                 # 城市官方模板/政策/材料/踩坑/案例/质量/变更/投稿流程
│   └── scripts/                    # 5 个可执行脚本 + data.py
├── .cnb/ISSUE_TEMPLATE/            # CNB 四类投稿表单（主仓）
├── .github/ISSUE_TEMPLATE/         # GitHub 镜像引导模板
├── contributions/                  # 投稿模板 + 认领榜 + 自动入库草稿
├── CONTRIBUTING.md / CONTRIBUTORS.md
├── LICENSE / LICENSE-CONTENT.md / DISCLAIMER.md
└── avatars/                        # 头像
```

## 头像

✅ `avatars/expert.png` 为 AI 生成的专业形象图（512×512、约 378 KB）：深青西装顾问，手持许可证文件夹与核查清单，背景含厂房剪影与图纸线稿。欢迎设计师贡献替换：PNG/JPG、512×512、≤500KB。

推荐 prompt：

```
Professional cartoon-style illustration avatar, a male Chinese real estate licensing consultant,
wearing a neat business suit with a lanyard badge, holding a folder of permit documents and a checklist,
confident and meticulous expression, subtle background of building blueprints and document checklists,
an industrial factory silhouette. Bust shot, facing forward. Clean deep teal with silver accents.
High quality, professional, natural.
```
