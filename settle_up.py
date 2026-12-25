"""Split shared expenses and work out who should pay whom.

Usage: python settle_up.py expenses.csv
"""

import argparse
import csv
import sys
from decimal import Decimal, InvalidOperation

REQUIRED_COLUMNS = {"description", "paid_by", "amount", "split_between"}


def to_cents(text):
    """Convert an amount such as '12.50' to whole cents (1250)."""
    try:
        cents = Decimal(text.strip()) * 100
    except InvalidOperation:
        raise ValueError(f"'{text}' is not a valid amount") from None
    if not cents.is_finite() or cents <= 0 or cents != int(cents):
        raise ValueError(
            f"'{text}' must be a positive amount with at most 2 decimal places"
        )
    return int(cents)


def read_expenses(path):
    """Read expenses from a CSV file as (payer, cents, people) tuples."""
    expenses = []
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing columns: {', '.join(sorted(missing))}")
        for row in reader:
            try:
                payer = (row["paid_by"] or "").strip()
                names = (row["split_between"] or "").split(";")
                people = [name.strip() for name in names if name.strip()]
                if not payer or not people:
                    raise ValueError("paid_by and split_between are required")
                if len(set(people)) != len(people):
                    raise ValueError("split_between lists someone twice")
                expenses.append((payer, to_cents(row["amount"] or ""), people))
            except ValueError as error:
                raise ValueError(f"line {reader.line_num}: {error}") from None
    return expenses


def calculate_balances(expenses):
    """Return each person's balance: positive is owed money, negative owes it."""
    balances = {}
    for payer, cents, people in expenses:
        balances[payer] = balances.get(payer, 0) + cents
        share, leftover = divmod(cents, len(people))
        for index, person in enumerate(people):
            # The first few people cover any cents that don't divide evenly.
            owed = share + (1 if index < leftover else 0)
            balances[person] = balances.get(person, 0) - owed
    return balances


def settle(balances):
    """Match the largest debtor with the largest creditor until all are paid.

    Returns (debtor, creditor, cents) tuples. With n people there are at most
    n - 1 payments, because each payment clears at least one person.
    """
    remaining = {name: cents for name, cents in balances.items() if cents}
    payments = []
    while remaining:
        debtor = min(remaining, key=lambda name: (remaining[name], name))
        creditor = min(remaining, key=lambda name: (-remaining[name], name))
        amount = min(-remaining[debtor], remaining[creditor])
        payments.append((debtor, creditor, amount))
        remaining[debtor] += amount
        remaining[creditor] -= amount
        for name in (debtor, creditor):
            if remaining[name] == 0:
                del remaining[name]
    return payments


def main(argv=None):
    parser = argparse.ArgumentParser(description="Work out who should pay whom.")
    parser.add_argument("csv_file", help="CSV file of shared expenses")
    args = parser.parse_args(argv)
    try:
        payments = settle(calculate_balances(read_expenses(args.csv_file)))
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    if not payments:
        print("Everyone is settled up.")
    for debtor, creditor, cents in payments:
        print(f"{debtor} pays {creditor} {cents // 100}.{cents % 100:02d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
