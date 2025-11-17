# utils/error_handler.py - Error handling and logging

import traceback
from datetime import datetime

class ErrorHandler:
    def __init__(self, log_file="ramu_notepad_error.log"):
        self.log_file = log_file
    
    def log_error(self, error_type, error_message, context=""):
        """Log error to file with timestamp"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(f"\n[{timestamp}] {error_type}: {error_message}\n")
                if context:
                    f.write(f"Context: {context}\n")
                f.write(f"Traceback:\n{traceback.format_exc()}\n")
        except Exception as e:
            print(f"Failed to log error: {str(e)}")
    
    def format_error_message(self, error):
        """Format error for user display"""
        error_str = str(error)
        if "FileNotFoundError" in str(type(error)):
            return "The file was not found. Please check the file path."
        elif "PermissionError" in str(type(error)):
            return "You don't have permission to access this file."
        elif "IOError" in str(type(error)):
            return "An I/O error occurred. Please try again."
        else:
            return f"An error occurred: {error_str}"
