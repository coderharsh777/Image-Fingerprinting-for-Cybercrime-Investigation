"""
Search Tab Module

Handles image search and matching operations.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import logging
import os
from PIL import Image, ImageTk
from threading import Thread

logger = logging.getLogger(__name__)


class SearchTab:
    """
    Search tab for finding similar images.
    """
    
    def __init__(self, parent, db, hasher, matcher, config):
        """
        Initialize the search tab.
        
        Args:
            parent: Parent widget
            db: Database instance
            hasher: ImageHasher instance
            matcher: ImageMatcher instance
            config: Configuration object
        """
        self.parent = parent
        self.db = db
        self.hasher = hasher
        self.matcher = matcher
        self.config = config
        
        self.query_image_path = None
        self.search_results = []
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        
        # Create UI
        self._create_query_panel()
        self._create_controls_panel()
        self._create_results_panel()
        
        logger.info("Search tab initialized")
    
    def _create_query_panel(self):
        """Create query image panel."""
        query_frame = ttk.LabelFrame(self.frame, text="Query Image", padding=10)
        query_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        # Left side - thumbnail
        left_frame = ttk.Frame(query_frame)
        left_frame.pack(side=tk.LEFT, padx=10)
        
        self.query_thumbnail = ttk.Label(left_frame, text="No image loaded\n\nClick 'Upload Query Image' to begin")
        self.query_thumbnail.pack()
        
        # Right side - info and buttons
        right_frame = ttk.Frame(query_frame)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        
        self.query_info_text = tk.Text(right_frame, height=8, width=50, wrap=tk.WORD)
        self.query_info_text.pack(fill=tk.BOTH, expand=True)
        self.query_info_text.config(state=tk.DISABLED)
        
        button_frame = ttk.Frame(right_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Upload Query Image", command=self.upload_query_image).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Clear", command=self.clear_query).pack(side=tk.LEFT, padx=2)
    
    def _create_controls_panel(self):
        """Create search controls panel."""
        controls_frame = ttk.LabelFrame(self.frame, text="Search Parameters", padding=10)
        controls_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        # Threshold slider
        threshold_frame = ttk.Frame(controls_frame)
        threshold_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(threshold_frame, text="Similarity Threshold:").pack(side=tk.LEFT, padx=5)
        
        self.threshold_var = tk.IntVar(value=self.matcher.threshold)
        self.threshold_scale = ttk.Scale(
            threshold_frame,
            from_=0,
            to=20,
            orient=tk.HORIZONTAL,
            variable=self.threshold_var,
            command=self._on_threshold_change
        )
        self.threshold_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        self.threshold_label = ttk.Label(threshold_frame, text=f"{self.threshold_var.get()}")
        self.threshold_label.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(threshold_frame, text="(Lower = Stricter)").pack(side=tk.LEFT, padx=5)
        
        # Search button
        button_frame = ttk.Frame(controls_frame)
        button_frame.pack(fill=tk.X, pady=5)
        
        self.search_button = ttk.Button(button_frame, text="Search", command=self.perform_search, state=tk.DISABLED)
        self.search_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Export Results", command=self.export_results).pack(side=tk.LEFT, padx=5)
    
    def _create_results_panel(self):
        """Create results display panel."""
        results_frame = ttk.LabelFrame(self.frame, text="Search Results", padding=10)
        results_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create treeview
        columns = ('Rank', 'Filename', 'Similarity', 'Quality', 'Dimensions', 'Path')
        self.results_tree = ttk.Treeview(results_frame, columns=columns, show='headings', selectmode='browse')
        
        # Configure columns
        self.results_tree.heading('Rank', text='Rank')
        self.results_tree.heading('Filename', text='Filename')
        self.results_tree.heading('Similarity', text='Similarity')
        self.results_tree.heading('Quality', text='Match Quality')
        self.results_tree.heading('Dimensions', text='Dimensions')
        self.results_tree.heading('Path', text='Path')
        
        self.results_tree.column('Rank', width=50)
        self.results_tree.column('Filename', width=200)
        self.results_tree.column('Similarity', width=100)
        self.results_tree.column('Quality', width=100)
        self.results_tree.column('Dimensions', width=100)
        self.results_tree.column('Path', width=300)
        
        # Add scrollbars
        vsb = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        hsb = ttk.Scrollbar(results_frame, orient=tk.HORIZONTAL, command=self.results_tree.xview)
        self.results_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # Pack widgets
        self.results_tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        results_frame.grid_rowconfigure(0, weight=1)
        results_frame.grid_columnconfigure(0, weight=1)
        
        # Bind double-click to view image
        self.results_tree.bind('<Double-1>', self.view_result_image)
    
    def _on_threshold_change(self, value):
        """Handle threshold slider change."""
        self.threshold_label.config(text=f"{int(float(value))}")
        self.matcher.threshold = int(float(value))
    
    def upload_query_image(self):
        """Upload query image."""
        try:
            filepath = filedialog.askopenfilename(
                title="Select Query Image",
                filetypes=[
                    ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.webp"),
                    ("All files", "*.*")
                ]
            )
            
            if not filepath:
                return
            
            self.query_image_path = filepath
            
            # Update thumbnail
            img = Image.open(filepath)
            img.thumbnail((200, 200))
            photo = ImageTk.PhotoImage(img)
            self.query_thumbnail.config(image=photo, text="")
            self.query_thumbnail.image = photo
            
            # Update info
            metadata = self.hasher.preprocessor.get_image_metadata(filepath)
            info_text = f"""Filename: {metadata['filename']}
