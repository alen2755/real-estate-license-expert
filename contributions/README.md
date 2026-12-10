# 投稿区

欢迎地产同行贡献属地经验。**不需要会 git**——按下面任一方式提交即可。

## 三种投稿方式

| 方式 | 适合谁 | 怎么做 |
|---|---|---|
| **表单投稿**（零门槛） | 纯业务人员 | 复制对应模板，填完发到项目 Issue 或维护者；不会填可发截图/文字，维护者代填 |
| **Issue 投稿**（低门槛） | 会用 Markdown | Fork 仓库 → 把填好的模板放到 `contributions/` → 提 Pull Request |
| **代码投稿**（技术向） | 会写代码 | 改 `scripts/data.py` 城市参数 + 附官方来源 → PR；改完跑 `python3 scripts/compliance_audit.py --city <城市> --json` 自测 |

## 投稿模板

| 模板 | 用途 | 产出 |
|---|---|---|
| `city-template.md` | 某城市预售/现售政策与参数 | 并入 `references/national-presale-spotsale-policy.md` + `data.py` |
| `pitfall-template.md` | 高频卡点、退回点、实操红线 | 并入 `references/pitfall-log.md` |
| `case-template.md` | 完整项目案例 | 并入 `references/case-library.md` |

## 投稿必守（质量守门）

1. **来源必填**：每条政策/条件写明文件名或官方链接；无来源的标「用户实操，需核验」，不写成官方规定。
2. **不编造**：没有的数据留空写「未填/待补」，不猜数字、不编条款。
3. **分场景**：商住/工业、预售/现售、新老项目口径不同，分开写，不泛化。
4. **署名**：模板头部「贡献者」字段必填（可用昵称）；投稿即同意 CC BY-SA 4.0 授权。
5. **双人复核**：维护者核对来源与逻辑后合并；无依据或与官方冲突的内容退回补充。

## 认领城市

见 `CITY-WANTED.md`。认领后负责该城参数的持续核验，署名记入 `CONTRIBUTORS.md`。
