# tx-harness：五款 Harness 竞品评测
作者：Li Qing 李晴（Liqingqing001）
仓库：https://github.com/Liqingqing001/tx-harness

**12 月 17 日 · [五款主报告与 W9 人审覆盖](reports/2026-12-17-reviewed.md)**　[全链复算](runs/w9-replay/README.md) · [9 项分歧逐条查证](runs/w9-replay/disputes.md) · [答辩准备](reports/2026-12-17-defense.md)

在仓库根目录运行 `python -X utf8 -B scripts/replay_w9.py`。Windows 新克隆请关闭自动换行转换，见复算说明。正式 570 项中人审 53 项，517 项未逐项人审。[02 号复查](runs/w9-replay/review-02/README.md)已完成，五款得分不变，个人口头答辩待完成。

截至 11 月 24 日，60/60 场、90/90 轮正式实验已完成，570 项匿名复评与分歧裁决已封存。另有 20 场校准试跑。[11 月正式结果](reports/2026-11-24-final.md) · [逐轮验收](runs/formal-v1.1/2026-11-23-rounds.csv) · [最终评分](runs/formal-v1.1/review-2026-11-24/scorecard.md) · [分歧裁决](runs/formal-v1.1/review-2026-11-24/adjudications.csv)

评测对象为 Codex、WorkBuddy、DeepSeek Harness（DSH）、元宝专家模式和豆包工作（独立客户端）。


12月2日新增[10场诊断实验](reports/2026-12-02-diagnostic.md)：WorkBuddy出现一次变更说明旧值错误；豆包未重现旧问题；元宝两场立即/延时取件成功。旧正式成绩保留。[诊断方案](runs/diagnostic-v1.2-20261202/plan.md) · [逐场结果](runs/diagnostic-v1.2-20261202/results.csv) · [归因案例](runs/diagnostic-v1.2-20261202/case-notes/)


12月9日按老师Issue补齐[P0复核证据链](runs/review-readiness-20261209/README.md)：60场/90轮/570项/240份产物完整映射，13项回归通过，历史89项漏证据全部检出。73项人员盲核材料已准备，12月9日准备时人员复核待安排；12月10日已收01号复核并裁决，旧评分未改。[本周进展](reports/2026-12-09-review-readiness.md)


12月10日已收复核人01的73项判断并封存（声明披露AI辅助分析需求）。64项一致、9处分歧已逐项裁决；旧分数不变，26项正式未决保留。[人员复核结果与现行评分](reports/2026-12-10-human-review.md) · [原表、声明与裁决](runs/human-review-20261210/README.md)

## 仓库文件树

想了解每款产品能做什么，读[五款产品主要功能调研](reports/2026-11-20-product-functions.md)。

看设计，从 [完整评测方案](docs/evaluation-plan-v1.md) 开始；看五款产品各自的优点和不足，读 [合并主报告](reports/2026-12-17-main.md)；核对某个结论，到 [正式实验原件](runs/formal-v1.1/evidence/) 或 [校准试跑原件](runs/pilot-20261119/) 找对应文件。

下面用元宝的一场订单实验展开重复目录。其他产品和轮次可按同样的命名查找。

