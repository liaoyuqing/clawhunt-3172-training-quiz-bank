# -*- coding: utf-8 -*-
"""知识点字典：编码 → 中文名称 → 本单范围中的对应表述。

覆盖表与校验脚本都以本字典为唯一事实源；新增知识点必须同时在此登记，
否则 validate_bank.py 的知识点闭合检查会失败。
"""

KNOWLEDGE_POINTS = [
    ('lead-grading', '线索分级与跟进时限', '线索分级与跟进时限'),
    ('official-site-sla', '官网线索处理时限', '官网线索处理时限'),
    ('first-visit', '首次到访需求挖掘（四维评分）', '首次到访的需求挖掘：需求挖掘 / 空间讲解 / 价值表达 / 约定下一步'),
    ('objection-price', '异议处理：嫌价格高', '常见异议处理 · 嫌价格高'),
    ('objection-commute', '异议处理：通勤不便', '常见异议处理 · 通勤不便'),
    ('objection-term', '异议处理：合同期限太长', '常见异议处理 · 合同期限太长'),
    ('objection-shortterm', '异议处理：想先短租', '常见异议处理 · 想先短租'),
    ('quote-approval', '报价审批规则', '报价审批规则'),
    ('room-hold', '房态预留规则', '房态预留规则'),
    ('assistant-boundary', '招商助理使用边界', 'AI 输出进复核队列、不得直接对外发送、AI 不计算金额'),
]

KNOWLEDGE_POINT_NAMES = {code: name for code, name, _ in KNOWLEDGE_POINTS}

# 四类异议 → 知识点编码，供覆盖校验使用
OBJECTION_TYPES = [
    ('嫌价格高', 'objection-price'),
    ('通勤不便', 'objection-commute'),
    ('合同期限太长', 'objection-term'),
    ('想先短租', 'objection-shortterm'),
]