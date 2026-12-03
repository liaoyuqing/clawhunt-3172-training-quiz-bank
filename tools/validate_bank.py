# -*- coding: utf-8 -*-
"""题库自检：断言题数、题型分布、情景题与异议覆盖、字段完整性、
CSV 与 JSON 逐题一一对应、CSV 引号转义、知识点无漏覆盖、JSON 可解析。

用法：python tools/validate_bank.py [--log docs/checks/validate-run.log]
退出码：0 = 全部通过（末行 RESULT: PASS），1 = 有不达标项。
日志同时写 stdout 与指定文件，两者内容完全一致。
"""

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

from knowledge_points import KNOWLEDGE_POINTS, OBJECTION_TYPES

JSON_PATH = ROOT / 'data' / 'question-bank.json'
CSV_PATH = ROOT / 'data' / 'question-bank.csv'
COVERAGE_PATH = ROOT / 'docs' / 'knowledge-coverage.md'

FIELDS = [
    'question_id', 'type', 'stem', 'options', 'answer', 'explanation',
    'knowledge_point', 'difficulty',
]
EXPECTED_TYPE_COUNTS = {'单选': 8, '多选': 6, '判断': 4, '情景': 12}
EXPECTED_TOTAL = 30
EXPECTED_SCENARIO = 12
MIN_OBJECTION_SCENARIOS = 6
ROUND_RE = re.compile(r'^第(\d+)轮 ', re.MULTILINE)


def options_text(question):
    """JSON 里 options 是逐行数组；CSV 里是同样的行用换行连成一个单元格。"""
    value = question['options']
    return '\n'.join(value) if isinstance(value, list) else value


class Checker:
    def __init__(self):
        self.lines = []
        self.failures = []

    def say(self, text=''):
        self.lines.append(text)

    def check(self, ok, label, detail):
        mark = 'PASS' if ok else 'FAIL'
        self.say('  [%s] %s — %s' % (mark, label, detail))
        if not ok:
            self.failures.append('%s（%s）' % (label, detail))
        return ok


def load_json(chk):
    chk.say('[1] JSON 可解析性')
    try:
        raw = JSON_PATH.read_bytes()
        text = raw.decode('utf-8')
    except FileNotFoundError:
        chk.check(False, 'JSON 文件存在', '未找到 data/question-bank.json')
        return None
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        chk.check(False, 'json.loads 解析', '解析失败：%s' % exc)
        return None
    chk.check(True, 'json.loads 解析', '标准库 json 解析成功，文件 %d 字节' % len(raw))
    chk.check(isinstance(data.get('questions'), list), 'questions 为数组', '类型 %s' % type(data.get('questions')).__name__)
    return data


def check_counts(chk, questions):
    chk.say('')
    chk.say('[2] 题数与题型分布')
    chk.check(len(questions) == EXPECTED_TOTAL, '题目总数', '实测 %d / 期望 %d' % (len(questions), EXPECTED_TOTAL))
    counts = {}
    for q in questions:
        counts[q.get('type')] = counts.get(q.get('type'), 0) + 1
    for tp in ['单选', '多选', '判断', '情景']:
        chk.check(counts.get(tp, 0) == EXPECTED_TYPE_COUNTS[tp],
                  '题型 %s' % tp,
                  '实测 %d / 期望 %d' % (counts.get(tp, 0), EXPECTED_TYPE_COUNTS[tp]))
    extra = set(counts) - set(EXPECTED_TYPE_COUNTS)
    chk.check(not extra, '无越界题型', '越界题型 %s' % (sorted(extra) if extra else '无'))


def check_fields(chk, questions):
    chk.say('')
    chk.say('[3] 每题 8 字段齐全且非空')
    missing = []
    for q in questions:
        for field in FIELDS:
            value = q.get(field)
            if value is None or (isinstance(value, str) and not value.strip()):
                missing.append('%s.%s' % (q.get('question_id', '?'), field))
    chk.check(not missing, '字段非空', '缺失 %d 处%s' % (len(missing), '' if not missing else '：' + '、'.join(missing[:8])))

    dup = [qid for qid in set(q['question_id'] for q in questions) if [x['question_id'] for x in questions].count(qid) > 1]
    chk.check(not dup, 'question_id 唯一', '重复 %s' % (dup if dup else '无'))

    bad_answer = []
    for q in questions:
        letters = sorted(q['answer'].replace('，', ',').split(','))
        opt_letters = sorted(re.findall(r'^([A-D])\. ', options_text(q), re.MULTILINE))
        if not letters or any(letter not in opt_letters for letter in letters):
            bad_answer.append(q['question_id'])
    chk.check(not bad_answer, '答案字母落在选项内', '越界 %s' % (bad_answer if bad_answer else '无'))

    multi_bad = [q['question_id'] for q in questions if q['type'] == '多选' and ',' not in q['answer']]
    single_bad = [q['question_id'] for q in questions if q['type'] in ('单选', '判断', '情景') and ',' in q['answer']]
    chk.check(not multi_bad, '多选题答案不少于 2 项', '异常 %s' % (multi_bad if multi_bad else '无'))
    chk.check(not single_bad, '单选/判断/情景为单答案', '异常 %s' % (single_bad if single_bad else '无'))


