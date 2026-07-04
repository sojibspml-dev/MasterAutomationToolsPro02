import os
from openpyxl import load_workbook
from openpyxl.styles import Alignment


def process(input_file, output_folder, params, log_signal=None, progress_signal=None):
    try:
        sheet_name = params.get("sheet_name", "")
        
        if log_signal:
            if sheet_name:
                log_signal.emit(f"Processing sheet: {sheet_name}")
            else:
                log_signal.emit("Processing all sheets")
        
        # Load workbook
        if log_signal:
            log_signal.emit("Loading workbook...")
        if progress_signal:
            progress_signal.emit(10)
        wb = load_workbook(input_file)
        
        sheets_to_process = [sheet_name] if sheet_name else wb.sheetnames
        total_sheets = len(sheets_to_process)
        current_sheet = 0
        
        for current_sheet_name in sheets_to_process:
            current_sheet += 1
            
            if current_sheet_name not in wb.sheetnames:
                if log_signal:
                    log_signal.emit(f"Warning: Sheet '{current_sheet_name}' not found, skipping")
                continue
            
            ws = wb[current_sheet_name]
            
            if log_signal:
                log_signal.emit(f"Adjusting column widths for {current_sheet_name}")
            
            # Auto fit columns
            for column_cells in ws.columns:
                max_length = 0
                column = column_cells[0].column_letter
                
                for cell in column_cells:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column].width = adjusted_width
            
            if progress_signal:
                progress = int(10 + ((current_sheet / total_sheets) * 80))
                progress_signal.emit(progress)
        
        # Save output
        base_name = os.path.basename(input_file)
        file_name, ext = os.path.splitext(base_name)
        output_file = os.path.join(output_folder, f"{file_name}_column_width{ext}")
        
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
