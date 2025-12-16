import sys
import os
import datetime # Added for robust date validation

# --- CRITICAL: Path Setup and Module Imports ---
# This ensures Python can find your files (models, managers, exceptions)
try:
    current_dir = os.path.abspath(os.path.dirname(__file__))
except NameError:
    # Fallback for interactive environments
    current_dir = os.path.abspath(os.getcwd())

if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# Now import the necessary classes from your existing files
try:
    from managers import AccountManager, TransactionManager, BudgetManager
    from exceptions import ValidationError, NotFoundError
except ImportError as e:
    print(f"FATAL ERROR: Could not import necessary modules. Ensure 'managers.py', 'exceptions.py', and 'models.py' are present and complete.")
    print(f"Details: {e}")
    sys.exit(1)


# --- UTILITY FUNCTIONS ---

def get_input(prompt, required=True, data_type=str):
    """Handles user input with basic validation."""
    while True:
        value = input(prompt).strip()
        if not value and required:
            print("This field is required. Please try again.")
            continue
        if not value and not required:
            return None
        
        if data_type == float:
            try:
                return float(value)
            except ValueError:
                print("Invalid input. Please enter a numerical value (e.g., 50.00).")
                continue
        elif data_type == int:
            try:
                return int(value)
            except ValueError:
                print("Invalid input. Please enter an integer.")
                continue
        elif data_type == datetime.date:
            # Specific validation for YYYY-MM-DD format
            try:
                datetime.date.fromisoformat(value)
                return value
            except ValueError:
                print("Invalid date format. Please use YYYY-MM-DD (e.g., 2024-06-25).")
                continue
        
        return value

def display_accounts(manager):
    """Displays all accounts in a formatted list."""
    accounts = manager.get_all_accounts()
    
    if not accounts:
        print("\n--- No Accounts Found ---")
        print("Please create an account first.")
        return
    
    print("\n--- Current Accounts ---")
    # Header format: ID is truncated for display simplicity in CLI
    print(f"{'ID (Last 4)':<15} | {'Type':<8} | {'Name':<25} | {'Currency':<8}")
    print("-" * 60)
    
    for acc in accounts:
        print(f"{acc.id[-4:]:^15} | {acc.type: <8} | {acc.name: <25} | {acc.currency: <8}")

# --- ACCOUNT MANAGEMENT FUNCTIONS ---
        
def create_new_account(manager):
    """Guides the user through creating a new account."""
    print("\n--- Create New Account ---")
    
    name = get_input("Enter account name: ")
    currency = get_input("Enter currency (e.g., USD, EUR): ").upper()
    
    while True:
        type_str = get_input("Enter account type (bank or cash): ").lower()
        if type_str in ['bank', 'cash']:
            break
        print("Invalid type. Must be 'bank' or 'cash'.")

    bank_name = None
    if type_str == 'bank':
        bank_name = get_input("Enter bank name: ")

    try:
        manager.create_account(name, type_str, currency, bank_name)
        print(f"\nSUCCESS: Account '{name}' created successfully.")
    except ValidationError as e:
        print(f"\nERROR: Invalid input: {e}")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        
def delete_account_menu(manager):
    """Guides the user through deleting an account."""
    display_accounts(manager)
    if not manager.get_all_accounts():
        return
        
    print("\n--- Delete Account ---")
    
    account_id_part = get_input("Enter the LAST 4 CHARACTERS of the account ID to delete: ")
    
    # Find the full ID based on the last 4 digits
    account_to_delete = None
    full_id = None
    for acc in manager.get_all_accounts():
        if acc.id.endswith(account_id_part):
            account_to_delete = acc
            full_id = acc.id
            break
            
    if not account_to_delete:
        print(f"\nERROR: Account matching ID ending in '{account_id_part}' not found.")
        return

    print(f"You selected: '{account_to_delete.name}' (ID ending in {account_id_part})")
    confirm = get_input("Are you sure you want to delete this account? (yes/no): ").lower()
    
    if confirm == 'yes':
        try:
            manager.delete_account(full_id)
            print(f"\nSUCCESS: Account '{account_to_delete.name}' deleted.")
        except NotFoundError:
            print(f"\nERROR: Account was not found (ID: {account_id_part}).")
        except Exception as e:
            print(f"\nAn unexpected error occurred during deletion: {e}")
    else:
        print("\nDeletion cancelled.")

# --- TRANSACTION MANAGEMENT FUNCTIONS ---

