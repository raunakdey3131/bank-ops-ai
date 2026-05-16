from .fraud import FraudDetector
from .ledger import LedgerService
from .reporting import ReportingService


class BankingAssistant:
    """LLM-ready assistant facade.

    The current implementation uses deterministic intent routing so sensitive
    banking answers remain predictable. A production LLM can be added as a
    language layer while this class continues to control the safe operations.
    """

    def __init__(
        self,
        ledger: LedgerService,
        fraud_detector: FraudDetector,
        reporting: ReportingService,
    ) -> None:
        self.ledger = ledger
        self.fraud_detector = fraud_detector
        self.reporting = reporting

    def answer(self, question: str) -> str:
        normalized = question.lower().strip()

        if "suspicious" in normalized or "fraud" in normalized or "risk" in normalized:
            return self._suspicious_transactions()

        if "daily" in normalized or "summary" in normalized:
            summary = self.reporting.daily_summary()
            return (
                f"Daily summary for {summary['date']}: "
                f"{summary['transaction_count']} transactions, "
                f"deposits {summary['deposit_total']}, "
                f"withdrawals {summary['withdrawal_total']}, "
                f"transfers {summary['transfer_total']}, "
                f"flagged {summary['flagged_transactions']}."
            )

        if "reconcile" in normalized or "ledger" in normalized:
            result = self.reporting.reconcile()
            return (
                f"Ledger status: {result['status']}. "
                f"Accounts: {result['account_count']}. "
                f"Total bank liability: {result['total_bank_liability']}."
            )

        if "balance" in normalized:
            account_id = self._extract_account_id(normalized)
            if not account_id:
                return "Please include an account ID, for example: balance for ACC1001."
            return f"Balance for {account_id}: {self.ledger.balance(account_id)}."

        return (
            "I can help with suspicious transactions, daily summary, ledger reconciliation, "
            "or account balance checks."
        )

    def _suspicious_transactions(self) -> str:
        signals = self.fraud_detector.score_transactions(self.ledger.all_transactions())
        if not signals:
            return "No suspicious transactions were found by the current risk rules."

        lines = ["Suspicious transaction report:"]
        for signal in signals[:5]:
            lines.append(
                f"- {signal.transaction_id}: {signal.severity} risk, "
                f"score {signal.score}, reasons: {', '.join(signal.reasons)}"
            )
        return "\n".join(lines)

    @staticmethod
    def _extract_account_id(text: str) -> str | None:
        for word in text.upper().replace(":", " ").split():
            if word.startswith("ACC"):
                return word
        return None

