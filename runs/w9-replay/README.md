# 从原件到五款分数

[合并主报告](../../reports/2026-12-17-reviewed.md) · [9 项逐条查证](disputes.md) · [演示与答辩](../../reports/2026-12-17-defense.md) · [老师的要求](https://github.com/Liqingqing001/tx-harness/issues/3)

在仓库根目录用 Python 3.10+ 运行。仅标准库，离线、只读，校验失败返回非零。Windows 新克隆建议用 `git -c core.autocrlf=false clone https://github.com/Liqingqing001/tx-harness.git` 保留原始换行。

```sh
python -X utf8 -B scripts/replay_w9.py
```

指定场次可再看原判依据、复核编号和裁决。正式用 [90 轮表](../formal-v1.1/2026-11-23-rounds.csv) 的场次，诊断用 [10 场表](../diagnostic-v1.2-20261202/results.csv) 的 actual_run。

```sh
python -X utf8 -B scripts/replay_w9.py --run T02-workbuddy-3
python -X utf8 -B scripts/replay_w9.py --run D04-workbuddy-A2
```

| 核对顺序 | 证据与规则 |
|---|---|
| 1. 现场 | [原件](../formal-v1.1/evidence/) → [P0 映射](../review-readiness-20261209/p0/index.json) → [逐项关联](../review-readiness-20261209/p0/item-map.csv)。校验 60 场、90 轮和匿名包封存。 |
| 2. 11 月原评分 | [初评和补证](../formal-v1.1/review-2026-11-23/)与[匿名复评](../formal-v1.1/review-2026-11-24/anonymous/)按场次、轮次、判据连接。应用 [92 项裁决](../formal-v1.1/review-2026-11-24/adjudications.csv)，逐项比对 [570 项正式表](../formal-v1.1/review-2026-11-24/final-review.csv)。 |
| 3. 12 月人审 | [确认表及封存](../human-review-20261210/) → [映射](../human-review-20261210/unblinded-map.csv) → [对照](../human-review-20261210/comparison.csv) → [9 项裁决](../human-review-20261210/adjudications.csv)。核对 6 处引用变更、抽样、原判和人判，重建逐条查证页。 |
| 4. 诊断 | [诊断包](../diagnostic-v1.2-20261202/)校验冻结文件、产物及两次取件的时间与字节，交叉检查 A2 写入、读回和聊天。D01 取 primary，D02 取 extra_facts。历史清单中的仓库首页和更新日志持续更新，跳过这两个根文件。 |
| 5. 汇总 | 按每轮通过数除以适用项数算下界，上界再计入未决，逐轮、逐场、逐题等权平均，最后保留一位小数。对照旧计分卡与主报告表格，验证 26 项未决分类。 |

**公开证据边界**　240 个归档位置中，239 份可核对原始字节，另 1 份为[下载拒绝的脱敏记录](../formal-v1.1/evidence/T04-yuanbao-3/round2/export-error.json)。P0 匿名包另遮蔽 4 份 Markdown 的标识。250 份辅助记录中，236 份逐字节匹配，含本次补入的 8 份旧工具事件。14 份会话删去产品、标题、请求配置、场次和线程标识等字段，按[公开摘要](public-projections.json)核对。整理时已在本地对照原件，公开端只能复验删减版。

程序复现记录和算分，不代替人工解释规则，也不证明复核人身份。11 月 AI 复评与 W9 人员复核分开。旧报告和评分保持原样。

## 修订报告的盲核安排

[封存清单](blind-lock.json)记录主报告、两包和私下映射文件的 SHA-256。产品使用新代号，9 项重新排序。只向复核人分步交付离线包，在两阶段结束前不公开映射。请未参与实施、未看公开报告和旧评分者独立完成。若曾见结果或辨认出产品，按声明记录，不能称完全盲态。

1. A 包含九项证据和判据，隐藏原判、人判、裁决及产品身份。收回判断表和声明，先保存原件并记录摘要。
2. B 包提供匿名主报告、570 项正式记录、20 项诊断、9 项对照及个案材料。核查 19 行，复核报告时可见结论，仍隐藏产品名。不得回改 A 表。
3. 收回 B 表和声明并封存后，按私下映射对照，记录分歧和是否修订。只对复核人实际检查的内容作声明。旧结果已公开，存在文风、数值与历史记忆造成的识别风险。

[02 号两阶段回表与处理结果](review-02/README.md)已归档。复算命令同时核对冻结原版、匿名表、回表摘要、修订版分数及空行判失败的影响。可运行 `python -X utf8 -B scripts/test_replay_w9.py` 验证复算器拒绝错项、错分和错引用。
