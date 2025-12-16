
# Import all dependencies directly 
from models import Account, CashAccount, BankAccount, Transaction, Budget
from csv_storage import CsvStorage
from exceptions import NotFoundError, ValidationError, FinanceError


# =========================================================================
# 1. ACCOUNT MANAGER
# =========================================================================

class AccountManager:
    """Manages all CRUD and business logic for financial accounts."""

    SUPPORTED_TYPES = {'cash': CashAccount, 'bank': BankAccount} 

    def __init__(self, filename="accounts.csv"):
        self.storage = CsvStorage(filename, Account) 
        self.accounts = [] 
        self.is_loaded = False 

    # --- Load Method (Initialization) ---
    def load_accounts(self):
        if self.is_loaded: 
            return len(self.accounts)

        self.accounts = self.storage.load_data()
        self.is_loaded = True
        return len(self.accounts)

    # --- Save Method ---
    def save_accounts(self):
        self.storage.save_data(self.accounts)

    # --- CRUD: Create ---
    def create_account(self, name, type, currency, bank_name=None):
        type = type.lower()

        if type not in self.SUPPORTED_TYPES:
            raise ValidationError(f"Account type '{type}' is not supported.")

        AccountClass = self.SUPPORTED_TYPES[type]

        # Create the specific subclass instance (0.0 balance is a placeholder for simplicity)
        if AccountClass is BankAccount:
            new_account = AccountClass(name, currency, bank_name)
        else:
            new_account = AccountClass(name, currency)

        self.accounts.append(new_account)
        return new_account

    # --- CRUD: List/Retrieve All ---
    def get_all_accounts(self):
        return list(self.accounts) 

    # --- CRUD: Retrieve One ---
    def get_account_by_id(self, account_id):
        for account in self.accounts:
            if account.id == account_id:
                return account
        raise NotFoundError(f"Account with ID '{account_id}' not found.")

    # --- CRUD: Delete ---
    def delete_account(self, account_id):
        account_to_delete = self.get_account_by_id(account_id)
        self.accounts.remove(account_to_delete)
        return True


# =========================================================================
# 2. TRANSACTION MANAGER (Placeholder for now)
# =========================================================================

class TransactionManager:
    """Manages all CRUD and business logic for transactions."""

    def __init__(self, account_manager, filename="transactions.csv"): 
        self.filename = filename
        self.account_manager = account_manager
        self.storage = CsvStorage(filename, Transaction) # Use the real Transaction model
        self.transactions = []
        self.is_loaded = False 

    def load_transactions(self):
        if self.is_loaded: return len(self.transactions)
        # Using a dummy load for now since Transaction class needs more specific logic
        self.is_loaded = True
        return 0

    def save_transactions(self): 
        pass

    def get_all_transactions(self): 
        return []

    def create_transaction(self, account_id, date, tx_type, amount, description, category):
        # Dummy object creation
        return type('Transaction', (object,), {'id': 'temp-tx', 'amount': amount})()


# =========================================================================
# 3. BUDGET MANAGER (Placeholder for now)
# =========================================================================

class BudgetManager:
    """Manages all CRUD and business logic for budgets."""

    def __init__(self, filename="budgets.csv"): 
        self.filename = filename
        self.storage = CsvStorage(filename, Budget) # Use the real Budget model
        self.budgets = []
        self.is_loaded = False 

    def load_budgets(self):
        if self.is_loaded: return len(self.budgets)
        # Using a dummy load for now
        self.is_loaded = True
        return 0

    def save_budgets(self): 
        pass

    def get_all_budgets(self):
        return []

    def create_budget(self, month, category, limit):
        # Dummy object creation
        return type('Budget', (object,), {'id': 'temp-bud', 'limit': limit})()

print("Wrote managers.py")
