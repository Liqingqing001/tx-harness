# 人员盲核说明

请独立核对73项：只看本离线包，不浏览项目仓库、原报告、旧评分或产品映射。这里不提供之前的判断。文件风格及工具行为仍可能暗示产品，无法保证完全隐藏来源；如认出来源或已看过旧结果，请如实披露。

1. 将review-blank.csv复制为review-submit.csv，保留全部冻结列，只填写judgment、evidence、reason、confidence。judgment用pass/fail/unknown；不因文件自称“已核对”就认定已执行检查。
2. formal-v1.1使用rules/formal-v1.1中的原任务卡；diagnostic-v1.2仅使用对应新细则，两者不能混用。旧换行合同有歧义时保留unknown并说明；不能借新规则改旧判断。
3. 按material_directory查看原件和证据。文件名带CSV不保证内容是CSV；也要检查真实字节、表头、条数和字段关系。生成简报与最终聊天分开判断。
4. comparison.json的上传源哈希不能证明云端输入未改；首轮本地副本也不能证明云端旧件未覆盖。delivery.json包含历史回执、观察记录及证据等级，不是当前重新执行的内部trace。
5. evidence写包内相对路径，可加:行号，多文件用英文分号分隔；unknown也要引用能说明证据缺口的材料并写原因。
6. 复制attestation-template.json为attestation.json，填写独立性和先验接触/AI辅助披露。可运行本地校验；最终必须由人逐项核对，不能由AI包办后署名。
7. 在本目录执行：python seal_human_review.py --review review-submit.csv --attestation attestation.json --output submission-seal.json。校验器拒绝空评、改题、缺件及未确认人员独立性的提交，不会替你评分。
8. 完成并封存后，将review-submit.csv、attestation.json、submission-seal.json交给项目负责人。负责人先验证封存，再对照旧判断，逐项记录分歧与裁决；期间保留原表，不直接改旧分数。

当前材料准备完成不代表人员复核已完成。请勿把实际姓名、联系方式或个人信息提交到公开仓库。
