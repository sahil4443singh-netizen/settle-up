# Settle Up

A small command-line tool that splits shared expenses and works out who should pay whom.

It needs Python 3.9 or later and has no other dependencies.

## Usage

```
python settle_up.py expenses.csv
```

With the sample file in this repository, it prints:

```
Chen pays Asha 2275.00
Ben pays Asha 1000.00
```

## Input format

| Column | Meaning |
| --- | --- |
| `description` | What the expense was |
| `paid_by` | Who paid |
| `amount` | Amount, with up to 2 decimal places |
| `split_between` | Who shares the cost, separated by semicolons |

All amounts must be in the same currency.

## How it works

1. Amounts are converted to whole cents, which avoids floating-point rounding errors.
2. Each expense is split equally. Leftover cents go to the first people listed.
3. The person who owes the most pays the person who is owed the most, and this repeats until every balance is zero.

For a group of *n* people, this takes at most *n* - 1 payments. It does not always find the smallest possible number of payments.

## Tests

```
python -m unittest
```
