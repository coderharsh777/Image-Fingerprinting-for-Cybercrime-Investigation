"""
Database Tab Module

Manages the fingerprint database view and operations.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import logging
import os
from PIL import Image, ImageTk
from threading import Thread

logger = logging.getLogger(__name__)


class DatabaseTab:
    """
    Database management tab.
    
    Displays fingerprints in database and provides add/remove operations.
    """
    
    def __init__(self, parent, db, hasher, config):
        """
        Initialize the database tab.
        
        Args:
            parent: Parent widget
            db: Database instance
            hasher: ImageHasher instance
            config: Configuration object
        """
        self.parent = parent
        self.db = db
        self.hasher = hasher
        self.config = config
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        
        # Create UI
        self._create_toolbar()
        self._create_database_view()
        self._create_details_panel()
        
        # Load initial data
        self.refresh_database()
        
        logger.info("Database tab initialized")
    
    def _create_toolbar(self):
        """Create toolbar with action buttons."""
        toolbar = ttk.Frame(self.frame)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="Add Image", command=self.add_single_image).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Batch Upload", command=self.batch_upload).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Remove Selected", command=self.remove_selected).pack(side=tk.LEFT, padx=2)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        ttk.Button(toolbar, text="Refresh", command=self.refresh_database).pack(side=tk.LEFT, padx=2)
        
        # Search box
        ttk.Label(toolbar, text="Search:").pack(side=tk.LEFT, padx=(10, 2))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=2)
        self.search_entry.bind('<Return>', lambda e: self.search_database())
        ttk.Button(toolbar, text="Search", command=self.search_database).pack(side=tk.LEFT, padx=2)
    
    def _create_database_view(self):
        """Create treeview for database entries."""
        # Create frame
        view_frame = ttk.Frame(self.frame)
        view_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create treeview
        columns = ('ID', 'Filename', 'Size', 'Dimensions', 'Added')
        self.tree = ttk.Treeview(view_frame, columns=columns, show='headings', selectmode='browse')
        
        # Configure columns
        self.tree.heading('ID', text='ID')
        self.tree.heading('Filename', text='Filename')
        self.tree.heading('Size', text='Size')
        self.tree.heading('Dimensions', text='Dimensions')
        self.tree.heading('Added', text='Added')
        
        self.tree.column('ID', width=50)
        self.tree.column('Filename', width=250)
        self.tree.column('Size', width=80)
        self.tree.column('Dimensions', width=100)
        self.tree.column('Added', width=150)
        
        # Add scrollbars
        vsb = ttk.Scrollbar(view_frame, orient=tk.VERTICAL, command=self.tree.yview)
        hsb = ttk.Scrollbar(view_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # Pack widgets
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        view_frame.grid_rowconfigure(0, weight=1)
        view_frame.grid_columnconfigure(0, weight=1)
        
        # Bind selection event
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
    
    def _create_details_panel(self):
        """Create details panel for selected image."""
        details_frame = ttk.LabelFrame(self.frame, text="Details", padding=10)
        details_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=5, pady=5, ipadx=10)
        
        # Thumbnail
        self.thumbnail_label = ttk.Label(details_frame, text="No image selected")
        self.thumbnail_label.pack(pady=10)
        
        # Details text
        self.details_text = tk.Text(details_frame, width=40, height=20, wrap=tk.WORD)
        self.details_text.pack(fill=tk.BOTH, expand=True)
        self.details_text.config(state=tk.DISABLED)
    
    def refresh_database(self):
        """Refresh database view."""
        try:
            # Clear existing items
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Get all fingerprints
            fingerprints = self.db.get_all_fingerprints()
            
            # Populate tree
            for fp in fingerprints:
                size_mb = fp['file_size'] / (1024 * 1024) if fp['file_size'] else 0
                dimensions = f"{fp['width']}x{fp['height']}" if fp['width'] and fp['height'] else "N/A"
                added = fp['created_at'][:19] if fp['created_at'] else "N/A"
                
                self.tree.insert('', tk.END, values=(
                    fp['id'],
                    fp['filename'],
                    f"{size_mb:.2f} MB",
                    dimensions,
                    added
                ))
            
            logger.info(f"Database refreshed: {len(fingerprints)} entries")
            
        except Exception as e:
            logger.error(f"Failed to refresh database: {e}")
            messagebox.showerror("Error", f"Failed to refresh database:\n{e}")
    
    def search_database(self):
        """Search database by filename."""
        try:
            search_term = self.search_var.get().strip()
            
            if not search_term:
                self.refresh_database()
                return
            
            # Clear existing items
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Search
            results = self.db.search_by_filename(search_term)
            
            # Populate tree
            for fp in results:
                size_mb = fp['file_size'] / (1024 * 1024) if fp['file_size'] else 0
                dimensions = f"{fp['width']}x{fp['height']}" if fp['width'] and fp['height'] else "N/A"
                added = fp['created_at'][:19] if fp['created_at'] else "N/A"
                
                self.tree.insert('', tk.END, values=(
                    fp['id'],
                    fp['filename'],
                    f"{size_mb:.2f} MB",
                    dimensions,
                    added
                ))
            
            logger.info(f"Search completed: {len(results)} results")
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            messagebox.showerror("Error", f"Search failed:\n{e}")
    
    def on_select(self, event):
        """Handle selection event."""
        try:
            selection = self.tree.selection()
            if not selection:
                return
            
            # Get selected item
            item = self.tree.item(selection[0])
            fp_id = item['values'][0]
            
            # Get fingerprint details
            fp = self.db.get_fingerprint(fp_id)
            if not fp:
                return
            
            # Update thumbnail
            self._update_thumbnail(fp['filepath'])
            
            # Update details
            self._update_details(fp)
            
        except Exception as e:
            logger.error(f"Failed to handle selection: {e}")
    
    def _update_thumbnail(self, filepath):
        """Update thumbnail display."""
        try:
            if os.path.exists(filepath):
                img = Image.open(filepath)
                img.thumbnail((200, 200))
                photo = ImageTk.PhotoImage(img)
                self.thumbnail_label.config(image=photo, text="")
                self.thumbnail_label.image = photo  # Keep reference
            else:
                self.thumbnail_label.config(image="", text="Image not found")
        except Exception as e:
            logger.error(f"Failed to update thumbnail: {e}")
            self.thumbnail_label.config(image="", text="Error loading image")
    
    def _update_details(self, fp):
        """Update details panel."""
        try:
            self.details_text.config(state=tk.NORMAL)
            self.details_text.delete(1.0, tk.END)
            
            details = f"""ID: {fp['id']}
