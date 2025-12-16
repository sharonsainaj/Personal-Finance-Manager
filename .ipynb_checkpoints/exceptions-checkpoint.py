
# Standard base class for all custom errors in this application
class FinanceError(Exception):
    """Base class for all finance manager exceptions."""
    pass

# Exception for when a user provides bad or missing input (Validation)
class ValidationError(FinanceError):
    """Raised when data validation fails (e.g., empty name, non-numeric amount)."""
    pass

# Exception for when a requested item cannot be found (CRUD-related)
class NotFoundError(FinanceError):
    """Raised when an item (Account, Transaction, etc.) with a given ID is not found."""
    pass

# Exception for issues related to file reading/writing (Storage)
class StorageError(FinanceError):
    """Raised when there is an issue with reading or writing to storage (CSV)."""
    pass

print("Created exceptions.py")
