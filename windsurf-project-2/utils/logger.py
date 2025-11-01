"""
Logging Configuration Module

Sets up logging for the application with file and console handlers.
"""

import os
import logging
from logging.handlers import RotatingFileHandler
from typing import Optional


def setup_logger(config=None) -> logging.Logger:
    """
    Setup application logging.
    
    Args:
        config: Configuration object
        
    Returns:
        Configured logger instance
    """
    # Get configuration values
    if config:
        log_level = config.get('Logging', 'level', fallback='INFO')
        log_file = config.get('Logging', 'file', fallback='logs/app.log')
        max_size_mb = config.getint('Logging', 'max_size_mb', fallback=10)
        backup_count = config.getint('Logging', 'backup_count', fallback=5)
        console_enabled = config.getboolean('Logging', 'console_enabled', fallback=True)
        log_format = config.get('Logging', 'format',
                               fallback='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    else:
        log_level = 'INFO'
        log_file = 'logs/app.log'
        max_size_mb = 10
        backup_count = 5
        console_enabled = True
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Ensure log directory exists
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Remove existing handlers
    logger.handlers = []
    
    # Create formatter
    formatter = logging.Formatter(log_format)
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=max_size_mb * 1024 * 1024,
        backupCount=backup_count
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    if console_enabled:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    logger.info("Logging initialized")
    logger.info(f"Log level: {log_level}")
    logger.info(f"Log file: {log_file}")
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a specific module.
    
    Args:
        name: Name of the module
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)
