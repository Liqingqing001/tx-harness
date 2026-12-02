# 12月2日诊断实验材料

[本周报告](../../reports/2026-12-02-diagnostic.md) · [冻结方案](plan.md) · [后续细则](rubric-v1.2.md) · [逐场结果](results.csv) · [归因案例](case-notes/)

```text
diagnostic-v1.2-20261202/
├── plan.md / prompts.json        设计与逐字提示，A/B仅差一句
├── config-preflight.md           产品配置和版本差异
├── freeze.json / schedule.csv    首场前冻结摘要与10场排期
├── results.csv / audit.json      逐场判断、CSV及封存文件检查
├── invalid-attempts.json         控制器误操作及替换场次
├── artifact-manifest.json        本次公开材料的原始字节SHA-256
├── inputs/                      两份合成会议资料
├── case-notes/                  两份精简归因，含证据和边界
└── runs/<运行编号>/
    ├── prompt-round*.txt        本场提示原文
    ├── input-manifest.json      输入字节摘要
    ├── events.jsonl             投递、归档、偏离事件
    ├── observations.md          控制器观察摘要，非完整trace
    ├── round1/ / round2/        产品原件与archive.json
    ├── native-receipt.json      WorkBuddy可见调用和公开回答节选
    ├── native-provenance.json   本地原日志的哈希和提取范围
    └── downloads/late/          元宝延时下载；时钟见download-timing.json
```

WorkBuddy A1原尝试失效，主分析使用A1-attempt2；原现场仍保留。元宝的本地副本哈希不能证明云端输入或旧件未改。观察摘要是执行后整理，没有冒充全量原生trace。

复算：仓库根目录执行 `python scripts/audit_diagnostic.py`，核对CSV、冻结文件和归档哈希。简报语义、来源关系及附加事实是人工判断，脚本保存明确判定，不把词语出现当作语义正确；本轮没有独立匿名复评。脚本通过不等于产品所有判断通过。
