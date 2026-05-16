# BankOps AI

BankOps AI is a Python-based banking operations assistant prototype. It tracks accounts and transactions, stores data in SQLite, runs useful banking algorithms, detects suspicious activity with explainable rules, and includes an LLM-ready assistant layer for day-to-day banking questions.

> This is an educational prototype. Real banking systems require licensed security reviews, regulatory compliance, audit controls, encryption, access control, disaster recovery, and professional validation.

## What It Can Do

- Create and manage bank accounts
- Record deposits, withdrawals, and transfers
- Store all transactions in SQLite
- Calculate account balances from ledger entries
- Detect suspicious transactions with rule-based risk scoring
- Generate daily transaction summaries
- Reconcile ledger totals
- Answer operational questions through a lightweight assistant layer
- Provide an extension point for a real LLM API later

## Project Structure

```text
bank-ops-ai/
├── README.md
├── requirements.txt
├── data/
│   └── sample_transactions.csv
├── src/
│   ├── bank_ops_ai/
│   │   ├── __init__.py
│   │   ├── assistant.py
│   │   ├── database.py
│   │   ├── fraud.py
│   │   ├── ledger.py
│   │   ├── models.py
│   │   └── reporting.py
│   └── main.py
└── tests/
    └── test_banking_flow.py
```

## Run The Demo

```bash
cd bank-ops-ai
python src/main.py
```

## Run Tests

```bash
cd bank-ops-ai
python -m unittest discover tests
```

## Example Questions

The assistant can respond to questions like:

- `show suspicious transactions`
- `daily summary`
- `balance for ACC1001`
- `reconcile ledger`

## Banking Algorithms Included

1. **Ledger Balance Calculation**  
   Balances are calculated from transaction history instead of manually editing balance values.

2. **Fraud Risk Scoring**  
   Transactions are scored using explainable risk rules such as high amount, unusual destination, rapid withdrawals, and account overdraft risk.

3. **Daily Summary Reporting**  
   The system summarizes total deposits, withdrawals, transfers, and flagged transaction counts.

4. **Ledger Reconciliation**  
   The reconciliation check compares account balances against transaction-derived ledger totals.

5. **LLM-Ready Assistant Layer**  
   The assistant currently uses deterministic routing for safe answers. A real LLM can be connected later for natural language understanding while keeping transaction execution behind strict rules.

