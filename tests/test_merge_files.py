import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.excel import merge_files
from openpyxl import Workbook

# Create test Excel files
test_folder = os.path.join(os.path.dirname(__file__), "merge_test_input")
os.makedirs(test_folder, exist_ok=True)
output_folder = os.path.join(os.path.dirname(__file__), "merge_test_output")
os.makedirs(output_folder, exist_ok=True)

print("Creating test Excel files...")

# File 1
wb1 = Workbook()
ws1 = wb1.active
ws1.title = "Sales"
ws1.append(["Product", "Quantity", "Price"])
ws1.append(["Widget A", 10, 5.99])
ws1.append(["Widget B", 15, 7.99])
file1 = os.path.join(test_folder, "file1.xlsx")
wb1.save(file1)
print(f"Created: {file1}")

# File 2
wb2 = Workbook()
ws2 = wb2.active
ws2.title = "Sales"
ws2.append(["Product", "Quantity", "Price"])
ws2.append(["Widget C", 20, 9.99])
ws2.append(["Widget D", 25, 11.99])
file2 = os.path.join(test_folder, "file2.xlsx")
wb2.save(file2)
print(f"Created: {file2}")

# File 3
wb3 = Workbook()
ws3 = wb3.active
ws3.title = "Inventory"
ws3.append(["Item", "Stock"])
ws3.append(["Widget A", 100])
ws3.append(["Widget B", 150])
file3 = os.path.join(test_folder, "file3.xlsx")
wb3.save(file3)
print(f"Created: {file3}")

print("\n" + "="*60)
print("TESTING MERGE MULTIPLE FILES TOOL")
print("="*60)

class MockSignal:
    def emit(self, message):
        print(message)

log_signal = MockSignal()
progress_signal = MockSignal()

# Test 1: Merge all sheets from all files
print("\n1. Testing merge all sheets from all files...")
params = {"sheet_name": ""}
result = merge_files.process(file1, output_folder, params, log_signal, progress_signal)
print(f"Result: {'SUCCESS' if result else 'FAILED'}\n")

# Test 2: Merge specific sheet
print("\n2. Testing merge specific sheet 'Sales'...")
params = {"sheet_name": "Sales"}
result = merge_files.process(file1, output_folder, params, log_signal, progress_signal)
print(f"Result: {'SUCCESS' if result else 'FAILED'}\n")

print("="*60)
print("TESTING COMPLETE")
print("="*60)
print(f"\nTest files in: {test_folder}")
print(f"Output files in: {output_folder}")