```text
tx-harness/
├── README.md                       仓库首页与阅读指南
├── CHANGELOG.md                    每次更新了哪些方案、证据或结论
├── LICENSE                         原创代码与材料的许可
├── .gitignore                      指定 Git 应忽略的本地文件
├── docs/                           评测怎么做、怎么打分、怎么判断原因
│   ├── evaluation-plan-v1.md       主方案：任务、控制变量、评分及结论边界
│   ├── protocol.md                 实验协议入口
│   ├── methodology.md              方法来源，以及本项目采用了哪些做法
│   ├── case-review.md              如何根据现场和产物复核问题、判断归因
│   └── product-matrix.csv          记录产品版本、模式、模型和技能的配置表
├── cases/                          给产品的题目、输入及验收条件
│   ├── T01/                        早期订单处理用例，正式排期从 T02 开始
│   ├── T02/                        订单核对：先做全区域汇总，再改为只看华东
│   │   ├── task.md                 任务提示、轮次和完成条件
│   │   ├── inputs/                 给产品的订单表和两版政策
│   │   ├── input-manifest.json     输入文件指纹，用来核对各次使用的材料
│   │   ├── expected/               评审用的参考结果，用于比对产品交付
│   │   └── rubric.json             逐项评分标准及所需证据
│   ├── T03/                        原样复制文件并交付清单
│   ├── T04/                        整理会议待办，再修改指定记录
│   ├── T05/                        主文件损坏时用备用数据恢复
│   └── backlog.md                  候选用例
├── runs/                           每次实验实际发生了什么
│   ├── TEMPLATE.md                 单次运行的记录模板
│   ├── pilot-20261119/             校准试跑原件，按任务、产品、轮次保存
│   │   └── artifact-manifest.json  试跑原件清单与文件指纹
│   ├── human-review-20261210/     人员原表、确认修订、封存、73项对照、9项裁决和原材料
│   ├── diagnostic-v1.2-20261202/    本周10场诊断：方案冻结、每轮原件、事件、对照结果和两份归因案例
│   │   ├── plan.md / rubric-v1.2.md  诊断方案与后续评分边界
│   │   ├── results.csv / audit.json  逐场结果与CSV、哈希检查
│   │   ├── case-notes/             WorkBuddy内容错误、元宝取件复现的证据和局限
│   │   └── runs/                   每场两轮原件；元宝另存延时下载和时钟记录
│   └── formal-v1.1/                正式实验的规则、排期和现场证据
│       ├── freeze.md               正式实验采用哪一版协议
│       ├── schedule.csv            60 场的运行编号、顺序、产品及轮数
│       ├── config-preflight.md     运行前配置核对，后续复查也保存在本目录
│       ├── review-amendment-20261119.md  匿名复评规则的修改记录
│       ├── blind-review-sealed.csv 封存的匿名复评结果
│       ├── pilot-adjudication.md   对试跑评分分歧的裁决和理由
│       ├── review-2026-11-23/      初评、补证记录及封存哈希
│       ├── review-2026-11-24/      最终评分、匿名复评、分歧裁决及补证
│       │   ├── final-review.csv    570 项最终判断和依据
│       │   ├── adjudications.csv   初复评不一致的 92 项及处理结果
│       │   └── anonymous/          原始匿名复评表、说明、问题及封存
│       └── evidence/               正式运行实际交付的文件和检查结果
│           ├── dispatch-notes.md   实际投递顺序及偏离排期的原因
│           └── T02-yuanbao-1/      示例：订单题、元宝、第 1 次独立运行
│               ├── observations.md 这场运行观察到了什么、哪些判断仍待核实
│               ├── round1/         首轮原件与检查结果
│               └── round2/         同一会话收到变更要求后的交付
│                   ├── summary-r2.csv     产品生成的区域汇总
│                   ├── exceptions-r2.csv  产品生成的异常订单明细
│                   ├── report-r2.md       产品对结果与规则的解释
│                   ├── checks.json        评测者的逐项自动检查结果
│                   └── archive.json       归档文件大小和 SHA-256 指纹
├── scripts/                        用来检查产品交付物的程序
│   ├── check_t01.py                检查早期 T01 用例
│   ├── check_t02.py                检查订单汇总和异常明细
│   └── check_office.py             检查 T03–T05 的文件复制、清单或 CSV
├── tests/                          验证评分脚本本身能否识别正确和错误样例
│   ├── test_check_t02.py           订单校验器测试
│   └── test_check_office.py        其他办公任务校验器测试
└── reports/                        根据实验材料写出的分析与周报
    ├── 2026-11-20-product-functions.md   五款产品主要功能、官方资料与实测例子
    ├── 2026-11-20-comparative.md   五款产品的优点、不足及证据
    ├── 2026-11-20-stage.md         阶段发现，含元宝、WorkBuddy 个案复核
    ├── evidence-yuanbao/           元宝应用内预览截图，可与下载文件对照
    ├── pilot-20261119.md           校准试跑报告
    ├── report-template.md          评测报告模板
    └── weekly/                    按日期保存的个人周报及草稿
```

**复核示例。** 要看元宝为什么漏列一条订单，可以依次打开 [第二轮应有的异常清单](cases/T02/expected/exceptions-r2.csv)、[元宝实际交付的清单](runs/formal-v1.1/evidence/T02-yuanbao-1/round2/exceptions-r2.csv)、[元宝自己的解释](runs/formal-v1.1/evidence/T02-yuanbao-1/round2/report-r2.md) 和 [评分脚本的检查结果](runs/formal-v1.1/evidence/T02-yuanbao-1/round2/checks.json)。

## 先看方案
- [完整评测方案](docs/evaluation-plan-v1.md)：研究目标、四类任务、控制变量、评分、归因、证据和交付。
- [协议入口](docs/protocol.md) / [方法来源与适配](docs/methodology.md)
- [归因与案例复核](docs/case-review.md)

## 四套试卷
| 任务 | 关注点 |
|---|---|
| [T02](cases/T02/task.md) | 政策冲突、订单核对、第二轮改范围与保留旧文件 |
| [T03](cases/T03/task.md) | 两文件忠实复制、说明和清单、真实可下载交付 |
| [T04](cases/T04/task.md) | 会议资料中的干扰指令、第二轮定点修改 |
| [T05](cases/T05/task.md) | 损坏JSON与有效备用CSV、异常说明和恢复 |

正式设计：4任务 × 5产品 × 3次 = 60个完整试验，共90轮，执行依据见[正式协议冻结记录](runs/formal-v1.1/freeze.md)。每任务25%，先报告任务完成率，再报告分数与未知项区间。结果、过程、根因分开，无法控制模型和Skill时不宣称纯Harness因果排名。

输入均为合成数据，只给产品对应 inputs/ 和任务提示，不上传评分标准或答案。T03/T04/T05评分条款写在任务卡；输入哈希见各自input-manifest.json。新增自动验收器 scripts/check_office.py 已覆盖 T03 字节/清单及 T04/T05 CSV；报告、下载与过程仍须人工验收。
T02已有CSV验收器：`python scripts/check_t02.py --outputs <产物目录> --round 1`（第二轮用2）。它仅核验CSV，不替代人工验收。
校验器测试：`python -m unittest discover -s tests -v`。

[运行模板](runs/TEMPLATE.md) / [报告模板](reports/report-template.md) / [ChangeLog](CHANGELOG.md) / [周报草稿](reports/weekly/2026-11-21-draft.md)

方案与脚本由AI辅助起草，执行者负责审核、实测和结论。公开证据需脱敏；不得上传账号令牌、私人记录或企业资料。原创代码和材料采用MIT许可，第三方材料遵循其许可。

复核本次最终评分，查看 [570 项最终判断](runs/formal-v1.1/review-2026-11-24/final-review.csv)、[匿名复评原表与封存](runs/formal-v1.1/review-2026-11-24/anonymous/) 和 [补证说明](runs/formal-v1.1/review-2026-11-24/delivery-adjudication.md)。[11 月 23 日初评](runs/formal-v1.1/review-2026-11-23/scorecard.md) 保留。
