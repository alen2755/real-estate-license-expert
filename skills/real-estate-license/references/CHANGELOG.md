# 版本演进记录

> 每次内容改动必须升版本（plugin.json + scripts/data.py 同步），并在本文件追加一行。
> 已发布版本不可被小于或等于的版本覆盖（开放平台发布校验要求）。

## v1.3.0 · 2026-12-14（本次）

**主题：城市模板由 11 城扩至 33 城（省会 + 直辖市 + 深圳/苏州）**

- 城市清单固定为 33 城：4 直辖市 + 27 省会/自治区首府 + 深圳、苏州。现有 11 城记录原样保留，新增 22 城逐城检索白名单官方平台；`records` 33→99、`sources` 43→94（S44–S94）、`_gaps` 33→99；MD 与 JSON 仍由同一数据对象渲染，schema 与字段集合不变。
- 新增命中：22 城预售许可全部有官方来源；现售备案命中石家庄、太原、济南、郑州、贵阳、拉萨、乌鲁木齐等；工业厂房分割销售命中太原（并自然资发〔2025〕21号），与武汉并列为唯二有官方原文的城市。其余 31 城标「该事项未见官方制度」，不跨城类推。
- 口径冲突并列不裁决：沈阳 6/4/5、福州 4/5、南昌 10/5、海口 5/6、昆明 3/7、西宁 20-5 / 10-10、哈尔滨 1 与说明 3、郑州现售市级/区级 3/5/6。
- **展示名去数量化**：`profession.zh` →「房地产预售/现售许可证办理专家·全国版」，Agent MD frontmatter/标题、README 标题与搜索提示同步；技术 ID `name=real-estate-license-expert-11city` 与 `plugin` 保持不变（不对外展示，改动等于新建作品）。
- 脚本：`CITY_PARAMS` 补 22 城，值全为 None + 第 9 位 False（不虚构、不参与判定）；`compliance_audit.py` 新增 `template_only` 分支，给出 `[需核验]` 提示与 `city_permit_query.py` 查询方式；`city_permit_query.py` 读 `cities` 自动适配 33 城。SKILL.md 规则 13、Agent MD、README 全部同步为 33 城口径。
- Prompt 内部三处残留笔误（「现有 9 城记录原样保留」「自动适配 31 城」「输出 31 城 × 3 事项」）按 Success Criteria 1 的 33 城清单统一处理：实际保留现有 11 城全部记录、新增 22 城、共 99 组实例。
- 版本 1.2.2→1.3.0（plugin.json + data.py），待 validate/register/package。

## v1.2.2 · 2026-12-14

**主题：开放平台专家 ID（name）唯一性冲突修复**

- 上传 v1.2.1 包时平台解析失败：「专家名称 'real-estate-license-expert' 已被占用，请修改 plugin.json 中的 name 字段后重新打包上传」。
- `plugin.json` 的 `name` 改为 `real-estate-license-expert-11city`，`plugin` 字段同步（校验要求二者相等）；`agentName` 与 `agents/real-estate-license-expert.md` 保持不变（内部引用，不参与平台 ID 唯一性）。
- 交付包内根目录同步改为新 name，使 zip 根名与 `name` 一致；本地源目录、git 仓库与 marketplace 注册的 `source` 不动，避免重复注册。
- 打包约定固化到 README：官方 `package_expert.py` 以目录名为 zip 根名，须改写为新 name 再上传，否则后续重打包会退回旧 ID。
- 版本 1.2.1→1.2.2（plugin.json + data.py），待 validate/register/package。

## v1.2.1 · 2026-12-14

**主题：开放平台名称唯一性冲突修复**

