from django.test import SimpleTestCase

from rorapi.common.csv_utils import validate_csv_row_update_syntax

INVALID_COMBINATION = "Invalid combination of update actions"


def _errors(field, value):
    return validate_csv_row_update_syntax({field: value})


class ValidateCsvRowUpdateSyntaxTestCase(SimpleTestCase):
    def assert_invalid_combination(self, errors):
        self.assertTrue(
            any(INVALID_COMBINATION in e for e in errors),
            f"Expected '{INVALID_COMBINATION}' error, got {errors}",
        )

    def test_add_and_delete_are_valid_in_either_order(self):
        for value in ("add==foo;delete==bar", "delete==bar;add==foo"):
            with self.subTest(value=value):
                self.assertEqual(_errors("domains", value), [])

    def test_other_two_action_combinations_are_invalid(self):
        for value in (
            "delete==bar;replace==foo",
            "replace==foo;delete==bar",
            "add==foo;replace==bar",
            "replace==bar;add==foo",
        ):
            with self.subTest(field="domains", value=value):
                self.assert_invalid_combination(_errors("domains", value))
        for value in ("delete==2000;replace==2001", "replace==2001;delete==2000"):
            with self.subTest(field="established", value=value):
                self.assert_invalid_combination(_errors("established", value))

    def test_single_valid_actions(self):
        for value in ("add==foo", "delete==foo", "replace==foo"):
            with self.subTest(value=value):
                self.assertEqual(_errors("domains", value), [])

    def test_three_actions_are_rejected(self):
        errors = _errors("domains", "add==a;delete==b;replace==c")
        self.assertTrue(
            any("3 update actions" in e and "only 2 are allowed" in e for e in errors),
            errors,
        )
