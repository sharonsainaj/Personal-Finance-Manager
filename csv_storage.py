
import csv
from exceptions import StorageError 
import os 
from typing import List, Any, Dict

# The Storage class is responsible only for file I/O (Input/Output)
class CsvStorage:
    # Constructor takes the filename (e.g., 'accounts.csv') and the Model Class (e.g., Account)
    def __init__(self, filename: str, model_class: Any):
        self.filename = filename
        self.model_class = model_class

        if not hasattr(model_class, 'REQUIRED_FIELDS'):
            # This check is essential for ensuring models.py loaded correctly
            raise TypeError(f"{model_class.__name__} must define a list called REQUIRED_FIELDS.")

        self.fieldnames = model_class.REQUIRED_FIELDS 

    # --- Method to save data from a list of objects to CSV ---
    def save_data(self, data_list: List[Any]):
        try:
            with open(self.filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=self.fieldnames)
                writer.writeheader() 

                for item in data_list:
                    writer.writerow(item.to_dict()) 

        except IOError as e:
            raise StorageError(f"Failed to write to file {self.filename}: {e}")

    # --- Method to load data from CSV into a list of objects ---
    def load_data(self) -> List[Any]:
        data_objects = []
        try:
            with open(self.filename, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)

                for row in reader:
                    # Dynamically create the object instance
                    item = self.model_class(**row) 
                    data_objects.append(item)

        except FileNotFoundError:
            print(f"File not found: {self.filename}. Starting with empty data.")
        except Exception as e:
            # Catching general exceptions here to trace corruption issues
            raise StorageError(f"Data corruption or structure error in {self.filename}: {e}")

        return data_objects

print("Wrote csv_storage.py")
