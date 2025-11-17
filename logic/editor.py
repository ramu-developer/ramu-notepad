# logic/editor.py - File operations for the notepad

import os
from pathlib import Path
from utils.error_handler import ErrorHandler

class EditorLogic:
    def __init__(self):
        self.current_file = None
        self.error_handler = ErrorHandler()
    
    def create_new_file(self):
        """Create a new file"""
        try:
            self.current_file = None
            return True, "New file created"
        except Exception as e:
            self.error_handler.log_error("NEW_FILE_ERROR", str(e))
            return False, self.error_handler.format_error_message(e)
    
    def open_file(self, file_path):
        """Open and read a file"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            self.current_file = file_path
            return True, content
        except FileNotFoundError as e:
            self.error_handler.log_error("FILE_NOT_FOUND", str(e), file_path)
            return False, self.error_handler.format_error_message(e)
        except PermissionError as e:
            self.error_handler.log_error("PERMISSION_ERROR", str(e), file_path)
            return False, self.error_handler.format_error_message(e)
        except IOError as e:
            self.error_handler.log_error("IO_ERROR", str(e), file_path)
            return False, self.error_handler.format_error_message(e)
        except Exception as e:
            self.error_handler.log_error("UNKNOWN_ERROR", str(e), file_path)
            return False, self.error_handler.format_error_message(e)
    
    def save_file(self, file_path, content):
        """Save content to a file"""
        try:
            # Create backup before saving
            if os.path.exists(file_path):
                backup_path = file_path + ".backup"
                with open(file_path, 'r', encoding='utf-8') as f:
                    backup_content = f.read()
                with open(backup_path, 'w', encoding='utf-8') as f:
                    f.write(backup_content)
            
            # Save the file
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(content)
            
            self.current_file = file_path
            return True, f"File saved successfully: {file_path}"
        except PermissionError as e:
            self.error_handler.log_error("SAVE_PERMISSION_ERROR", str(e), file_path)
            return False, self.error_handler.format_error_message(e)
        except IOError as e:
            self.error_handler.log_error("SAVE_IO_ERROR", str(e), file_path)
            return False, self.error_handler.format_error_message(e)
        except Exception as e:
            self.error_handler.log_error("SAVE_UNKNOWN_ERROR", str(e), file_path)
            return False, self.error_handler.format_error_message(e)
    
    def delete_file(self, file_path):
        """Delete a file"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            os.remove(file_path)
            self.current_file = None
            return True, f"File deleted: {file_path}"
        except FileNotFoundError as e:
            self.error_handler.log_error("DELETE_FILE_NOT_FOUND", str(e), file_path)
            return False, self.error_handler.format_error_message(e)
        except PermissionError as e:
            self.error_handler.log_error("DELETE_PERMISSION_ERROR", str(e), file_path)
            return False, self.error_handler.format_error_message(e)
        except Exception as e:
            self.error_handler.log_error("DELETE_ERROR", str(e), file_path)
            return False, self.error_handler.format_error_message(e)
