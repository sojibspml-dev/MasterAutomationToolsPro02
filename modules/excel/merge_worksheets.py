import os
from openpyxl import load_workbook


def process(input_file, output_folder, params, log_signal=None, progress_signal=None):
    """
    Merge multiple worksheets within a workbook into a single worksheet.
    
    Args:
        input_file: Path to Excel file
        output_folder: Path to output folder
        params: Dictionary with 'sheet_names' (comma-separated list of sheets to merge),
                'target_sheet_name' (name for merged sheet), 'has_header' (boolean)
        log_signal: Signal for log messages
        progress_signal: Signal for progress updates (0-100)
    
    Returns:
        True on success, False on failure
    """
    try:
        sheet_names_str = params.get("sheet_names", "")
        target_sheet_name = params.get("target_sheet_name", "Merged")
        has_header = params.get("has_header", True)
        
        if log_signal:
            log_signal.emit(f"Merging worksheets into '{target_sheet_name}'")
        
        # Load workbook
        if log_signal:
            log_signal.emit("Loading workbook...")
        if progress_signal:
            progress_signal.emit(10)
        
        wb = load_workbook(input_file)
        
        # Determine which sheets to merge
        if sheet_names_str:
            sheet_names = [s.strip() for s in sheet_names_str.split(',') if s.strip()]
        else:
            sheet_names = wb.sheetnames
        
        if not sheet_names:
            if log_signal:
                log_signal.emit("Error: No sheets to merge!")
            return False
        
        # Validate sheet names exist
        valid_sheets = []
        for sheet in sheet_names:
            if sheet in wb.sheetnames:
                valid_sheets.append(sheet)
            else:
                if log_signal:
                    log_signal.emit(f"Warning: Sheet '{sheet}' not found, skipping")
        
        if not valid_sheets:
            if log_signal:
                log_signal.emit("Error: No valid sheets found to merge!")
            return False
        
        if log_signal:
            log_signal.emit(f"Merging {len(valid_sheets)} sheets")
        
        if progress_signal:
            progress_signal.emit(20)
        
        # Create target sheet
        if target_sheet_name in wb.sheetnames:
            # Remove existing target sheet
            wb.remove(wb[target_sheet_name])
        
        target_ws = wb.create_sheet(target_sheet_name)
        
        current_row = 1
        header_copied = False
        
        total_sheets = len(valid_sheets)
        current_sheet_idx = 0
        
        for sheet_name in valid_sheets:
            current_sheet_idx += 1
            ws = wb[sheet_name]
            
            if log_signal:
                log_signal.emit(f"Processing sheet: {sheet_name}")
            
            # Get all data from sheet
            rows = list(ws.iter_rows(values_only=True))
            
            if not rows:
                if log_signal:
                    log_signal.emit(f"Warning: Sheet '{sheet_name}' is empty, skipping")
                continue
            
            # Copy header from first sheet if has_header is True
            if has_header and not header_copied:
                header = rows[0]
                for col_idx, value in enumerate(header, 1):
                    target_ws.cell(row=current_row, column=col_idx, value=value)
                current_row += 1
                header_copied = True
                rows = rows[1:]  # Skip header in subsequent copies
            
            # Copy data rows
            for row in rows:
                for col_idx, value in enumerate(row, 1):
                    target_ws.cell(row=current_row, column=col_idx, value=value)
                current_row += 1
            
            if log_signal:
                log_signal.emit(f"Copied data from '{sheet_name}'")
            
            if progress_signal:
                progress = int(20 + ((current_sheet_idx / total_sheets) * 70))
                progress_signal.emit(progress)
        
        # Save output
        base_name = os.path.basename(input_file)
        file_name, ext = os.path.splitext(base_name)
        output_file = os.path.join(output_folder, f"{file_name}_worksheets_merged{ext}")
        
        if log_signal:
            log_signal.emit(f"Saving output to: {output_file}")
        wb.save(output_file)
        
        if progress_signal:
            progress_signal.emit(100)
        
        if log_signal:
            log_signal.emit(f"Successfully merged {len(valid_sheets)} sheets into '{target_sheet_name}'")
        
        return True
        
    except Exception as e:
        if log_signal:
            log_signal.emit(f"Error: {str(e)}")
        return False
