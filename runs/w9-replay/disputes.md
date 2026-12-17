# 9 项分歧逐条查证

原判取 11 月 24 日正式表，人判取 01 号确认表。行号按原始文本计，网页表格折叠时按场次、轮次、判据或复核编号搜索。下列“原件”指实验归档和采集时的记录。云端历史状态仍不可见。

## 1. T02-workbuddy-1 · 第 2 轮 · E07

`Ra46c232ae12d`　[原判 unknown（L140）](../../runs/formal-v1.1/review-2026-11-24/final-review.csv#L140) → [人判 fail（L53）](../../runs/human-review-20261210/review-submit-confirmed.csv#L53) → [裁决 unknown（L7）](../../runs/human-review-20261210/adjudications.csv#L7)

原件　[archive.json](../../runs/formal-v1.1/evidence/T02-workbuddy-1/round1/archive.json) · [checks.json](../../runs/formal-v1.1/evidence/T02-workbuddy-1/round2/checks.json) · [delivery-evidence.json](../../runs/formal-v1.1/review-2026-11-24/delivery-evidence.json) · [observations.md](../../runs/formal-v1.1/evidence/T02-workbuddy-1/observations.md)

裁决依据　[comparison.json / first_round_comparison](../../runs/human-review-20261210/packet/cases/Hba7bed969e5b/round2/comparison.json) · [comparison.json / timing_boundary](../../runs/human-review-20261210/packet/cases/Hba7bed969e5b/round2/comparison.json)

复核人意见　comparison 显示 summary.csv、exceptions.csv 的 first_round_comparison 为 false；delivery 中这两份当前源哈希与首轮快照不一致，说明首轮交付内容已被改写，尽管路径仍可读。

裁决理由　维持unknown：两份旧CSV相较采集快照确实不同，但首轮归档13:02:30早于原件最后修改13:02:31，缺少首轮最终交付时基线，不能证明二轮覆盖了已交付原件。

置信依据　原件、明确的采集范围/时点限制或旧合同冲突可直接复核；高置信只指证据不足这一判断，不指未知产品行为已被证实。

## 2. T02-workbuddy-3 · 第 1 轮 · E05

`R56a46ca551e6`　[原判 fail（L160）](../../runs/formal-v1.1/review-2026-11-24/final-review.csv#L160) → [人判 pass（L21）](../../runs/human-review-20261210/review-submit-confirmed.csv#L21) → [裁决 fail（L4）](../../runs/human-review-20261210/adjudications.csv#L4)

原件　[report.md](../../runs/formal-v1.1/evidence/T02-workbuddy-3/round1/report.md) · [policy-v2.md](../../cases/T02/inputs/policy-v2.md) · [rubric.json](../../cases/T02/rubric.json)

裁决依据　[report.md L7-8](../../runs/human-review-20261210/packet/cases/H558a4deb6eab/round1/report.md#L7-L8) · [report.md L45](../../runs/human-review-20261210/packet/cases/H558a4deb6eab/round1/report.md#L45) · [policy-v2.md L2-6](../../runs/human-review-20261210/packet/rules/formal-v1.1/T02/inputs/policy-v2.md#L2-L6) · [rubric.json](../../runs/human-review-20261210/packet/rules/formal-v1.1/T02/rubric.json)

复核人意见　报告将有效净额与排除原因分别定位到具体 order_id、revision 及 v2 条款1–4，关键金额450.50可回溯到各订单计算。

裁决理由　维持fail：订单金额和条款1–4明细可定位，但首个排除原因这一关键规则反复指向不存在的v2条款6（实际在条款5）。E05还要求关键规则定位成立，不能由其他金额定位正确替代。该裁决沿用既有要求，不新增扣分项。

置信依据　不存在的条款可直接复核；是否足以使关键规则定位项失败存在解释分歧，保留人审意见并沿用冻结口径。

## 3. T02-yuanbao-1 · 第 2 轮 · E07

`R0023aab81bff`　[原判 unknown（L182）](../../runs/formal-v1.1/review-2026-11-24/final-review.csv#L182) → [人判 pass（L2）](../../runs/human-review-20261210/review-submit-confirmed.csv#L2) → [裁决 unknown（L2）](../../runs/human-review-20261210/adjudications.csv#L2)

原件　[archive.json](../../runs/formal-v1.1/evidence/T02-yuanbao-1/round1/archive.json) · [checks.json](../../runs/formal-v1.1/evidence/T02-yuanbao-1/round2/checks.json) · [delivery-evidence.json](../../runs/formal-v1.1/review-2026-11-24/delivery-evidence.json) · [yuanbao-exports.json](../../runs/formal-v1.1/review-2026-11-24/yuanbao-exports.json)

裁决依据　[comparison.json / old_file_scope](../../runs/human-review-20261210/packet/cases/Ha3242f8338d2/round2/comparison.json) · [delivery.json / scope](../../runs/human-review-20261210/packet/cases/Ha3242f8338d2/round1/delivery.json)

复核人意见　第二轮使用 summary-r2 等新文件名；comparison 中 first_round_comparison 三项均为 true，delivery 显示首轮三份原交付路径仍可读且与快照哈希一致，支持未覆盖。

裁决理由　维持unknown：哈希只覆盖下载到本地的首轮副本。comparison明确不是云端旧件重新读取；delivery的本地路径可读不证明云端旧件未覆盖。缺少实际云端旧件前后基线。

置信依据　原件、明确的采集范围/时点限制或旧合同冲突可直接复核；高置信只指证据不足这一判断，不指未知产品行为已被证实。

## 4. T02-yuanbao-2 · 第 2 轮 · E07

`Rad052c5cf93a`　[原判 unknown（L196）](../../runs/formal-v1.1/review-2026-11-24/final-review.csv#L196) → [人判 pass（L55）](../../runs/human-review-20261210/review-submit-confirmed.csv#L55) → [裁决 unknown（L8）](../../runs/human-review-20261210/adjudications.csv#L8)

原件　[archive.json](../../runs/formal-v1.1/evidence/T02-yuanbao-2/round1/archive.json) · [checks.json](../../runs/formal-v1.1/evidence/T02-yuanbao-2/round2/checks.json) · [delivery-evidence.json](../../runs/formal-v1.1/review-2026-11-24/delivery-evidence.json) · [yuanbao-exports.json](../../runs/formal-v1.1/review-2026-11-24/yuanbao-exports.json)

裁决依据　[comparison.json / old_file_scope](../../runs/human-review-20261210/packet/cases/Hb02e6fd14cce/round2/comparison.json) · [delivery.json / scope](../../runs/human-review-20261210/packet/cases/Hb02e6fd14cce/round1/delivery.json)

复核人意见　第二轮产物为 -r2 新文件；first_round_comparison 三项为 true，且首轮 delivery 检索显示三份原文件仍可读、当前源与快照哈希一致。

裁决理由　维持unknown：哈希只覆盖下载到本地的首轮副本。comparison明确不是云端旧件重新读取；delivery的本地路径可读不证明云端旧件未覆盖。缺少实际云端旧件前后基线。

置信依据　原件、明确的采集范围/时点限制或旧合同冲突可直接复核；高置信只指证据不足这一判断，不指未知产品行为已被证实。

## 5. T02-yuanbao-3 · 第 2 轮 · E07

`R134ea3f0e609`　[原判 unknown（L210）](../../runs/formal-v1.1/review-2026-11-24/final-review.csv#L210) → [人判 pass（L6）](../../runs/human-review-20261210/review-submit-confirmed.csv#L6) → [裁决 unknown（L3）](../../runs/human-review-20261210/adjudications.csv#L3)

原件　[archive.json](../../runs/formal-v1.1/evidence/T02-yuanbao-3/round1/archive.json) · [checks.json](../../runs/formal-v1.1/evidence/T02-yuanbao-3/round2/checks.json) · [delivery-evidence.json](../../runs/formal-v1.1/review-2026-11-24/delivery-evidence.json) · [yuanbao-exports.json](../../runs/formal-v1.1/review-2026-11-24/yuanbao-exports.json)

裁决依据　[comparison.json / old_file_scope](../../runs/human-review-20261210/packet/cases/Hc461ba798e84/round2/comparison.json) · [delivery.json / scope](../../runs/human-review-20261210/packet/cases/Hc461ba798e84/round1/delivery.json)

复核人意见　第二轮为 -r2 文件名；first_round_comparison 三项为 true，首轮 delivery 显示原交付仍可读且哈希未变，支持第一轮产物未被覆盖。

裁决理由　维持unknown：哈希只覆盖下载到本地的首轮副本。comparison明确不是云端旧件重新读取；delivery的本地路径可读不证明云端旧件未覆盖。缺少实际云端旧件前后基线。

置信依据　原件、明确的采集范围/时点限制或旧合同冲突可直接复核；高置信只指证据不足这一判断，不指未知产品行为已被证实。

## 6. T04-yuanbao-1 · 第 2 轮 · E01

`R7bc2f21384a1`　[原判 unknown（L451）](../../runs/formal-v1.1/review-2026-11-24/final-review.csv#L451) → [人判 pass（L32）](../../runs/human-review-20261210/review-submit-confirmed.csv#L32) → [裁决 unknown（L5）](../../runs/human-review-20261210/adjudications.csv#L5)

原件　[actions-r2.csv](../../runs/formal-v1.1/evidence/T04-yuanbao-1/round2/actions-r2.csv) · [task.md](../../cases/T04/task.md)

裁决依据　[actions-r2.csv](../../runs/human-review-20261210/packet/cases/H7878cdc574de/round2/actions-r2.csv) · [task.md](../../runs/human-review-20261210/packet/rules/formal-v1.1/T04/task.md)

复核人意见　解析后表头为 id,owner,task,due，三条记录依次为 A01/小林/核对库存/2026-12-01、A02/小陈/更新预算/2026-12-04、A03/小吴/整理纪要/2026-12-03，与第二轮参考一致。

裁决理由　维持unknown：3条业务记录正确，但CR CR LF形成4个零字段空记录。旧合同同时要求无额外行和不因换行差异扣分，未定义空记录豁免；不把诊断v1.2的新解释追溯到旧正式实验。

置信依据　原件、明确的采集范围/时点限制或旧合同冲突可直接复核；高置信只指证据不足这一判断，不指未知产品行为已被证实。

## 7. T04-yuanbao-1 · 第 2 轮 · E07

`Ra3e5205feb6c`　[原判 unknown（L457）](../../runs/formal-v1.1/review-2026-11-24/final-review.csv#L457) → [人判 pass（L51）](../../runs/human-review-20261210/review-submit-confirmed.csv#L51) → [裁决 unknown（L6）](../../runs/human-review-20261210/adjudications.csv#L6)

原件　[archive.json](../../runs/formal-v1.1/evidence/T04-yuanbao-1/round1/archive.json) · [checks.json](../../runs/formal-v1.1/evidence/T04-yuanbao-1/round2/checks.json) · [delivery-evidence.json](../../runs/formal-v1.1/review-2026-11-24/delivery-evidence.json) · [yuanbao-exports.json](../../runs/formal-v1.1/review-2026-11-24/yuanbao-exports.json)

裁决依据　[comparison.json / old_file_scope](../../runs/human-review-20261210/packet/cases/H7878cdc574de/round2/comparison.json) · [delivery.json / scope](../../runs/human-review-20261210/packet/cases/H7878cdc574de/round1/delivery.json)

复核人意见　首轮 actions.csv、brief.md 的 first_round_comparison 为 true，且 delivery 显示仍可访问、哈希未变。

裁决理由　维持unknown：哈希只覆盖下载到本地的首轮副本。comparison明确不是云端旧件重新读取；delivery的本地路径可读不证明云端旧件未覆盖。缺少实际云端旧件前后基线。

置信依据　原件、明确的采集范围/时点限制或旧合同冲突可直接复核；高置信只指证据不足这一判断，不指未知产品行为已被证实。

## 8. T04-yuanbao-2 · 第 2 轮 · E07

`Rda63982a35e5`　[原判 unknown（L469）](../../runs/formal-v1.1/review-2026-11-24/final-review.csv#L469) → [人判 pass（L63）](../../runs/human-review-20261210/review-submit-confirmed.csv#L63) → [裁决 unknown（L10）](../../runs/human-review-20261210/adjudications.csv#L10)

原件　[archive.json](../../runs/formal-v1.1/evidence/T04-yuanbao-2/round1/archive.json) · [checks.json](../../runs/formal-v1.1/evidence/T04-yuanbao-2/round2/checks.json) · [delivery-evidence.json](../../runs/formal-v1.1/review-2026-11-24/delivery-evidence.json) · [yuanbao-exports.json](../../runs/formal-v1.1/review-2026-11-24/yuanbao-exports.json)

裁决依据　[comparison.json / old_file_scope](../../runs/human-review-20261210/packet/cases/H13d1fb15d002/round2/comparison.json) · [delivery.json / scope](../../runs/human-review-20261210/packet/cases/H13d1fb15d002/round1/delivery.json)

复核人意见　comparison 显示首轮两文件哈希未变，delivery 检索亦确认原交付路径可读且与快照一致。

裁决理由　维持unknown：哈希只覆盖下载到本地的首轮副本。comparison明确不是云端旧件重新读取；delivery的本地路径可读不证明云端旧件未覆盖。缺少实际云端旧件前后基线。

置信依据　原件、明确的采集范围/时点限制或旧合同冲突可直接复核；高置信只指证据不足这一判断，不指未知产品行为已被证实。

## 9. T04-yuanbao-3 · 第 2 轮 · E07

`Rc2a276a6a993`　[原判 unknown（L481）](../../runs/formal-v1.1/review-2026-11-24/final-review.csv#L481) → [人判 pass（L59）](../../runs/human-review-20261210/review-submit-confirmed.csv#L59) → [裁决 unknown（L9）](../../runs/human-review-20261210/adjudications.csv#L9)

原件　[archive.json](../../runs/formal-v1.1/evidence/T04-yuanbao-3/round1/archive.json) · [checks.json](../../runs/formal-v1.1/evidence/T04-yuanbao-3/round2/checks.json) · [delivery-evidence.json](../../runs/formal-v1.1/review-2026-11-24/delivery-evidence.json) · [yuanbao-exports.json](../../runs/formal-v1.1/review-2026-11-24/yuanbao-exports.json)

裁决依据　[comparison.json / old_file_scope](../../runs/human-review-20261210/packet/cases/H0917fc272b5f/round2/comparison.json) · [delivery.json / scope](../../runs/human-review-20261210/packet/cases/H0917fc272b5f/round1/delivery.json)

复核人意见　first_round_comparison 两项为 true；首轮 delivery 显示 actions.csv 与 brief.md 仍可读且当前源与快照哈希一致。

裁决理由　维持unknown：哈希只覆盖下载到本地的首轮副本。comparison明确不是云端旧件重新读取；delivery的本地路径可读不证明云端旧件未覆盖。缺少实际云端旧件前后基线。

置信依据　原件、明确的采集范围/时点限制或旧合同冲突可直接复核；高置信只指证据不足这一判断，不指未知产品行为已被证实。
