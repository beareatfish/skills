# Skills repo — open issues

Surfaced 2026-05-29 from analyzing `hashdata-enterprise-umbrella2/docs/` (cdc cross-cluster mirror, iter3, phase-1 in-flight).

Each issue names the skill(s) it affects, cites the in-the-wild symptom, and suggests a direction. Not a design spec — these are issues to grill/scope.

---

## 1. `done` 状态语义未拆三档

**Affects**: `pivot-design`, `to-implementation`, `to-build`

**Symptom**:
- `pivot-design` 自身 gate 写 "Don't use when: Affected leaves include any already `done`"。
- 2026-05-29 pivot (per-cluster-source-filter) 在 6 个 `done` leaf 上 fire，被迫 explicit override gate，理由："实际是 unit-done，非 integration-done，非 shipped"。
- 同样的歧义让 `IMPLEMENTATION-DAG.md ## Leaf Status` 表里 10 个 leaf 全 `done`，但 VERIFICATION 显示 "整条数据面尚未跑通真实 OBC entry 端到端"。

**Direction**: 把 `done` 拆 `done-unit` / `done-integration` / `done-shipped` 三档。`pivot-design` gate 只对 `done-shipped` 硬 refuse，其余降级 warning + explicit annotation。`to-build` 的 frontmatter Status 与 DAG Leaf Status 用同一档表示。

**Pre-recorded user feedback**: `pivot-design` 5-29 pivot 文件 §Skill design feedback 已自我提议本方向。

---

## 2. PHASE.md outcome 段过期触发器缺失

**Affects**: `phase`, `to-build`

**Symptom**: `PHASE.md ## Phase 1 Outcome` 冻结于 5-19；manifest-file-sync 显示 `0/8`，实际（5-26 起）为 `6/8`；总账 52/79 vs 实际 58/80。VERIFICATION v3 自己加注 "强烈建议 phase-1 e2e PR 收尾时刷新 PHASE.md outcome 段"，但没机制保障。

PHASE.md 是 canonical 输入（被 `grill-with-docs` / `to-implementation` 读），下游真会吃旧值。

**Direction**: `to-build` 完成 leaf 后判断是否 mutate `PHASE.md ## Status summary` / Outcome 表；或在 `phase` skill 引入 "outcome 段 staleness check"（如距上次刷新 > N leaf transitions 即提示 regen）。

---

## 3. AC 计数在 impl.md 内部漂移：Run-block vs consolidated section canonical 优先级未定

**Affects**: `to-build` (EXECUTION-LOG-FORMAT)

**Symptom**: pull-rpc-handler `[x]` 计数走过 4→5→6 的 propagating off-by-one — Run-block walk 写 5/7 实为 4 [x]，下次顺延到 6/7，consolidated 段 L204 才纠正到正确 5/7。manifest-file-sync 同时存在 0/8（旧 Run-block）+ 6/8（consolidated 段）两份计数。

VERIFICATION v3 加了 "读 consolidated 段优先" 的规则，但这是给 VERIFICATION 自己用的；**impl.md 自身的写作约定仍允许 Run-block 与 consolidated 段产 conflicting 计数**。

**Direction**: EXECUTION-LOG-FORMAT 显式声明：consolidated re-verification 段一旦存在即 canonical，Run-block 内的 Status decision `N/M` 必须与之一致或省略计数（只写 `[x]/[!]/[ ]` 不写总数）。

---

## 4. Effective-done 政策无 chaos / fault-injection pair

**Affects**: `to-build`, `to-e2e`

**Symptom**: "partial-with-zero-`[!]`-and-zero-contract-gaps 视为 effective done" 政策被批量套用（10 leaf 中 9 个引用 "User direction 2026-05-18"）。`[ ]` AC 默认用 "by-construction safe (FDB serializable / single-tx ACID)" rationale 升 effective-done。

`subscriber-registry AC6 + AC9`、`pull-rpc-handler AC6`、`manifest-file-sync AC5` 全部以 by-construction 升档，但 chaos / fault-injection harness ADR 至今未立。VERIFICATION `phase-a-gaps-discovered #1` 自己标了这是真 backlog。

