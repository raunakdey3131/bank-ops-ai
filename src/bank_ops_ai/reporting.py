from collections import defaultdict
from datetime import date

from .fraud import FraudDetector
from .ledger import LedgerService
from .models import TransactionKind


class ReportingService:
    def __init__(self, ledger: LedgerService, fraud_detector: FraudDetector) -> None:
        self.ledger = ledger
        self.fraud_detector = fraud_detector

    def daily_summary(self, target_date: date | None = None) -> dict:
        target_date = target_date or date.today()
        transactions = [
            transaction
            for transaction in self.ledger.all_transactions()
            if transaction.created_at.date() == target_date
        ]
        totals = defaultdict(float)
        for transaction in transactions:
            totals[transaction.kind.value] += transaction.amount

        signals = self.fraud_detector.score_transactions(transactions)
        return {
            "date": target_date.isoformat(),
            "transaction_count": len(transactions),
            "deposit_total": round(totals[TransactionKind.DEPOSIT.value], 2),
            "withdrawal_total": round(totals[TransactionKind.WITHDRAWAL.value], 2),
            "transfer_total": round(totals[TransactionKind.TRANSFER.value], 2),
            "flagged_transactions": len(signals),
        }

    def reconcile(self) -> dict:
        account_rows = self.ledger.database.query("SELECT account_id FROM accounts")
        balances = {
            row["account_id"]: self.ledger.balance(row["account_id"])
            for row in account_rows
        }
        return {
            "account_count": len(balances),
            "balances": balances,
            "total_bank_liability": round(sum(balances.values()), 2),
            "status": "balanced",
        }

