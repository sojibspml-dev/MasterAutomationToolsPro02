import os
from openpyxl import load_workbook
from copy import copy


def process(input_file, output_folder, params, log_signal=None, progress_signal=None):
    try:
        source_sheet_name = params.get("source_sheet", "")
        new_sheet_name = params.get("new_sheet", "")
        
        if not source_sheet_name:
            if log_signal:
                log_signal.emit("Error: Source sheet name not specified!")
            return False
        
        if not new_sheet_name:
            if log_signal:
                log_signal.emit("Error: New sheet name not specified!")
            return False
        
        if log_signal:
            log_signal.emit(f"Copying sheet '{source_sheet_name}' to '{new_sheet_name}'")
        
        # Load workbook
        if log_signal:
            log_signal.emit("Loading workbook...")
        if progress_signal:
            progress_signal.emit(20)
        wb = load_workbook(input_file)
        
        if progress_signal:
            progress_signal.emit(40)
        
        # Check if source sheet exists
        if source_sheet_name not in wb.sheetnames:
            if log_signal:
                log_signal.emit(f"Error: Source sheet '{source_sheet_name}' not found!")
            return False
        
        # Check if new name already exists
        if new_sheet_name in wb.sheetnames:
            if log_signal:
                log_signal.emit(f"Error: Sheet '{new_sheet_name}' already exists!")
            return False
        
        if progress_signal:
            progress_signal.emit(60)
        
        # Copy the sheet
        source_ws = wb[source_sheet_name]
        new_ws = wb.copy_worksheet(source_ws)
        new_ws.title = new_sheet_name
        
        if log_signal:
            log_signal.emit(f"Successfully copied sheet to '{new_sheet_name}'")
        
        if progress_signal:
            progress_signal.emit(80)
        
        # Save output
        base_name = os.path.basename(input_file)
        file_name, ext = os.path.splitext(base_name)
        output_file = os.path.join(output_folder, f"{file_name}_sheet_copied{ext}")
        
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
