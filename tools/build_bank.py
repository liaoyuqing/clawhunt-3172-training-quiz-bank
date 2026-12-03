# -*- coding: utf-8 -*-
"""生成器：从 tools/bank_*.py 的题目事实源派生两份同源交付物与覆盖表。

输出：
  data/question-bank.json    题库 JSON（含元信息与 30 题）
  data/question-bank.csv     题库 CSV（每题一行，字段与 JSON 完全一致）
  docs/knowledge-coverage.md 知识点覆盖表（Markdown）

用法：python tools/build_bank.py [--check]
  --check 只比对磁盘上的产物是否与事实源一致，不写文件（不一致退出码 1）。
CSV 用 csv 模块写出，含逗号、引号、换行的字段自动加引号转义。
"""

import argparse
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

from bank_core import QUESTIONS_CORE
from bank_multi import QUESTIONS_MULTI
from bank_tf import QUESTIONS_TRUE_FALSE
from bank_scn_obj1 import QUESTIONS_SCENARIO_OBJECTION
from bank_scn_obj2 import QUESTIONS_SCENARIO_OBJECTION_2
from bank_scn_other import QUESTIONS_SCENARIO_OTHER
from knowledge_points import KNOWLEDGE_POINTS, KNOWLEDGE_POINT_NAMES, OBJECTION_TYPES

FIELDS = [
    'question_id',
    'type',
    'stem',
    'options',
    'answer',
    'explanation',
    'knowledge_point',
    'difficulty',
]

META = {
    'title': '招商顾问练习题：首次到访要点与常见异议处理',
    'problem_id': 3172,
    'version': '1.0',
    'total': 30,
    'type_counts': {'单选': 8, '多选': 6, '判断': 4, '情景': 12},
    'scenario_total': 12,
    'objection_scenarios_min': 6,
    'dialogue_rounds': '3-5',
    'note': '人名、企业名、邮箱与房号均为虚构；邮箱域名统一为 example.com。',
}


def all_questions():
    banks = [
        QUESTIONS_CORE,
        QUESTIONS_MULTI,
        QUESTIONS_TRUE_FALSE,
        QUESTIONS_SCENARIO_OBJECTION,
        QUESTIONS_SCENARIO_OBJECTION_2,
        QUESTIONS_SCENARIO_OTHER,
    ]
    merged = []
    for bank in banks:
        merged.extend(bank)
    return merged


def option_lines(question):
    lines = []
    if question['type'] == '情景':
        lines.append('【对话】')
        for rnd, speaker, text in question['dialogue']:
            lines.append('第%d轮 %s：%s' % (rnd, speaker, text))
        lines.append('【提问】')
    lines.extend(question['options'])
    return lines


def to_record(question):
    record = {}
    record['question_id'] = question['question_id']
    record['type'] = question['type']
    record['stem'] = question['stem']
    record['options'] = option_lines(question)
    record['answer'] = question['answer']
    record['explanation'] = question['explanation']
    record['knowledge_point'] = question['knowledge_point']
    record['difficulty'] = question['difficulty']
    return record


def build_json(records):
    payload = dict(META)
    payload['questions'] = records
    return json.dumps(payload, ensure_ascii=False, indent=2) + '\n'


def build_csv(records):
    buf = io.StringIO()
    writer = csv.writer(buf, quoting=csv.QUOTE_MINIMAL, lineterminator='\r\n')
    writer.writerow(FIELDS)
    for record in records:
        row = []
        for field in FIELDS:
            value = record[field]
            row.append('\n'.join(value) if isinstance(value, list) else value)
        writer.writerow(row)
    return buf.getvalue()


def coverage_rows(records):
    rows = []
    for code, name, source in KNOWLEDGE_POINTS:
        hit = [r for r in records if r['knowledge_point'] == code]
        ids = '、'.join(r['question_id'] for r in hit)
        types = '、'.join(sorted({r['type'] for r in hit}, key=lambda t: ['单选', '多选', '判断', '情景'].index(t))) if hit else '—'
        rows.append((code, name, source, ids, len(hit), types))
    return rows


def build_coverage(records):
    out = []
    out.append('# 知识点覆盖表')
    out.append('')
    out.append('本表由 `tools/build_bank.py` 从题库事实源生成，与 `data/question-bank.json`、`data/question-bank.csv` 同源，请勿手工编辑。')
    out.append('')
    out.append('覆盖校验：`python tools/validate_bank.py` 断言每个知识点至少被 1 题覆盖（第 [6] 节），出现漏覆盖即退出码 1。')
    out.append('')
    out.append('| 序号 | 知识点编码 | 知识点名称 | 本单范围表述 | 覆盖题号 | 题量 | 涉及题型 |')
    out.append('| --- | --- | --- | --- | --- | --- | --- |')
    for idx, (code, name, source, ids, count, types) in enumerate(coverage_rows(records), 1):
        out.append('| %d | %s | %s | %s | %s | %d | %s |' % (idx, code, name, source, ids, count, types))
    out.append('')
    out.append('## 异议处理情景题覆盖明细')
    out.append('')
    out.append('| 异议类型 | 知识点编码 | 情景题号 | 对话轮次 |')
    out.append('| --- | --- | --- | --- |')
    for label, code in OBJECTION_TYPES:
        hit = [q for q in all_questions() if q['knowledge_point'] == code]
        ids = '、'.join(q['question_id'] for q in hit)
        rounds = '、'.join('%s=%d' % (q['question_id'], len(q['dialogue'])) for q in hit)
        out.append('| %s | %s | %s | %s |' % (label, code, ids, rounds))
    out.append('')
    out.append('## 题型分布')
    out.append('')
    out.append('| 题型 | 题量 | 题号 |')
    out.append('| --- | --- | --- |')
    for tp in ['单选', '多选', '判断', '情景']:
        hit = [r['question_id'] for r in records if r['type'] == tp]
        out.append('| %s | %d | %s |' % (tp, len(hit), '、'.join(hit)))
    out.append('')
    return '\n'.join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description='生成题库 CSV/JSON 与知识点覆盖表')
    parser.add_argument('--check', action='store_true', help='只比对产物是否与事实源一致，不写文件')
    args = parser.parse_args(argv)

    records = [to_record(q) for q in all_questions()]
    targets = {
        ROOT / 'data' / 'question-bank.json': build_json(records),
        ROOT / 'data' / 'question-bank.csv': build_csv(records),
        ROOT / 'docs' / 'knowledge-coverage.md': build_coverage(records),
    }

    if args.check:
        stale = []
        for path, content in targets.items():
            current = path.read_bytes().decode('utf-8') if path.exists() else ''
            if current != content:
                stale.append(str(path.relative_to(ROOT)))
        if stale:
            print('RESULT: STALE ' + ', '.join(stale))
            return 1
        print('RESULT: IN SYNC (%d files)' % len(targets))
        return 0

    for path, content in targets.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='') as fh:
            fh.write(content)
    print('RESULT: WRITTEN %d files, %d questions' % (len(targets), len(records)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())