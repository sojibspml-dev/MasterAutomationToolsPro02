import os
from openpyxl import load_workbook


def parse_column_input(col_str):
    """Parse column input like 'A,C,E' or '1,3,5' into 1-based column indices"""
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
            columns.append(col_num)
        else:
            # Already a number
            columns.append(int(part))
    return sorted(columns, reverse=True)


def process(input_file, output_folder, params, log_signal=None, progress_signal=None):
    try:
        col_str = params.get("columns", "")
        if not col_str:
            if log_signal:
                log_signal.emit("Error: No columns specified!")
            return False
        
        columns_to_delete = parse_column_input(col_str)
        if not columns_to_delete:
            if log_signal:
                log_signal.emit("Error: No valid columns specified!")
            return False
        
        if log_signal:
            log_signal.emit(f"Columns to delete: {columns_to_delete}")
        
        # Load workbook
        if log_signal:
            log_signal.emit("Loading workbook...")
        wb = load_workbook(input_file)
        
        total_sheets = len(wb.sheetnames)
        current_sheet = 0
        
        for sheet_name in wb.sheetnames:
            current_sheet += 1
            ws = wb[sheet_name]
            
            if log_signal:
                log_signal.emit(f"Processing sheet: {sheet_name}")
            
            for col in columns_to_delete:
                if col <= ws.max_column:
                    ws.delete_cols(col)
                    if log_signal:
                        log_signal.emit(f"Deleted column {col} from {sheet_name}")
            
            if progress_signal:
                progress = int((current_sheet / total_sheets) * 80)
                progress_signal.emit(progress)
        
        # Save output
        base_name = os.path.basename(input_file)
        file_name, ext = os.path.splitext(base_name)
        output_file = os.path.join(output_folder, f"{file_name}_columns_deleted{ext}")
        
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
