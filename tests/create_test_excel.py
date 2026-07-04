from openpyxl import Workbook
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Create test Excel file
wb = Workbook()
ws = wb.active
ws.title = "TestSheet"

# Add some test data
headers = ["Name", "Age", "City", "Country", "Email"]
ws.append(headers)

# Add test rows
test_data = [
    ["John Doe", 30, "New York", "USA", "john@example.com"],
    ["Jane Smith", 25, "London", "UK", "jane@example.com"],
    ["John Doe", 30, "New York", "USA", "john@example.com"],  # Duplicate
    ["Bob Johnson", 35, "Paris", "France", "bob@example.com"],
    ["Alice Brown", 28, "Berlin", "Germany", "alice@example.com"],
]

for row in test_data:
    ws.append(row)

# Save test file
test_file = os.path.join(os.path.dirname(__file__), "test_excel.xlsx")
wb.save(test_file)
print(f"Test Excel file created: {test_file}")