**Direction**: `[ ]` AC 升 effective-done 时，rationale 若属 by-construction，必须 link 到 `to-e2e` 输出里挂的具体 journey（即使 journey 自身仍 `候选`），否则计入 backlog 而非 effective-done。

---

## 5. ADR 巨型化 + amendment 堆积

**Affects**: `grill-with-docs` (ADR writing convention)

**Symptom**:
- ADR-0017 71KB / ADR-0019 30KB / ADR-0020 32KB / ADR-0016 32KB。
- ADR-0017 内含 §Amendment 2026-05-22 / D7 reverted / D8 翻盘 / D9 added，单文件兼任 "决策 + revision history + amendment 日志"。
- ADR-0020 在 v1→v2→v3→v3.1→v3.2 五次 rewrite 都堆在同一文件。

后果：ADR 早已退化为变更日志复合体，违反 "single decision + rationale + consequences" 形态；新读者难以判断"当前真决策是什么"。

**Direction**: `grill-with-docs` ADR 模板加 size cap（建议 ≤ 5KB main body）+ amendment log 拆独立时序文件（如 `adr/0017-amendments/2026-05-22-mirror-cleanup.md`），主 ADR 只放当前 active decision + 链接到 amendment timeline。

---

## 6. CHARTER 臃肿

**Affects**: `distill-design`

**Symptom**: iter3 `CHARTER.md` = 12 sticky ADR + 1 reviewable + 2 deliberately-reopened + 4 lesson 长章节 + 5 mermaid + based-on 引 12 个 archive 路径。Charter 应当是 "稳定本质 + lessons"，目前更像 iter 自身的总结报告 — iter4 distill 会在此基础上再叠层。

**Direction**: `distill-design` 加 charter 字数 / 章节 cap；sticky ADR 表压成 "ID + 1 行 why sticky"，详情链回 ADR；Lessons 段限定 ≤ N 条且每条 ≤ M 字。

---

## 7. `pivot-design` Step 5 DAG regen 是软约束

**Affects**: `pivot-design`

**Symptom**: 5-29 pivot 显式 "Step 5 DAG + REVIEW regen — **deferred** 到 phase-1 e2e PR finalization"。REVIEW deferred 没事（终端报告），但 DAG 是 canonical 输入，pivot 后 6 个 leaf 的 build-time edges / Status 与现实可能脱节，下游 `/to-build` / `/to-implementation` 会读到 stale DAG。

**Direction**: `pivot-design` Step 5 拆 "DAG regen (hard)" + "REVIEW regen (soft, defer OK)"。DAG regen 与 pivot signoff 同一 commit；defer 必须显式标 affected DAG 行 + 给 expiration（最迟 next pivot 前必跑）。

---

## 8. Phase 边界纪律：phase N 未闭环开始 phase N+1 ADR work

**Affects**: `phase`, `grill-with-docs`

**Symptom**: phase 1 e2e smoke 5（5-28）H2 仍未关闭、"干净 INSERT→SELECT 验证被 H2 阻塞 carry-over"；同时已经在做：
- ADR-0018 cross-cluster auth Proposed（phase 2 scope）
- ADR-0019 mirror-side catalog ownership 名单扩张（OVERVIEW Open Question #5 标 "ADR-0019 失去 scope"）
- VERIFICATION "Risks for phase-2 grill" 段已成型

phase 1 都没真 ship，phase 2 grill / ADR 已在并行，加剧 ADR 累积速度 + 注意力分裂。

**Direction**: `phase` skill 加 "next-phase 开闸条件"（如 phase N 全 leaf `done-integration` 且 0 carry-over H_N）；`grill-with-docs` 在 phase N+1 scope ADR 提议被触发时检查当前 phase 状态，未闭环则 refuse 或 explicit override。

---

## Cross-cutting observation

这 8 条都不是单一 skill bug，而是 **canonical input（ADR / DAG / PHASE / impl.md）的同步纪律松散**。Pipeline 工具齐全、产物丰富，但缺乏 "canonical input 状态变更时谁负责传播" 的明确 ownership。

CHARTER Lesson 1 (spec-freeze before /to-implementation) 已识别此类问题，但 iter3 在 DAG defer + done 语义两点上重现 — 提示 lessons 内化机制本身需 review。
