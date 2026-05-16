import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bank_ops_ai.assistant import BankingAssistant
from bank_ops_ai.database import BankDatabase
from bank_ops_ai.fraud import FraudDetector
from bank_ops_ai.ledger import LedgerService
from bank_ops_ai.models import TransactionKind
from bank_ops_ai.reporting import ReportingService


class BankingFlowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.database = BankDatabase()
        self.ledger = LedgerService(self.database)
        self.fraud = FraudDetector()
        self.reporting = ReportingService(self.ledger, self.fraud)
        self.assistant = BankingAssistant(self.ledger, self.fraud, self.reporting)
        self.ledger.create_account("ACC1001", "Test User", "savings")

    def tearDown(self) -> None:
        self.database.close()

    def test_balance_updates_from_transactions(self) -> None:
        self.ledger.record_transaction("ACC1001", TransactionKind.DEPOSIT, 1000, "CASH", "Deposit")
        self.ledger.record_transaction("ACC1001", TransactionKind.WITHDRAWAL, 250, "ATM", "Withdrawal")

        self.assertEqual(self.ledger.balance("ACC1001"), 750)

    def test_overdraft_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.ledger.record_transaction("ACC1001", TransactionKind.WITHDRAWAL, 100, "ATM", "Withdrawal")

    def test_fraud_detector_flags_high_value_unknown_transfer(self) -> None:
        self.ledger.record_transaction("ACC1001", TransactionKind.DEPOSIT, 200000, "CASH", "Deposit")
        transaction = self.ledger.record_transaction(
            "ACC1001",
            TransactionKind.TRANSFER,
            90000,
            "UNKNOWN-WALLET",
            "Large transfer",
        )

        signals = self.fraud.score_transactions(self.ledger.all_transactions())
        matching = [signal for signal in signals if signal.transaction_id == transaction.transaction_id]

        self.assertEqual(matching[0].severity, "high")

    def test_assistant_can_answer_balance_question(self) -> None:
        self.ledger.record_transaction("ACC1001", TransactionKind.DEPOSIT, 500, "CASH", "Deposit")

        answer = self.assistant.answer("balance for ACC1001")

        self.assertIn("500", answer)


if __name__ == "__main__":
    unittest.main()
