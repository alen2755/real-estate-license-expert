---
name: real-estate-license
description: 房地产销售许可参考资产——33 城官方办事指南模板（流程/材料/完结时限）、全国预售/现售政策框架、武汉政策与实操、工业地块分割销售、可执行脚本。当用户询问预售许可、现售备案、工业厂房分割销售的政策、条件、材料、流程、时限或卡点时使用（流程/材料/时限查城市模板，制度定性查政策框架）。
---

# 房地产销售许可参考资产

本 skill 存放「办证通」专家的可复用资产（references/）。

## 当前资产

- `references/city-permit-templates.md` — **33 城 × 3 事项官方办事指南模板（检索日 2026-12-14；首轮 2026-12-13）**：统一 schema、99 个逐城实例（流程节点/所需资料/完结时间）、94 条白名单来源台账、99 条缺口清单、横向差异摘要、自检结果。**用户问某城「流程/材料/完结时间」时优先查此文件**；每条带来源四元组，无来源字段固定写「未找到来源」。
- `references/city-permit-templates.json` — 与上一文件同构同数据对象的机器可读版；由 `scripts/city_permit_query.py` 消费，`_gaps` 记录全部缺口。不得直接改 JSON 而不改 MD（两份须同步）。
- `references/national-presale-spotsale-policy.md` — **全国政策框架（官方来源，2026-12-09 梳理）**：国家法规层级、建房规〔2026〕3 号、京沪穗深+杭蓉宁苏渝西 10 城细则对比、全国执行参数三档速查、六城工业厂房分割对比。**非武汉城市问题优先查此文件**，区分 `[官方]/[解读]/[需核验]`。
- `references/wuhan-sales-policy-research.md` — **武汉政策框架（官方来源，2026-12-09 梳理）**：武汉预售/现售/工业厂房分割三条制度线、2026-8-28 新老划断、现售备案条件、分割销售政策体系、用户经验与新政口径冲突表。回答政策/条件类问题时**优先查此文件**，区分 `[官方]/[解读]/[需核验]`。
- `references/materials-spotsale-wuhan-industrial.md` — **正式参考（用户填报版）**：武汉工业地块现售备案材料、流程、属地政策核验，含案例项目画像。
- `references/pitfall-log.md` — **正式参考（用户填报版）**：高频退回点、流程卡点、政策边界。
- `references/wuhan-industrial-spotsale-checklist.md` — 待填模板（已填报，留档）。
- `references/case-library.md` — **真实案例库**：唯一实操案例（武汉工业厂房现售备案），含项目画像/关键动作/缺口，标 `[待补]` 不编造。
- `references/answer-quality-guide.md` — **回答质量自检**：输出前 8 项、四类问题骨架、证据等级、时效规则。**每次回答前自检**。
- `references/CHANGELOG.md` — **版本演进**：v1.0.0 至今改动与升级规则。
- `references/feedback-template.md` — **反馈→改进闭环**：反馈台账 + PDCA 流程 + 升级判定表。收到纠错/补充时按此记录。
- `references/submission-workflow.md` — **投稿自动更新流程**：CNB Issue 模板四类入口、标签闸门（待审核→已审核→已入库）、写入目标、校验规则、回滚。维护者处理投稿时使用。
- `references/community-city-params.md` — **社区城市参数**：由投稿自动写入；标「社区投稿，需维护者复核」，未复核不作为结论引用。
- `contributions/`（项目根）— **开源投稿区**：`city-template.md`/`pitfall-template.md`/`case-template.md` 三类模板、`README.md` 投稿说明、`CITY-WANTED.md` 城市认领榜。用户贡献属地经验或问如何参与时使用。
- `.cnb/ISSUE_TEMPLATE/` — CNB 在线投稿表单（城市参数/卡点/案例/纠错）；`.github/ISSUE_TEMPLATE/` 为镜像仓引导模板。

## 可执行脚本（scripts/）

纯 Python 标准库，无依赖；数据来自 `scripts/data.py`——用户填报数据 + 全国/武汉政策框架参数，均带来源标注。

| 脚本 | 用途 | 示例 |
|---|---|---|
| `checklist_gen.py` | 生成材料清单（Markdown/JSON） | `python3 scripts/checklist_gen.py --split` |
| `milestone_calc.py` | 节点倒排（相对日，可给绝对日期） | `python3 scripts/milestone_calc.py --anchor 2026-12-20` |
| `compliance_audit.py` | 按项目条件 + 城市 + 取证时点自查：命中红线、新老规判定、定金上限、五段式输出 | `python3 scripts/compliance_audit.py --city 苏州 --permit-date 2026-10-01 --deposit-ratio 0.05 --five-section` |
| `sync_submissions.py` | 扫描 CNB Issue 投稿、校验来源、入库、升版本、双仓推送、回评关单 | `python3 scripts/sync_submissions.py --scan` ｜ 入库：`--apply --issue N --yes` |
| `city_permit_query.py` | 查 33 城 × 3 事项官方模板：流程/材料/时限/来源台账/缺口，只呈现不推断 | `python3 scripts/city_permit_query.py --city 武汉 --matter presale --with-url` ｜ `--list` / `--compare presale` / `--sources` / `--gaps` / `--json` |

