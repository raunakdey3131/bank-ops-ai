from bank_ops_ai.assistant import BankingAssistant
from bank_ops_ai.database import BankDatabase
from bank_ops_ai.fraud import FraudDetector
from bank_ops_ai.ledger import LedgerService
from bank_ops_ai.models import TransactionKind
from bank_ops_ai.reporting import ReportingService


def seed_demo_data(ledger: LedgerService) -> None:
    ledger.create_account("ACC1001", "Aarav Sharma", "savings")
    ledger.create_account("ACC1002", "Nisha Rao", "current")

    ledger.record_transaction("ACC1001", TransactionKind.DEPOSIT, 120000, "EMPLOYER", "Salary credit")
    ledger.record_transaction("ACC1001", TransactionKind.WITHDRAWAL, 18000, "ATM-22", "Cash withdrawal")
    ledger.record_transaction("ACC1002", TransactionKind.DEPOSIT, 250000, "CLIENT-A", "Invoice payment")
    ledger.record_transaction("ACC1002", TransactionKind.TRANSFER, 98000, "UNKNOWN-WALLET", "Large transfer")
    ledger.record_transaction("ACC1001", TransactionKind.WITHDRAWAL, 76000, "ATM-91", "Large cash withdrawal")


def main() -> None:
    database = BankDatabase()
    ledger = LedgerService(database)
    fraud_detector = FraudDetector()
    reporting = ReportingService(ledger, fraud_detector)
    assistant = BankingAssistant(ledger, fraud_detector, reporting)

    seed_demo_data(ledger)

    print("BankOps AI demo is ready.")
    print("Try: suspicious transactions, daily summary, balance for ACC1001, reconcile ledger")
    print()

    for question in [
        "daily summary",
        "show suspicious transactions",
        "balance for ACC1001",
        "reconcile ledger",
    ]:
        print(f"> {question}")
        print(assistant.answer(question))
        print()


if __name__ == "__main__":
    main()
