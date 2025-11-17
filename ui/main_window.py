# ui/main_window.py - GUI components and layout

import sys
import ctypes
from PyQt6.QtWidgets import (QMainWindow, QPlainTextEdit, QFileDialog, 
                             QMessageBox, QVBoxLayout, QWidget)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QKeySequence, QPalette, QColor
import config
from logic.editor import EditorLogic

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.editor_logic = EditorLogic()
        self.init_ui()
        self.apply_dark_titlebar()
    
    def apply_dark_titlebar(self):
        """Apply dark title bar on Windows"""
        try:
            # Windows 10/11 dark title bar
            hwnd = int(self.winId())
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            value = ctypes.c_int(2)  # 2 = dark, 1 = light
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 
                DWMWA_USE_IMMERSIVE_DARK_MODE, 
                ctypes.byref(value), 
                ctypes.sizeof(value)
            )
        except Exception as e:
            print(f"Could not apply dark title bar: {e}")
    
    def init_ui(self):
        """Initialize the user interface"""
        # Set window properties
        self.setWindowTitle(config.WINDOW_TITLE)
        self.setGeometry(100, 100, config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        
        # Set dark palette for title bar
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.WindowText, QColor(255, 255, 255))
        self.setPalette(palette)
        
        # Create text editor widget
        self.text_editor = QPlainTextEdit()
        self.setCentralWidget(self.text_editor)
        
        # Apply styling
        self.apply_styling()
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create status bar
        self.statusBar().showMessage("Ready")
    
    def apply_styling(self):
        """Apply black background and white text styling"""
        stylesheet = f"""
            QPlainTextEdit {{
                background-color: {config.BACKGROUND_COLOR};
                color: {config.TEXT_COLOR};
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE}px;
                border: none;
                padding: 5px;
            }}
            QMainWindow {{
                background-color: {config.BACKGROUND_COLOR};
            }}
            QMenuBar {{
                background-color: #1e1e1e;
                color: white;
                border: none;
                padding: 3px;
            }}
            QMenuBar::item {{
                background-color: #1e1e1e;
                color: white;
                padding: 5px 10px;
            }}
            QMenuBar::item:selected {{
                background-color: #3e3e42;
            }}
            QMenu {{
                background-color: #1e1e1e;
                color: white;
                border: 1px solid #3e3e42;
            }}
            QMenu::item {{
                padding: 5px 20px;
            }}
            QMenu::item:selected {{
                background-color: #3e3e42;
            }}
            QStatusBar {{
                background-color: #1e1e1e;
                color: white;
            }}
        """
        self.setStyleSheet(stylesheet)
    
    def create_menu_bar(self):
        """Create menu bar with File menu"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        # New action
        new_action = QAction("&New", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.setStatusTip("Create a new file")
        new_action.triggered.connect(self.new_file)
        file_menu.addAction(new_action)
        
        # Open action
        open_action = QAction("&Open", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.setStatusTip("Open a file")
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)
        
        # Save action
        save_action = QAction("&Save", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.setStatusTip("Save the file")
        save_action.triggered.connect(self.save_file)
        file_menu.addAction(save_action)
        
        # Save As action
        save_as_action = QAction("Save &As...", self)
        save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)
        save_as_action.setStatusTip("Save the file with a new name")
        save_as_action.triggered.connect(self.save_as_file)
        file_menu.addAction(save_as_action)
        
        # Delete action
        delete_action = QAction("&Delete", self)
        delete_action.setShortcut("Ctrl+D")
        delete_action.setStatusTip("Delete the current file")
        delete_action.triggered.connect(self.delete_file)
        file_menu.addAction(delete_action)
        
        file_menu.addSeparator()
        
        # Exit action
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.setStatusTip("Exit the application")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
    
    def new_file(self):
        """Handle new file action"""
        try:
            if self.text_editor.document().isModified():
                reply = QMessageBox.question(
                    self, 
                    "Unsaved Changes",
                    "You have unsaved changes. Do you want to save them?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                if reply == QMessageBox.StandardButton.Yes:
                    self.save_file()
            
            success, message = self.editor_logic.create_new_file()
            self.text_editor.clear()
            self.setWindowTitle(config.WINDOW_TITLE)
            self.statusBar().showMessage("New file created")
        except Exception as e:
            self.show_error(f"Error creating new file: {str(e)}")
    
    def open_file(self):
        """Handle open file action"""
        try:
            file_dialog = QFileDialog(self)
            file_dialog.setWindowTitle("Open File")
            file_dialog.setNameFilter("Text Files (*.txt);;All Files (*.*)")
            file_dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
            
            if file_dialog.exec():
                file_path = file_dialog.selectedFiles()[0]
                success, content = self.editor_logic.open_file(file_path)
                
                if success:
                    self.text_editor.setPlainText(content)
                    self.setWindowTitle(f"{config.WINDOW_TITLE} - {file_path}")
                    self.statusBar().showMessage(f"Opened: {file_path}")
                    self.text_editor.document().setModified(False)
                else:
                    self.show_error(content)
        except Exception as e:
            self.show_error(f"Error opening file: {str(e)}")
    
    def save_file(self):
        """Handle save file action"""
        try:
            if self.editor_logic.current_file is None:
                self.save_as_file()
                return
            
            content = self.text_editor.toPlainText()
            success, message = self.editor_logic.save_file(
                self.editor_logic.current_file, 
                content
            )
            
            if success:
                self.statusBar().showMessage(message)
                self.text_editor.document().setModified(False)
            else:
                self.show_error(message)
        except Exception as e:
            self.show_error(f"Error saving file: {str(e)}")
    
    def save_as_file(self):
        """Handle save as action"""
        try:
            file_dialog = QFileDialog(self)
            file_dialog.setWindowTitle("Save File As")
            file_dialog.setNameFilter("Text Files (*.txt);;All Files (*.*)")
            file_dialog.setFileMode(QFileDialog.FileMode.AnyFile)
            file_dialog.setDefaultSuffix("txt")
            file_dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
            
            if file_dialog.exec():
                file_path = file_dialog.selectedFiles()[0]
                content = self.text_editor.toPlainText()
                success, message = self.editor_logic.save_file(file_path, content)
                
                if success:
                    self.setWindowTitle(f"{config.WINDOW_TITLE} - {file_path}")
                    self.statusBar().showMessage(message)
                    self.text_editor.document().setModified(False)
                else:
                    self.show_error(message)
        except Exception as e:
            self.show_error(f"Error saving file: {str(e)}")
    
    def delete_file(self):
        """Handle delete file action"""
        try:
            if self.editor_logic.current_file is None:
                self.show_warning("No file to delete", "Please open a file first.")
                return
            
            reply = QMessageBox.question(
                self,
                "Confirm Delete",
                f"Are you sure you want to delete:\n{self.editor_logic.current_file}?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                success, message = self.editor_logic.delete_file(
                    self.editor_logic.current_file
                )
                
                if success:
                    self.text_editor.clear()
                    self.setWindowTitle(config.WINDOW_TITLE)
                    self.statusBar().showMessage(message)
                else:
                    self.show_error(message)
        except Exception as e:
            self.show_error(f"Error deleting file: {str(e)}")
    
    def show_error(self, message):
        """Display error message"""
        QMessageBox.critical(self, config.ERROR_TITLE, message)
    
    def show_warning(self, title, message):
        """Display warning message"""
        QMessageBox.warning(self, title, message)
