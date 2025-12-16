
import uuid
from typing import List, Optional, Dict, Any
# Import custom exceptions for validation checks
from exceptions import ValidationError 


# =========================================================================
# 2. DATA MODELS (OOP)
# =========================================================================

class BaseFinancialEntity:
    """Base class providing common functionality like ID generation."""
    REQUIRED_FIELDS: List[str] = ['id'] 

    def __init__(self, entity_id: Optional[str] = None):
        self.id = entity_id or str(uuid.uuid4()) 

    def to_dict(self) -> Dict[str, Any]:
        return {'id': self.id}

# --- Account Model and Subclasses ---

class Account(BaseFinancialEntity):
    REQUIRED_FIELDS = ['id', 'name', 'type', 'currency']

    def __init__(self, name: str, type: str, currency: str, entity_id: Optional[str] = None):
        super().__init__(entity_id) 

        if not name or not name.strip():
            raise ValidationError("Account name cannot be empty.")
        if not currency or not currency.strip():
            raise ValidationError("Currency cannot be empty.")

        self.name = name
        self.type = type
        self.currency = currency

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'currency': self.currency
        }

class CashAccount(Account):
    def __init__(self, name: str, currency: str, entity_id: Optional[str] = None):
        super().__init__(name, 'cash', currency, entity_id)

class BankAccount(Account):
    REQUIRED_FIELDS = Account.REQUIRED_FIELDS + ['bank_name']

    def __init__(self, name: str, currency: str, bank_name: str, entity_id: Optional[str] = None):
        super().__init__(name, 'bank', currency, entity_id)

        if not bank_name or not bank_name.strip():
            raise ValidationError("Bank Account requires a bank name.")

        self.bank_name = bank_name

    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict() 
        data['bank_name'] = self.bank_name 
        return data

# --- Transaction Model ---

class Transaction(BaseFinancialEntity):
    REQUIRED_FIELDS = ['id', 'account_id', 'date', 'amount', 'category', 'description']

    def __init__(self, account_id: str, date: str, amount: Any, category: str, description: str, entity_id: Optional[str] = None):
        super().__init__(entity_id) 

        try:
            self.amount = float(amount)
            if self.amount <= 0:
                raise ValidationError("Transaction amount must be greater than zero.")
        except ValueError:
            raise ValidationError("Transaction amount must be a number.")

        self.account_id = account_id
        self.date = date
        self.category = category
        self.description = description

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'account_id': self.account_id,
            'date': self.date,
            'amount': self.amount, 
            'category': self.category,
            'description': self.description
        }

# --- Budget Model ---

class Budget(BaseFinancialEntity):
    REQUIRED_FIELDS = ['id', 'category', 'limit', 'start_date', 'end_date']

    def __init__(self, category: str, limit: Any, start_date: str, end_date: str, entity_id: Optional[str] = None):
        super().__init__(entity_id)

        try:
            self.limit = float(limit)
            if self.limit < 0:
                raise ValidationError("Budget limit cannot be negative.")
        except ValueError:
            raise ValidationError("Budget limit must be a number.")

        self.category = category
        self.start_date = start_date
        self.end_date = end_date

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'category': self.category,
            'limit': self.limit,
            'start_date': self.start_date,
            'end_date': self.end_date
        }

print("Wrote models.py (guaranteed Account class definition)")
