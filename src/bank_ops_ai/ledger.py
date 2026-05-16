from datetime import UTC, datetime
from uuid import uuid4

from .database import BankDatabase
from .models import Account, Transaction, TransactionKind


class LedgerService:
    def __init__(self, database: BankDatabase) -> None:
        self.database = database

    def create_account(self, account_id: str, holder_name: str, account_type: str) -> Account:
        account = Account(
            account_id=account_id,
            holder_name=holder_name,
            account_type=account_type,
            created_at=datetime.now(UTC),
        )
        self.database.execute(
            """
            INSERT INTO accounts(account_id, holder_name, account_type, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                account.account_id,
                account.holder_name,
                account.account_type,
                account.created_at.isoformat(),
            ),
        )
        return account

    def record_transaction(
        self,
        account_id: str,
        kind: TransactionKind,
        amount: float,
        counterparty: str,
        description: str,
    ) -> Transaction:
        if amount <= 0:
            raise ValueError("Transaction amount must be positive.")

        if kind in {TransactionKind.WITHDRAWAL, TransactionKind.TRANSFER}:
            balance = self.balance(account_id)
            if balance - amount < 0:
                raise ValueError("Transaction rejected because it would overdraw the account.")

        transaction = Transaction(
            transaction_id=f"TXN-{uuid4().hex[:10].upper()}",
            account_id=account_id,
            kind=kind,
            amount=amount,
            counterparty=counterparty,
            description=description,
            created_at=datetime.now(UTC),
        )
        self.database.execute(
            """
            INSERT INTO transactions(
                transaction_id, account_id, kind, amount, counterparty, description, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                transaction.transaction_id,
                transaction.account_id,
                transaction.kind.value,
                transaction.amount,
                transaction.counterparty,
                transaction.description,
                transaction.created_at.isoformat(),
            ),
        )
        return transaction

    def balance(self, account_id: str) -> float:
        rows = self.database.query(
            """
            SELECT kind, amount FROM transactions WHERE account_id = ?
            """,
            (account_id,),
        )
        total = 0.0
        for row in rows:
            if row["kind"] == TransactionKind.DEPOSIT.value:
                total += row["amount"]
            else:
                total -= row["amount"]
        return round(total, 2)

    def all_transactions(self) -> list[Transaction]:
        rows = self.database.query(
            """
            SELECT transaction_id, account_id, kind, amount, counterparty, description, created_at
            FROM transactions
            ORDER BY created_at DESC
            """
        )
        return [
            Transaction(
                transaction_id=row["transaction_id"],
                account_id=row["account_id"],
                kind=TransactionKind(row["kind"]),
                amount=row["amount"],
                counterparty=row["counterparty"],
                description=row["description"],
                created_at=datetime.fromisoformat(row["created_at"]),
            )
            for row in rows
        ]
