"""Numerical, safety, and clustered-inference checks for the benchmark scorer."""

import unittest

from evaluation import (
    EvaluationError, compare_policies, paired_cluster_bootstrap,
    parse_prediction, safe_evaluate, score_prediction,
)


class ArithmeticTests(unittest.TestCase):
    def test_financial_arithmetic(self):
        self.assertAlmostEqual(safe_evaluate("(1200-1000)/1000"), .2)
        self.assertAlmostEqual(safe_evaluate("(1.05**3)-1"), .157625)
        self.assertAlmostEqual(safe_evaluate("-(-2.5e3)/1e6"), .0025)

    def test_finqa_program_and_backward_reference(self):
        prediction = parse_prediction("subtract(1200, 1000), divide(#0, const_1000), EOF")
        self.assertAlmostEqual(prediction["value"], .2)
        self.assertAlmostEqual(parse_prediction("multiply(25, const_0_01)")["value"], .25)
        self.assertIsNone(parse_prediction("divide(#0, 100)")["value"])
        self.assertIsNone(parse_prediction("table_sum(revenue, none)")["value"])

    def test_explicit_formatting_without_prose_number_guessing(self):
        self.assertAlmostEqual(parse_prediction("<think>wrong: 500</think>\nAnswer: (40-30)/30")["value"], 1/3)
        self.assertEqual(parse_prediction("```python\n1,200 - 200\n```")["value"], 1000)
        self.assertEqual(parse_prediction("Final answer: 12.5%")["value"], .125)
        self.assertIsNone(parse_prediction("There were 3 entries and I cannot answer.")["value"])
        self.assertIsNone(parse_prediction("<think>Answer: 99")["value"])
        self.assertIsNone(parse_prediction("1+2=3")["value"])

    def test_unsafe_or_unbounded_expressions_are_rejected(self):
        expressions = [
            "__import__('os').system('echo forbidden')", "(1).__class__",
            "[1][0]", "sum([1, 2])", "True", "1/0", "10**100000000",
            "10**10**10", "1e101", "1e99*1e99", "(-1)**.5", "1//2",
            "1%2", "[x for x in range(10)]",
        ]
        for expression in expressions:
            with self.subTest(expression=expression):
                with self.assertRaises(EvaluationError):
                    safe_evaluate(expression)
                self.assertIsNone(parse_prediction(expression)["value"])


class MetricTests(unittest.TestCase):
    def test_tolerance_is_distinct_from_execution_equality(self):
        result = score_prediction("100.5", 100)
        self.assertTrue(result["correct"])
        self.assertFalse(result["execution_exact"])
        self.assertFalse(result["severe"])
        self.assertTrue(score_prediction("0.00009", 0)["correct"])
        self.assertFalse(score_prediction("0.00011", 0)["correct"])

    def test_invalid_is_retained_and_severe(self):
        result = score_prediction("I cannot answer", 0)
        self.assertIsNone(result["value"])
        self.assertTrue(result["invalid"])
        self.assertTrue(result["severe"])
        self.assertFalse(result["correct"])
        self.assertIsNone(result["absolute_error"])

    def test_sign_scale_and_near_zero_errors(self):
        self.assertTrue(score_prediction("-2", 2)["sign_error"])
        self.assertTrue(score_prediction("200", 2)["scale_error"])
        self.assertTrue(score_prediction(".02", 2)["scale_error"])
        self.assertFalse(score_prediction("2", 0)["scale_error"])
        self.assertFalse(score_prediction(".005", 0)["severe"])
        self.assertTrue(score_prediction(".0051", 0)["severe"])
        self.assertEqual(score_prediction("12.5%", .125)["value"], .125)


class ClusterBootstrapTests(unittest.TestCase):
    def test_paired_identity_has_exactly_zero_difference(self):
        scores = [score_prediction(value, 1) for value in (1, 2, 1, "invalid", 1)]
        result = paired_cluster_bootstrap(scores, scores, ["A", "A", "B", "C", "C"], n_boot=200)
        for metric in result["metrics"].values():
            self.assertEqual(metric["difference"], 0)
            self.assertEqual(metric["difference_ci"], [0, 0])

    def test_unequal_cluster_sizes_keep_question_weighting_and_pairing(self):
        wrong, right = score_prediction(2, 1), score_prediction(1, 1)
        base = [wrong, wrong, wrong, right]
        candidate = [right, right, right, wrong]
        result = paired_cluster_bootstrap(base, candidate, ["A", "A", "A", "B"], n_boot=1000, seed=43)
        accuracy = result["metrics"]["accuracy"]
        self.assertEqual(accuracy["baseline"], .25)
        self.assertEqual(accuracy["candidate"], .75)
        self.assertEqual(accuracy["difference"], .5)
        self.assertEqual(accuracy["difference_ci"], [-1, 1])
        self.assertEqual(result["corrected_errors"], 3)
        self.assertEqual(result["introduced_errors"], 1)
        self.assertEqual(result, paired_cluster_bootstrap(base, candidate, ["A", "A", "A", "B"], n_boot=1000, seed=43))

    def test_no_spurious_interval_from_a_single_cluster(self):
        wrong, right = score_prediction("invalid", 1), score_prediction(1, 1)
        result = paired_cluster_bootstrap([wrong] * 4, [right] * 4, ["one"] * 4, n_boot=20)
        self.assertIsNone(result["metrics"]["accuracy"]["difference_ci"])
        self.assertEqual(result["metrics"]["severe_rate"]["difference"], -1)

    def test_policy_comparisons_and_alignment_guard(self):
        scores = [score_prediction(1, 1), score_prediction(2, 1)]
        result = compare_policies({"A": scores, "B": scores}, ["A", "B"], "A", n_boot=50)
        self.assertEqual(result["comparisons"]["B"]["metrics"]["accuracy"]["difference"], 0)
        with self.assertRaises(ValueError):
            paired_cluster_bootstrap(scores, scores[:1], ["A", "B"])


if __name__ == "__main__":
    unittest.main()