def display_transactions(trans_manager, acc_manager):
    """Displays all transactions in a formatted list."""
    transactions = trans_manager.get_all_transactions()
    
    if not transactions:
        print("\n--- No Transactions Found ---")
        return
    
    # Helper to map account ID to name for display
    def get_account_name(account_id):
        try:
            # Note: We must call the correct getter method defined in your managers.py
            return acc_manager.get_account_by_id(account_id).name
        except NotFoundError:
            return "UNKNOWN ACCOUNT"
        
    print("\n--- All Transactions ---")
    print(f"{'ID (Last 4)':<10} | {'Date':<10} | {'Type':<8} | {'Amount':<12} | {'Category':<15} | {'Account':<15} | Description")
    print("-" * 95)
    
    for t in transactions:
        amount_display = f"{t.amount:.2f}"
        
        if t.amount > 0:
            type_label = "INCOME"
        else:
            type_label = "EXPENSE"

        print(
            f"{t.id[-4:]:^10} | {t.date:<10} | {type_label:<8} | {amount_display:<12} | {t.category:<15} | "
            f"{get_account_name(t.account_id):<15} | {t.description}"
        )

def create_new_transaction(trans_manager, acc_manager):
    """Guides the user through creating a new transaction."""
    print("\n--- Create New Transaction ---")

    # 1. Select Account
    display_accounts(acc_manager)
    accounts = acc_manager.get_all_accounts()
    if not accounts:
        print("\nERROR: Cannot create a transaction. Please create an account first.")
        return

    account_id = None
    while not account_id:
        account_id_part = get_input("Enter LAST 4 CHAR of target Account ID: ")
        target_account = next((acc for acc in accounts if acc.id.endswith(account_id_part)), None)
        
        if target_account:
            account_id = target_account.id
            print(f"-> Selected Account: {target_account.name}")
        else:
            print(f"Account ID ending in '{account_id_part}' not found. Try again.")

    # 2. Get Transaction Details
    description = get_input("Description: ")
    amount = get_input("Amount (use negative for expenses, positive for income): ", data_type=float)
    # FIX/IMPROVEMENT: Using data_type=datetime.date now forces YYYY-MM-DD format
    date_str = get_input("Date (YYYY-MM-DD): ", data_type=datetime.date) 
    category = get_input("Category (e.g., Groceries, Salary, Rent): ")

    try:
        # NOTE: The manager handles type inference based on amount, and the category name is now used
        trans_manager.create_transaction(
            account_id=account_id, 
            date=date_str, 
            amount=amount, 
            description=description,
            category=category
        )
        print("\nSUCCESS: Transaction created successfully.")
    except ValidationError as e:
        print(f"\nERROR: Validation failed: {e}")
    except NotFoundError as e:
        print(f"\nERROR: Account not found: {e}")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")

def delete_transaction_menu(trans_manager):
    """Guides the user through deleting a transaction."""
    
    transactions = trans_manager.get_all_transactions()
    if not transactions:
        print("\n--- No Transactions to Delete ---")
        return
    
    print("\n--- Transactions for Deletion Lookup ---")
    
    transaction_id_part = get_input("Enter the LAST 4 CHARACTERS of the Transaction ID to delete: ")
    
    transaction_to_delete = None
    full_id = None
    for t in transactions:
        if t.id.endswith(transaction_id_part):
            transaction_to_delete = t
            full_id = t.id
            break
            
    if not transaction_to_delete:
        print(f"\nERROR: Transaction matching ID ending in '{transaction_id_part}' not found.")
        return

    print(f"You selected: '{transaction_to_delete.description}' on {transaction_to_delete.date} ({transaction_id_part})")
    confirm = get_input("Are you sure you want to delete this transaction? (yes/no): ").lower()
    
    if confirm == 'yes':
        try:
            trans_manager.delete_transaction(full_id)
            print(f"\nSUCCESS: Transaction deleted.")
        except NotFoundError:
            print(f"\nERROR: Transaction was not found (ID: {full_id}).")
        except Exception as e:
            print(f"\nAn unexpected error occurred during deletion: {e}")
    else:
        print("\nDeletion cancelled.")

def transaction_menu(trans_manager, acc_manager):
    """The main loop for managing transactions."""
    while True:
        print("\n---- TRANSACTION MENU ----")
        print("1. View All Transactions")
        print("2. Create New Transaction")
        print("3. Delete Transaction")
        print("4. Back to Main Menu")
        trans_choice = get_input("Enter transaction choice (1-4): ", data_type=str)
        
        if trans_choice == '1':
            display_transactions(trans_manager, acc_manager)
        elif trans_choice == '2':
            create_new_transaction(trans_manager, acc_manager)
        elif trans_choice == '3':
            delete_transaction_menu(trans_manager)
        elif trans_choice == '4':
            break
        else:
            print("Invalid choice.")


# --- BUDGET MANAGEMENT FUNCTIONS ---

def display_budgets(manager):
    """Displays all budgets in a formatted list."""
    budgets = manager.get_all_budgets()
    
    if not budgets:
        print("\n--- No Budgets Found ---")
        return
    
    print("\n--- Current Budgets ---")
    print(f"{'ID (Last 4)':<10} | {'Category':<20} | {'Name':<25} | {'Limit':<12}")
    print("-" * 70)
    
    for b in budgets:
        limit_display = f"{b.limit:.2f}"
        print(f"{b.id[-4:]:^10} | {b.category: <20} | {b.name: <25} | {limit_display: <12}")

