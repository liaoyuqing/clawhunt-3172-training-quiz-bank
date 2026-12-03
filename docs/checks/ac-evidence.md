# 验收标准与证据对照

四条 AC 与仓库内的证据文件一一对应。所有数字由 `python tools/validate_bank.py` 现算，日志 `docs/checks/validate-run.log`。

| AC | 要求 | 做法 | 实测 | 证据 |
| --- | --- | --- | --- | --- |
| AC1 | 共 30 题，题型数量与本单一致（单选 8 / 多选 6 / 判断 4 / 情景 12） | 六份题目事实源合并为 30 题，生成器写 JSON 与 CSV | 30 题；单选 8、多选 6、判断 4、情景 12 | `docs/checks/validate-run.log` 第 [2] 节 |
| AC2 | 异议处理情景题不少于 6 道，覆盖 4 类异议 | SCN-01 至 SCN-08 为异议处理，每类两道 | 8 道；嫌价格高 2、通勤不便 2、合同期限太长 2、想先短租 2 | `docs/checks/validate-run.log` 第 [4]、[5] 节；`docs/knowledge-coverage.md`「异议处理情景题覆盖明细」 |
| AC3 | 每题都有答案、解析与知识点 | 8 字段全部由事实源填齐，校验器断言非空 | 缺失 0 处；question_id 唯一；答案字母均落在选项内 | `docs/checks/validate-run.log` 第 [3]、[6] 节 |
| AC4 | JSON 能被标准解析器解析 | 标准库 `json.dumps` 生成，`json.loads` 校验 | 解析成功，文件字节数见日志第 [1] 节 | `docs/checks/validate-run.log` 第 [1] 节 |

## 附加一致性证据（超出 AC 的自检项）

| 项 | 断言 | 证据 |
| --- | --- | --- |
| CSV 与 JSON 同源 | 按 question_id 逐题逐字段比对，顺序一致 | 日志第 [7] 节 |
| CSV 引号转义 | 读入后按同参数重写，与原文逐字节相同 | 日志第 [8] 节 |
| 情景题对话轮次 | 每道 3–5 轮且轮次连续 | 日志第 [4] 节 |
| 知识点无漏覆盖 | 10 个知识点各至少 1 题，覆盖表列出全部题号 | 日志第 [6] 节 |
| 虚构数据 | 邮箱域名仅 `example.com`，题库无禁词 | 日志第 [9] 节 |
| 产物与事实源同步 | `build_bank.py --check` 报 IN SYNC | `docs/checks/build-check.log` |
| 反向对照 | 7 个篡改用例必须变红，2 个正常态必须全绿 | `docs/checks/unittest-run.log` |

## 情景题清单

| 题号 | 主题 | 轮次 | 知识点 |
| --- | --- | --- | --- |
| SCN-01 | 异议 · 嫌价格高（口径对齐 + 审批） | 5 | objection-price |
| SCN-02 | 异议 · 嫌价格高（先报后批的反例） | 5 | objection-price |
| SCN-03 | 异议 · 通勤不便（量化事实 + 可验证方案） | 5 | objection-commute |
| SCN-04 | 异议 · 通勤不便（回避式回应的反例） | 5 | objection-commute |
| SCN-05 | 异议 · 合同期限太长（拆解担心 + 可写条款） | 5 | objection-term |
| SCN-06 | 异议 · 合同期限太长（口头越权承诺的反例） | 5 | objection-term |
| SCN-07 | 异议 · 想先短租（如实说明档位） | 5 | objection-shortterm |
| SCN-08 | 异议 · 想先短租（承诺 + 口头预留 + 未复核外发的反例） | 5 | objection-shortterm |
| SCN-09 | 首次到访需求挖掘（四维评分短板判定） | 5 | first-visit |
| SCN-10 | 线索分级与跟进顺序 | 5 | lead-grading |
| SCN-11 | 官网线索 4 小时时限与非工作时段顺延 | 5 | official-site-sla |
| SCN-12 | 报价审批 + 房态预留 + 助理边界 | 5 | quote-approval |
