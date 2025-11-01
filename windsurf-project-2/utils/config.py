"""
Configuration Management Module

Handles loading and accessing configuration settings.
"""

import os
import configparser
import logging

logger = logging.getLogger(__name__)


class Config:
    """
    Configuration manager for the application.
    
    Wraps configparser with additional functionality.
    """
    
    def __init__(self, config_file: str = 'config.ini'):
        """
        Initialize configuration.
        
        Args:
            config_file: Path to configuration file
        """
        self.config_file = config_file
        self.config = configparser.ConfigParser()
        
        # Load configuration
        if os.path.exists(config_file):
            self.config.read(config_file)
            logger.info(f"Configuration loaded from: {config_file}")
        else:
            logger.warning(f"Configuration file not found: {config_file}")
            self._create_default_config()
    
    def _create_default_config(self):
        """Create default configuration."""
        self.config['Database'] = {
            'path': 'data/fingerprints.db',
            'backup_enabled': 'true'
        }
        
        self.config['Matching'] = {
            'default_threshold': '10',
            'algorithm_weights': 'phash:0.5,dhash:0.3,whash:0.2'
        }
        
        self.config['Processing'] = {
            'resize_width': '512',
            'resize_height': '512',
            'convert_grayscale': 'true',
            'max_batch_size': '1000',
            'worker_threads': '4'
        }
        
        self.config['GUI'] = {
            'theme': 'default',
            'window_width': '1200',
            'window_height': '800',
            'thumbnail_size': '150'
        }
        
        self.config['Logging'] = {
            'level': 'INFO',
            'file': 'logs/app.log',
            'max_size_mb': '10',
            'backup_count': '5',
            'console_enabled': 'true'
        }
        
        self.config['Export'] = {
            'default_format': 'pdf',
            'output_dir': 'reports/',
            'include_thumbnails': 'true'
        }
        
        logger.info("Default configuration created")
    
    def get(self, section: str, option: str, fallback=None):
        """
        Get a configuration value.
        
        Args:
            section: Configuration section
            option: Configuration option
            fallback: Default value if not found
            
        Returns:
            Configuration value
        """
        try:
            return self.config.get(section, option, fallback=fallback)
        except (configparser.NoSectionError, configparser.NoOptionError):
            return fallback
    
    def getint(self, section: str, option: str, fallback=0):
        """Get an integer configuration value."""
        try:
            return self.config.getint(section, option, fallback=fallback)
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            return fallback
    
    def getfloat(self, section: str, option: str, fallback=0.0):
        """Get a float configuration value."""
        try:
            return self.config.getfloat(section, option, fallback=fallback)
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            return fallback
    
    def getboolean(self, section: str, option: str, fallback=False):
        """Get a boolean configuration value."""
        try:
            return self.config.getboolean(section, option, fallback=fallback)
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            return fallback
    
    def set(self, section: str, option: str, value):
        """
        Set a configuration value.
        
        Args:
            section: Configuration section
            option: Configuration option
            value: Value to set
        """
        if not self.config.has_section(section):
            self.config.add_section(section)
        
        self.config.set(section, option, str(value))
    
    def save(self):
        """Save configuration to file."""
        try:
            with open(self.config_file, 'w') as f:
                self.config.write(f)
            logger.info(f"Configuration saved to: {self.config_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            return False
    
    def get_algorithm_weights(self):
        """
        Parse algorithm weights from configuration.
        
        Returns:
            Dictionary of algorithm weights
        """
        weights_str = self.get('Matching', 'algorithm_weights',
                              fallback='phash:0.5,dhash:0.3,whash:0.2')
        
        weights = {}
        for pair in weights_str.split(','):
            if ':' in pair:
                algo, weight = pair.split(':')
                weights[algo.strip()] = float(weight.strip())
        
        return weights
