import os
import sys

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.excel import delete_columns, rename_sheet, copy_sheet, remove_duplicates, auto_column_width

# Test file
test_file = os.path.join(os.path.dirname(__file__), "test_excel.xlsx")
output_folder = os.path.join(os.path.dirname(__file__), "output")

# Create output folder if not exists
os.makedirs(output_folder, exist_ok=True)

class MockSignal:
    def emit(self, message):
        print(message)

class MockProgress:
    def emit(self, value):
        pass

log_signal = MockSignal()
progress_signal = MockProgress()

print("=" * 60)
print("TESTING EXCEL TOOLS")
print("=" * 60)

# Test 1: Delete Columns
print("\n1. Testing Delete Columns...")
params = {"columns": "B,D"}  # Delete columns 2 and 4 (Age and Country)
result = delete_columns.process(test_file, output_folder, params, log_signal, progress_signal)
print(f"Delete Columns Result: {'SUCCESS' if result else 'FAILED'}")

# Test 2: Rename Sheet
print("\n2. Testing Rename Sheet...")
params = {"old_name": "TestSheet", "new_name": "RenamedSheet"}
result = rename_sheet.process(test_file, output_folder, params, log_signal, progress_signal)
print(f"Rename Sheet Result: {'SUCCESS' if result else 'FAILED'}")

# Test 3: Copy Sheet
print("\n3. Testing Copy Sheet...")
params = {"source_sheet": "TestSheet", "new_sheet": "CopiedSheet"}
result = copy_sheet.process(test_file, output_folder, params, log_signal, progress_signal)
print(f"Copy Sheet Result: {'SUCCESS' if result else 'FAILED'}")

# Test 4: Remove Duplicate Rows
print("\n4. Testing Remove Duplicate Rows...")
params = {"has_header": True, "columns": ""}
result = remove_duplicates.process(test_file, output_folder, params, log_signal, progress_signal)
print(f"Remove Duplicates Result: {'SUCCESS' if result else 'FAILED'}")

# Test 5: Auto Column Width
print("\n5. Testing Auto Column Width...")
params = {"sheet_name": ""}
result = auto_column_width.process(test_file, output_folder, params, log_signal, progress_signal)
print(f"Auto Column Width Result: {'SUCCESS' if result else 'FAILED'}")

print("\n" + "=" * 60)
print("TESTING COMPLETE")
print("=" * 60)
print(f"\nOutput files saved to: {output_folder}")