def check_scenarios(chk, questions):
    chk.say('')
    chk.say('[4] 情景题题数与对话轮次')
    scenarios = [q for q in questions if q['type'] == '情景']
    chk.check(len(scenarios) == EXPECTED_SCENARIO, '情景题数', '实测 %d / 期望 %d' % (len(scenarios), EXPECTED_SCENARIO))
    bad_rounds = []
    round_detail = []
    for q in scenarios:
        rounds = [int(n) for n in ROUND_RE.findall(options_text(q))]
        round_detail.append('%s=%d' % (q['question_id'], len(rounds)))
        seq_ok = rounds == list(range(1, len(rounds) + 1))
        if not (3 <= len(rounds) <= 5) or not seq_ok:
            bad_rounds.append('%s(%d 轮)' % (q['question_id'], len(rounds)))
    chk.check(not bad_rounds, '每道情景题 3–5 轮且轮次连续', '异常 %s；实测 %s' % (bad_rounds if bad_rounds else '无', '、'.join(round_detail)))


def check_objections(chk, questions):
    chk.say('')
    chk.say('[5] 异议处理情景题覆盖 4 类异议')
    objection_codes = {code for _, code in OBJECTION_TYPES}
    hit = [q for q in questions if q['type'] == '情景' and q['knowledge_point'] in objection_codes]
    chk.check(len(hit) >= MIN_OBJECTION_SCENARIOS,
              '异议处理情景题数量',
              '实测 %d / 期望 >= %d（%s）' % (len(hit), MIN_OBJECTION_SCENARIOS, '、'.join(q['question_id'] for q in hit)))
    for label, code in OBJECTION_TYPES:
        matched = [q['question_id'] for q in hit if q['knowledge_point'] == code]
        chk.check(len(matched) >= 1, '异议类型 %s' % label, '覆盖题号 %s' % ('、'.join(matched) if matched else '无'))


def check_coverage(chk, questions):
    chk.say('')
    chk.say('[6] 知识点覆盖（无漏覆盖）')
    known = {code for code, _, _ in KNOWLEDGE_POINTS}
    used = {q['knowledge_point'] for q in questions}
    unknown = sorted(used - known)
    chk.check(not unknown, '知识点编码在字典内闭合', '未登记编码 %s' % (unknown if unknown else '无'))
    uncovered = []
    covered_detail = []
    for code, name, _ in KNOWLEDGE_POINTS:
        ids = [q['question_id'] for q in questions if q['knowledge_point'] == code]
        covered_detail.append('%s(%d 题)' % (code, len(ids)))
        if not ids:
            uncovered.append('%s %s' % (code, name))
    chk.check(not uncovered, '每个知识点至少 1 题', '漏覆盖 %s；实测 %s' % (uncovered if uncovered else '无', '、'.join(covered_detail)))

    text = COVERAGE_PATH.read_text(encoding='utf-8') if COVERAGE_PATH.exists() else ''
    chk.check(bool(text), '覆盖表存在', str(COVERAGE_PATH.relative_to(ROOT)) if text else '缺失')
    absent_in_table = [code for code, _, _ in KNOWLEDGE_POINTS if code not in text]
    chk.check(not absent_in_table, '覆盖表列出全部知识点', '缺 %s' % (absent_in_table if absent_in_table else '无'))
    table_gaps = [q['question_id'] for q in questions if q['question_id'] not in text]
    chk.check(not table_gaps, '覆盖表列出全部题号', '缺 %s' % (table_gaps if table_gaps else '无'))


