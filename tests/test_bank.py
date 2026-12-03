# -*- coding: utf-8 -*-
"""题库回归测试：正常态必须全绿，篡改后必须变红（反向对照）。

每个用例把仓库的 data/ docs/ tools/ 复制到临时目录，在副本上改动某一处，
再调用副本里的 tools/validate_bank.py，断言退出码与 RESULT 行。
原仓库文件不被修改。

运行：python -m unittest discover -s tests -v
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class BankValidatorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='bank-test-')
        self.work = Path(self.tmp) / 'repo'
        for name in ('data', 'docs', 'tools'):
            shutil.copytree(ROOT / name, self.work / name,
                            ignore=shutil.ignore_patterns('__pycache__'))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_validator(self):
        env = dict(os.environ, PYTHONIOENCODING='utf-8')
        proc = subprocess.run(
            [sys.executable, 'tools/validate_bank.py', '--log', 'docs/checks/test-tmp.log'],
            cwd=str(self.work), capture_output=True, text=True, encoding='utf-8', env=env,
        )
        return proc.returncode, proc.stdout + proc.stderr

    def edit(self, rel, old, new, count=1):
        path = self.work / rel
        text = path.read_text(encoding='utf-8')
        self.assertIn(old, text, '%s 中未找到待替换片段' % rel)
        path.write_text(text.replace(old, new, count), encoding='utf-8')

    # --- 正常态 ---

    def test_baseline_passes(self):
        code, out = self.run_validator()
        self.assertEqual(code, 0, out)
        self.assertIn('RESULT: PASS', out)
        self.assertIn('题目总数 — 实测 30 / 期望 30', out)

    def test_generator_reproduces_artifacts(self):
        env = dict(os.environ, PYTHONIOENCODING='utf-8')
        proc = subprocess.run([sys.executable, 'tools/build_bank.py', '--check'],
                              cwd=str(self.work), capture_output=True, text=True,
                              encoding='utf-8', env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('RESULT: IN SYNC', proc.stdout)

    # --- 反向对照：篡改必须变红 ---

    def test_missing_question_goes_red(self):
        path = self.work / 'data' / 'question-bank.json'
        text = path.read_text(encoding='utf-8')
        text = text.replace('"question_id": "TF-04"', '"question_id": "TF-04X"', 1)
        path.write_text(text, encoding='utf-8')
        code, out = self.run_validator()
        self.assertEqual(code, 1, out)
        self.assertIn('RESULT: FAIL', out)
        self.assertIn('question_id 集合一致', out)

    def test_type_count_change_goes_red(self):
        self.edit('data/question-bank.json', '"type": "判断"', '"type": "单选"')
        code, out = self.run_validator()
        self.assertEqual(code, 1, out)
        self.assertIn('题型 判断', out)
        self.assertIn('[FAIL]', out)

    def test_csv_cell_mismatch_goes_red(self):
        path = self.work / 'data' / 'question-bank.csv'
        raw = path.read_bytes().decode('utf-8')
        mutated = raw.replace('SC-01,单选', 'SC-01,多选', 1)
        self.assertNotEqual(raw, mutated)
        path.write_bytes(mutated.encode('utf-8'))
        code, out = self.run_validator()
        self.assertEqual(code, 1, out)
        self.assertIn('同名字段逐题逐字一致', out)

    def test_short_dialogue_goes_red(self):
        self.edit('data/question-bank.json', '第3轮 客户：', '第三轮 客户：')
        code, out = self.run_validator()
        self.assertEqual(code, 1, out)
        self.assertIn('每道情景题 3–5 轮且轮次连续', out)

    def test_uncovered_knowledge_point_goes_red(self):
        self.edit('docs/knowledge-coverage.md', '| 10 | assistant-boundary | 招商助理使用边界 |', '| 10 | zz-code-unregistered | 招商助理使用边界 |')
        code, out = self.run_validator()
        self.assertEqual(code, 1, out)
        self.assertIn('覆盖表列出全部知识点', out)

    def test_empty_explanation_goes_red(self):
        path = self.work / 'data' / 'question-bank.json'
        text = path.read_text(encoding='utf-8')
        pattern = re.compile(r'("question_id": "MC-02",[\s\S]*?"explanation": )"[^"]*"')
        mutated, n = pattern.subn(r'\1""', text, count=1)
        self.assertEqual(n, 1)
        path.write_text(mutated, encoding='utf-8')
        code, out = self.run_validator()
        self.assertEqual(code, 1, out)
        self.assertIn('字段非空', out)
        self.assertIn('MC-02.explanation', out)

    def test_broken_json_goes_red(self):
        path = self.work / 'data' / 'question-bank.json'
        text = path.read_text(encoding='utf-8')
        path.write_text(text.rstrip()[:-1], encoding='utf-8')
        code, out = self.run_validator()
        self.assertEqual(code, 1, out)
        self.assertIn('json.loads 解析', out)


if __name__ == '__main__':
    unittest.main(verbosity=2)