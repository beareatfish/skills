# SKETCH.md template

Fill the skeleton below. Nine sections in order. **Output language matches the source docs.** Section titles here are English-with-Chinese; emit them in the source-doc language.

Layout rules (non-negotiable — these are what keep it readable):
- Cross-cutting concerns (经线): heading → one "why" sentence → **bullet-list落点** → optional "→ 于是". Never a paragraph with inline `·`-separated runs.
- Every `·`-run enumeration becomes a vertical bullet list.
- Grounding anchors (`file:line` / ADR id) go at line-ends in `〔...〕`, never mid-prose.
- Introduce each term at first use (reader is from zero).
- Tables only for lookup (dimensions / modules / surfaces).

```md
---
spec-version: <skill spec-version>
produced-by: design-sketch
produced-at: <date>
tree-snapshot: docs/design/<root>/ @ <branch/sha>
reader-question: "形态 / form" — OVERVIEW=narrative / REVIEW=drift / VERIFICATION=status / SKETCH=form
method: 三透镜生成（form / measurement / actor-interface）+ 多源坐实（design · adr · code · tests）
---

# <系统名> 设计素描

一句读法说明：顺读建立完整心智模型；§<经线章> 是最全的横向参考，可按维度跳读。

## 0. 一眼概览 / At-a-glance
≤ 5 行：它是什么 + 交付什么 + 谁来用。可用 2-3 个 bullet 列交付物。

## 1. 需求与目的 / Purpose
系统解决什么问题、给谁、成功长什么样。短。

## 2. 如何衡量这个系统 / How it's measured
判好/坏/能不能跑的维度——也是完整性标尺。表格：

| 衡量维度 | 凭什么算好 / 坏 | 对应经线 |
|---|---|---|
| 正确性 | ... | <经线号> |
| 崩溃安全 | ... | ... |
| ...（见 COMPLETENESS-GATE 的维度菜单，按系统增删） | | |

## 3. 角色与操作界面 / Roles & operational surfaces
**角色**（bullet：每个角色一行，含 autonomous-loop actors）
**用户**（bullet）
**操作界面**（bullet，按类分行：CLI / 部署config / GUC / RPC / 文件 / 查询 / 观测）

## 4. 解剖：模块与不变量 / Anatomy
模块职责表 + 一张协作图（≤ 15 节点；默认单一主轴，但 producer ↔ 跨边界 ↔ consumer / 多集群拓扑可用**双泳道**布局，不必硬塞单轴）+ 不变量 bullet 列。

## 5. 流程 / Flows
### 🔄 自治循环（建成后自动运行）
**主循环**（最详的一根）：代码块画出 happy-path 步骤，行尾挂别针 ①②…；引用块解释术语 + 别针指向哪根经线。
其余自治循环：bullet，每条一行（触发 → 做什么）。
### 🧑‍💻 operator 流程（人驱动）
bullet：建立 / 配置 / 观察 / 恢复 / 拆除 等，每条一行。

## 6. 经线（横贯关注点）/ Cross-cutting concerns
每根：`### 经线 N · 名字（衡量维度）` → 一句 why → bullet落点〔锚〕 → 可选 → 于是。
功能要害在前，工程关注点在后（中间一条分隔线 + 一句 "以下为工程关注点"）。划分判据：**功能要害**＝核心数据路径的正确性 / 崩溃安全 / 活性 / 不干扰；**工程关注点**＝使它得以运行 / 操作 / 演进的 viability / operability / isolation / 资源 / 演进。

## 7. 操作面决策 / Operational decisions
单列 bullet：**决策** — 一句为什么〔锚〕。（"怎么被建立/驱动"的抉择，性质不同于数据面经线。）

## 8. 局部决策 / Local decisions
3-beat 卡。判据：仅当一个抉择**只触及单条流程的单一步骤**才留在此节——跨多流程 → 升经线（§6），建立 / 驱动类 → 操作面决策（§7），全系统规则 → 不变量（§4）。
**<决策>**（<所属流程>）
- 直觉：...
- 会坏在：...
- 所以：...
（若 cdc 式系统决策几乎都横贯，这节会很短——照实说明即可。）

## 9. 下钻 / 刷新 / Drill-down & refresh
- 逐条 AC / 行号 → `implementation.md`；漂移 → `REVIEW.md`；状态 → `VERIFICATION.md`；叙事 → `OVERVIEW.md`；决策原文 → `docs/adr/`。
- 哪几节随设计变（稳）、哪节随实现微调；改动只重写对应一节。本文为只读派生物。
```

Section count is a ceiling, not a quota: if a system has no meaningful "operational surfaces" (e.g. a pure library), collapse §3 into a line rather than padding it. Keep every line earning its place.
