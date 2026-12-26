"""Policy loading hashes each function's exact source text, in time linear in the source size."""
import ast
from pathlib import Path
import sys
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sc2_zvz import code_policy  # noqa: E402

POLICIES = Path(__file__).resolve().parents[1] / 'policies'


class SourceSegmentTests(unittest.TestCase):
    def assert_same_as_stdlib(self, source):
        lines = code_policy._LINES.findall(source)
        self.assertEqual(lines, ast._splitlines_no_ff(source))
        for node in ast.parse(source).body:
            if isinstance(node, ast.FunctionDef):
                self.assertEqual(code_policy._source_segment(lines, node), ast.get_source_segment(source, node))

    def test_line_endings_unicode_and_one_line_functions(self):
        self.assert_same_as_stdlib('def a(x): return x\r\n\r\ndef b(obs, state):\r\n    # 中文 ñ\r\n    return {"k": "é"}\r\n')
        self.assert_same_as_stdlib('def a():\r    return 1\rdef b(): return " "\n\x0c\ndef c():\n    return 2')
        self.assert_same_as_stdlib('X = 1\ndef f(o, s):\n    return [\n        1,\n    ]  # tail')

    def test_installed_policies_match_stdlib(self):
        for path in sorted(POLICIES.glob('*/policy.py')):
            with self.subTest(policy=path.parent.name):
                self.assert_same_as_stdlib(path.read_bytes().decode('utf-8'))

    def test_large_policy_loads_in_linear_time(self):
        path = POLICIES / 'adaptive-zerg-4'
        started = time.perf_counter()
        code_policy.PolicyInstance.from_directory(path)
        # The quadratic stdlib path took ~6 s for this 237 KB policy.
        self.assertLess(time.perf_counter() - started, 2.0)


if __name__ == '__main__':
    unittest.main()
