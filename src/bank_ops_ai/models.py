from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class TransactionKind(str, Enum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER = "transfer"


@dataclass(frozen=True)
class Account:
    account_id: str
    holder_name: str
    account_type: str
    created_at: datetime


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_id: str
    kind: TransactionKind
    amount: float
    counterparty: str
    description: str
    created_at: datetime


@dataclass(frozen=True)
class RiskSignal:
    transaction_id: str
    score: int
    severity: str
    reasons: list[str]

