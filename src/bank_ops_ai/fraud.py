from collections import defaultdict
from datetime import timedelta

from .models import RiskSignal, Transaction, TransactionKind


class FraudDetector:
    def __init__(self, high_value_limit: float = 75000.0) -> None:
        self.high_value_limit = high_value_limit

    def score_transactions(self, transactions: list[Transaction]) -> list[RiskSignal]:
        withdrawals_by_account = defaultdict(list)
        for transaction in transactions:
            if transaction.kind == TransactionKind.WITHDRAWAL:
                withdrawals_by_account[transaction.account_id].append(transaction)

        signals = []
        for transaction in transactions:
            score = 0
            reasons = []

            if transaction.amount >= self.high_value_limit:
                score += 40
                reasons.append("High-value transaction")

            if "UNKNOWN" in transaction.counterparty.upper():
                score += 30
                reasons.append("Unknown or untrusted counterparty")

            if transaction.kind == TransactionKind.WITHDRAWAL:
                nearby = [
                    item
                    for item in withdrawals_by_account[transaction.account_id]
                    if abs(item.created_at - transaction.created_at) <= timedelta(minutes=10)
                ]
                if len(nearby) >= 2:
                    score += 20
                    reasons.append("Multiple withdrawals within 10 minutes")

            if transaction.kind == TransactionKind.TRANSFER and transaction.amount >= 50000:
                score += 20
                reasons.append("Large outbound transfer")

            if score > 0:
                signals.append(
                    RiskSignal(
                        transaction_id=transaction.transaction_id,
                        score=min(score, 100),
                        severity=self._severity(score),
                        reasons=reasons,
                    )
                )

        return sorted(signals, key=lambda signal: signal.score, reverse=True)

    @staticmethod
    def _severity(score: int) -> str:
        if score >= 70:
            return "high"
        if score >= 40:
            return "medium"
        return "low"

