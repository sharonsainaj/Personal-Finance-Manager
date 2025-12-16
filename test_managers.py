import unittest
from unittest.mock import MagicMock, patch
import sys
import os
import uuid
from datetime import datetime

# ========================================================================
# CRITICAL FIX: PATH SETUP
# This ensures the current directory is always on the path for imports
# ========================================================================
try:
    current_dir = os.path.abspath(os.path.dirname(__file__))
except NameError:
    current_dir = os.path.abspath(os.getcwd())

if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# ========================================================================
# IMPORTS (Now using the correct 'managers' file)
# ========================================================================
# FIX: Import all managers from the correct file: managers.py
from managers import AccountManager, TransactionManager, BudgetManager
from models import BankAccount, CashAccount, Transaction, Budget
from exceptions import NotFoundError, ValidationError, FinanceError

# --- UNIT TEST CLASS: AccountManager ---

class TestAccountManager(unittest.TestCase):
    """Tests the core business logic in AccountManager."""

    def setUp(self):
        """Set up fresh manager instances before each test, using explicit patching."""
        # 1. Start patching 'managers.CsvStorage'
        self.patcher = patch('managers.CsvStorage')
        self.patcher.start()
        # Ensure the patch is stopped when the test is finished
        self.addCleanup(self.patcher.stop)
        
        # 2. Instantiate the real manager which now uses the mocked CsvStorage
        self.acc_manager = AccountManager()
        
        # 3. Get the mock storage instance and set its return value for load_data
        mock_storage_instance = self.acc_manager.storage 
        mock_storage_instance.load_data.return_value = []
        
        # 4. Load accounts for a clean test state
        self.acc_manager.load_accounts()
        self.initial_count = len(self.acc_manager.get_all_accounts())

    def test_account_create_and_list(self):
        """Test creating an account and verifying it appears in the list."""
        acc = self.acc_manager.create_account("My Savings", "bank", "EUR", "BNP")
        self.assertEqual(len(self.acc_manager.get_all_accounts()), self.initial_count + 1)
        self.assertIsInstance(acc, BankAccount)

    def test_cash_account_creation(self):
        """Test creating a cash account."""
        acc = self.acc_manager.create_account("Wallet", "cash", "USD")
        self.assertIsInstance(acc, CashAccount)

    def test_get_account_by_id_success(self):
        """Test retrieving an existing account by its ID."""
        new_acc = self.acc_manager.create_account("Test Check", "bank", "USD", "Chase")
        retrieved_acc = self.acc_manager.get_account_by_id(new_acc.id)
        self.assertEqual(retrieved_acc.name, "Test Check")

    def test_get_account_by_id_not_found(self):
        """Test exception when account ID does not exist."""
        with self.assertRaises(NotFoundError):
            self.acc_manager.get_account_by_id(str(uuid.uuid4()))

    def test_delete_account_success(self):
        """Test successful deletion of an account."""
        new_acc = self.acc_manager.create_account("Temp Delete", "cash", "EUR")
        self.assertEqual(len(self.acc_manager.get_all_accounts()), self.initial_count + 1)
        
        self.acc_manager.delete_account(new_acc.id)
        self.assertEqual(len(self.acc_manager.get_all_accounts()), self.initial_count)
        with self.assertRaises(NotFoundError):
            self.acc_manager.get_account_by_id(new_acc.id)

    def test_create_account_invalid_type(self):
        """Test validation error for unsupported account type."""
        with self.assertRaises(ValidationError):
            self.acc_manager.create_account("Bad Acc", "crypto", "BTC")


# --- UNIT TEST CLASS: Full Suite (Interactions) ---

class TestFullSuite(unittest.TestCase):
    """Tests involving interactions between managers (using real placeholders)."""

    def setUp(self):
        # Start patching 'managers.CsvStorage'
        self.patcher = patch('managers.CsvStorage')
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        
        # 1. Setup Accounts (Initialize AccountManager)
        self.acc_manager = AccountManager()
        mock_storage_instance = self.acc_manager.storage
        mock_storage_instance.load_data.return_value = []
        self.acc_manager.load_accounts()
        
        # Create a test account (must exist for transactions)
        self.test_acc = self.acc_manager.create_account("Main Check", "bank", "USD", "Chase")
        self.test_acc_id = self.test_acc.id
        
        # 2. Setup Transactions (Initialize TransactionManager, PASSING acc_manager)
        self.trans_manager = TransactionManager(account_manager=self.acc_manager) 
        self.trans_manager.load_transactions()
        
        # 3. Setup Budgets (using the real BudgetManager)
        self.bud_manager = BudgetManager()
        self.bud_manager.load_budgets()

    def test_transaction_creation_and_list(self):
        """Tests that the create_transaction method works and uses the account manager for validation."""
        tx = self.trans_manager.create_transaction(
            self.test_acc_id, 
            "2024-01-01", 
            "income", 
            1500.0, 
            "Salary", 
            "Income"
        )
        self.assertTrue(hasattr(tx, 'id')) 

    def test_budget_creation_and_list(self):
        """Tests that the create_budget placeholder is callable."""
        bud = self.bud_manager.create_budget("2024-02", "Travel", 500.0)
        self.assertTrue(hasattr(bud, 'limit')) 

# --- EXECUTION LOGIC ---
if __name__ == '__main__':
    print("--- Running Unit Tests ---")
    unittest.main(argv=['first-arg-is-ignored'], exit=False)