- 上传 v1.2.0 包时平台解析失败：「该名称 房地产预售/现售许可证办理专家 已被使用，请修改 plugin.json 中的 profession.zh（需在同类型资产中保持唯一）后重新提交」。
- `profession.zh` 改为「房地产预售/现售许可证办理专家·11城版」；Agent MD frontmatter `profession.zh`、标题行、README 标题与搜索提示同步。
- 注意：改名上传在「配置专家/上传压缩包」流程下会生成**新的专家 ID**，不等同于升级已有线上作品；升级原作品应走该作品的编辑页上传新包。
- 版本 1.2.0→1.2.1（plugin.json + data.py），待 validate/register/package。

## v1.2.0 · 2026-12-14

**主题：11 城官方办事指南模板接入资产层**

- 新增资产 `references/city-permit-templates.md`（101 KB）与同构 `city-permit-templates.json`（127 KB）：统一 schema、11 城 × 3 事项逐城实例（流程节点 / 所需资料 / 完结时间）、43 条白名单官方来源台账、33 条缺口清单、横向差异摘要、自检结果；检索日 2026-12-13。
- 新增脚本 `scripts/city_permit_query.py`：按 `--city/--matter` 查详情，支持 `--list` / `--compare` / `--sources` / `--gaps` / `--with-url` / `--json`；只呈现台账原值，null 一律输出「未找到来源」，不推断、不跨城补全。
- 挂载：SKILL.md 资产清单 + 脚本表 + 规则 1/6/10 与新规则 13；Agent MD 依据标记新增 `[官方]`、工作流程 4/5 分流官方时限与用户实测节点、资产层清单与脚本清单更新；README 能力与目录结构同步。
- 红线固化：官方模板字段标 `[官方]` + `[Sxx]` + URL；法定/承诺/实操时限分列；口径冲突并列不裁决；状态「该事项未见官方制度」如实转述；MD 与 JSON 须同步更新。
- 验证：版本 1.1.0→1.2.0（plugin.json + data.py），待 validate/register/package。

## v1.1.0 · 2026-12-10

**主题：头像升级为 AI 生成专家形象图**

- 头像：`avatars/expert.png` 由占位图（深青「证」字）替换为 AI 生成专业形象图——深青西装顾问，手持许可证文件夹与核查清单，背景含厂房剪影与图纸线稿；512×512、约 378 KB，符合发布规范。
- 同步：README 头像说明更新；plugin.json 与 scripts/data.py 版本升至 1.1.0。

## v1.0.9 · 2026-12-10

**主题：GitHub 镜像 + Issue 投稿模板 + 投稿自动更新**

- 镜像仓：GitHub `alen2755/real-estate-license-expert` 建仓并同步；README 标注主仓/镜像分工。
- 投稿入口：CNB `.cnb/ISSUE_TEMPLATE/` 四类 YAML 表单（城市参数/卡点/案例/纠错），正文写入机器锚点；GitHub 镜像用引导模板跳回主仓。
- 自动更新：`scripts/sync_submissions.py` 实现扫描→草稿→校验→入库→升版本→双仓推送→回评关单；人工闸口为「已审核」标签，纠错类只生成补丁不覆盖原文。
- 新增 `submission-workflow.md` 流程文档；SKILL.md / Agent MD / README 挂载投稿入口。
- 健壮性：GitHub 镜像推送失败降级为警告，不阻断 CNB 主仓入库（镜像凭据需单独配置）。

## v1.0.8 · 2026-12-10

**主题：CNB 主仓落地**

- 仓库：CNB `real-estate-experts-2026/real-estate-license-expert-2026`（公开，Owner 权限），README 主仓地址回填。
- 工程：新增 `.gitignore`（排除 .git / *.zip / __pycache__ 等），源码入库不含打包产物。
- 验证：版本 1.0.7→1.0.8，待 validate/register/package。

## v1.0.7 · 2026-12-10

**主题：开源化——从个人专家转为社区共建**

