import os
import tempfile
import unittest

from settle_up import calculate_balances, read_expenses, settle, to_cents


class SettleUpTests(unittest.TestCase):
    def read(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "expenses.csv")
            with open(path, "w", encoding="utf-8") as file:
                file.write(text)
            return read_expenses(path)

    def test_amounts_are_converted_exactly(self):
        self.assertEqual(to_cents("0.29"), 29)
        self.assertEqual(to_cents("1200"), 120000)

    def test_bad_amounts_are_rejected(self):
        for text in ("", "abc", "-5", "0", "1.234", "NaN", "Infinity"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                to_cents(text)

    def test_leftover_cents_are_not_lost(self):
        balances = calculate_balances([("Asha", 1000, ["Asha", "Ben", "Chen"])])
        self.assertEqual(balances, {"Asha": 666, "Ben": -333, "Chen": -333})
        self.assertEqual(sum(balances.values()), 0)

    def test_payments_clear_every_balance(self):
        balances = {"Asha": 700, "Ben": -500, "Chen": -300, "Dev": 100}
        payments = settle(balances)
        for debtor, creditor, cents in payments:
            balances[debtor] += cents
            balances[creditor] -= cents
        self.assertTrue(all(value == 0 for value in balances.values()))
        self.assertLess(len(payments), len(balances))

    def test_settled_group_needs_no_payments(self):
        self.assertEqual(settle({"Asha": 0, "Ben": 0}), [])

    def test_csv_is_read(self):
        text = "description,paid_by,amount,split_between\nTaxi,Ben,9.50,Asha; Ben\n"
        self.assertEqual(self.read(text), [("Ben", 950, ["Asha", "Ben"])])

    def test_csv_error_names_the_line(self):
        text = "description,paid_by,amount,split_between\nTaxi,Ben,oops,Asha\n"
        with self.assertRaisesRegex(ValueError, "line 2"):
            self.read(text)


if __name__ == "__main__":
    unittest.main()
