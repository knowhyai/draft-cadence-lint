import subprocess
import sys
import unittest
from pathlib import Path

from cadence_lint import scan

HERE = Path(__file__).resolve().parent


class StarterTest(unittest.TestCase):
    def test_english(self):
        result = scan((HERE / "example-en.md").read_text(encoding="utf-8"), "en")
        self.assertEqual([(item["line"], item["severity"]) for item in result["findings"]],
                         [(3, "strong"), (4, "hint"), (5, "strong")])
        self.assertGreater(result["sentence_length"]["n"], 2)

    def test_chinese(self):
        result = scan("\ufeff🙂 打开无限可能。\r\n打开无限可能。", "zh")
        self.assertEqual([item["column"] for item in result["findings"]], [3, 1])

    def test_cli(self):
        run = subprocess.run([sys.executable, "cadence_lint.py", "example-zh.md", "--lang",
                              "zh", "--json", "--fail-on", "strong"], cwd=HERE, capture_output=True)
        self.assertEqual(run.returncode, 1)
        self.assertIn(b'"sentence_length"', run.stdout)


if __name__ == "__main__":
    unittest.main()
