import os
from openpyxl import load_workbook


def parse_column_input(col_str):
    """Parse column input like 'A,C,E' or '1,3,5' into 1-based column indices"""
    if not col_str:
        return []
    columns = []
    parts = col_str.split(',')
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if part.isalpha():
            # Convert column letter to number (A=1, B=2, ...)
            col_num = 0
            for char in part.upper():
                col_num = col_num * 26 + (ord(char) - ord('A') + 1)
            columns.append(col_num - 1)  # convert to 0-based
        else:
            # Already a number
            columns.append(int(part) - 1)  # convert to 0-based
    return columns


def process(input_file, output_folder, params, log_signal=None, progress_signal=None):
    try:
        has_header = params.get("has_header", True)
        col_str = params.get("columns", "")
        columns_to_check = parse_column_input(col_str)
        
        if log_signal:
            if columns_to_check:
                log_signal.emit(f"Checking columns: {[c+1 for c in columns_to_check]}")
            else:
                log_signal.emit("Checking all columns for duplicates")
        
        # Load workbook
        if log_signal:
            log_signal.emit("Loading workbook...")
        if progress_signal:
            progress_signal.emit(10)
        wb = load_workbook(input_file)
        
        total_sheets = len(wb.sheetnames)
        current_sheet = 0
        total_removed = 0
        
        for sheet_name in wb.sheetnames:
            current_sheet += 1
            ws = wb[sheet_name]
            
            if log_signal:
                log_signal.emit(f"Processing sheet: {sheet_name}")
            
            # Get all rows
            rows = list(ws.iter_rows(values_only=True))
            if not rows:
                continue
            
            start_row = 1 if has_header else 0
            header = rows[0] if has_header else None
            
            # Determine which columns to check
            if not columns_to_check:
                columns_to_check = list(range(len(rows[0])))
            
            # Remove duplicates
            seen = set()
            new_rows = []
            
            if has_header and header:
                new_rows.append(header)
            
            rows_removed = 0
            
            for i, row in enumerate(rows[start_row:], start=start_row):
                # Get the key from specified columns
                key = tuple(row[c] for c in columns_to_check)
                if key not in seen:
                    seen.add(key)
                    new_rows.append(row)
                else:
                    rows_removed += 1
                    total_removed += 1
            
            if log_signal and rows_removed > 0:
                log_signal.emit(f"Removed {rows_removed} duplicate rows from {sheet_name}")
            
            # Clear existing worksheet
            ws.delete_rows(1, ws.max_row)
            
            # Write new rows
            for r_idx, row in enumerate(new_rows, 1):
                for c_idx, value in enumerate(row, 1):
                    ws.cell(row=r_idx, column=c_idx, value=value)
            
            if progress_signal:
                progress = int(10 + ((current_sheet / total_sheets) * 80))
                progress_signal.emit(progress)
        
        if log_signal:
            log_signal.emit(f"Total duplicate rows removed: {total_removed}")
        
        # Save output
        base_name = os.path.basename(input_file)
        file_name, ext = os.path.splitext(base_name)
        output_file = os.path.join(output_folder, f"{file_name}_duplicates_removed{ext}")
        
        if log_signal:
            log_signal.emit(f"Saving output to: {output_file}")
        wb.save(output_file)
        
        if progress_signal:
            progress_signal.emit(100)
        
        return True
        
    except Exception as e:
        if log_signal:
            log_signal.emit(f"Error: {str(e)}")
        return False
