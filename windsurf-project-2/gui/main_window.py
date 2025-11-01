"""
Main Window Module

Creates the main application window with tabs and menu bar.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import logging
import os

from db.database import Database
from core.hasher import ImageHasher
from core.matcher import ImageMatcher
from utils.config import Config
from .database_tab import DatabaseTab
from .search_tab import SearchTab
from .settings_dialog import SettingsDialog

logger = logging.getLogger(__name__)


class MainWindow:
    """
    Main application window.
    
    Manages the overall GUI layout and coordinates between components.
    """
    
    def __init__(self, root: tk.Tk, config: Config):
        """
        Initialize the main window.
        
        Args:
            root: Tkinter root window
            config: Configuration object
        """
        self.root = root
        self.config = config
        
        # Set window properties
        self.root.title("Image Fingerprinting for Cybercrime Investigation")
        
        # Get window size from config
        width = self.config.getint('GUI', 'window_width', fallback=1200)
        height = self.config.getint('GUI', 'window_height', fallback=800)
        self.root.geometry(f"{width}x{height}")
        
        # Initialize components
        self.db = None
        self.hasher = None
        self.matcher = None
        
        # Setup components
        self._setup_database()
        self._setup_core_components()
        self._create_menu_bar()
        self._create_main_layout()
        self._create_status_bar()
        
        logger.info("Main window initialized")
    
    def _setup_database(self):
        """Initialize database connection."""
        try:
            db_path = self.config.get('Database', 'path', fallback='data/fingerprints.db')
            self.db = Database(db_path)
            logger.info("Database connected")
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            messagebox.showerror("Database Error",
                               f"Failed to connect to database:\n{e}")
    
    def _setup_core_components(self):
        """Initialize core processing components."""
        try:
            # Initialize hasher
            self.hasher = ImageHasher()
            
            # Initialize matcher
            threshold = self.config.getint('Matching', 'default_threshold', fallback=10)
            weights = self.config.get_algorithm_weights()
            self.matcher = ImageMatcher(threshold=threshold, algorithm_weights=weights)
            
            logger.info("Core components initialized")
        except Exception as e:
            logger.error(f"Failed to initialize core components: {e}")
    
    def _create_menu_bar(self):
        """Create the menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Add Image", command=self._on_add_image)
        file_menu.add_command(label="Batch Upload", command=self._on_batch_upload)
        file_menu.add_separator()
        file_menu.add_command(label="Export Database", command=self._on_export_database)
        file_menu.add_command(label="Backup Database", command=self._on_backup_database)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._on_exit)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Find Duplicates", command=self._on_find_duplicates)
        tools_menu.add_command(label="Database Statistics", command=self._on_show_statistics)
        tools_menu.add_command(label="Audit Log", command=self._on_show_audit_log)
        tools_menu.add_separator()
        tools_menu.add_command(label="Settings", command=self._on_settings)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="User Manual", command=self._on_user_manual)
        help_menu.add_command(label="About", command=self._on_about)
    
    def _create_main_layout(self):
        """Create the main layout with tabs."""
        # Create notebook (tabbed interface)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create tabs
        self.database_tab = DatabaseTab(self.notebook, self.db, self.hasher, self.config)
        self.search_tab = SearchTab(self.notebook, self.db, self.hasher, self.matcher, self.config)
        
        # Add tabs to notebook
        self.notebook.add(self.database_tab.frame, text="  Fingerprint Database  ")
        self.notebook.add(self.search_tab.frame, text="  Search Image  ")
        
        logger.info("Main layout created")
    
    def _create_status_bar(self):
        """Create the status bar."""
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Status label
        self.status_label = ttk.Label(self.status_bar, text="Ready", relief=tk.SUNKEN)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2, pady=2)
        
        # Database stats label
        self.stats_label = ttk.Label(self.status_bar, text="", relief=tk.SUNKEN)
        self.stats_label.pack(side=tk.RIGHT, padx=2, pady=2)
        
        # Update stats
        self._update_stats()
    
    def _update_stats(self):
        """Update database statistics in status bar."""
        try:
            if self.db:
                stats = self.db.get_statistics()
                total = stats.get('total_fingerprints', 0)
                size_mb = stats.get('database_size_mb', 0)
                self.stats_label.config(text=f"Database: {total} images | {size_mb:.2f} MB")
        except Exception as e:
            logger.error(f"Failed to update stats: {e}")
    
    def set_status(self, message: str):
        """
        Set status bar message.
        
        Args:
            message: Status message to display
        """
        self.status_label.config(text=message)
        self.root.update_idletasks()
    
    # Menu callbacks
    def _on_add_image(self):
        """Handle Add Image menu action."""
        self.notebook.select(0)  # Switch to database tab
        self.database_tab.add_single_image()
    
    def _on_batch_upload(self):
        """Handle Batch Upload menu action."""
        self.notebook.select(0)  # Switch to database tab
        self.database_tab.batch_upload()
    
    def _on_export_database(self):
        """Handle Export Database menu action."""
        try:
            filepath = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if filepath:
                # Get all fingerprints
                fingerprints = self.db.get_all_fingerprints()
                
                # Export to CSV
                from utils.export import ReportExporter
                exporter = ReportExporter()
                exporter.export_to_csv(fingerprints, os.path.basename(filepath))
                
                messagebox.showinfo("Success", f"Database exported to:\n{filepath}")
                logger.info(f"Database exported to: {filepath}")
        except Exception as e:
            logger.error(f"Export failed: {e}")
            messagebox.showerror("Error", f"Failed to export database:\n{e}")
    
    def _on_backup_database(self):
        """Handle Backup Database menu action."""
        try:
            filepath = filedialog.asksaveasfilename(
                defaultextension=".db",
                filetypes=[("Database files", "*.db"), ("All files", "*.*")]
            )
            
            if filepath:
                if self.db.backup(filepath):
                    messagebox.showinfo("Success", f"Database backed up to:\n{filepath}")
                    logger.info(f"Database backed up to: {filepath}")
                else:
                    messagebox.showerror("Error", "Failed to backup database")
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            messagebox.showerror("Error", f"Failed to backup database:\n{e}")
    
    def _on_exit(self):
        """Handle Exit menu action."""
        if messagebox.askokcancel("Exit", "Are you sure you want to exit?"):
            logger.info("Application closing")
            self.root.quit()
    
    def _on_find_duplicates(self):
        """Handle Find Duplicates menu action."""
        try:
            self.set_status("Finding duplicates...")
            
            # Get all fingerprints
            fingerprints = self.db.get_all_fingerprints()
            
            if not fingerprints:
                messagebox.showinfo("No Data", "No fingerprints in database")
                self.set_status("Ready")
                return
            
            # Find duplicates
            duplicate_groups = self.matcher.find_duplicates(fingerprints, strict=True)
            
            if duplicate_groups:
                # Show results
                result_text = f"Found {len(duplicate_groups)} duplicate groups:\n\n"
                for i, group in enumerate(duplicate_groups, 1):
                    result_text += f"Group {i} ({len(group)} images):\n"
                    for item in group:
                        result_text += f"  - {item['filename']}\n"
                    result_text += "\n"
                
                # Create results window
                result_window = tk.Toplevel(self.root)
                result_window.title("Duplicate Images Found")
                result_window.geometry("600x400")
                
                text_widget = tk.Text(result_window, wrap=tk.WORD)
                text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
                text_widget.insert(1.0, result_text)
                text_widget.config(state=tk.DISABLED)
                
                scrollbar = ttk.Scrollbar(text_widget)
                scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
                text_widget.config(yscrollcommand=scrollbar.set)
                scrollbar.config(command=text_widget.yview)
            else:
                messagebox.showinfo("No Duplicates", "No duplicate images found")
            
            self.set_status("Ready")
            
        except Exception as e:
            logger.error(f"Find duplicates failed: {e}")
            messagebox.showerror("Error", f"Failed to find duplicates:\n{e}")
            self.set_status("Ready")
    
    def _on_show_statistics(self):
        """Handle Show Statistics menu action."""
        try:
            stats = self.db.get_statistics()
            
            stats_text = "Database Statistics\n\n"
            stats_text += f"Total Fingerprints: {stats['total_fingerprints']}\n"
            stats_text += f"Total Image Size: {stats['total_image_size_mb']:.2f} MB\n"
            stats_text += f"Database Size: {stats['database_size_mb']:.2f} MB\n"
            
            messagebox.showinfo("Database Statistics", stats_text)
            
        except Exception as e:
            logger.error(f"Show statistics failed: {e}")
            messagebox.showerror("Error", f"Failed to get statistics:\n{e}")
    
    def _on_show_audit_log(self):
        """Handle Show Audit Log menu action."""
        try:
            logs = self.db.get_audit_logs(limit=100)
            
            if not logs:
                messagebox.showinfo("Audit Log", "No audit log entries found")
                return
            
            # Create audit log window
            log_window = tk.Toplevel(self.root)
            log_window.title("Audit Log")
            log_window.geometry("800x600")
            
            # Create treeview
            tree = ttk.Treeview(log_window, columns=('Timestamp', 'User', 'Action', 'Details'),
                               show='headings')
            tree.heading('Timestamp', text='Timestamp')
            tree.heading('User', text='User')
            tree.heading('Action', text='Action')
            tree.heading('Details', text='Details')
            
            tree.column('Timestamp', width=150)
            tree.column('User', width=100)
            tree.column('Action', width=100)
            tree.column('Details', width=400)
            
            # Add scrollbar
            scrollbar = ttk.Scrollbar(log_window, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscroll=scrollbar.set)
            
            # Pack widgets
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
            
            # Populate tree
            for log in logs:
                tree.insert('', tk.END, values=(
                    log['timestamp'],
                    log['user'],
                    log['action'],
                    log['details']
                ))
            
        except Exception as e:
            logger.error(f"Show audit log failed: {e}")
            messagebox.showerror("Error", f"Failed to show audit log:\n{e}")
    
    def _on_settings(self):
        """Handle Settings menu action."""
        dialog = SettingsDialog(self.root, self.config)
        if dialog.result:
            # Reload components with new settings
            self._setup_core_components()
            messagebox.showinfo("Settings", "Settings updated successfully")
    
    def _on_user_manual(self):
        """Handle User Manual menu action."""
        manual_path = "docs/USER_MANUAL.md"
        if os.path.exists(manual_path):
            os.startfile(manual_path)  # Windows
        else:
            messagebox.showinfo("User Manual",
                              "User manual not found.\nPlease refer to README.md")
    
    def _on_about(self):
        """Handle About menu action."""
        about_text = """Image Fingerprinting for Cybercrime Investigation
        
Version: 1.0.0

A comprehensive digital forensics tool for generating,
storing, and matching perceptual hashes of images.

Developed for cybercrime investigation and
digital forensics use-cases.

© 2025 Forensics Team
"""
        messagebox.showinfo("About", about_text)