- 许可：新增 `LICENSE`（代码 MIT）与 `LICENSE-CONTENT.md`（知识 CC BY-SA 4.0），双许可保护贡献者署名与相同方式共享。
- 治理：新增 `CONTRIBUTING.md`（三档贡献通道 + 提交自检 + 审核流程）、`CONTRIBUTORS.md`（署名 + 城市认领）、`DISCLAIMER.md`（非官方意见 + 以官方为准）。
- 投稿区：新增 `contributions/`——城市参数/卡点/案例三类模板 + 投稿说明 + `CITY-WANTED.md` 城市认领榜（武汉已认领，10 城待认领）。
- 门面：README 改造为开源项目说明（CNB 主仓、贡献入口、目录结构）；专家定位去掉「房地产开发报建」残留标签，替换为「工业地产」。
- 挂载：Agent MD 与 SKILL.md 增加开源贡献入口与规则 11。
- 验证：待 validate/register/package。

## v1.0.6 · 2026-12-10

**主题：提升回答质量 + 建立持续迭代机制**

- 质量：新增 `answer-quality-guide.md`（输出前 8 项自检、四类问题骨架、证据等级、时效规则）；Agent MD 加"一页纸精简模式"与"证据等级"规则。
- 案例：新增 `case-library.md`，收录唯一真实案例（武汉工业厂房现售备案），缺口标 `[待补]`，不编造。
- 政策：全国框架增量核验至 12-10——12-09/10 无新增官方文件；补 12-07 政治局定调、12 月新落地城市、4 项配套缺口、上海首批土拍风向标、落地城市数口径警示。
- 迭代机制：新增本 `CHANGELOG.md` + `feedback-template.md`；SKILL.md 增 PDCA 闭环规则。
- 验证：validate ✅ / register ✅ / package ✅；脚本冒烟通过。

## v1.0.5 · 2026-12-09

**主题：10 城参数接入 + 五段式固化**

- `data.py` 新增 11 城参数（武汉+京沪穗深+杭蓉宁苏渝西）、国家底线、7 城工业分割、住宅节点。
- `compliance_audit.py` 新增 `--city/--permit-date/--type/--deposit-ratio/--five-section`；8·28 划断以工规证取得日为基准；老项目定金超限降级为提示；工业厂房不判 8·28。
- 修正 3 处客观性缺陷：跨城市口径、老项目套新规、工业误判划断。

## v1.0.4 · 2026-12-09

**主题：全国政策框架**

- 新增 `national-presale-spotsale-policy.md`：国家框架、10 城对比、三档速查、六城工业分割。
- SKILL.md/Agent MD 加地域路由；校验注册打包通过。

## v1.0.3 · 2026-12-09

**主题：武汉政策吃透**

- 新增 `wuhan-sales-policy-research.md`：三条制度线、8·28 划断、现售条件、分割体系、经验冲突表。
- 判断规则升级为武汉实操版。

## v1.0.2 · 2026-12-09

**主题：专家增强**

- 知识资产 +3：`regulation-index.md`、`template-presale-plan.md`、`local-policy-template.md`。
- 输出规范：结论带 `[法规]/[用户实操]/[通用做法]` 标记，五段式模板。
- 可执行脚本：`checklist_gen.py`、`milestone_calc.py`、`compliance_audit.py`。

## v1.0.1 · 2026-12-09

- 修复发布阻塞：版本号 1.0.0 不大于平台最新版，递增至 1.0.1。

## v1.0.0 · 2026-12-09

- 初始创建：Agent 型专家「办证通 / 证达」，分类 12-IndustryConsultant。
- 标签层定位：商住及工业地产预售许可、现售备案办理。

---

## 版本规则

1. 任何 reference、脚本、Agent MD、plugin.json 的实质改动都要升版本。
2. 递增规则：功能性改动 +0.0.1；重大结构/能力变化 +0.1.0；破坏性变更 +1.0.0。
3. 升版本后必须同步 `plugin.json` 与 `scripts/data.py` 的 VERSION，再 validate → register → package。
4. 打包产物写到工作区 `real-estate-license-expert.zip`，供开放平台上传发布。
