# 房地产预售/现售许可证办理专家（办证通 PermitPilot）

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
3. 在 WorkBuddy「专家」页搜索「房地产预售/现售许可证办理专家」。

打包分享：`python3 scripts/package_expert.py <expert-dir>`

## 能力

- 许可路径判定：预售 vs 现售、商住/工业差异、工业厂房不走商品房预售
- 政策划断：商品住房按 2026-8-28 新老划断；11 城参数 + 全国框架
- 条件与材料清单：逐项梳理，带证据等级标记
- 合规自查：3 个脚本，按城市 + 工规证日判定新旧规、定金上限、五段式输出
- 踩坑红线：来自一线经办的高频退回点与规避动作

使用示例：
- 我有一个商住项目准备申请预售许可证，需要哪些条件、材料？
- 工业地产项目销售需要办什么证？现售备案怎么走？
- 苏州新项目拟收 5% 现房定金，合规吗？

## 参与贡献

**三种方式，不用会 git**：

| 方式 | 适合谁 | 操作 |
|---|---|---|
| 表单投稿 | 纯业务人员 | 复制 `contributions/*-template.md` 填好，发 Issue 或给维护者；不会填可发截图/文字 |
| Issue/PR | 会用 Markdown | 填模板放 `contributions/`，提 PR |
| 代码 | 会写代码 | 改 `scripts/data.py` 城市参数 + 官方来源，PR 前跑 `python3 scripts/compliance_audit.py --city <城市> --json` |

- 投稿模板：`contributions/city-template.md`（城市参数）、`pitfall-template.md`（卡点）、`case-template.md`（案例）
- 质量守门：来源必填、无来源标「需核验」、双人复核（详见 `contributions/README.md`）
- 城市认领：`contributions/CITY-WANTED.md`
- 署名：投稿人写入 `CONTRIBUTORS.md` + 各内容头部

## 仓库与许可

- **主仓**：[CNB · real-estate-license-expert-2026](https://cnb.cool/real-estate-experts-2026/real-estate-license-expert-2026)（腾讯系，WorkBuddy 原生连接器支持，国内访问快）；GitHub 镜像待建
- **代码**：MIT（`LICENSE`）｜**知识内容**：CC BY-SA 4.0（`LICENSE-CONTENT.md`）
- 免责声明：`DISCLAIMER.md`｜变更记录：`references/CHANGELOG.md`

## 目录结构

```
real-estate-license-expert/
├── .codebuddy-plugin/plugin.json   # 专家元信息
├── agents/                         # 专家提示词
├── skills/real-estate-license/
│   ├── SKILL.md                    # 资产使用规则
│   ├── references/                 # 政策/材料/踩坑/案例/质量/变更
│   └── scripts/                    # 3 个可执行脚本 + data.py
├── contributions/                  # 投稿模板 + 认领榜
├── CONTRIBUTING.md / CONTRIBUTORS.md
├── LICENSE / LICENSE-CONTENT.md / DISCLAIMER.md
└── avatars/                        # 头像
```

## 头像

⚠️ 当前 `avatars/expert.png` 为占位图（深青底「证」字，512×512）。自动生成曾被权限拒绝，欢迎设计师贡献替换：PNG/JPG、512×512、≤500KB。

推荐 prompt：

```
Professional cartoon-style illustration avatar, a male Chinese real estate licensing consultant,
wearing a neat business suit with a lanyard badge, holding a folder of permit documents and a checklist,
confident and meticulous expression, subtle background of building blueprints and document checklists,
an industrial factory silhouette. Bust shot, facing forward. Clean deep teal with silver accents.
High quality, professional, natural.
```