def check_csv(chk, questions):
    chk.say('')
    chk.say('[7] CSV 与 JSON 逐题一一对应')
    raw = CSV_PATH.read_bytes().decode('utf-8')
    rows = list(csv.reader(io.StringIO(raw, newline='')))
    chk.check(bool(rows), 'CSV 非空', '%d 行' % len(rows))
    chk.check(rows[0] == FIELDS, '表头为 8 字段', '、'.join(rows[0]))
    body = rows[1:]
    chk.check(len(body) == len(questions), '数据行数等于题数', 'CSV %d 行 / JSON %d 题' % (len(body), len(questions)))

    csv_by_id = {row[0]: row for row in body}
    json_by_id = {q['question_id']: q for q in questions}
    chk.check(set(csv_by_id) == set(json_by_id),
              'question_id 集合一致',
              'CSV 独有 %s；JSON 独有 %s' % (sorted(set(csv_by_id) - set(json_by_id)) or '无', sorted(set(json_by_id) - set(csv_by_id)) or '无'))
    chk.check([row[0] for row in body] == [q['question_id'] for q in questions],
              'question_id 顺序一致',
              '双方顺序%s' % ('一致' if [row[0] for row in body] == [q['question_id'] for q in questions] else '不一致'))

    mismatched = []
    for qid, q in json_by_id.items():
        row = csv_by_id.get(qid)
        if row is None:
            continue
        if len(row) != len(FIELDS):
            mismatched.append('%s 列数 %d' % (qid, len(row)))
            continue
        for idx, field in enumerate(FIELDS):
            expected = options_text(q) if field == 'options' else q[field]
            if row[idx] != expected:
                mismatched.append('%s.%s' % (qid, field))
    chk.check(not mismatched, '同名字段逐题逐字一致', '不一致 %d 处%s' % (len(mismatched), '' if not mismatched else '：' + '、'.join(mismatched[:8])))


def check_csv_quoting(chk):
    chk.say('')
    chk.say('[8] CSV 引号转义')
    raw = CSV_PATH.read_bytes().decode('utf-8')
    rows = list(csv.reader(io.StringIO(raw, newline='')))
    buf = io.StringIO()
    writer = csv.writer(buf, quoting=csv.QUOTE_MINIMAL, lineterminator='\r\n')
    for row in rows:
        writer.writerow(row)
    chk.check(buf.getvalue() == raw, '解析后重写与原文逐字节相同', '读写往返%s' % ('一致' if buf.getvalue() == raw else '不一致'))

    quoted = re.findall(r'"(?:[^"]|"")*"', raw)
    needs_quote = sum(1 for row in rows[1:] for cell in row if any(ch in cell for ch in ',"\n') or '\r' in cell)
    chk.check(needs_quote > 0, '存在需要转义的字段', '含逗号/引号/换行的字段 %d 个' % needs_quote)
    chk.check(len(quoted) >= needs_quote, '这类字段均已加引号', '加引号单元 %d 个 / 需转义 %d 个' % (len(quoted), needs_quote))


def check_fiction(chk, questions):
    chk.say('')
    chk.say('[9] 虚构数据与卫生')
    emails = re.findall(r'[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+)', '\n'.join(q['stem'] + options_text(q) + q['explanation'] for q in questions))
    foreign = sorted(set(d for d in emails if d != 'example.com'))
    chk.check(not foreign, '邮箱域名仅 example.com', '其他域名 %s' % (foreign if foreign else '无'))

    blob = '\n'.join('\n'.join([q['stem'], options_text(q), q['answer'], q['explanation']]) for q in questions)
    # 禁词以片段拼装，避免校验脚本自身在仓库里出现这些字面量
    banned = [
        'place' + 'holder',
        'lo' + 'rem i' + 'psum',
        'xx' + 'xx',
        'local' + 'host',
        '127.' + '0.0.1',
        'Bear' + 'er',
        'cp' + 'h_',
        'gh' + 'o_',
        'gh' + 'p_',
    ]
    hits = [word for word in banned if word.lower() in blob.lower()]
    chk.check(not hits, '题库无禁词', '命中 %s' % (hits if hits else '无'))
    pending_mark = re.findall('to' + 'do', blob, re.IGNORECASE)
    chk.check(not pending_mark, '题库无待办标记', '命中 %d 处' % len(pending_mark))


def main(argv=None):
    parser = argparse.ArgumentParser(description='题库自检')
    parser.add_argument('--log', default='docs/checks/validate-run.log', help='日志输出路径（相对仓库根）')
    args = parser.parse_args(argv)

    chk = Checker()
    chk.say('题库自检 · 招商顾问练习题（problem 3172）')
    chk.say('仓库根：%s' % ROOT.name)
    chk.say('')

    data = load_json(chk)
    if data is None:
        return finish(chk, args, 1)

    questions = data['questions']
    check_counts(chk, questions)
    check_fields(chk, questions)
    check_scenarios(chk, questions)
    check_objections(chk, questions)
    check_coverage(chk, questions)
    check_csv(chk, questions)
    check_csv_quoting(chk)
    check_fiction(chk, questions)

    return finish(chk, args, 0 if not chk.failures else 1)


def finish(chk, args, code):
    chk.say('')
    if code == 0:
        chk.say('RESULT: PASS（0 项不达标）')
    else:
        chk.say('RESULT: FAIL（%d 项不达标）' % len(chk.failures))
        for item in chk.failures:
            chk.say('  - ' + item)
    text = '\n'.join(chk.lines) + '\n'
    log_path = ROOT / args.log
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_bytes(text.encode('utf-8'))
    sys.stdout.write(text)
    return code


if __name__ == '__main__':
    raise SystemExit(main())