import os
from openpyxl import load_workbook


def process(input_file, output_folder, params, log_signal=None, progress_signal=None):
    """
    Merge multiple Excel files from input folder into a single workbook.
    
    Args:
        input_file: Path to any file in the input folder (used to locate the folder)
        output_folder: Path to output folder
        params: Dictionary with 'sheet_name' (optional, specific sheet to merge)
        log_signal: Signal for log messages
        progress_signal: Signal for progress updates (0-100)
    
    Returns:
        True on success, False on failure
    """
    try:
        sheet_name = params.get("sheet_name", "")
        
        # Get the input folder from the input_file path
        input_folder = os.path.dirname(input_file)
        
        if log_signal:
            if sheet_name:
                log_signal.emit(f"Merging sheet '{sheet_name}' from all Excel files in folder")
            else:
                log_signal.emit("Merging all sheets from all Excel files in folder")
        
        # Find all Excel files in the input folder
        excel_files = []
        for ext in ['.xlsx', '.xlsm', '.xls']:
            excel_files.extend([os.path.join(input_folder, f) for f in os.listdir(input_folder) if f.endswith(ext)])
        
        if not excel_files:
            if log_signal:
                log_signal.emit("Error: No Excel files found in input folder!")
            return False
        
        if log_signal:
            log_signal.emit(f"Found {len(excel_files)} Excel files to merge")
        
        if progress_signal:
            progress_signal.emit(10)
        
        # Create a new workbook for the merged output
        from openpyxl import Workbook
        merged_wb = Workbook()
        # Remove the default sheet
        if "Sheet" in merged_wb.sheetnames:
            merged_wb.remove(merged_wb["Sheet"])
        
        total_files = len(excel_files)
        current_file = 0
        
        for file_path in excel_files:
            current_file += 1
            
            if log_signal:
                log_signal.emit(f"Processing: {os.path.basename(file_path)}")
            
            try:
                wb = load_workbook(file_path, data_only=True)
                
                # Determine which sheets to merge
                sheets_to_merge = [sheet_name] if sheet_name else wb.sheetnames
                
                for sheet in sheets_to_merge:
                    if sheet not in wb.sheetnames:
                        if log_signal:
                            log_signal.emit(f"Warning: Sheet '{sheet}' not found in {os.path.basename(file_path)}, skipping")
                        continue
                    
                    ws = wb[sheet]
                    
                    # Create a unique sheet name for the merged workbook
                    base_name = sheet
                    counter = 1
                    new_sheet_name = f"{base_name}_{os.path.splitext(os.path.basename(file_path))[0]}"
                    
                    # Ensure unique sheet name
                    while new_sheet_name in merged_wb.sheetnames:
                        new_sheet_name = f"{base_name}_{os.path.splitext(os.path.basename(file_path))[0]}_{counter}"
                        counter += 1
                    
                    # Create new sheet and copy data manually
                    new_ws = merged_wb.create_sheet(new_sheet_name)
                    
                    # Copy all data from source sheet
                    for row in ws.iter_rows():
                        for cell in row:
                            new_ws[cell.coordinate].value = cell.value
                            # Copy basic formatting if available
                            if cell.has_style:
                                new_ws[cell.coordinate].font = cell.font.copy()
                                new_ws[cell.coordinate].border = cell.border.copy()
                                new_ws[cell.coordinate].fill = cell.fill.copy()
                                new_ws[cell.coordinate].number_format = cell.number_format
                                new_ws[cell.coordinate].protection = cell.protection.copy()
                                new_ws[cell.coordinate].alignment = cell.alignment.copy()
                    
                    if log_signal:
                        log_signal.emit(f"Merged sheet '{sheet}' as '{new_sheet_name}'")
                
                if progress_signal:
                    progress = int(10 + ((current_file / total_files) * 80))
                    progress_signal.emit(progress)
                    
            except Exception as e:
                if log_signal:
                    log_signal.emit(f"Warning: Could not process {os.path.basename(file_path)}: {str(e)}")
                continue
        
        # Save the merged workbook
        output_file = os.path.join(output_folder, "merged_files.xlsx")
        
        if log_signal:
            log_signal.emit(f"Saving merged workbook to: {output_file}")
        
        merged_wb.save(output_file)
        
        if progress_signal:
            progress_signal.emit(100)
        
        if log_signal:
            log_signal.emit(f"Successfully merged {total_files} files into {len(merged_wb.sheetnames)} sheets")
        
        return True
        
    except Exception as e:
        if log_signal:
            log_signal.emit(f"Error: {str(e)}")
        return False