`compliance_audit.py` 关键参数：
- `--city <城市>`：武汉/北京/上海/广州/深圳/杭州/成都/南京/苏州/重庆/西安；不传只给国家底线。
- `--permit-date YYYY-MM-DD`：建设工程规划许可证取得日，**新老划断的唯一基准**；不传则明确"无法判定"，不假设。
- `--type industrial`：工业厂房分割（查工业参数，不走住宅定金/封顶逻辑，不判 8-28）。
- `--deposit-ratio 0.05`：拟收现房定金比例，与城市上限比对；老项目超限降级为提示（新规口径不套老项目）。
- `--five-section`：一次性输出五段式（结论/依据/红线/节点/核验）。
- `--json`：结构化输出；`--split/--unfinished/--no-qualification/--first-registration`：用户实操红线条件。

`checklist_gen.py` / `milestone_calc.py` 输出中的天数均为用户实测相对值，非法定时限；`city_permit_query.py` 输出的法定/承诺时限来自 2026-12-14 官方台账（首轮 2026-12-13），两者不可混用。`compliance_audit.py` 城市参数均为 2026-12-09 政策梳理，须核验属地最新细则。各脚本完整参数以 `--help` 为准。

## 使用规则

1. 按问题类型分流：**流程节点 / 所需资料 / 完结时间** → `city-permit-templates.md`（或 `city_permit_query.py`）；**政策/条件/制度定性**按地域查：武汉 → `wuhan-sales-policy-research.md`，其他城市或全国性问题 → `national-presale-spotsale-policy.md`；**实操红线/退回点** → `pitfall-log.md`。三条制度线不可混用（工业厂房不走商品房预售许可）；商品住房按 2026-8-28 划断新老项目。
2. 引用正式参考时标注「据用户实操填报」；其中标「需核验」「未填」的项，武汉提示以市住房和城市更新局现行规定为准，其他城市提示以项目所在地住建/自然资源部门现行规定为准。跨城市调用 `compliance_audit.py` 时脚本已自动切换口径。
3. 用户经验与新政口径冲突时（如"现售无需资金监管"仅限工业厂房、商品住房现房有定金监管），必须分场景表述，不可泛化；时效存疑文件（武政规〔2023〕3 号有效期 2 年）提示核验。
4. 不把用户填报内容表述为官方条文；不编造条款数字、时限、收费。
5. 用户提供新数据或来源后，更新对应行并补依据，同时更新 `scripts/data.py`。
6. 回答涉及取证/材料/流程时，按 Agent MD「结构化回答模板」五段输出，每条结论带 `[法规]/[官方]/[用户实操]/[通用做法]` 标记；政策类加 `[需核验]`。
7. 遇到具体项目自查，优先调 `compliance_audit.py --five-section`：先问城市与工规证取得日（缺一不可判定），再按 `--type` 分流住宅/工业。判定结果仅为辅助，不替代窗口核验。
8. **质量自检**：输出前按 `answer-quality-guide.md` 8 项过一遍；用户要简短时走"一页纸精简模式"（结论/红线/核验 3 行，保留来源与核验标记）。
9. **PDCA 迭代**：收到用户纠错/新经验/政策更新，按 `feedback-template.md` 记台账 → 改对应资产 → 升版本（plugin.json + data.py 同步）→ validate/register/package → 更新 `CHANGELOG.md`。同类问题 ≥2 次或结论性错误必须固化，不重复犯。
10. **时效声明**：政策类回答开头声明"截至 2026-12-10 梳理，须核验属地最新"；引用城市官方模板时声明"官方台账检索日 2026-12-14，须核验属地现行版本"；落地城市数如引用中指口径标 `[解读]`，不作官方统计。
11. **开源贡献**：用户想贡献属地经验/问如何参与时，指引 `contributions/` 模板或 CNB 主仓 Issue 表单（零门槛可发文字/截图）；强调来源必填、不编造、署名规则（CC BY-SA 4.0）。
12. **投稿自动更新**：处理社区投稿严格按 `submission-workflow.md`：先 `--scan/--draft` 看校验结果，维护者核验后给 Issue 打「已审核」，再 `--apply --issue N --yes`。无「已审核」标签不写；纠错类只生成补丁不覆盖原文；引用社区内容标「需维护者复核」。
13. **城市官方模板使用规则**（`city-permit-templates.md` / `.json`，检索日 2026-12-14；首轮 2026-12-13）：
    - 引用模板字段标 `[官方]`，附来源编号 `[Sxx]` 及 URL；材料名称保留官方原名，不改写字面表述。
    - 值为「未找到来源」/ null 的字段，一律写「未找到来源」并列入「核验」段；**禁止**用他城口径、用户实操、通用做法或先验知识补齐。
    - 法定时限 / 承诺办结时限 / 实操时长分列，不互相替代；33 城 99 组「实操时长」全部为 null。
    - 台账标「口径冲突，需窗口核验」的，并列列出全部口径，不择一采信、不自行裁决。
    - 状态为「该事项未见官方制度」的城市事项，如实转述，不得推断该城无此制度。
    - 引用时带检索日期并提示核验属地现行版本；模板更新须 MD 与 JSON 同步、CHANGELOG 留痕。