Filename: {fp['filename']}
Path: {fp['filepath']}
Size: {fp['file_size'] / (1024*1024):.2f} MB
Dimensions: {fp['width']} x {fp['height']}
Format: {fp['format']}
Mode: {fp['mode']}

Hashes:
pHash: {fp['phash']}
dHash: {fp['dhash']}
wHash: {fp['whash']}

Added: {fp['created_at']}
Added By: {fp['added_by']}
"""
            
            self.details_text.insert(1.0, details)
            self.details_text.config(state=tk.DISABLED)
            
        except Exception as e:
            logger.error(f"Failed to update details: {e}")
    
    def add_single_image(self):
        """Add a single image to database."""
        try:
            filepath = filedialog.askopenfilename(
                title="Select Image",
                filetypes=[
                    ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.webp"),
                    ("All files", "*.*")
                ]
            )
            
            if not filepath:
                return
            
            # Process in thread
            def process():
                try:
                    # Compute hashes
                    result = self.hasher.compute_hashes_with_metadata(filepath)
                    
                    if result:
                        # Add to database
                        fp_id = self.db.add_fingerprint(
                            filename=result['metadata']['filename'],
                            filepath=result['metadata']['filepath'],
                            phash=result['hashes']['phash'],
                            dhash=result['hashes']['dhash'],
                            whash=result['hashes']['whash'],
                            ahash=result['hashes']['ahash'],
                            metadata=result['metadata']
                        )
                        
                        if fp_id:
                            self.frame.after(0, lambda: messagebox.showinfo(
                                "Success", f"Image added successfully (ID: {fp_id})"))
                            self.frame.after(0, self.refresh_database)
                        else:
                            self.frame.after(0, lambda: messagebox.showerror(
                                "Error", "Failed to add image to database"))
                    else:
                        self.frame.after(0, lambda: messagebox.showerror(
                            "Error", "Failed to process image"))
                
                except Exception as e:
                    logger.error(f"Failed to add image: {e}")
                    self.frame.after(0, lambda: messagebox.showerror(
                        "Error", f"Failed to add image:\n{e}"))
            
            Thread(target=process, daemon=True).start()
            
        except Exception as e:
            logger.error(f"Add image failed: {e}")
            messagebox.showerror("Error", f"Failed to add image:\n{e}")
    
    def batch_upload(self):
        """Batch upload images from folder."""
        try:
            folder = filedialog.askdirectory(title="Select Folder")
            
            if not folder:
                return
            
            # Create progress window
            progress_window = tk.Toplevel(self.frame)
            progress_window.title("Batch Upload")
            progress_window.geometry("400x150")
            progress_window.transient(self.frame)
            
            ttk.Label(progress_window, text="Processing images...").pack(pady=10)
            progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
            progress_bar.pack(fill=tk.X, padx=20, pady=10)
            progress_bar.start()
            
            status_label = ttk.Label(progress_window, text="")
            status_label.pack(pady=5)
            
            # Process in thread
            def process():
                try:
                    results = self.hasher.scan_folder(folder, recursive=True, show_progress=False)
                    
                    success_count = 0
                    for filepath, result in results:
                        if result:
                            fp_id = self.db.add_fingerprint(
                                filename=result['metadata']['filename'],
                                filepath=result['metadata']['filepath'],
                                phash=result['hashes']['phash'],
                                dhash=result['hashes']['dhash'],
                                whash=result['hashes']['whash'],
                                ahash=result['hashes']['ahash'],
                                metadata=result['metadata']
                            )
                            if fp_id:
                                success_count += 1
                    
                    progress_window.after(0, progress_window.destroy)
                    self.frame.after(0, lambda: messagebox.showinfo(
                        "Batch Upload Complete",
                        f"Successfully added {success_count} out of {len(results)} images"))
                    self.frame.after(0, self.refresh_database)
                    
                except Exception as e:
                    logger.error(f"Batch upload failed: {e}")
                    progress_window.after(0, progress_window.destroy)
                    self.frame.after(0, lambda: messagebox.showerror(
                        "Error", f"Batch upload failed:\n{e}"))
            
            Thread(target=process, daemon=True).start()
            
        except Exception as e:
            logger.error(f"Batch upload failed: {e}")
            messagebox.showerror("Error", f"Batch upload failed:\n{e}")
    
    def remove_selected(self):
        """Remove selected fingerprint from database."""
        try:
            selection = self.tree.selection()
            if not selection:
                messagebox.showwarning("No Selection", "Please select an entry to remove")
                return
            
            # Get selected item
            item = self.tree.item(selection[0])
            fp_id = item['values'][0]
            filename = item['values'][1]
            
            # Confirm deletion
            if messagebox.askyesno("Confirm Deletion",
                                  f"Are you sure you want to remove:\n{filename}?"):
                if self.db.delete_fingerprint(fp_id):
                    messagebox.showinfo("Success", "Fingerprint removed successfully")
                    self.refresh_database()
                else:
                    messagebox.showerror("Error", "Failed to remove fingerprint")
            
        except Exception as e:
            logger.error(f"Remove failed: {e}")
            messagebox.showerror("Error", f"Failed to remove fingerprint:\n{e}")