Size: {metadata['file_size'] / (1024*1024):.2f} MB
Dimensions: {metadata['width']} x {metadata['height']}
Format: {metadata['format']}
"""
            
            self.query_info_text.config(state=tk.NORMAL)
            self.query_info_text.delete(1.0, tk.END)
            self.query_info_text.insert(1.0, info_text)
            self.query_info_text.config(state=tk.DISABLED)
            
            # Enable search button
            self.search_button.config(state=tk.NORMAL)
            
            logger.info(f"Query image loaded: {filepath}")
            
        except Exception as e:
            logger.error(f"Failed to load query image: {e}")
            messagebox.showerror("Error", f"Failed to load image:\n{e}")
    
    def clear_query(self):
        """Clear query image."""
        self.query_image_path = None
        self.query_thumbnail.config(image="", text="No image loaded\n\nClick 'Upload Query Image' to begin")
        self.query_info_text.config(state=tk.NORMAL)
        self.query_info_text.delete(1.0, tk.END)
        self.query_info_text.config(state=tk.DISABLED)
        self.search_button.config(state=tk.DISABLED)
        
        # Clear results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        self.search_results = []
    
    def perform_search(self):
        """Perform similarity search."""
        if not self.query_image_path:
            messagebox.showwarning("No Query Image", "Please upload a query image first")
            return
        
        try:
            # Create progress window
            progress_window = tk.Toplevel(self.frame)
            progress_window.title("Searching...")
            progress_window.geometry("300x100")
            progress_window.transient(self.frame)
            
            ttk.Label(progress_window, text="Searching for similar images...").pack(pady=10)
            progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
            progress_bar.pack(fill=tk.X, padx=20, pady=10)
            progress_bar.start()
            
            # Search in thread
            def search():
                try:
                    # Compute query hashes
                    query_hashes = self.hasher.compute_hashes(self.query_image_path)
                    
                    if not query_hashes:
                        progress_window.after(0, progress_window.destroy)
                        self.frame.after(0, lambda: messagebox.showerror(
                            "Error", "Failed to compute hashes for query image"))
                        return
                    
                    # Get all fingerprints from database
                    database_entries = self.db.get_all_fingerprints()
                    
                    if not database_entries:
                        progress_window.after(0, progress_window.destroy)
                        self.frame.after(0, lambda: messagebox.showinfo(
                            "No Data", "No fingerprints in database"))
                        return
                    
                    # Find matches
                    matches = self.matcher.find_matches(query_hashes, database_entries, return_all=False)
                    
                    # Store results
                    self.search_results = []
                    for entry_id, score, entry in matches:
                        similarity_pct = self.matcher.calculate_similarity_percentage(score)
                        quality = self.matcher.get_match_quality(score)
                        
                        result = {
                            'id': entry_id,
                            'filename': entry['filename'],
                            'filepath': entry['filepath'],
                            'similarity_score': score,
                            'similarity_percentage': similarity_pct,
                            'match_quality': quality,
                            'width': entry['width'],
                            'height': entry['height'],
                            'file_size': entry['file_size'],
                            'created_at': entry['created_at']
                        }
                        self.search_results.append(result)
                    
                    # Update UI
                    progress_window.after(0, progress_window.destroy)
                    self.frame.after(0, self._display_results)
                    
                except Exception as e:
                    logger.error(f"Search failed: {e}")
                    progress_window.after(0, progress_window.destroy)
                    self.frame.after(0, lambda: messagebox.showerror(
                        "Error", f"Search failed:\n{e}"))
            
            Thread(target=search, daemon=True).start()
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            messagebox.showerror("Error", f"Search failed:\n{e}")
    
    def _display_results(self):
        """Display search results in treeview."""
        # Clear existing results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        if not self.search_results:
            messagebox.showinfo("No Matches", "No matching images found")
            return
        
        # Populate results
        for rank, result in enumerate(self.search_results, 1):
            dimensions = f"{result['width']}x{result['height']}"
            
            self.results_tree.insert('', tk.END, values=(
                rank,
                result['filename'],
                f"{result['similarity_percentage']}%",
                result['match_quality'],
                dimensions,
                result['filepath']
            ))
        
        messagebox.showinfo("Search Complete", f"Found {len(self.search_results)} matching images")
        logger.info(f"Search complete: {len(self.search_results)} matches found")
    
    def view_result_image(self, event):
        """View selected result image."""
        try:
            selection = self.results_tree.selection()
            if not selection:
                return
            
            item = self.results_tree.item(selection[0])
            filepath = item['values'][5]
            
            if os.path.exists(filepath):
                # Open with default viewer
                os.startfile(filepath)  # Windows
            else:
                messagebox.showerror("Error", "Image file not found")
                
        except Exception as e:
            logger.error(f"Failed to view image: {e}")
            messagebox.showerror("Error", f"Failed to view image:\n{e}")
    
    def export_results(self):
        """Export search results to report."""
        if not self.search_results:
            messagebox.showwarning("No Results", "No search results to export")
            return
        
        try:
            # Ask for format
            format_choice = messagebox.askquestion(
                "Export Format",
                "Export as PDF?\n\n(Click 'No' for CSV format)",
                icon='question'
            )
            
            from utils.export import ReportExporter
            exporter = ReportExporter()
            
            if format_choice == 'yes':
                # Export as PDF
                query_info = {
                    'query_image': os.path.basename(self.query_image_path),
                    'threshold': self.matcher.threshold,
                    'match_count': len(self.search_results)
                }
                
                filepath = exporter.export_to_pdf(
                    self.search_results,
                    query_info=query_info,
                    include_thumbnails=True
                )
                
                messagebox.showinfo("Success", f"Results exported to:\n{filepath}")
            else:
                # Export as CSV
                filepath = exporter.export_to_csv(self.search_results)
                messagebox.showinfo("Success", f"Results exported to:\n{filepath}")
            
            logger.info(f"Results exported to: {filepath}")
            
        except Exception as e:
            logger.error(f"Export failed: {e}")
            messagebox.showerror("Error", f"Failed to export results:\n{e}")
