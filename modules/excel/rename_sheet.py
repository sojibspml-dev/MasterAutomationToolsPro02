import os
from openpyxl import load_workbook


def process(input_file, output_folder, params, log_signal=None, progress_signal=None):
    try:
        old_name = params.get("old_name", "")
        new_name = params.get("new_name", "")
        
        if not old_name:
            if log_signal:
                log_signal.emit("Error: Old sheet name not specified!")
            return False
        
        if not new_name:
            if log_signal:
                log_signal.emit("Error: New sheet name not specified!")
            return False
        
        if log_signal:
            log_signal.emit(f"Renaming sheet '{old_name}' to '{new_name}'")
        
        # Load workbook
        if log_signal:
            log_signal.emit("Loading workbook...")
        if progress_signal:
            progress_signal.emit(20)
        wb = load_workbook(input_file)
        
        if progress_signal:
            progress_signal.emit(40)
        
        # Check if old sheet exists
        if old_name not in wb.sheetnames:
            if log_signal:
                log_signal.emit(f"Error: Sheet '{old_name}' not found!")
            return False
        
        # Check if new name already exists
        if new_name in wb.sheetnames:
            if log_signal:
                log_signal.emit(f"Error: Sheet '{new_name}' already exists!")
            return False
        
        if progress_signal:
            progress_signal.emit(60)
        
        # Rename the sheet
        wb[old_name].title = new_name
        if log_signal:
            log_signal.emit(f"Successfully renamed sheet to '{new_name}'")
        
        if progress_signal:
            progress_signal.emit(80)
        
        # Save output
        base_name = os.path.basename(input_file)
        file_name, ext = os.path.splitext(base_name)
        output_file = os.path.join(output_folder, f"{file_name}_sheet_renamed{ext}")
        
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
