"""
Settings Dialog Module

Provides configuration interface for the application.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging

logger = logging.getLogger(__name__)


class SettingsDialog:
    """
    Settings configuration dialog.
    """
    
    def __init__(self, parent, config):
        """
        Initialize the settings dialog.
        
        Args:
            parent: Parent window
            config: Configuration object
        """
        self.parent = parent
        self.config = config
        self.result = False
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Settings")
        self.dialog.geometry("500x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Create UI
        self._create_widgets()
        
        # Center dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
        
        # Wait for dialog to close
        self.dialog.wait_window()
    
    def _create_widgets(self):
        """Create dialog widgets."""
        # Create notebook for categories
        notebook = ttk.Notebook(self.dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Matching settings
        matching_frame = ttk.Frame(notebook, padding=10)
        notebook.add(matching_frame, text="Matching")
        self._create_matching_settings(matching_frame)
        
        # Processing settings
        processing_frame = ttk.Frame(notebook, padding=10)
        notebook.add(processing_frame, text="Processing")
        self._create_processing_settings(processing_frame)
        
        # GUI settings
        gui_frame = ttk.Frame(notebook, padding=10)
        notebook.add(gui_frame, text="GUI")
        self._create_gui_settings(gui_frame)
        
        # Buttons
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="Save", command=self._on_save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self._on_cancel).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Reset to Defaults", command=self._on_reset).pack(side=tk.LEFT, padx=5)
    
    def _create_matching_settings(self, parent):
        """Create matching settings."""
        # Threshold
        ttk.Label(parent, text="Default Threshold:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.threshold_var = tk.IntVar(value=self.config.getint('Matching', 'default_threshold', fallback=10))
        threshold_spinbox = ttk.Spinbox(parent, from_=0, to=64, textvariable=self.threshold_var, width=10)
        threshold_spinbox.grid(row=0, column=1, sticky=tk.W, pady=5)
        ttk.Label(parent, text="(0-64, lower = stricter)").grid(row=0, column=2, sticky=tk.W, padx=5)
        
        # Algorithm weights
        ttk.Label(parent, text="Algorithm Weights:", font=('TkDefaultFont', 10, 'bold')).grid(
            row=1, column=0, columnspan=3, sticky=tk.W, pady=(15, 5))
        
        weights = self.config.get_algorithm_weights()
        
        ttk.Label(parent, text="pHash weight:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.phash_weight_var = tk.DoubleVar(value=weights.get('phash', 0.5))
        ttk.Entry(parent, textvariable=self.phash_weight_var, width=10).grid(row=2, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(parent, text="dHash weight:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.dhash_weight_var = tk.DoubleVar(value=weights.get('dhash', 0.3))
        ttk.Entry(parent, textvariable=self.dhash_weight_var, width=10).grid(row=3, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(parent, text="wHash weight:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.whash_weight_var = tk.DoubleVar(value=weights.get('whash', 0.2))
        ttk.Entry(parent, textvariable=self.whash_weight_var, width=10).grid(row=4, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(parent, text="(Weights should sum to 1.0)", font=('TkDefaultFont', 8, 'italic')).grid(
            row=5, column=0, columnspan=3, sticky=tk.W, pady=5)
    
    def _create_processing_settings(self, parent):
        """Create processing settings."""
        # Resize dimensions
        ttk.Label(parent, text="Resize Width:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.resize_width_var = tk.IntVar(value=self.config.getint('Processing', 'resize_width', fallback=512))
        ttk.Spinbox(parent, from_=128, to=2048, textvariable=self.resize_width_var, width=10).grid(
            row=0, column=1, sticky=tk.W, pady=5)
        ttk.Label(parent, text="pixels").grid(row=0, column=2, sticky=tk.W, padx=5)
        
        ttk.Label(parent, text="Resize Height:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.resize_height_var = tk.IntVar(value=self.config.getint('Processing', 'resize_height', fallback=512))
        ttk.Spinbox(parent, from_=128, to=2048, textvariable=self.resize_height_var, width=10).grid(
            row=1, column=1, sticky=tk.W, pady=5)
        ttk.Label(parent, text="pixels").grid(row=1, column=2, sticky=tk.W, padx=5)
        
        # Grayscale conversion
        self.grayscale_var = tk.BooleanVar(value=self.config.getboolean('Processing', 'convert_grayscale', fallback=True))
        ttk.Checkbutton(parent, text="Convert to grayscale", variable=self.grayscale_var).grid(
            row=2, column=0, columnspan=3, sticky=tk.W, pady=10)
        
        # Batch size
        ttk.Label(parent, text="Max Batch Size:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.batch_size_var = tk.IntVar(value=self.config.getint('Processing', 'max_batch_size', fallback=1000))
        ttk.Spinbox(parent, from_=10, to=10000, textvariable=self.batch_size_var, width=10).grid(
            row=3, column=1, sticky=tk.W, pady=5)
        
        # Worker threads
        ttk.Label(parent, text="Worker Threads:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.worker_threads_var = tk.IntVar(value=self.config.getint('Processing', 'worker_threads', fallback=4))
        ttk.Spinbox(parent, from_=1, to=16, textvariable=self.worker_threads_var, width=10).grid(
            row=4, column=1, sticky=tk.W, pady=5)
    
    def _create_gui_settings(self, parent):
        """Create GUI settings."""
        # Window size
        ttk.Label(parent, text="Window Width:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.window_width_var = tk.IntVar(value=self.config.getint('GUI', 'window_width', fallback=1200))
        ttk.Spinbox(parent, from_=800, to=2560, textvariable=self.window_width_var, width=10).grid(
            row=0, column=1, sticky=tk.W, pady=5)
        ttk.Label(parent, text="pixels").grid(row=0, column=2, sticky=tk.W, padx=5)
        
        ttk.Label(parent, text="Window Height:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.window_height_var = tk.IntVar(value=self.config.getint('GUI', 'window_height', fallback=800))
        ttk.Spinbox(parent, from_=600, to=1440, textvariable=self.window_height_var, width=10).grid(
            row=1, column=1, sticky=tk.W, pady=5)
        ttk.Label(parent, text="pixels").grid(row=1, column=2, sticky=tk.W, padx=5)
        
        # Thumbnail size
        ttk.Label(parent, text="Thumbnail Size:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.thumbnail_size_var = tk.IntVar(value=self.config.getint('GUI', 'thumbnail_size', fallback=150))
        ttk.Spinbox(parent, from_=50, to=500, textvariable=self.thumbnail_size_var, width=10).grid(
            row=2, column=1, sticky=tk.W, pady=5)
        ttk.Label(parent, text="pixels").grid(row=2, column=2, sticky=tk.W, padx=5)
    
    def _on_save(self):
        """Save settings."""
        try:
            # Validate weights
            total_weight = (self.phash_weight_var.get() + 
                          self.dhash_weight_var.get() + 
                          self.whash_weight_var.get())
            
            if abs(total_weight - 1.0) > 0.01:
                messagebox.showerror("Invalid Weights",
                                   f"Algorithm weights must sum to 1.0\nCurrent sum: {total_weight:.2f}")
                return
            
            # Save matching settings
            self.config.set('Matching', 'default_threshold', str(self.threshold_var.get()))
            weights_str = f"phash:{self.phash_weight_var.get()},dhash:{self.dhash_weight_var.get()},whash:{self.whash_weight_var.get()}"
            self.config.set('Matching', 'algorithm_weights', weights_str)
            
            # Save processing settings
            self.config.set('Processing', 'resize_width', str(self.resize_width_var.get()))
            self.config.set('Processing', 'resize_height', str(self.resize_height_var.get()))
            self.config.set('Processing', 'convert_grayscale', str(self.grayscale_var.get()))
            self.config.set('Processing', 'max_batch_size', str(self.batch_size_var.get()))
            self.config.set('Processing', 'worker_threads', str(self.worker_threads_var.get()))
            
            # Save GUI settings
            self.config.set('GUI', 'window_width', str(self.window_width_var.get()))
            self.config.set('GUI', 'window_height', str(self.window_height_var.get()))
            self.config.set('GUI', 'thumbnail_size', str(self.thumbnail_size_var.get()))
            
            # Save to file
            if self.config.save():
                self.result = True
                self.dialog.destroy()
                logger.info("Settings saved successfully")
            else:
                messagebox.showerror("Error", "Failed to save settings")
                
        except Exception as e:
            logger.error(f"Failed to save settings: {e}")
            messagebox.showerror("Error", f"Failed to save settings:\n{e}")
    
    def _on_cancel(self):
        """Cancel settings."""
        self.result = False
        self.dialog.destroy()
    
    def _on_reset(self):
        """Reset to default settings."""
        if messagebox.askyesno("Reset Settings", "Reset all settings to defaults?"):
            # Reset to defaults
            self.threshold_var.set(10)
            self.phash_weight_var.set(0.5)
            self.dhash_weight_var.set(0.3)
            self.whash_weight_var.set(0.2)
            self.resize_width_var.set(512)
            self.resize_height_var.set(512)
            self.grayscale_var.set(True)
            self.batch_size_var.set(1000)
            self.worker_threads_var.set(4)
            self.window_width_var.set(1200)
            self.window_height_var.set(800)
            self.thumbnail_size_var.set(150)