def create_new_budget(manager):
    """Guides the user through creating a new budget."""
    print("\n--- Create New Budget ---")
    
    name = get_input("Enter budget name: ")
    category = get_input("Enter category (e.g., Entertainment, Food): ")
    limit = get_input("Enter budget limit amount: ", data_type=float)
    
    try:
        manager.create_budget(name, category, limit)
        print(f"\nSUCCESS: Budget '{name}' created successfully for category '{category}'.")
    except ValidationError as e:
        print(f"\nERROR: Invalid input: {e}")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")

def delete_budget_menu(manager):
    """Guides the user through deleting a budget."""
    display_budgets(manager)
    if not manager.get_all_budgets():
        return
        
    print("\n--- Delete Budget ---")
    
    budget_id_part = get_input("Enter the LAST 4 CHARACTERS of the Budget ID to delete: ")
    
    budget_to_delete = None
    full_id = None
    for b in manager.get_all_budgets():
        if b.id.endswith(budget_id_part):
            budget_to_delete = b
            full_id = b.id
            break
            
    if not budget_to_delete:
        print(f"\nERROR: Budget matching ID ending in '{budget_id_part}' not found.")
        return

    print(f"You selected: '{budget_to_delete.name}' (ID ending in {budget_id_part})")
    confirm = get_input("Are you sure you want to delete this budget? (yes/no): ").lower()
    
    if confirm == 'yes':
        try:
            manager.delete_budget(full_id)
            print(f"\nSUCCESS: Budget '{budget_to_delete.name}' deleted.")
        except NotFoundError:
            print(f"\nERROR: Budget was not found (ID: {budget_id_part}).")
        except Exception as e:
            print(f"\nAn unexpected error occurred during deletion: {e}")
    else:
        print("\nDeletion cancelled.")

def budget_menu(budget_manager, acc_manager):
    """The main loop for managing budgets."""
    while True:
        print("\n---- BUDGET MENU ----")
        print("1. View All Budgets")
        print("2. Create New Budget")
        print("3. Delete Budget")
        print("4. Back to Main Menu")
        budget_choice = get_input("Enter budget choice (1-4): ", data_type=str)
        
        if budget_choice == '1':
            display_budgets(budget_manager)
        elif budget_choice == '2':
            create_new_budget(budget_manager)
        elif budget_choice == '3':
            delete_budget_menu(budget_manager)
        elif budget_choice == '4':
            break
        else:
            print("Invalid choice.")

# --- MAIN CLI LOOP ---

def main():
    """Initializes managers and runs the main command-line interface."""
    print("\n=============================================")
    print("     PERSONAL FINANCE MANAGER CLI")
    print("=============================================")
    
    # 1. Initialize and Load Managers
    acc_manager = None
    trans_manager = None
    budget_manager = None

    try:
        # Load Account Manager first 
        acc_manager = AccountManager()
        acc_manager.load_accounts()
        
        # FIX: Correctly pass the dependency (acc_manager)
        trans_manager = TransactionManager(account_manager=acc_manager) 
        trans_manager.load_transactions()
        
        budget_manager = BudgetManager()
        budget_manager.load_budgets()
        
        print("Managers initialized and data loaded successfully.")
        
    except (ValidationError, Exception) as e:
        print(f"FATAL ERROR during startup: {e}. Exiting.")
        sys.exit(1)

    while True:
        print("\n----------------------------------")
        print("          MAIN MENU")
        print("----------------------------------")
        print("1. Account Management (View, Create, Delete)")
        print("2. Transaction Management (Create, View, Delete)")
        print("3. Budget Management (Create, View, Delete)")
        print("0. Exit Application")
        print("----------------------------------")
        
        choice = get_input("Enter your choice (0-3): ", data_type=str)
        
        if choice == '1':
            while True:
                print("\n---- ACCOUNT MENU ----")
                print("1. View All Accounts")
                print("2. Create New Account")
                print("3. Delete Account")
                print("4. Back to Main Menu")
                acc_choice = get_input("Enter account choice (1-4): ", data_type=str)
                if acc_choice == '1':
                    display_accounts(acc_manager)
                elif acc_choice == '2':
                    create_new_account(acc_manager)
                elif acc_choice == '3':
                    delete_account_menu(acc_manager)
                elif acc_choice == '4':
                    break
                else:
                    print("Invalid choice.")
                    
        elif choice == '2':
            transaction_menu(trans_manager, acc_manager)
        elif choice == '3':
            budget_menu(budget_manager, acc_manager)
        elif choice == '0':
            print("\nApplication exiting. Goodbye!")
            break
        else:
            print("Invalid choice. Please select a number between 0 and 3.")

if __name__ == "__main__":
    main()