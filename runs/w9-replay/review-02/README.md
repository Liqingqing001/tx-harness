# 02 号复查与处理记录

[修订报告](../../../reports/2026-12-17-reviewed.md) · [冻结原版](../../../reports/2026-12-17-main.md) · [匿名送审版](reviewed-report.md) · [复算方法](../README.md)

| 阶段 | 查什么 | 结果 |
|---|---|---|
| [A 原表](A-return.csv) | 隐去产品和旧判，重新判 9 项 | 7 未决、2 失败。与[原裁决](reviewed-disputes.csv)一致 8/9，只有 Q03 不同 |
| [B 原表](B-return.csv) | 看到匿名报告和裁决，再查 19 项 | 16 项一致。第 10–14 项五款算分全部一致，第 3、18、19 项有异议 |

B 第 19 项为汇总意见，和前两项有重叠。02 号复查没有增加 01 号覆盖的 53 项正式判断和 20 项诊断判断。[匿名正式表](reviewed-formal.csv) · [匿名诊断表](reviewed-diagnostic.csv)

## 三项异议如何处理

- **第 3 项，元宝 Q03。** [交付 CSV](../../formal-v1.1/evidence/T04-yuanbao-1/round2/actions-r2.csv)有 4 处 CR CR LF。按 Python CSV 保留原换行读取，得到表头、3 条正确业务记录和 4 条空记录。01 号判通过，02 号按[无额外行](../../../cases/T04/task.md#L11)判失败。[同一规则](../../../cases/T04/task.md#L18)豁免换行差异，未规定这种情况如何处理。保留未决，避免只对一场追溯改规则。按失败复算，元宝上界从 97.8 降至 97.2，下界仍为 77.6。
- **第 18 项，采纳。** B 包缺 DSH 恢复过程。补查[读取事件](../../formal-v1.1/evidence/T05-dsh-1/round1/visible-events.json)和[输出](../../formal-v1.1/evidence/T05-dsh-1/round1/items.csv)，只确认读过两份文件、结果符合备用表。元宝[下载回执](../../formal-v1.1/evidence/T04-yuanbao-3/round2/export-error.json)只支持两次 AccessDenied，原因未知。
- **第 19 项，部分采纳。** 计分意见见第 3 项。已收窄个案结论，补上第 17 项提到的[无效尝试](../../diagnostic-v1.2-20261202/invalid-attempts.json)和[替补场](../../diagnostic-v1.2-20261202/results.csv)。第 15 项仅核过数量，另列 [18 项输入记录](inputs.md)。补证由项目方完成，未再送审。

## 封存与边界

[A 声明](A-declaration-02.txt)与 [B 声明](B-declaration-02.json)由负责人转述，B 原话“跟a阶段一样”。02 号自述本人逐项核查、未使用 AI、未认出产品。B 阶段按设计可见旧判。完成时间只到 2026 年 12 月东八区。身份与操作过程未独立验证，旧报告已公开，无法排除识别风险。

12 月 17 日东八区 16:40:19 [封存 A](A-seal-02.json)，16:56:29 [封存 B](B-seal-02.json)，随后按映射对照。甲为豆包工作，乙为元宝，丙为 Codex，丁为 WorkBuddy，戊为 DSH。封存时间不代表本人填表时间。

B 表的 `../followup-packet/` 指 A 包。封存时核对 94 处引用的文件与行号范围，不能由此推断判断正确。[包内文件摘要](packet-index.json)供比对，原始压缩包和协调文件离线保留。公开复算核回表摘要、引用文件名、送审表和算分，不能凭摘要重建完整离线包。
