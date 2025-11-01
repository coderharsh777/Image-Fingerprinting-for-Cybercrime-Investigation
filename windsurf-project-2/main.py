#!/usr/bin/env python3
"""
Image Fingerprinting for Cybercrime Investigation
Main Application Entry Point

This is the main entry point for the Image Fingerprinting application.
It initializes the GUI and starts the application.

Author: Forensics Team
Version: 1.0.0
License: MIT
"""

import sys
import os
import argparse
import tkinter as tk
from tkinter import messagebox

# Add project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.logger import setup_logger
from utils.config import Config
from db.database import Database
from gui.main_window import MainWindow


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Image Fingerprinting for Cybercrime Investigation'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='config.ini',
        help='Path to configuration file (default: config.ini)'
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug mode with verbose logging'
    )
    parser.add_argument(
        '--init-db',
        action='store_true',
        help='Initialize database and exit'
    )
    parser.add_argument(
        '--version',
        action='version',
        version='Image Fingerprinting System v1.0.0'
    )
    return parser.parse_args()


def initialize_directories():
    """Create necessary directories if they don't exist."""
    directories = [
        'data',
        'logs',
        'reports',
        'resources/icons',
        'resources/sample_images'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"[OK] Directory created/verified: {directory}")


def initialize_database(config):
    """Initialize the database."""
    try:
        db_path = config.get('Database', 'path', fallback='data/fingerprints.db')
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Initialize database
        db = Database(db_path)
        print(f"[OK] Database initialized: {db_path}")
        
        # Test connection
        stats = db.get_statistics()
        print(f"  - Total fingerprints: {stats['total_fingerprints']}")
        print(f"  - Database size: {stats['database_size_mb']:.2f} MB")
        
        return True
    except Exception as e:
        print(f"[ERROR] Database initialization failed: {e}")
        return False


def main():
    """Main application entry point."""
    # Parse command line arguments
    args = parse_arguments()
    
    # Print banner
    print("=" * 60)
    print("  Image Fingerprinting for Cybercrime Investigation")
    print("  Version 1.0.0")
    print("=" * 60)
    print()
    
    try:
        # Initialize directories
        print("Initializing directories...")
        initialize_directories()
        print()
        
        # Load configuration
        print(f"Loading configuration from: {args.config}")
        config = Config(args.config)
        
        # Override debug mode if specified
        if args.debug:
            config.set('Logging', 'level', 'DEBUG')
            config.set('Advanced', 'debug_mode', 'true')
        
        print("[OK] Configuration loaded")
        print()
        
        # Setup logging
        logger = setup_logger(config)
        logger.info("Application starting...")
        logger.info(f"Python version: {sys.version}")
        logger.info(f"Platform: {sys.platform}")
        
        # Initialize database
        print("Initializing database...")
        if not initialize_database(config):
            logger.error("Failed to initialize database")
            sys.exit(1)
        print()
        
        # If --init-db flag is set, exit after database initialization
        if args.init_db:
            print("Database initialization complete. Exiting.")
            sys.exit(0)
        
        # Start GUI application
        print("Starting GUI application...")
        logger.info("Launching GUI...")
        
        # Create root window
        root = tk.Tk()
        
        # Set window icon (if available)
        try:
            icon_path = 'resources/icons/app_icon.ico'
            if os.path.exists(icon_path):
                root.iconbitmap(icon_path)
        except Exception as e:
            logger.warning(f"Could not set window icon: {e}")
        
        # Create main application window
        app = MainWindow(root, config)
        
        # Center window on screen
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        logger.info("GUI initialized successfully")
        print("[OK] Application started successfully")
        print()
        print("Close the application window to exit.")
        print("=" * 60)
        
        # Start the GUI event loop
        root.mainloop()
        
        logger.info("Application closed normally")
        
    except KeyboardInterrupt:
        print("\n\nApplication interrupted by user")
        logger.info("Application interrupted by user (Ctrl+C)")
        sys.exit(0)
        
    except Exception as e:
        error_msg = f"Fatal error: {str(e)}"
        print(f"\n[ERROR] {error_msg}")
        
        # Try to log the error
        try:
            logger.critical(error_msg, exc_info=True)
        except:
            pass
        
        # Show error dialog if possible
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "Fatal Error",
                f"The application encountered a fatal error:\n\n{str(e)}\n\n"
                "Please check the log file for details."
            )
        except:
            pass
        
        sys.exit(1)


if __name__ == '__main__':
    main()
