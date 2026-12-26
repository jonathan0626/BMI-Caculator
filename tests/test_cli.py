"""Black-box checks for the same calculator binary users run."""

from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
BINARY = ROOT / "build" / ("bmi.exe" if sys.platform == "win32" else "bmi")


def run(*args, stdin=""):
    return subprocess.run(
        [str(BINARY), *args], input=stdin, encoding="utf-8", capture_output=True, timeout=5
    )


class CalculatorTests(unittest.TestCase):
    def test_category_boundaries(self):
        for kg, expected in [
            ("18.49", "Underweight"),
            ("18.5", "Healthy weight"),
            ("24.9", "Healthy weight"),
            ("24.99", "Healthy weight"),
            ("25", "Overweight"),
            ("29.9", "Overweight"),
            ("29.99", "Overweight"),
            ("30", "Obesity"),
        ]:
            with self.subTest(kg=kg):
                result = run(kg, "100")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, f"BMI {float(kg):.2f} kg/m² · {expected}\n")

    def test_centimetre_conversion_at_exact_cutoffs(self):
        for kg, cm, expected in [
            ("49.7576", "164", "18.50 kg/m² · Healthy weight"),
            ("73.96", "172", "25.00 kg/m² · Overweight"),
            ("56.475225", "150.3", "25.00 kg/m² · Overweight"),
            ("79.707", "163", "30.00 kg/m² · Obesity"),
        ]:
            with self.subTest(kg=kg, cm=cm):
                self.assertEqual(run(kg, cm).stdout, f"BMI {expected}\n")

    def test_near_boundary_keeps_extra_precision(self):
        self.assertEqual(run("24.999", "100").stdout, "BMI 24.999 kg/m² · Healthy weight\n")

    def test_invalid_arguments_never_print_a_result(self):
        for pair in [
            ("0", "170"), ("-1", "170"), ("65", "0"), ("65", "-170"), ("65", "1.7"),
            ("nan", "170"), ("65", "inf"), ("1e309", "170"), ("1e308", "100"),
            ("65", "1e200"), ("65kg", "170"), ("65", "170cm"), ("65 7", "170"),
            ("", "170"), ("65", ""), ("65",), ("65", "170", "200"),
        ]:
            with self.subTest(args=pair):
                result = run(*pair)
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue(result.stderr)
                self.assertEqual(result.stdout, "")

    def test_interactive_and_direct_modes_agree(self):
        direct = run("65", "170")
        self.assertEqual(direct.returncode, 0)
        self.assertEqual(direct.stdout, "BMI 22.49 kg/m² · Healthy weight\n")
        interactive = run(stdin="1\n 65.0 \n 170 \n")
        self.assertEqual(interactive.returncode, 0, interactive.stderr)
        self.assertIn("公斤", interactive.stdout)
        self.assertIn("公分", interactive.stdout)
        self.assertTrue(interactive.stdout.endswith(direct.stdout))

    def test_exit_invalid_choice_and_incomplete_input(self):
        self.assertEqual(run(stdin="0\n").returncode, 0)
        for stdin in ["2\n", "1 0\n", "1\n", "1\n65\n", "1\n65\n1.7\n"]:
            with self.subTest(stdin=stdin):
                result = run(stdin=stdin)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("kg/m²", result.stdout)

    def test_interactive_retries_only_the_invalid_field(self):
        result = run(stdin=" 1 \n65kg\n65\n1.7\n-2\n170\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("請輸入體重"), 2)
        self.assertEqual(result.stdout.count("請輸入身高"), 3)
        self.assertEqual(result.stderr.count("(kg)"), 1)
        self.assertEqual(result.stderr.count("(cm)"), 2)
        self.assertTrue(result.stdout.endswith(run("65", "170").stdout))

    def test_incomplete_weight_never_prompts_for_height(self):
        result = run(stdin="1\n-1\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("身高", result.stdout)
        self.assertNotIn("kg/m²", result.stdout)

    def test_help(self):
        result = run("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("WEIGHT_KG HEIGHT_CM", result.stdout)
