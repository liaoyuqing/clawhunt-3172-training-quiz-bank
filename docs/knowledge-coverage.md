# 知识点覆盖表

本表由 `tools/build_bank.py` 从题库事实源生成，与 `data/question-bank.json`、`data/question-bank.csv` 同源，请勿手工编辑。

覆盖校验：`python tools/validate_bank.py` 断言每个知识点至少被 1 题覆盖（第 [6] 节），出现漏覆盖即退出码 1。

| 序号 | 知识点编码 | 知识点名称 | 本单范围表述 | 覆盖题号 | 题量 | 涉及题型 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | lead-grading | 线索分级与跟进时限 | 线索分级与跟进时限 | SC-01、SC-07、MC-01、TF-01、SCN-10 | 5 | 单选、多选、判断、情景 |
| 2 | official-site-sla | 官网线索处理时限 | 官网线索处理时限 | SC-02、MC-02、SCN-11 | 3 | 单选、多选、情景 |
| 3 | first-visit | 首次到访需求挖掘（四维评分） | 首次到访的需求挖掘：需求挖掘 / 空间讲解 / 价值表达 / 约定下一步 | SC-03、SC-08、MC-03、SCN-09 | 4 | 单选、多选、情景 |
| 4 | objection-price | 异议处理：嫌价格高 | 常见异议处理 · 嫌价格高 | SCN-01、SCN-02 | 2 | 情景 |
| 5 | objection-commute | 异议处理：通勤不便 | 常见异议处理 · 通勤不便 | SCN-03、SCN-04 | 2 | 情景 |
| 6 | objection-term | 异议处理：合同期限太长 | 常见异议处理 · 合同期限太长 | SCN-05、SCN-06 | 2 | 情景 |
| 7 | objection-shortterm | 异议处理：想先短租 | 常见异议处理 · 想先短租 | SCN-07、SCN-08 | 2 | 情景 |
| 8 | quote-approval | 报价审批规则 | 报价审批规则 | SC-04、MC-04、SCN-12 | 3 | 单选、多选、情景 |
| 9 | room-hold | 房态预留规则 | 房态预留规则 | SC-05、MC-05、TF-02 | 3 | 单选、多选、判断 |
| 10 | assistant-boundary | 招商助理使用边界 | AI 输出进复核队列、不得直接对外发送、AI 不计算金额 | SC-06、MC-06、TF-03、TF-04 | 4 | 单选、多选、判断 |

## 异议处理情景题覆盖明细

| 异议类型 | 知识点编码 | 情景题号 | 对话轮次 |
| --- | --- | --- | --- |
| 嫌价格高 | objection-price | SCN-01、SCN-02 | SCN-01=5、SCN-02=5 |
| 通勤不便 | objection-commute | SCN-03、SCN-04 | SCN-03=5、SCN-04=5 |
| 合同期限太长 | objection-term | SCN-05、SCN-06 | SCN-05=5、SCN-06=5 |
| 想先短租 | objection-shortterm | SCN-07、SCN-08 | SCN-07=5、SCN-08=5 |

## 题型分布

| 题型 | 题量 | 题号 |
| --- | --- | --- |
| 单选 | 8 | SC-01、SC-02、SC-03、SC-04、SC-05、SC-06、SC-07、SC-08 |
| 多选 | 6 | MC-01、MC-02、MC-03、MC-04、MC-05、MC-06 |
| 判断 | 4 | TF-01、TF-02、TF-03、TF-04 |
| 情景 | 12 | SCN-01、SCN-02、SCN-03、SCN-04、SCN-05、SCN-06、SCN-07、SCN-08、SCN-09、SCN-10、SCN-11、SCN-12 |
