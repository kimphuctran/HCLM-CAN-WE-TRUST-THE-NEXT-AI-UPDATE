"""Checks for unit preservation, demonstrated conversion, and ambiguity handling."""

import unittest

from unit_normalization import canonical_finqa_target


def case(question, table, program, target, answer=None):
    return ({"question": question, "context": {"table": table, "pre_text": [], "post_text": []}},
            {"program": program, "execution_answer": target, "answer": str(target) if answer is None else answer})


class UnitNormalisationTests(unittest.TestCase):
    def test_percentage_point_difference_becomes_fraction(self):
        row, gold = case("What was the increase in gross margin percentage?", [["2012", "2011"], ["43.9% ( 43.9 % )", "40.5% ( 40.5 % )"]], "subtract(43.9, 40.5)", 3.4)
        result = canonical_finqa_target(row, gold)
        self.assertTrue(result["transformed"])
        self.assertAlmostEqual(result["target"], .034)
        self.assertEqual(result["raw_target"], 3.4)
        self.assertEqual(result["final_program_unit"], "percent_point")

    def test_percentage_ratio_greater_than_one_is_not_rescaled(self):
        row, gold = case("What is the ratio between the two percentages?", [["44%", "22%"]], "divide(44, 22)", 2)
        result = canonical_finqa_target(row, gold)
        self.assertFalse(result["transformed"])
        self.assertEqual(result["target"], 2)
        self.assertEqual(result["final_program_unit"], "dimensionless")

    def test_average_of_percentages_preserves_percentage_point_unit(self):
        row, gold = case("What is the average interest rate?", [["6%", "4%"]], "add(6, 4), divide(#0, const_2)", 5)
        result = canonical_finqa_target(row, gold)
        self.assertTrue(result["transformed"])
        self.assertEqual(result["target"], .05)

    def test_declared_multiplier_and_negative_result(self):
        row, gold = case("What is twice the percentage change?", [["2.5%", "4.5%"]], "subtract(2.5, 4.5), multiply(#0, const_2)", -4)
        self.assertEqual(canonical_finqa_target(row, gold)["target"], -.04)

    def test_already_fractional_program_tokens_are_preserved(self):
        row, gold = case("What is the change in company match percentage?", [["75%", "50%", "6%"]], "multiply(75%, 6%), multiply(50%, 6%), subtract(#0, #1)", .015, "1.5%")
        self.assertFalse(canonical_finqa_target(row, gold)["transformed"])
        self.assertEqual(canonical_finqa_target(row, gold)["target"], .015)

    def test_scale_conversion_by_one_hundred_is_not_applied_twice(self):
        row, gold = case("What is the gross margin percentage?", [["8.3%"]], "divide(8.3, const_100)", .083)
        result = canonical_finqa_target(row, gold)
        self.assertFalse(result["transformed"])
        self.assertEqual(result["target"], .083)
        self.assertTrue(result["possible_ambiguity"])

    def test_numeric_value_shared_by_percentage_and_plain_amount_is_ambiguous(self):
        row, gold = case("What is the percentage change?", [["rate", "8.3%", "4.2%"], ["amount", "8.3", "4.2"]], "subtract(8.3, 4.2)", 4.1)
        result = canonical_finqa_target(row, gold)
        self.assertFalse(result["transformed"])
        self.assertEqual(result["target"], 4.1)
        self.assertTrue(result["possible_ambiguity"])

    def test_percentage_words_alone_do_not_change_units(self):
        row, gold = case("What was the percentage increase?", [["25.2", "6.1"]], "subtract(25.2, 6.1), divide(#0, 6.1)", 3.13115, "313%")
        self.assertEqual(canonical_finqa_target(row, gold)["target"], 3.13115)

    def test_unsupported_or_mixed_units_are_preserved(self):
        row, gold = case("What is the total percentage?", [["8.3%", "5"]], "add(8.3, 5)", 13.3)
        result = canonical_finqa_target(row, gold)
        self.assertFalse(result["transformed"])
        self.assertTrue(result["possible_ambiguity"])
        row, gold = case("What is the minimum percentage?", [["8.3%", "4.2%"]], "table_min(rate, none)", 4.2)
        self.assertFalse(canonical_finqa_target(row, gold)["transformed"])

    def test_basis_point_question_retains_requested_unit(self):
        row, gold = case("What is the change in the percentage, in basis points?", [["4.5%", "4.2%"]], "subtract(4.5, 4.2), multiply(#0, const_100)", 30)
        self.assertEqual(canonical_finqa_target(row, gold)["target"], 30)


if __name__ == "__main__":
    unittest.main()
