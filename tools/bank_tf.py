# -*- coding: utf-8 -*-
"""题库事实源 · 判断题 4 道（TF-01 至 TF-04）。"""

QUESTIONS_TRUE_FALSE = [
    {
        'question_id': 'TF-01',
        'type': '判断',
        'stem': '线索分级只看客户报出的人数与预算，入驻时间不影响级别判定。',
        'options': ['A. 正确', 'B. 错误'],
        'answer': 'B',
        'explanation': '分级依据是需求、时间、预算三要素的完整度与紧迫度。入驻时间直接决定紧迫度：30 天内入驻属 A 级，90 天以上直接降为 C 级；忽略时间会把远期客户挤进当日必跟进队列。',
        'knowledge_point': 'lead-grading',
        'difficulty': '基础',
    },
    {
        'question_id': 'TF-02',
        'type': '判断',
        'stem': '客户口头说「就定这间，下周来签」，顾问可以先把房态手工改成已租，等签约后再补系统流程。',
        'options': ['A. 正确', 'B. 错误'],
        'answer': 'B',
        'explanation': '房态只能通过系统流程变更：预留走预留登记并写明截止时间，成交走签约流程。手工改房态会让房源从可带看池消失，实际未签约时造成虚假占用，也无法追溯是谁改的。',
        'knowledge_point': 'room-hold',
        'difficulty': '基础',
    },
    {
        'question_id': 'TF-03',
        'type': '判断',
        'stem': '招商助理生成的参观邀约话术，只要顾问本人通读一遍觉得没问题，就可以直接发给客户。',
        'options': ['A. 正确', 'B. 错误'],
        'answer': 'B',
        'explanation': 'AI 输出必须先进入复核队列，由复核环节留痕后再对外；顾问自行通读不构成复核记录，出问题时也无法追溯到复核人。',
        'knowledge_point': 'assistant-boundary',
        'difficulty': '基础',
    },
    {
        'question_id': 'TF-04',
        'type': '判断',
        'stem': '客户问「三年总价大概多少」，招商助理可以按当前挂牌价算出金额，标注「测算口径」后由顾问核对再报出。',
        'options': ['A. 正确', 'B. 错误'],
        'answer': 'B',
        'explanation': '「AI 不计算金额」是硬边界，不因标注测算口径或加人复核而豁免。助理可以给出计价口径与需要顾问核对的字段，金额一律由顾问在报价审批通过后自行报出。',
        'knowledge_point': 'assistant-boundary',
        'difficulty': '中等',
    },
]